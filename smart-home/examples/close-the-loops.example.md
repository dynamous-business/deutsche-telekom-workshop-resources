# Close the loops: Plug watch

## 1. One likely miss: fix the system, in the work-order stage prompt

**The miss.** `.claude/references/review-policy.md:16` still points at the spec's cost value: a three-decimal cost
is "only a note" because "the `€25.06` acceptance test catches it". The work order replaced that value (A1: the
counter is in Wh, so the corrected example is `0.84 kWh`, `0.25 EUR`). It also made two decimals a decision (A2),
where the spec only showed two in an example. No `€25.06` test will exist. So the reviewer is told to wave a cost
format bug through and trust a test that isn't there. The only safety net is item 1's exact-string acceptance
line, and that covers one example, not the no-price or placeholder paths. The policy also breaks its own first
rule: it "makes a document untrue".

**Patch or fix the system?** Fix the system. Patching the line fixes this release. The cause will come back: the
work order overrode spec values ("this order wins, the spec file is left as it is") and nothing checked which
other files still quoted the old values. The next release with a wrong spec example will leak the same way.

**Where it lives: a stage prompt.** Add one line to the work-order stage: *"For every decision that replaces a spec
value, search `.claude/` and `release/` for the old value. Add each match outside the spec and SPEC_CHECK to the
order as a fix, or rule it harmless."* Run on this release, that line finds `review-policy.md:16`, and the patch
(cite A2 and item 1's acceptance, not `€25.06`) becomes part of the order. It is not a standing check because the
replaced values change every release. The work order already lists them, so the stage that writes the list should
run the search.

## 2. Three numbers about the factory while the release is built

1. **Send-backs per item, and the policy line each one cites.** A send-back with no "Sends the change back" line
   behind it means the reviewer is drifting from the policy. If items take many rounds, the brief was too thin.
2. **Escapes: problems caught after review passed.** Anything found at G1-G3, or by a person after merge into
   `release/plug-watch`. This is the review's real miss rate. Item 4's bot line can only be checked by review
   until G3, so watch it first.
3. **Builder guesses not covered by A1-A15.** How many new defaults or questions each builder writes down that
   the work order didn't settle. If the number rises from wave 1 to wave 4, the order is going stale against the
   code. If it stays near zero, the SPEC_CHECK pass earned its cost.

## 3. One signal that should propose the next work

**Signal: how long after each Telegram alert the plug drops back to standby.** plug-watch already knows both
times (it sends the alert, and the period closes on the first reading at or below 5 W), so this needs no new
data source. A short gap means the alert worked. If most alerts are followed by another hour or more above
standby, people are ignoring it, or the load is meant to run that long.

**The work it proposes:** plug-watch records every left-on period (start, alert time, end) in a local file. It
stays read only toward the plug and the CSE, so it is inside the release's limits. The bot then sends a short
weekly summary: "3 alerts, 2 switched off within 20 min." That brings back the success metric A14 cut, the hours
above standby per day, from data the factory now keeps. It also gives the household the evidence to answer the
two owner questions behind the alert: the 2 h limit and the 5 W standby (A12 assumed 5 W, nobody has ruled on it).

## 4. Which autonomy step it starts on, and what moves it up

**Starts at step 1, suggests only.** The work changes what the household is sent on Telegram. And the decision it
leads to (raise the limit, change standby, mute an expected load) belongs to the owner, per CLAUDE.md "ask, don't
guess". The factory writes the proposal with the alert-to-standby numbers attached. A person decides whether to
build it.

**What moves it up:**
- **To step 2** (builds what you pick): its proposals get picked with no rewriting, for example 3 of the last
  4, and the numbers it attaches match when a person checks them against the plug-watch log.
- **To step 3** (ships that kind of work alone), only for a narrow kind: logging and metrics inside plug-watch
  that send nothing new to people and change no owner value. It gets there after several such items clear the
  release gates with zero escapes (number 2 above).
- **Never by track record alone:** anything that changes a Telegram message, the threshold, the price or the
  chat. Those stay rulings from a person, whatever the factory's record.
