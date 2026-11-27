# Policies: what each step holds work to

A factory's standards don't live in its prompts. Most steps read a policy file, and your project's line wins over
any default. These are starting points. Every line marked EXAMPLE is a placeholder for what your maintainers
actually decide.

| File | Read by | What it says |
|---|---|---|
| `rulings.md` | every step, before it asks you anything | Questions you already answered. A ruled question is never asked again |
| `review.md` | the review check and the verdict | What sends a change back, and what's only a note |
| `land.md` | the land gate, the land step and the check after landing | What may merge without asking, and what must hold afterwards |
| `discoveries.md` | the manager agent that sorts what agents noticed | What's worth filing as new work |
| `ask.md` | reference only: the factory's own question format, not a file your project sets | When something is a question for a person, and how to write one |

Two rules for growing them:
- When you keep making the same call, write it down once as a policy line.
- A rule that must never break belongs in code (a hook, a test, a schema), not only in a policy. An agent reads
  prose a little differently every run.

The defaults these came from are in the factory pack: https://github.com/dynamous-community/archon-software-factory/tree/main/policy.
