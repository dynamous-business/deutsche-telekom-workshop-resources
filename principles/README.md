# The principles, in one page

Everything the workshop teaches, written down so you can come back to it. The principles come from a software
factory Cole runs every day, built on [Archon](https://github.com/coleam00/Archon) with Rasmus Widing's
[factory pack](https://github.com/Wirasm/archon-software-factory). You don't need either to use them. They work in
any pipeline.

Each section points to its diagram in [`../diagrams/`](../diagrams/). D1 shows the whole factory, one item start to finish.

---

## 1. The foundation

- **Every agent reads the same AI layer:**
  - rules for conventions;
  - skills for procedures;
  - hooks for what must always happen;
  - subagents for focused jobs;
  - tools to reach outside;
  - search to find the code.

  Build it once, keep it in the repo.
- **Every step is one loop in a fresh context:** research, plan, implement, validate. The planner plans, the
  builder builds, and someone else checks. The builder never grades its own work.
- **Guidance vs guarantee.** Rules and skills are guidance: the agent chooses to follow them. Hooks, tests and
  scripts are guarantees. Anything that must never happen belongs in a guarantee.

## 2. The spec (diagram D2)

- **Everything downstream inherits the spec.** The plan, the code, the tests and the review all agree with it,
  so none of them can catch a gap in it.
- **Two documents, two jobs:**
  - **The PRD** is what and why: the problem, how you'd know you were wrong, and what's out of scope.
  - **The spec** is how: the decisions, real captured requests and responses, and acceptance a test can check.
  - **A fresh plan per task** is written just in time.
- **Five tests for a spec:**
  - **Reality:** real captures, not assumptions.
  - **The system:** it fits what already exists.
  - **Intent:** a person owns what we want.
  - **Testable:** no guessing.
  - **Agreement:** two agents who never talk would build the same thing.
- **Test the spec before anyone builds.**
  - One agent writes tests from the spec alone and logs its guesses.
  - Another plans the build with the code and lists its questions.
  - Write down the bar ("block only on what the real system can do"), or the checker never says ready.
- **Some gaps are choices, some are facts.** The agent decides a choice and writes it down. A fact needs an
  experiment against the real thing.
- **How much the system can write itself, step by step:**
  1. A person interviews.
  2. The agent proposes and you confirm.
  3. The agent decides choices and runs experiments for facts.
  4. You own only the intent.

## 3. Intake (diagram D3)

- **Three questions before anything is built:**
  1. Is it worth building?
  2. Is it one change?
  3. Can it start now?
- **Anything that doesn't start a build is shown to you.**
- **Split only where you have to.** Real reasons:
  - separate outcomes;
  - one piece has to ship and be used first;
  - one piece waits on a decision the rest doesn't need;
  - so many separate parts that nobody could review it as one change.

  Length and size on their own are not reasons. Slice vertically.
- **Wait only when you have to.** An item waits if it uses what another adds. "Nicer after" never waits.
- **Work orders.** A batch of items goes in together. Each item lands on its own, one at a time, on the branch you
  name. Landing that branch on main is your call. One item on its own is an order of one.

## 4. Confidence (diagrams D4, D5)

- **Track the item, not the run.** The item keeps where it came from, every decision and answer, open questions
  and the change itself. A run is a short attempt, thrown away after.
  - A crash costs one step.
  - A send-back reaches the same builder.
  - An answer picks up where it was.
- **Three checks, each looking for something else:**
  - code review;
  - the tests;
  - a user's view (run it, try it).

  Put them on a different model from the builder.
- **A verdict sorts what they find:**
  - inside the task goes back to the builder;
  - caused by the change gets fixed once, then it's a note;
  - unrelated gets noted, and becomes new work later.

  After a few rounds it asks you instead of looping.
- **A reviewer left alone approves everything.** Measure how often work actually gets sent back.
- **Scripts check facts, agents judge.** Never ask an agent what a script can answer.

## 5. Human on the loop (diagram D6)

- **Stop prompting, start answering.** You sit above the work, and it asks you only what is yours.
- **A good question:**
  - one sentence;
  - the context;
  - real options, each with its cost;
  - always a recommendation.

  Your answer starts the next step.
- **Answer each question once.**
  1. Answer it.
  2. Write a ruling.
  3. The same call about ten times becomes a policy line.
  4. An advisor suggests and you compare.
  5. Shadow mode ("would do, because...").
  6. Then it acts.

Templates for rulings and policies: [`../templates/factory/policy/`](../templates/factory/policy/).

## 6. Improve or extend itself (diagram D7)

- **Built today:**
  - Agents note what they see outside their task. They never fix it in place.
  - A manager agent sorts the list by your project's taste: file it, fold it in, hold it, or drop it.
  - Filed work comes back through intake.
- **Where it's going:** signals from outside (metrics, feedback, chat) lead an agent to propose a work order. You
  approve it, then it runs. The order is the boundary.
- **Autonomy is earned one lane at a time:**
  1. Suggest only.
  2. Build what you pick.
  3. Ship in one lane.
  4. Decide inside your limits.

  Climb when its picks keep matching yours.
