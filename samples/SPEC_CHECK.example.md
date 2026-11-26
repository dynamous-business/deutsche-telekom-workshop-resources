# SPEC_CHECK: usage alerts

**Verdict:** NOT READY
**Blocking findings:** 18 (12 choices, 4 facts, 0 for a person, 2 contradictions) · **Defaults recorded:** 11
**Checked:** 2026-11-25 · **Spec:** samples/sample-spec.md · **Code:** no code: planned against the spec alone

## Blocking findings

| # | Spec § | Finding | Found by | Choice or fact? | Resolve with |
|---|---|---|---|---|---|
| 1 | Where the data comes from | The response of `GET /teams/{id}/usage` is never shown: body shape, field name, unit, and what period it covers (billing cycle, calendar month, all time). Every test and every build invents its own stub. | both | fact | Experiment: call it for one real team and paste the request and response verbatim into the spec |
| 2 | Where the data comes from | Nothing says `teams.quota` and metering usage use the same unit. If they differ, every percentage is wrong. | both | fact | Experiment: compare one team's `quota` with its metering response and with the invoice line it maps to |
| 3 | Where the data comes from / Done when | "Resets with the team's billing cycle" names no source for the cycle: no column, no service, no period. "The right reset date" cannot be computed or tested. The PRD says "monthly"; the spec does not say every cycle is monthly. | both | fact | Experiment: find where the billing cycle anchor is stored (billing service, a column), capture one real record |
| 4 | How to alert | Where the team lead and their email come from is never named (column, users table with a role, directory). Whether a team can have more than one lead is unknown. | both | fact | Look it up in the schema; write the table and column into the spec |
| 5 | When to alert | Usage at exactly 80%: "above" reads as `>`, "passes" can read as `>=`. Also unspecified: whether the percentage is rounded before the comparison (80.4% rounds to 80%). | both | choice | Decide (`>=` on the exact ratio is the usual pick) and write it down |
| 6 | When to alert | "At 100%" can mean `>=`, `==` or `>`. | both | choice | Decide (`>=`) and write it down |
| 7 | When to alert | A team that goes from below 80% to above 100% between two runs: send both alerts, only the 100% one, or one combined email. | both | choice | Decide and add a done-when line for it |
| 8 | When to alert | "Don't send the same alert twice" never gives a scope: once per threshold per billing cycle, or once per team ever. Under "ever", nobody is warned after the first month. | both | choice | Decide (per threshold per cycle) and write it down |
| 9 | When to alert | Whether to alert again when usage falls below 80% (credit, correction) and rises again in the same cycle. | both | choice | Decide and write it down |
| 10 | When to alert | Quota changed mid-cycle: compare against the current quota or the one at cycle start; does a raise re-arm the alert? | builder | choice | Decide and write it down |
| 11 | How to alert | "Try again" gives no count, no backoff, and no answer to whether retries happen in the same run or the next hourly run, or what happens once they run out (marked failed, or retried forever). A test that counts attempts fails one of two builds. | both | choice | Decide a retry policy and write it down |
| 12 | How to alert | "Says how much of the quota is used": percent, used/quota, or both; rounding (`85%` vs `85.0%`). | both | choice | Decide and paste an example email body into the spec |
| 13 | How to alert / Done when | "When it resets": format (ISO date, long date, relative), time zone, and meaning (first day of the new cycle or last day of this one). Also month-end anchors (cycle on the 31st, in February). | both | choice | Decide, and include it in the example email body from #12 |
| 14 | Where the data comes from | Quota `NULL` or `0`: skip, treat as unlimited, or always alert. | both | choice | Decide and write it down |
| 15 | How to alert | A team with no lead or no lead email: skip, error, or fall back to an admin. | both | choice | Decide and write it down |
| 16 | Where the data comes from | The metering call fails for one team (5xx, timeout): skip that team and continue, or abort the run. | both | choice | Decide (skip and continue) and write it down |
| 17 | How to alert vs When to alert | "If the email fails, try again" and "Don't send the same alert twice" cannot both hold when a send is ambiguous (the provider accepted it, the client timed out). | both | contradiction | Fix the spec: say which one wins, and whether "sent" is recorded before or after the provider accepts |
| 18 | What it does vs When to alert / Done when | "Passes 80%" reads as a crossing; "above 80%" reads as a level. Under the crossing reading, a team already at 85% when the job is deployed never crosses and gets nothing, which breaks "a team at 85% gets one alert". | builder | contradiction | Fix the spec: use one word, a level check |

## Defaults a builder would choose

Every default is a choice the builder made for you. Keep it or change it, but write it down.

| # | Spec § | Default | A test can tell? |
|---|---|---|---|
| 1 | When to alert | No further alerts above 100% (none at 120%, 150%) | yes |
| 2 | How to alert | Separate wording and subject for the 80% and 100% emails | yes, if a test checks the subject |
| 3 | How to alert | The email goes to the lead only, no CCs | yes |
| 4 | How to alert | A send that fails after all retries is logged or reported as a metric, not dropped silently | yes, if a test checks logs |
| 5 | Schedule | The job can be triggered on demand, with an injectable clock, so it can be tested | no (test harness) |
| 6 | Schedule | Runs at minute 0 of every hour, not every 60 minutes from deploy | no |
| 7 | Schedule | Missed runs are not caught up | no |
| 8 | Schedule | A lock stops two runs overlapping | no |
| 9 | Where the data comes from | Metering call timeout of 10s | no |
| 10 | When to alert | Dedup state in a new `quota_alerts(team_id, cycle_start, threshold, sent_at)` table with a unique key | no |
| 11 | (all) | File names and placement | no |

## Lint

```json
{
  "documents": ["sample-spec.md"],
  "findings": [
    {
      "check": "missing_capture",
      "where": "spec § Where the data comes from",
      "detail": "1 external call(s) with no verbatim response or payload capture in this section: GET /teams/{id}/usage"
    }
  ]
}
```

- The uncovered-FR check passed only because the spec has no `FR-n` IDs at all, so it had nothing to check. The probes used the spec bullets as requirements.
- No project spec validator found in the repo; only the bundled lint was run.

## Next steps, for your backlog

- **Choices to decide** (write each decision into the spec):
  - 80% boundary and rounding before the comparison (#5)
  - Meaning of "at 100%" (#6)
  - Jump past both thresholds in one run (#7)
  - Dedup scope: per threshold per cycle (#8)
  - Re-alert after usage falls below 80% (#9)
  - Mid-cycle quota change (#10)
  - Retry count, backoff, same run or next run, what happens when retries run out (#11)
  - Email body: usage format and reset date format, time zone and meaning, as one pasted example (#12, #13)
  - Quota NULL/0 (#14)
  - Missing lead (#15)
  - Metering failure for one team (#16)
- **Facts to find out** (one experiment each):
  - Call `GET /teams/{id}/usage` for one team and paste the raw response: shape, unit, period covered (#1)
  - For the same team, compare `teams.quota` with the metering number and the invoice line: same unit? (#2)
  - Find where the billing cycle anchor is stored and paste one record; confirm every cycle is monthly (#3)
  - Find the table and column that hold the team lead's email, and whether a team can have more than one lead (#4)
- **Questions for a person** (not blocking by the grading rule, but the build cannot start without them):
  - Metering service base URL and credentials, and which email provider and sender account to use. Recommendation: whoever owns the metering service and the email account provides them as environment config.
  - The 100% alert fires after the quota has already run out, which goes past the PRD goal of warning *before* it runs out. Recommendation: keep it but write it down as a deliberate "you are now over quota" notice, so it does not read as scope creep.
- **Spec fixes** (contradictions):
  - Say which wins between retry and no duplicates, and when "sent" is recorded (#17)
  - Replace "passes 80%" with the same level wording as "above 80%" (#18)
  - Give the requirements `FR-n` IDs so the lint can check their coverage

## Probes

- Probe A (test writer, spec only): 31 guesses, 3 untestable (the quota reset has no actor; "early enough to act" has no lead time; "the right reset date" has no source), 2 contradictions (retry vs no duplicates; weak: the 80% "what it does" line omits the 100% alert). Judgment: yes, a second test writer could fail a build this one passes, most clearly on the reset date.
- Probe B (builder, spec alone): 15 questions (8 facts, 7 choices), 22 defaults (17 a test can tell, 5 it cannot), 2 conflicts, 1 scope.
