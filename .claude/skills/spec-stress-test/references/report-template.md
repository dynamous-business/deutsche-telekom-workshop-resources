# Spec check: <feature name>

**<READY | NOT READY>** · <n> blocking · <n> defaults recorded
Spec: `<path>` · Code: `<path, or "none: planned against the spec alone">` · <date>

## Blocking: settle these before anyone builds

<!-- One entry per finding, most important first. Exactly this shape, three lines, no tables.
Line 1: the gap, bold, one sentence of at most 20 words, readable by someone who has not read the code.
Line 2: what two builders would do differently because of it, one sentence.
Line 3: your recommendation, then how it gets settled, one of:
  Decide: two or more reasonable options, nobody picked one
  Find out: something about the real system nobody has observed; settle it by trying it
  Ask: only a person can answer it (a value, consent, what users want)
  Fix the spec: the spec contradicts itself or the code
Merge findings that share one fix into one entry. Code references and evidence go in Details, not here. -->

1. **The week's start day is never fixed.**
   One build starts weeks on Monday, the other on Sunday, so a test run on a Sunday fails one of them.
   Recommend: Monday, the company's calendar uses it. *Decide*

2. **What the export returns when it times out is unknown.**
   One build retries, the other shows an error.
   Recommend: trigger a timeout and paste the real response into the spec. *Find out*

## Defaults a builder would pick

Each is a choice made for you. Keep it or change it, but write it down. One line each.

- <the default> (<a test can tell: yes / no>)

## Details

### Evidence for each blocking finding

1. <spec section, code references (file:line), and what each probe saw>

### Lint

<the deterministic lint output as it came out, plus the project's own validator if it has one>

### Probes

- Probe A (test writer, spec only): <n> open values, <n> untestable, <n> contradictions
- Probe B (builder, spec + code, or spec alone): <n> questions, <n> defaults, <n> conflicts, <n> out of scope
