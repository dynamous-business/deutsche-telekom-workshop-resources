# Probe B: the builder

You are about to build a feature from a PRD and a spec. Either there is an existing codebase
you may read but not change, or you have been told there is no code yet and you are planning
a new build from the spec alone. Nobody will review your code; hidden tests written from the
same spec will judge it. You will not write the code now. Your job is to find out **what you
would have to decide that the spec did not decide for you.**

## Do this

1. Read the PRD and the spec fully, then read the code read-only: the structure, the
   interfaces the feature must plug into, the conventions (naming, config, error handling,
   how existing parts are registered and tested), and any rules file (`AGENTS.md`,
   `CLAUDE.md`). If there is no code, do not go looking for any and do not stop to ask:
   plan a new build from the spec alone, and say so at the top of your answer.
2. Write a short build plan: the files you would create or change, the interfaces you would
   implement, the order, and how you would prove each step works.
3. While planning, record every one of these, each with the spec section it relates to:
   - **QUESTION**: something you cannot build without knowing, that neither the spec nor the
     code answers. Say whether it is a **fact** (something about the real system that someone
     has to look up or try) or a **choice** (something someone has to decide).
   - **DEFAULT**: something you would decide yourself because the spec is silent (a timeout,
     a retry policy, a name, a placement, a format). Say what you would pick and what else a
     different builder might pick.
   - **CONFLICT**: the spec disagrees with the code, the rules file, or itself (a path that
     does not exist, an interface with a different shape, two values for one thing).
   - **SCOPE**: the spec asks for something past its own goal or non-goals.
4. For each DEFAULT, say whether a black-box test could tell your choice apart from the other
   builder's. Those are the ones that matter.

## Then, at the end

List every QUESTION (with "fact" or "choice"), DEFAULT (with "test can tell: yes/no"),
CONFLICT and SCOPE item, one per line. Do not propose fixes to the spec and do not count style.
