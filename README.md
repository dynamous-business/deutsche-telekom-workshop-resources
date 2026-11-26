# Deutsche Telekom T-Labs · The Software Factory

**Workshop** · Cole Medin · Thursday 3 December 2026, 14:00-18:00

Three questions run through the afternoon:
1. How do you write a spec an agent can build from, and how much of it can the system write itself?
2. How do you know the agent's work is right?
3. How does a system find its own next work?

The answers come from a software factory that runs every day: work goes in, agents plan, build and check it,
and a person answers only the decisions that are really theirs. You don't need to adopt that factory. The
principles work in any pipeline.

- **Start here:** [`principles/`](principles/README.md), everything on one page.
- **Diagrams:** [`diagrams/`](diagrams/). Open them full screen and zoom in.

---

## The afternoon

| Time | Part | What it covers |
|---|---|---|
| 14:00 | Opening | Three questions, what a factory is, the factory in one picture |
| 14:15 | 1 · The foundation | The AI layer every agent reads, and the loop each step runs |
| 14:30 | 2 · The spec | What makes a spec good, testing it before anyone builds, intake. Exercises 1 and 2 |
| 15:45 | Break | |
| 15:55 | 3 · Confidence | Track the item, not the run; three checks and a verdict. Exercise 3 |
| 16:35 | 4 · Human on the loop | Good questions from agents, and answering each one once |
| 16:50 | 5 · Improve or extend itself | The factory improving the factory, work it finds while building, work from outside signals. Exercise 4 |
| 17:45 | Monday, and questions | |

---

## Setup (before the 3rd, 10 minutes)

You need **Git**, **Python 3** (the spec lint is one standard-library script) and a coding agent: **Claude Code**
(what the day is shown in) or **Pi**. Everything in `.claude/` works in both (see
[One layer, two agents](#one-layer-two-agents)). Optional, only if you turn on the hooks or the code-search tool:
[`uv`](https://docs.astral.sh/uv/) and a bash shell (Git Bash on Windows).

1. Clone this repo.
2. Copy its `.claude/` folder into a project of your own, or work in this repo directly.
3. Open your agent there and ask it to list the skills it can see. `spec-stress-test` should be one of them.

For the exercises, bring a spec or PRD you're working on. If you don't have one, use
[`samples/sample-spec.md`](samples/sample-spec.md).

---

## Exercises

### Exercise 1 · Stress-test a spec (20 min)
Find the gaps in a real spec before anyone builds from it.
1. Take a spec you have, or the sample spec in the workshop repo ([`samples/sample-spec.md`](samples/sample-spec.md)).
2. Run the `spec-stress-test` skill on it in Claude Code or Pi. In Claude Code:
   `/spec-stress-test samples/sample-spec.md` (pass the file). No codebase? That's fine, it runs on the spec alone.
3. Read the findings marked blocking first.
4. Mark each one: a **choice**, or a **fact**?

You leave with a list of gaps, sorted into choices you can decide today and facts that need an experiment.
It takes about three minutes to run. To see what a finished run looks like, open
[`samples/SPEC_CHECK.example.md`](samples/SPEC_CHECK.example.md) (the sample spec's own result).

### Exercise 2 · Slice it and order it (10 min)
Turn your spec into work a factory can take in.
1. Is it one change? If not, which real reason applies?
2. Slice it vertically: every piece works end to end.
3. Which pieces wait on another? Blocking, or just nicer?
4. Write it as a work order: the items, what waits, where it lands.

Write the work order to a local markdown file (for example `work-order.md`). No tracker needed.
`piv-slice-epic` can do a first pass if you want help. If it asks for a tracker or an architecture doc, tell it
to skip both and just write the slices to that file, then check its splits against the real reasons to split.

You leave with a short work order for your own idea, with the dependencies you'd defend in review.

### Exercise 3 · Write your review rules (10 min)
Decide what sends work back, before an agent decides it for you. Start from
[`templates/factory/policy/review.md`](templates/factory/policy/review.md):
1. List 3 things that should always send a change back.
2. List 3 things that are only a note, never another round.
3. Pick one rule that must never break: can a script check it instead?
4. Save it as a review policy your agents read.

For step 4: save it as `.claude/references/review-policy.md`, and add one line to your `CLAUDE.md` / `AGENTS.md`:
"Reviews hold changes to `.claude/references/review-policy.md`." The review skills here (`piv-review-changes`,
`piv-review-pr`) read the rules file and `.claude/references/` as their standard.

You leave with a first review policy for your codebase, and one rule moved from prose into a check.

### Exercise 4 · Close your loops (10 min)
How your pipeline gets better, and where its next work comes from.
1. Take one miss from last week: patch, or fix the system? Where would the fix live?
2. Pick three numbers you'd track about the pipeline itself.
3. Pick one outside signal you'd trust to propose work.
4. Which rung does that lane start on, and what moves it up?

You leave with one system fix, three numbers to watch, and a first lane for work from outside. If you have logs
from your own agent runs, the `opportunity-scan` skill can do step 1 for you: point it at one run, or at a few weeks.

---

## What's in this repo

| Where | What |
|---|---|
| [`principles/`](principles/) | Everything the workshop teaches, on one page |
| [`diagrams/`](diagrams/) | The diagrams, plus Excalidraw sources in `diagrams/source/` |
| [`slides/`](slides/) | The deck |
| [`samples/`](samples/) | A sample spec with deliberate gaps, for Exercise 1 |
| [`templates/factory/`](templates/factory/) | `MISSION.md` and policy templates: rulings, review, land, discoveries, and what a good question looks like |
| [`.claude/`](.claude/) | The AI layer: skills (including `spec-stress-test`), subagents, references, hooks |

### The AI Layer (`.claude/`)

Copy it into your repo, then **derive** the rules for that repo with `/rules-create-global`.
Don't hand-write them from the template.

**Prime and plan**

| Skill | What it does |
|---|---|
| `prime-codebase`, `prime-backend`, `prime-frontend` | Orient the agent before planning, scoped to what the work touches |
| `plan-create-prd` | Interviews you into a problem-first PRD. Intent, never engineering decisions |
| `plan-architecture` | A working session on how to build it: approach, data shape, one-way doors |
| `plan-with-priorities` | Elicits your priorities before recommending options, with small spikes when you need to try alternatives |
| `piv-slice-epic`, `plan-create-stories` | Slice a PRD or epic into tickets with a dependency graph |
| **`spec-stress-test`** | **Built for this workshop.** Two independent probes and a lint test a PRD + spec before anyone builds from it, and sort every gap into a choice or a fact |

**The loop**

| Skill | What it does |
|---|---|
| `piv-plan-implementation` | Codebase analysis + short interview + research into a one-pass-ready plan |
| `piv-implement` | Executes the plan task by task, validating as it goes |
| `piv-validate` | The project's full suite, one PASS/FAIL |
| `piv-review-changes` | Fresh-context review of what changed |
| `piv-fix-review-findings` | You decide what gets fixed now and what's deferred |
| `piv-commit`, `piv-create-pr`, `piv-review-pr` | Commit, open the merge request, review it |
| `piv-run-full-loop` | Chains the core loop from one description |
| `piv-investigate-issue`, `piv-implement-issue` | Root cause first, then the fix with a regression test |
| `worktree-create`, `worktree-merge` | Parallel work in isolated worktrees, merged through one integration branch |

**Factories and automation**

| Skill | What it does |
|---|---|
| `build-dark-factory` | Builds the five components of a dark factory into a real repo, agent-agnostic (Claude Code, Codex, Pi, ...) |
| `compose-headless-workflow`, `compose-sdk-workflow` | The loop as a headless script, or as an SDK program when it outgrows the shell |
| `compose-hook-workflow` | A workflow made of lifecycle hooks: react, gate, hand the baton |
| `compose-ci-workflow` | Agents in CI with an explicit trust boundary (the templates are GitHub Actions; the trust model carries to GitLab CI) |
| `compose-orchestrator`, `orchestrate-issues` | A conversational front door over the whole layer |
| `archon-cli` | Drives [Archon](https://github.com/coleam00/Archon) workflows |

**Build and evolve the layer itself**

| Skill | What it does |
|---|---|
| `rules-create-global` | Derives a lean `AGENTS.md` / `CLAUDE.md` from the codebase |
| `rules-check-drift` | Checks the rules still match the code |
| `ablate-ai-layer` | Tests whether your rules still earn their place by running the same task with and without them |
| `ai-layer-review` | Reviews a change to the AI Layer the way code gets reviewed |
| `skills-create`, `hooks-create` | Build a skill, or turn a plain-English guarantee into a tested hook |
| `opportunity-scan` | What in the layer would have prevented this run's failure, or what you keep doing by hand |
| `system-execution-report`, `system-evolution-review` | Reflect on a run against its plan and recommend layer fixes |

Plus `agent-browser` (test the dashboard like a user) and `ast-grep` (structural code search).

**Subagents** (`.claude/agents/`): `codebase-analyst`, `research-agent`, `code-reviewer`, `system-reviewer`, `meta-agent`.
**References** (`.claude/references/`): on-demand guides the rules file points at instead of inlining them.
**Hooks** (`.claude/hooks/`): both sets ship switched off. The safety pair (`pre_tool_use.py` blocks secrets and
`rm -rf`, `post_tool_use.py` logs every tool call) is the one to turn on first. Of the automation hooks,
`stop-gate.sh` runs your test suite (set `GATE_CHECK_CMD`) and `format-touched.sh` runs `ruff`. Read
[`.claude/hooks/README.md`](.claude/hooks/README.md) before you turn any of them on. They are for a developer's
session.

### One layer, two agents

- **Rules:** keep `AGENTS.md` as the one source of truth, and a one-line `CLAUDE.md` containing `@AGENTS.md` so
  Claude Code loads the same file. Pi reads `AGENTS.md` (or `CLAUDE.md`) from the working directory and its parents.
- **Skills:** Claude Code reads `.claude/skills/`. Point Pi at the same folder in `.pi/settings.json`:

  ```json
  { "skills": ["../.claude/skills"] }
  ```

  This is Pi's own documented setup for Claude Code skills. Pi loads project-level skills and settings only once
  you trust the project (or for a single run with `pi --approve`).

- **Hooks:** Claude Code hooks live in `.claude/settings.json`. Pi's equivalent is an extension (`pi.on(...)`
  events, the same mechanism as a provider extension in `.pi/extensions/`).

### Automation and templates

| Where | What |
|---|---|
| [`automations/`](automations/) | The same fix loop as a headless script and as an Agent SDK program, plus CI workflow templates |
| [`.archon/workflows/`](.archon/workflows/) | Archon workflows: the PIV loop, issue fix, parallel implementation |
| [`templates/factory/policy/`](templates/factory/policy/) | Worked policy files for your repo: rulings, review, land, discoveries, and the ask contract |
| [`templates/steering/`](templates/steering/) | `engineering.md` and `direction.md`: the steering documents plan, implement and review read |
| [`templates/factory/`](templates/factory/) | `MISSION.md` for a self-extending system: the envelope a human owns and every agent reads |
| [`tooling/mcp/`](tooling/mcp/) | A local codebase-search MCP server (`where_is`, `find_references`, `outline`) |

---

## Three things to try on Monday

1. **Stress-test your next spec** before anyone builds from it. Sort the gaps into choices and facts.
2. **Write down your review rules:** what sends work back, and what's only a note.
3. **Track one piece of work as an item,** with every decision and answer kept with it, not in a chat log.

---

*Cole Medin · [Dynamous](https://dynamous.ai) · cole@dynamous.ai*
