---
name: settle-or-ask
description: Work through the open findings in a spec check (SPEC_CHECK.md from spec-stress-test) the way an agent should when a person is on the loop rather than in it - settle every finding it can on its own, write each decision into the spec where the factory will read it, and bring the person only the calls that are really theirs, one question at a time, each with just enough context, two to four options with their cost, and a recommendation. Use after spec-stress-test, when the user says "settle the findings", "only ask me what matters", "work through the spec check", or runs /settle-or-ask.
argument-hint: "[path/to/SPEC_CHECK.md] (default: the SPEC_CHECK.md next to the spec)"
---

# Settle or ask

**What the user typed:** $ARGUMENTS

The person is on the loop, not in it. Your job is to settle everything you can and spend
their attention only where it matters. Every question you ask costs them; every decision you
make without writing it down costs the next agent.

## Inputs

- The spec check: the path above, or `SPEC_CHECK.md` next to the spec. If there is none,
  say so and tell the user to run `/spec-stress-test` first. Stop.
- The spec it checked (named at the top of the spec check), and the code in the current
  folder, read-only.

Never edit the code. The only change to the spec is the `## Decisions` section this skill adds at its end (step 3):
the spec is what the factory reads when the work goes in, so a decision written anywhere else would be asked again.

## 1. Sort every blocking finding

For each blocking finding in the spec check, put it in exactly one of these, in this order of
preference:

| Bucket | When | What you do |
|---|---|---|
| **Already answered** | The code, the brief, the rules file, the project's policy files, or the spec's own `## Decisions` section already settles it | Quote where, and record it |
| **You decide** | Small and easy to change later, and nobody would care much which way it went (a format, a label, a retry count, an internal name) | Pick the sensible option and record it, with one line of why |
| **Find out** | A fact about the real system that only trying it can settle (what a device or service really sends, how often, in what unit) | You cannot run it here: record the experiment, one line, and a safe default to build with until it is run |
| **Ask** | It changes what the product does for someone (who is told, what happens to existing data, who can see it, money), or only a person knows the value | Ask the person (step 2) |

Ask only when the finding is truly theirs. If you are unsure between **You decide** and
**Ask**, the test is: would the person be annoyed to find you decided it? If not, decide it.

## 2. Ask, one question at a time

Ask with your question tool (`AskUserQuestion` in Claude Code), never as a paragraph. If your
agent has no question tool, print the questions in the same shape, numbered, and stop so the
person can answer in one reply.

Every question has this shape:

- **One sentence** the person can answer by picking an option.
- **Just enough context** to decide without opening a file: one or two sentences.
- **Two to four real options**, each with what it costs.
- **Your recommendation first**, marked recommended, with why in a few words.

Keep it short. A person on the loop answers many of these a day.

## 3. Write it all down, where the factory will read it

Add a `## Decisions` section at the END of the spec (replace it if one is already there). Do not change any other
line of the spec. The spec is the item the factory builds from, so every stage after this reads these decisions and
nothing here is asked again.

```markdown
## Decisions

Settled <date> from <path to SPEC_CHECK.md>. Where this section and a line above disagree, this section wins.

## Asked you
- **<finding, short>**: <the answer>. (<option picked: recommended or not>)

## Decided by the agent
- **<finding, short>**: <the decision>. Why: <one line>

## Already answered
- **<finding, short>**: <the answer>. Source: <file or doc>

## To find out
- **<finding, short>**: <the experiment, one line>. Until then: <the safe default>

## For your policy
- <a decision that will come up again in other work, written as one policy line, and the stage whose policy it belongs in>
```

Only put a decision under **For your policy** when it is a standing rule for the project (it would come up in the
next spec too), not a one-off for this feature. Those lines are proposals: the person copies them into the project's
policy files, which every stage reads for every item.

## 4. Tell the person, in plain text

```
<n> blocking findings: <n> asked you, <n> decided by the agent, <n> already answered, <n> to find out.
Decisions written into <path to the spec>, section Decisions. <n> proposed as policy lines.
```

Then one line: which of the agent's own decisions is the one the person is most likely to
want to change, so they can check it first.
