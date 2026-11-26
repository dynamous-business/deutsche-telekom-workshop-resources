#!/usr/bin/env python3
"""spec_lint.py - deterministic checks on a PRD + spec before anyone builds from them.

Standard library only (runs under `python -S`), so an agent never has to install anything.

    python spec_lint.py <folder | spec.md> [--json]

A folder is read as PRD.md + spec.md; if it has neither, every .md file in it is read.
A file is read on its own, plus its PRD.md / spec.md sibling if there is one.

Checks:
  placeholder       TBD / TODO / ??? / <fill in> left in either document
  uncovered_fr      an FR-n that no definition-of-done or acceptance line mentions
  missing_capture   an external call (an HTTP method + path, a URL, a query, a message topic)
                    anywhere in a section, with no fenced capture of a real response or
                    payload in that same section
  missing_anchor    no summary or goal, no definition of done, or no non-goals

A section is a markdown heading, or (for the anchors) a paragraph that opens with a bold
label such as **Goal.** or **Out of scope:**.

Exit code 0 when nothing is found, 1 when anything is, 2 on bad input. These are facts for
the report, not a verdict: the probes decide whether the spec is buildable.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"\bTBD\b|\bTODO\b|\?\?\?|<fill in>|\[\[NEEDS", re.IGNORECASE)
FR_ID = re.compile(r"\bFR-(\d+)\b")

# External calls, matched anywhere in a line (inside a bullet, inside backticks, mid-sentence).
HTTP_CALL = re.compile(r"\b(GET|POST|PUT|PATCH|DELETE|HEAD)\s+`?(/|https?://)[^\s`]*")
URL = re.compile(r"(?<!\]\()\bhttps?://[^\s`)>\]]+")  # a bare URL, not a markdown link target
SQL_QUERY = re.compile(r"\b(SELECT|INSERT\s+INTO|UPDATE|DELETE\s+FROM)\b[^\n]*?\b(FROM|SET|VALUES|WHERE)\b")
GRAPHQL = re.compile(r"\b(query|mutation)\s+[A-Z]\w*\s*[({]|\b(query|mutation)\s*\{")
TOPIC = re.compile(r"\btopic:\s*`([^`]+)`", re.IGNORECASE)

HEADING = re.compile(r"^(#{1,6})\s+(.*)$", re.MULTILINE)
BOLD_LEAD = re.compile(r"^(?:\*\*|__)([^*_\n]{1,60}?)[.:]?\s*(?:\*\*|__)", re.MULTILINE)
CAPTURE_HINT = re.compile(r"verbatim|captured|capture|observed|actual response|response|payload|returns",
                          re.IGNORECASE)

DONE_TITLE = r"definition of done|acceptance|done when|done criteria|success criteria|exit criteria"
ANCHORS = {
    "summary or goal": re.compile(r"summary|overview|goals?\b|objective|purpose|problem", re.IGNORECASE),
    "definition of done": re.compile(DONE_TITLE, re.IGNORECASE),
    "non-goals": re.compile(r"non-goals?|out of scope|out-of-scope|not in scope", re.IGNORECASE),
}


def load(target: Path) -> dict[str, str]:
    if target.is_dir():
        files = [p for p in (target / "PRD.md", target / "spec.md") if p.exists()]
        if not files:
            files = sorted(p for p in target.glob("*.md") if p.name != "SPEC_CHECK.md")
        docs = {p.name: p.read_text(encoding="utf-8") for p in files}
    elif target.is_file():
        docs = {target.name: target.read_text(encoding="utf-8")}
        sibling = target.parent / ("spec.md" if target.name == "PRD.md" else "PRD.md")
        if sibling.exists() and sibling != target:
            docs[sibling.name] = sibling.read_text(encoding="utf-8")
    else:
        docs = {}
    return docs


def sections(text: str, bold_leads: bool = False) -> list[tuple[str, str]]:
    """Split a markdown document into (title, body) pairs at every heading.

    With bold_leads, a paragraph that opens with a bold label (**Goal.** ...) also starts a
    section. That is right for finding anchors, and wrong for the capture check, where a bold
    "**Captured response:**" line must stay in the same section as the call it captures.
    """
    marks = [(m.start(), m.end(), m.group(2).strip()) for m in HEADING.finditer(text)]
    if bold_leads:
        marks += [(m.start(), m.end(), m.group(1).strip()) for m in BOLD_LEAD.finditer(text)]
        marks.sort()
    out = []
    for i, (_start, end, title) in enumerate(marks):
        stop = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        out.append((title, text[end:stop]))
    return out or [("(document)", text)]


def done_text(doc: str) -> str:
    keep = []
    for head, body in sections(doc, bold_leads=True):
        if re.search(DONE_TITLE + r"|test", head, re.IGNORECASE):
            keep.append(body)
    return "\n".join(keep)


def external_calls(body: str) -> list[str]:
    calls: list[str] = []
    for line in body.splitlines():
        found = [m.group(0) for m in HTTP_CALL.finditer(line)]
        found += [u for u in URL.findall(line) if not any(u in c for c in found)]
        found += [m.group(0) for m in SQL_QUERY.finditer(line)]
        found += [m.group(0) for m in GRAPHQL.finditer(line)]
        found += TOPIC.findall(line)
        calls += found
    return calls


def lint(docs: dict[str, str]) -> list[dict]:
    findings: list[dict] = []
    for name, text in docs.items():
        in_fence = False
        for n, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
            if not in_fence and PLACEHOLDER.search(line):
                findings.append({"check": "placeholder", "where": f"{name}:{n}", "detail": line.strip()[:160]})

    prd = docs.get("PRD.md", "")
    spec = docs.get("spec.md", "")
    all_text = "\n".join(docs.values())

    # Every FR must be reachable from a done/acceptance line somewhere (PRD or spec).
    defined = sorted({int(x) for x in FR_ID.findall(prd or all_text)})
    done = "\n".join(done_text(t) for t in docs.values())
    uncovered = [fr for fr in defined if f"FR-{fr}" not in done]
    if defined and len(uncovered) == len(defined):
        # One finding, not one per FR: the done section is written as behavior with no ids at all,
        # so traceability from requirement to check only exists downstream (in a planner), if anywhere.
        findings.append({
            "check": "uncovered_fr",
            "where": "PRD.md" if prd else "spec",
            "detail": f"none of the {len(defined)} FRs is named in a definition-of-done or acceptance "
                      "section; map each FR to the done line that proves it",
        })
    else:
        for fr in uncovered:
            findings.append({
                "check": "uncovered_fr",
                "where": "PRD.md" if prd else "spec",
                "detail": f"FR-{fr} is not named in any definition-of-done or acceptance section",
            })

    # External calls need a capture of what really came back, in the same section.
    for head, body in sections(spec or all_text):
        # A call written inside a fenced block is part of a capture, not a new call.
        outside = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
        calls = external_calls(outside)
        if not calls:
            continue
        fenced = body.count("```") >= 2
        has_capture = fenced and CAPTURE_HINT.search(body) is not None
        if not has_capture:
            shown = ", ".join(dict.fromkeys(c.strip("`.,;:") for c in calls))[:160]
            findings.append({
                "check": "missing_capture",
                "where": f"spec § {head}",
                "detail": f"{len(calls)} external call(s) with no verbatim response or payload capture "
                          f"in this section: {shown}",
            })

    titles = [head for t in docs.values() for head, _ in sections(t, bold_leads=True)]
    for label, pattern in ANCHORS.items():
        if not any(pattern.search(h) for h in titles):
            findings.append({"check": "missing_anchor", "where": "PRD/spec", "detail": f"no {label} section"})
    return findings


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    docs = load(Path(args[0]))
    if not docs:
        print(f"no spec found at {args[0]}: pass a spec file, or a folder holding PRD.md / spec.md "
              "or other .md files", file=sys.stderr)
        return 2
    findings = lint(docs)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--json" in argv:
        print(json.dumps({"documents": sorted(docs), "findings": findings}, indent=2))
    else:
        print(f"checked: {', '.join(sorted(docs))}")
        for f in findings:
            print(f"- [{f['check']}] {f['where']}: {f['detail']}")
        print("OK" if not findings else f"{len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
