---
name: spec-stress-test
description: Test a PRD and spec before anyone builds from them, by having two independent agents try to use the spec (one drafts black-box tests from it, one plans the build against the code, or against the spec alone when there is no code yet) and recording every place either had to guess, plus a deterministic lint. Produces SPEC_CHECK.md with a READY / NOT READY verdict, and sorts every gap into a choice (decide it and write it down) or a fact (find it out with an experiment). Use when a spec was written by an agent (plan-create-prd, or any drafting step) or by a person and is about to go to a coding agent with nobody reading the code; when the user asks "is this spec good enough", "what makes a good spec", "test the spec", "can we build from this", "stress-test the spec"; and before handing a spec to an autonomous development loop.
argument-hint: "[path/to/spec.md, or a folder with PRD.md + spec.md] [optional: path/to/code]"
---

# Spec stress test

**What the user typed:** $ARGUMENTS

A spec is ready when two agents who never talk to each other would build the same thing
from it. This skill checks that directly instead of asking a model whether the spec
"looks complete". A test that passes before the code exists checks nothing, and a spec that
leaves the builder guessing specifies nothing.

The development loop already finds these gaps, late: a test agent reports "untestable", a
hidden test asserts a value the spec never fixed, a builder picks a default nobody chose.
This moves the same verdict to before the build, where fixing it costs one line in the spec.

## Inputs

Work out from the line above:

- **The spec.** A single spec file, or a folder holding `PRD.md` and `spec.md`. Both
  documents are read when both exist. If there is no spec at all, say so and stop.
- **The code** (optional). The directory the build will change. If it is not given, use the
  obvious one if there is one (a single app directory next to the spec). If there is no code
  yet (a new project, or a sample spec on its own), that is fine: probe B plans against the
  spec alone. Do not stop to ask either way. Write which code was used, or "no code: planned
  against the spec alone", in the report.
- **The project's own spec validator** (optional). If the repo already has one, run it in
  step 1 *as well as* the bundled lint and keep both results. Never replace the project's
  check with this one.

Never edit the spec, the code or the tests. This skill only writes `SPEC_CHECK.md`.

## The procedure

### 1. Deterministic lint (no model)

Run the bundled lint from this skill's directory:

```bash
python scripts/spec_lint.py <spec.md or folder> --json
```

It is standard library only, so it needs no install. It reports:

- placeholders left in (`TBD`, `TODO`, `???`, `<fill in>`);
- functional requirements (`FR-n`) that no definition-of-done line or acceptance criterion
  mentions;
- external calls (an HTTP method and path, a URL, a query, a message topic) with no verbatim
  capture of a real response next to them, in the same section;
- missing sections: a summary or goal, a definition of done, non-goals. A heading counts, and
  so does a paragraph that opens with a bold label such as **Goal.** or **Done when:**.

List its output in the report as it is. If a finding looks wrong (a section it missed
because of unusual wording), say so in one line next to it rather than dropping it.

### 2. Two probes, in fresh contexts, in parallel

Each probe is a **separate agent run with a fresh context** (a subagent in Claude Code, a
separate `pi -p` / `claude -p` call elsewhere). The two never see each other's output, and
neither sees this skill's reasoning. Independence is the point: one context that both writes
the tests and plans the build agrees with itself.

**Probe A, the test writer.** Give it the PRD and spec only. No code, no other files.
Prompt it with [references/probe-test-writer.md](references/probe-test-writer.md). It drafts
a black-box test plan (given / when / then) covering every functional requirement and every
definition-of-done line, and marks every value it used that is not written in the spec as
`GUESS`, with the alternative values it considered.

**Probe B, the builder.** Give it the PRD, the spec, and read-only access to the code if
there is any. Prompt it with [references/probe-builder.md](references/probe-builder.md). It
plans the build at the level of files and interfaces, and lists every question it would need
answered before writing code, every default it would have to choose, and every place the
spec contradicts the code or itself. With no code, tell it so in the prompt: it plans a new
build from the spec alone and does not go looking for code.

Agents without a subagent tool run the probes as two headless calls, for example:

```bash
pi -p "$(cat references/probe-test-writer.md) SPEC: $(cat PRD.md spec.md)" > probe-a.md
claude -p "$(cat references/probe-builder.md) SPEC: ... CODE: src/ (or: no code yet)" > probe-b.md
```

### 3. Merge the findings

Collect the lint output, every `GUESS` from probe A and every question, default and
contradiction from probe B. Then:

- **Merge duplicates.** The same gap found by both probes is one finding, marked
  `found by: both`. Those are the strongest signal on the page.
- **Sort each finding: a choice or a fact?** This is the question that decides what to do
  next, so every finding gets one of these:

  | Finding | Kind | Resolve with |
  |---|---|---|
  | Two or more reasonable options, and nobody picked one (a threshold, a format, a retry policy, a time zone) | **Decide** | Recommend one option. The agent can pick; write the decision into the spec (or a policy line if it will come up again) |
  | Something about the real system that nobody has observed (what a call returns, a unit, where a value comes from, how fresh data is) | **Find out** | An experiment: call it, look it up, capture the result verbatim in the spec |
  | Only a person can answer it (a credential, consent, an irreversible choice, what users actually want) | **Ask** | A question, with the options and a recommendation |
  | The spec contradicts itself or the code | **Fix the spec** | Say which side to keep |
  | The spec asks for more than its goal | **out of scope** | Cut it |

  A choice can be made right away. A fact cannot: reasoning about it harder only produces a
  confident guess, so it needs an experiment.

- **Grade severity honestly:**
  - `blocks`: two reasonable builders would produce different behavior, and a hidden test
    would fail one of them.
  - `default`: a builder would pick a sensible default and both would pass the same tests
    (timeouts, naming, log format). Record it; it is not a reason to stop. A default is a
    choice the builder made for you.
  - Drop anything purely stylistic. A finding list padded with wording nits teaches people to
    ignore it.

### 4. The verdict

- **READY** when there are zero `blocks` findings and the lint reports no missing capture
  for an external call and no uncovered FR.
- **NOT READY** otherwise.

Write `SPEC_CHECK.md` next to the spec, using
[references/report-template.md](references/report-template.md). Follow its shape exactly:
people read the blocking list first, so every entry is three short lines (the gap in bold,
what two builders would do differently, your recommendation and how it gets settled), most
important first, with all evidence moved to Details. Every finding carries a recommendation,
including the ones only a person can answer. Merge findings that share one fix.

Then tell the user, in plain text with no table:

```
NOT READY: 7 blocking findings (3 Decide, 2 Find out, 1 Ask, 1 Fix the spec)

1. <line 1 of each blocking finding, without the bold>
2. ...

Full report: <path to SPEC_CHECK.md>
```

## What "good" means, in one table

Use this when the user asks what makes a good spec. A spec is tested against four things:

| Against | It holds when |
|---|---|
| **Reality** | Every external call has a verbatim capture of a real request and response. Nothing the builder needs was reasoned about instead of observed. |
| **The system** | It fits the code that exists: paths, interfaces and conventions are named, and what works today still works. |
| **Intent** | The goal, the definition of done and the non-goals are written down, and nothing in the spec builds past them. |
| **Testability** | Every requirement can become a black-box test without a guess. |

Agreement is the verdict over all four: two agents who never talk build the same thing.

## Notes

- A spec that passes this check can still describe the wrong thing. This checks that the spec
  is *unambiguous*, not that it is what the users need. Intent is checked where it enters:
  the goal, owned by a person.
- Run it again after the findings are resolved. A second run that finds new `blocks` items
  usually means the first fixes added detail without captures.
- If the same kind of finding shows up across several specs (every spec leaves the time zone
  open, say), that is a gap in whatever writes the specs, not in one spec. Fix the template or
  the drafting prompt, not each spec.
