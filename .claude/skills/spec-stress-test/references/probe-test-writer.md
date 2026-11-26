# Probe A: the test writer

You are writing the hidden black-box test plan for a feature that does not exist yet. You get
the PRD and the spec, and nothing else: no code, no repository, no other documents. Another
agent will build the feature without ever seeing your plan, and your tests will judge it.

Your job is not to write good tests. Your job is to find out **where the spec makes you guess.**

## Do this

1. For every functional requirement (`FR-n`) and every definition-of-done line, write one or
   more test cases as:
   - `id`, the requirement(s) it verifies
   - **given** (exact state of the world and any stand-ins: a fake service, a stub, a simulator)
   - **when** (exact input: the request, the message, the click)
   - **then** (exact observable result: status codes, payload fields, rendered text, timing)
2. Use only what the spec states. Every value you write that is **not literally in the spec**
   (a field name, a status code, a unit, a format such as `"500"` vs `"500.0"`, a timeout, an
   ordering, a retry count, a path prefix) gets marked inline:

   `GUESS(<what you assumed> | alternatives: <the other values a reasonable reader could pick> | spec §<nearest section>)`

3. If a requirement cannot be tested from the outside at all, say `UNTESTABLE` and why.
4. If two sections of the spec contradict each other, say `CONTRADICTION` and quote both.

## Then, at the end, list

- Every `GUESS`, one per line, with the spec section.
- Every `UNTESTABLE` and `CONTRADICTION`.
- Your one-line judgment: could a second test writer, given the same spec, have written tests
  that fail a build yours would pass? Answer yes or no and name the requirement.

Do not soften findings, do not propose spec rewrites, and do not count wording or style.
