# The principles, in one page

Everything the workshop teaches, written down so you can come back to it. The principles come from a software
factory Cole runs every day, built on [Archon](https://github.com/coleam00/Archon) with Rasmus Widing's
[factory pack](https://github.com/dynamous-community/archon-software-factory). You don't need either to use them. They work in
any pipeline.

Each section names the slides it comes from, in the deck: [`../slides/telekom-tlabs-workshop-slides.pptx`](../slides/telekom-tlabs-workshop-slides.pptx). Slide 4 shows the whole factory, one item start to finish.

---

## 1. The foundation (slides 8-10)

- **Every agent reads the same AI layer** (slide 8):
  - rules for conventions;
  - skills for procedures;
  - hooks for what must always happen;
  - subagents for focused jobs;
  - tools to reach outside;
  - search to find the code.

  Build it once, keep it in the repo.
- **Every step is one loop in a fresh context** (slide 9): research, plan, implement, validate. The planner plans, the
  builder builds, and someone else checks. The builder never grades its own work.
- **Guidance vs guarantee** (slide 10). Rules and skills are guidance: the agent chooses to follow them. Hooks, tests and
  scripts are guarantees. Anything that must never happen belongs in a guarantee.

## 2. The spec (slides 13-20)

- **The spec controls everything downstream** (slide 13). The plan is written from it, the tests to its acceptance lines, and
  review holds the change to it. One unclear line becomes the same guess in all of them.
- **Three documents, each with one job** (slide 14):
  - **The PRD** is what and why: the problem, how you'd know you were wrong, and what's out of scope.
  - **The spec** is how: the decisions, a real response pasted in for every API it calls, and acceptance a test can check.
  - **A fresh plan per task** is written just in time.
- **Five tests for a spec** (slide 15):
  - **Reality:** real responses, not guesses.
  - **The system:** it fits what already exists.
  - **Intent:** a person owns what we want.
  - **Testable:** no guessing.
  - **Agreement:** two agents who never talk would build the same thing.
- **Test the spec before the factory gets it** (slides 16-17, and Exercise 2 on slide 20: the `spec-stress-test` skill; the factory itself has no such stage).
  - Agent A reads only the spec and drafts the tests, noting every guess.
  - Agent B reads the spec and the code and plans the build, noting every question.
  - A gap only blocks when two builders would build different things a test can tell apart. Write that rule down,
    or the checker never says ready.
- **Let the agent decide the small things** (slide 18). Easy to change later, and nobody would care much which way it went: the
  agent decides and writes it down. That saves you from deciding everything. What changes the product for someone
  comes to you. A fact is neither: find it out by trying the real system.
- **How much the system can write itself, step by step** (slide 19):
  1. You write it; the stress test finds the gaps (most teams start here).
  2. The agent interviews you and writes it down.
  3. The agent drafts it, makes the small calls, and brings you the big ones.
  4. You give only the intent (the goal).

  Move up a step once you've stopped changing its answers at the step you're on.

## 3. Factory design: policy and intake (slides 25-31)

- **Policy tells each stage what you would decide** (slides 25-26). Your rules file says how code is written; a stage's prompt says
  how to do the job and is the same for every project; policy says what you'd decide at that stage (what's worth
  building, what sends a change back, what may land without asking). One file per stage, and yours wins over the
  factory's default. Want the factory to behave differently? Change a policy line, not the factory.
- **Policy is the dial** (slide 27). A question you keep answering becomes a policy line; an overrule you keep making means one
  is missing; a land policy whose calls keep matching yours is how a factory earns the right to merge alone (the land gate
  records what the policy would do and still asks you, until you switch it on).
  Templates: [`../templates/factory/policy/`](../templates/factory/policy/).

- **Three questions before anything is built** (slide 28):
  1. Is it worth building?
  2. Is it one change?
  3. Can it start now?
- **Anything that doesn't start a build is shown to you.**
- **Split only where you have to** (slide 29). Real reasons:
  - separate outcomes;
  - one piece has to ship and be used first;
  - one piece waits on a decision the rest doesn't need;
  - so many separate parts that nobody could review it as one change.

  Length and size on their own are not reasons. Slice vertically.
- **Wait only when you have to** (slide 30). An item waits if it uses what another adds. "Nicer after" never waits.
- **Work orders** (slide 31). A batch of items goes in together. Each item lands on its own, one at a time, on the branch you
  name. Landing that branch on main is your call. One item on its own is a work order of one.

## 4. Confidence (slides 33, 36-40)

- **Track the item, not the run** (slide 33). The item keeps where it came from, every decision and answer, open questions
  and the change itself. A run is a short attempt, thrown away after.
  - A crash costs one step.
  - A send-back reaches the same builder.
  - An answer picks up where it was.
- **Three checks, each looking for something else** (slide 37):
  - code review: does it do what the item asked, and is the code clean and secure?
  - the tests: do they pass, and would they fail if the code were wrong?
  - a user's view: test it the way a user would, through the real user journeys.

  Each check is its own fresh session, separate from the builder. A different model is optional.
- **A verdict sorts what they find** (slide 38; Exercise 4 on slide 40):
  - inside the task goes back to the builder;
  - caused by the change gets fixed once, then it's a note;
  - beside the task gets noted, and can become new work later.

  Broke something that used to work? Always back. After three rounds it asks you instead of looping.
- **A reviewer left alone approves almost everything** (slide 36). Measure how often work actually gets sent back.
- **Scripts check facts, agents judge** (slide 39). Never ask an agent what a script can answer.

## 5. Human on the loop (slides 42-45, and 24)

- **Stop prompting, start answering** (slide 42). You sit above the work, and it asks you only what is yours.
- **A good question** (slide 43):
  - one sentence;
  - the context;
  - real options, each with its cost;
  - always a recommendation.

  Your answer starts the next step.
- **Answer each question once** (slide 44; Exercise 5 on slide 45).
  1. Answer it, the first time it comes up.
  2. Write it into the policy, so no stage asks you again.
  3. Test an agent in shadow: it records what it would answer, so you can check its calls. Nothing acts on it.
  4. Once its answers match yours, let it act on its own (today only the land gate has this switch).
- **An orchestrator agent sits on the loop with you** (slide 24). It starts the work, watches every run, reads the logs when
  something fails, and brings you each decision with a recommendation. You talk to one agent, not to every run.

Templates for policies (including `rulings.md`, the questions you already answered): [`../templates/factory/policy/`](../templates/factory/policy/).

## 6. Improve or extend itself (slides 47-55)

Three loops, at three different stages (slide 47). All new work lands in your tracker, and you pick what gets built. Nothing
starts on its own.

**1. Improve: the factory fixes the factory (slides 48-50).** The factory measures itself today; a person makes the change.
- **Two loops** (slide 48). The inner loop ships items. The outer loop changes the factory. Go in reactively, after one mistake
  ("what would have prevented this?"), or proactively, every few weeks ("what keeps costing us?").
- **Patch the bug, or fix the system** (slide 48). If the same kind of mistake will happen again, the fix is a policy
  line, a stage prompt, a spec template line, or a check. If it must never happen, make it a check or a hook.
- **Measure the factory, not just the code** (slide 49). Rounds to ready, sent back vs noted, recommendations taken, overrules
  by stage, what a shadow would have done vs what happened, cost and time per item. Read each as a question.
- **Every overrule is a missing sentence** (slide 50). Log every time you do something other than what a stage said, with why
  and what kind (scope, wrong, better fix, policy, taste). The same kind, again and again, is a line missing from
  that stage's prompt or policy.
- **Change the factory like code** (slide 49). One change at a time, in shadow first, judged on the items it delivers. Keep it
  if it holds up; remove it if it doesn't.

**2. Extend: work it finds while building (slides 51-52, built today).**
- Agents note what they see outside their task. They never fix it in place: the change would grow and stop being
  one item.
- After a change lands, a manager agent reads the notes as reports, not facts: it checks them against the code,
  merges duplicates, and folds what's already open. It files only what's worth doing, with no quota.
- What it files is a real issue: outcome, problem, why it matters, what must hold, how it's accepted.

**3. Extend: work from production (slides 53-54, custom to each system).** Device data, what users tell a support bot, and
support requests lead an agent to propose a work order. You approve it, then it runs. The work order is the
boundary. After it lands, check the same data: if the problem didn't go away, the work comes back as a new item.

**Autonomy is earned one kind of work at a time (slide 55):**
1. Suggest only.
2. Build what you pick.
3. Ship one kind of work alone, where checking is cheap.
4. Decide inside your limits.

Move up when its picks keep matching yours. Today everything starts because someone picked it (step 2).
