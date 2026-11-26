# SPEC_CHECK: <feature name>

**Verdict:** READY | NOT READY
**Blocking findings:** <n> (<n> choices, <n> facts, <n> for a person) · **Defaults recorded:** <n>
**Checked:** <date> · **Spec:** <path> · **Code:** <path, or "no code: planned against the spec alone">

## Blocking findings

| # | Spec § | Finding | Found by | Choice or fact? | Resolve with |
|---|---|---|---|---|---|
| 1 | Reports | Whether a "week" starts on Monday or Sunday is never fixed; a hidden test on a Sunday fails one of the two builds. | both | choice | Decide it and write it into the spec |
| 2 | Export API | What the export call returns on a timeout is never shown; one builder retries, the other reports an error. | builder | fact | Experiment: trigger a timeout, paste the response into the spec |

## Defaults a builder would choose

Every default is a choice the builder made for you. Keep it or change it, but write it down.

| # | Spec § | Default | A test can tell? |
|---|---|---|---|

## Lint

<the deterministic lint output, as it came out: placeholders, uncovered FRs, external calls
without a capture, missing sections; plus the project's own validator result if it has one>

## Next steps, for your backlog

- **Choices to decide** (write each decision into the spec): <one line each>
- **Facts to find out** (one experiment each, phrased so a short probe answers it): <one line each>
- **Questions for a person** (only what a person alone can answer, with a recommendation): <one line each>
- **Spec fixes** (contradictions) and **cuts** (out of scope): <one line each>

## Probes

- Probe A (test writer, spec only): <n> guesses, <n> untestable, <n> contradictions
- Probe B (builder, spec + code, or spec alone): <n> questions, <n> defaults, <n> conflicts, <n> scope
