# Deutsche Telekom T-Labs · The Software Factory

**Workshop** · Cole Medin · Thursday 3 December 2026, 14:00-18:00

Three questions run through the afternoon:
1. How do you write a spec an agent can build from, and how much of it can the system write itself?
2. How do you know the agent's work is right?
3. How does a system find its own next work?

The answers come from a software factory that runs every day: work goes in, agents plan, build and check it,
and a person answers only the decisions that are really theirs. You don't need to adopt that factory. The
principles work in any pipeline.

- **Slides:** [`slides/telekom-tlabs-workshop-slides.pptx`](slides/telekom-tlabs-workshop-slides.pptx), the workshop deck.
- **The principles:** [`principles/`](principles/README.md), everything on one page, each with its slide numbers.

---

## The afternoon

| Time | Part | What it covers |
|---|---|---|
| 14:00 | Opening | Three questions, what a software factory is, one factory in one picture |
| 14:15 | 1 · The foundation | The AI layer every agent reads, the R-PIV loop, guidance and guarantees. Exercise 1 |
| 14:35 | 2 · The spec | What makes a spec good, testing it before the factory gets it, what the agent may decide. Exercise 2 |
| 15:25 | 3 · Factory design | How a factory works under the hood: the stages, intake, splitting, waiting, work orders, the item. Exercise 3 |
| 16:00 | Break | |
| 16:10 | 4 · Confidence | Three checks and a verdict. Exercise 4 (a discussion) |
| 16:30 | 5 · Human on the loop | Good questions from agents, answering each one once, and letting the agent bring you only the big calls. Exercise 5 |
| 16:55 | 6 · Improve or extend itself | The factory improving itself, work it finds while building, and work that comes from production |
| 17:40 | Recap, and questions | |

---

## Setup (before the 3rd, 10 minutes)

You need **Git**, **Python 3** (the spec lint is one standard-library script) and a coding agent: **Claude Code**
(what the day is shown in) or **Pi**. Everything in `.claude/` works in both (see
[One layer, two agents](#one-layer-two-agents)).

1. Clone this repo.
2. Open your agent in the `smart-home/` folder and ask it to list the skills it can see. `rules-create-global`,
   `hooks-create`, `spec-stress-test`, `piv-slice-epic`, and `settle-or-ask` should all be there.
3. The hook Exercise 1 writes usually runs with [uv](https://docs.astral.sh/uv/). Install it, or ask the skill for plain `python`.

---

## Exercises: one release, all afternoon

Every exercise works on the same thing, and runs from the same folder, `smart-home/`: [`smart-home/`](smart-home/), part of a real smart home system (a dashboard
of tiles that read devices through a oneM2M hub, and a Telegram bot), and its next release, **Plug watch**: today's
energy and cost on the smart plug's tile, and a Telegram message when the plug's been left on. The brief and the
spec are in [`smart-home/release/`](smart-home/release/). Each exercise builds on the one before. You can do each one
yourself or follow along on Cole's screen: he does every one live.

### Exercise 1 · Give the smart home repo its AI layer (10 min)
1. Open your agent in the `smart-home/` folder.
2. Run `/rules-create-global` (about 3 to 4 minutes), then read the rules file it writes.
3. Find a rule that should be a guarantee, or think of one yourself.
4. Run `/hooks-create <your rule>` to turn it into a hook the agent can't skip (about 3 minutes).

Finished examples: [`answers/CLAUDE.example.md`](answers/CLAUDE.example.md) and
[`answers/hook.example/`](answers/hook.example/) (a hook that refuses any edit writing a real
IP address into a test file).

### Exercise 2 · Stress-test the Plug watch spec (20 min)
1. Read [`BRIEF.md`](smart-home/release/BRIEF.md), then [`plug-watch-spec.md`](smart-home/release/plug-watch-spec.md).
2. In the same `smart-home/` folder: `/spec-stress-test release/plug-watch-spec.md .` (about 4 minutes).
3. Read the blocking findings first: each one would make two builds come out different.
4. For each one, write down: you decide it, you take the agent's recommendation, or you'd check with someone else.
   Keep your list: Exercise 5 compares it with the agent's.

Finished example: [`SPEC_CHECK.example.md`](answers/SPEC_CHECK.example.md).

### Exercise 3 · Slice Plug watch into a work order (10 min)
1. In `smart-home/`: `/piv-slice-epic release/plug-watch-spec.md` and tell it to write the work order to
   `release/work-order.md`, skip the tracker, and use `release/SPEC_CHECK.md` for the gaps (about 8 minutes).
2. While it runs: is it one change (a single issue or ticket)? If not, which reason to split applies?
3. Check each piece: does it work end to end?
4. Check what it made wait: does that piece really need the other one first?

`piv-slice-epic` does the same job as the split stage in Cole's factory (which has its own prompt).

Finished example: [`answers/work-order.example.md`](answers/work-order.example.md).

### Exercise 4 · Back to the builder, or back to the plan? (5 min, a group discussion)
When a check finds something the change got wrong, it goes back either to the builder (fix it inside the same plan)
or to planning (the approach itself is wrong). Vote on six findings: B or P? Then: what rule tells the two apart?
That rule is what goes in a review policy, starting from
[`templates/factory/policy/review.md`](templates/factory/policy/review.md).

### Exercise 5 · Let the agent bring you only the big calls (10 min)
1. In `smart-home/`: `/settle-or-ask release/SPEC_CHECK.md` (about 2 minutes, plus your answers).
2. Answer each question it brings you.
3. Compare its sort with yours from Exercise 2: what did it ask that you'd have let it decide, or decide that you'd
   want to be asked?
4. Open the spec: every answer is now in its `## Decisions` section, so the factory never asks again. Decisions that
   will come up again in other work are proposed as policy lines ("For your policy").

Finished example: [`answers/plug-watch-spec.decided.example.md`](answers/plug-watch-spec.decided.example.md).

---

## What's in this repo

| Where | What |
|---|---|
| [`slides/`](slides/) | The deck |
| [`principles/`](principles/) | Everything the workshop teaches, on one page |
| [`smart-home/`](smart-home/) | The running example: the smart home system and the Plug watch release |
| [`templates/factory/`](templates/factory/) | `MISSION.md` and policy templates: rulings, review, land, discoveries, and what a good question looks like |
| [`.claude/`](.claude/) | The AI layer: skills (including `spec-stress-test`), subagents, references, hooks |
| [`diagrams/`](diagrams/) | Background diagrams, with Excalidraw sources in `diagrams/source/` |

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
| **`spec-stress-test`** | **Built for this workshop.** Two independent probes and a lint test a PRD + spec before anyone builds from it; every blocking gap gets a recommendation and how to settle it |
| **`settle-or-ask`** | **Built for this workshop.** Works through a spec check: settles what the agent can, writes every decision into the spec, and asks you only the calls that are yours |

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
- **Skills:** Claude Code reads `.claude/skills/` from the folder you open it in and its parents. Pi reads
  `.pi/settings.json` only from the folder you start it in, so `smart-home/.pi/settings.json` (already in this repo)
  points it at the same skills:

  ```json
  { "skills": ["../../.claude/skills"] }
  ```

  Start Pi in `smart-home/` and trust the project when it asks (or run `pi --approve` for one session): Pi loads
  project skills only after that. In Pi a skill runs as `/skill:<name>`, for example
  `/skill:spec-stress-test release/plug-watch-spec.md .`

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

## Three things to try next week

1. **Stress-test your next spec** before anyone builds from it, and let the agent decide the small gaps.
2. **Write your review policy:** what sends work back, and what's only a note.
3. **Track one piece of work as an item,** with every decision and answer kept with it, not in a chat log.

---

*Cole Medin · [Dynamous](https://dynamous.ai) · cole@dynamous.ai*
