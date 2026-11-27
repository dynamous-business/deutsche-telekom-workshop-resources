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
| 14:00 | Opening | Three questions, what a software factory is, one factory in one picture |
| 14:15 | 1 · The foundation | The AI layer every agent reads, the R-PIV loop, guidance and guarantees. Exercise 1 |
| 14:35 | 2 · The spec | What makes a spec good, testing it before the factory gets it, what the agent may decide. Exercise 2 |
| 15:25 | 3 · Factory design | How a factory works under the hood: the stages, intake, splitting, waiting, work orders, the item. Exercise 3 |
| 16:00 | Break | |
| 16:10 | 4 · Confidence | Three checks and a verdict. Exercise 4 |
| 16:35 | 5 · Human on the loop | Good questions from agents, and answering each one once. Exercise 5 |
| 16:55 | 6 · Improve or extend itself | The factory improving the factory, work it finds while building, work from outside signals. Exercise 6 |
| 17:40 | Recap, and questions | |

---

## Setup (before the 3rd, 10 minutes)

You need **Git**, **Python 3** (the spec lint is one standard-library script) and a coding agent: **Claude Code**
(what the day is shown in) or **Pi**. Everything in `.claude/` works in both (see
[One layer, two agents](#one-layer-two-agents)).

1. Clone this repo.
2. Open your agent in the `smart-home/` folder and ask it to list the skills it can see. `spec-stress-test` and
   `rules-create-global` should both be there.

---

## Exercises: one release, all afternoon

Every exercise works on the same thing, and runs from the same folder, `smart-home/`: [`smart-home/`](smart-home/), part of a real smart home system (a dashboard
of tiles that read devices through a oneM2M hub, and a Telegram bot), and its next release, **Plug watch**: today's
energy and cost on the smart plug's tile, and a Telegram message when the plug's been left on. The brief and the
spec are in [`smart-home/release/`](smart-home/release/). Each exercise builds on the one before. You can do each one
yourself or follow along on Cole's screen: he does every one live.

### Exercise 1 · Give the smart home repo its AI layer (10 min)
1. Open your agent in the `smart-home/` folder.
2. Run the `rules-create-global` skill (about 3 to 4 minutes).
3. Read the rules file it writes, and mark one rule that should be a guarantee.
4. Name the hook, test or check that would enforce it.

Finished example: [`smart-home/examples/CLAUDE.example.md`](smart-home/examples/CLAUDE.example.md).

### Exercise 2 · Stress-test the Plug watch spec (20 min)
1. Read [`BRIEF.md`](smart-home/release/BRIEF.md), then [`plug-watch-spec.md`](smart-home/release/plug-watch-spec.md).
2. In the same `smart-home/` folder: `/spec-stress-test release/plug-watch-spec.md .` (about 4 minutes).
3. Read the blocking findings first.
4. Sort each one: **the agent decides** (a small call, written down), **find it out** (only trying the real system
   settles it), or **ask a person** (what the owner actually wants).

Finished example: [`SPEC_CHECK.example.md`](smart-home/release/SPEC_CHECK.example.md). In the report, "choice" means
the agent decides.

### Exercise 3 · Slice Plug watch into a work order (10 min)
1. Is it one change? If not, which real reason to split applies?
2. Slice it vertically: every piece works end to end.
3. Which pieces wait on another? Blocking, or only nicer after?
4. Write the work order: the items, what waits, where it lands.

Write it to `smart-home/release/work-order.md`. `piv-slice-epic` can do a first pass: tell it to write the slices to
that file and skip the tracker, then check its splits against the four real reasons.

### Exercise 4 · Write the review rules for Plug watch (10 min)
1. List 3 things that should always send a Plug watch change back.
2. List 3 things that are only a note, never another round.
3. Pick one rule that must never break: can a script check it instead?
4. Save it as the review policy the factory reads.

Start from [`templates/factory/policy/review.md`](templates/factory/policy/review.md) and save it as
`smart-home/.claude/references/review-policy.md`.

### Exercise 5 · Answer Plug watch's questions once (8 min)
1. Take the gaps you sorted as "ask a person" in Exercise 2.
2. Write one as a question card: one sentence, options with costs, a recommendation.
3. Answer it, then write the answer down as a ruling.
4. Which ruling will come up in every device release? Make it a policy line.

Save rulings in `smart-home/.claude/references/rulings.md`: the question, the answer, and why.

### Exercise 6 · Close the loops on Plug watch (10 min)
1. Pick one likely miss in the release: patch it, or fix the system? Where would the fix live?
2. Pick three numbers you'd watch while the release is built.
3. Pick one signal from the plug or the bot that should propose the next work.
4. Which autonomy step would that kind of work start on?

If you have logs from your own agent runs, the `opportunity-scan` skill can do step 1 for you: point it at one run,
or at a few weeks.

---

## What's in this repo

| Where | What |
|---|---|
| [`principles/`](principles/) | Everything the workshop teaches, on one page |
| [`diagrams/`](diagrams/) | The diagrams, plus Excalidraw sources in `diagrams/source/` |
| [`slides/`](slides/) | The deck |
| [`smart-home/`](smart-home/) | The running example: the smart home system and the Plug watch release |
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

## Three things to try next week

1. **Stress-test your next spec** before anyone builds from it, and let the agent decide the small gaps.
2. **Write down your review rules:** what sends work back, and what's only a note.
3. **Track one piece of work as an item,** with every decision and answer kept with it, not in a chat log.

---

*Cole Medin · [Dynamous](https://dynamous.ai) · cole@dynamous.ai*
