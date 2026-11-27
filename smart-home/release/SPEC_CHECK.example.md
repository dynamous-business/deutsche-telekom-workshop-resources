# SPEC_CHECK: Plug watch

**Verdict:** NOT READY
**Blocking findings:** 14 (6 choices, 1 fact, 2 for a person, 5 contradictions) · **Defaults recorded:** 12
**Checked:** 2026-11-27 · **Spec:** `smart-home/release/plug-watch-spec.md` · **Code:** `smart-home/` (`smart_home_center/`, `bot/`, `tools/`)

No project spec validator exists, so only the bundled lint ran. No rules file (CLAUDE.md / AGENTS.md) exists in `smart-home/` or its parents.
Code references below were spot-checked by hand after the probes reported.

## Blocking findings

| # | Spec § | Finding | Found by | Choice or fact? | Resolve with |
|---|---|---|---|---|---|
| 1 | Done when FR-1, FR-2 | The energy counter is in **Wh**: the code divides `con` by 1000 (`apps/shelly_plug.py`, `apps/README.md`: `89329.211` -> `89.329kWh`), and the PRD quotes `89.329kWh`. So 89412.75 - 89329.211 = 83.539 Wh = **0.08 kWh / about €0.03**, not `83.54 kWh` / `€25.06`. One builder follows the code, the other the acceptance line, and a hidden test fails one of them. | both | contradiction | Fix the Done-when numbers. Pick readings with a delta big enough to show 2 decimals (for example +835.39 Wh = `0.84 kWh`) |
| 2 | Behaviour vs Done when FR-2 | Cost format is given two ways: `0.25 EUR` in the tile example, `€25.06` in Done when. The Today segment also differs: `Today: 0.84 kWh, ...` in the example, a bare `83.54 kWh` in Done when. | both | contradiction | Fix the spec: one exact string for the Today segment |
| 3 | D5, FR-2 | The price per kWh is never stated. 0.30 €/kWh can only be back-solved from the wrong example in #1. Where it is configured (env var, config file, constant) is not named either, so hidden tests cannot set it. | both | for a person (the value) + choice (where it lives) | Ask the household for the price. Decide the config key (recommend an env var, for example `ELECTRICITY_PRICE_EUR_PER_KWH`) and what shows when it is unset |
| 4 | Left on | "Above standby" has no number. The only bounds are 1.4 W (never alerts) and 60 W (alerts). Any threshold from 1.5 W to 59 W passes the Done-when tests and gives different behaviour at, say, 5 W. Strict vs inclusive at the threshold is also open. | both | choice | Decide a wattage and `>` vs `>=` (informed by the standby fact in Next steps) |
| 5 | FR-3, FR-4, Out of scope | FR-4 has no way onto the tile. plug-watch decides left-on (FR-3), the dashboard polls only the CSE through `/api/tiles` (`server.py`), and the PRD forbids new CSE writes. `TileData` has only `title`, `value` and `error` (`apps/base.py:15-19`), and `web/app.js:13-16` renders only `error ?? value`, so a "second line" also has nowhere to go. | both | contradiction | Fix the spec. Pick the channel (plug-watch HTTP endpoint, a shared file, the tile recomputing left-on itself, or allowing a CSE container) and name the new tile field |
| 6 | D1, Left on | The time zone is not named for "midnight" or for the `14:05` in the alert and tile text. | both | choice | Decide it (recommend the household's local time zone, named explicitly) |
| 7 | D1 vs D2 | D1 says "today means since midnight", while D2 uses the first reading the dashboard sees. These differ whenever the dashboard was not polling at midnight, or the server restarted during the day (the baseline is in memory). | both | contradiction | Fix the spec. Either accept "since first seen" and say what happens on restart, or require a reading at or after midnight from the CSE (the energy container keeps 10 instances for 24 h, `seed_shelly.sh:27`) |
| 8 | D4 | No Telegram chat is named. The bot drops any pipeline record without `chat_id` (`bot/bot.py:155-158`). | both | for a person | Ask which chat or chats receive household alerts, and record the config key |
| 9 | D4 | "Delivers it like any other pipeline message" is false today. `pipeline.smart_home.alert` is not in `PIPELINE_RESPONSE_TOPICS` (`bot/bot.py:72-79`), so the bot must change. The payload shape is not captured (lint), though the consumer requires `{"chat_id", "message"}`. | both | contradiction | Fix the spec. Say the bot subscribes to the new topic and paste the exact payload |
| 10 | Left on | What the alert text says and when the period starts are both open. The example says `(2 h 10 min)`, but a once-a-minute check fires at about 2 h 1 min. The start time could be the first above-standby poll, that reading's `ct`, or the last standby poll. | both | choice | Decide it: the start source and whether the duration is measured at send time. Make the example match the Done-when scenario |
| 11 | Left on, FR-5 | It is not said what ends a period. Options include a single dip below standby or N consecutive readings (debounce). It is also not said what a 404 or stale `/la` reading does mid-period: keep the timer, reset it, or pause it. | both | choice | Decide it and write it into the spec |
| 12 | FR-6, Out of scope | "Exactly one message per period" across a plug-watch restart is undecided. In-memory state re-alerts after a restart, and the PRD forbids persisting it to the CSE. | both | choice | Decide whether a duplicate after a restart is acceptable or how state persists locally |
| 13 | FR-7 | "The placeholder" is not spelled out for the Today segment. The code's placeholder is U+2014, but the layout is open: `Today: <ph>` vs `Today: <ph> kWh, <ph> EUR`. The case where the AE is missing is also open: 3 or 4 placeholders (`shelly_plug.py:80`). | both | choice | Write the exact strings for both cases |
| 14 | D3, What this builds on | Nobody has observed how often the live IPE writes power. The seed's power container expires instances after 3600 s (`seed_shelly.sh:27`). If the IPE writes only on change, a steady 60 W load makes `power/la` return 404 before the 2 h mark, and #11 decides whether the alert ever fires. The capture is from a stand-in CSE only. | builder | fact | Experiment: watch `power/la` on the live CSE under a steady load for more than 1 h and record the write interval and `mia` |

## Defaults a builder would choose

Every default is a choice the builder made for you. Keep it or change it, but write it down.

| # | Spec § | Default | A test can tell? |
|---|---|---|---|
| 1 | FR-1, FR-2 | Rounding: half-up vs half-even, and cost from unrounded vs 2-decimal kWh | yes, at edge values only |
| 2 | FR-1 | Zero-padding: `1.50` vs `1.5` (FR-1 says two decimals, so most builders pad) | yes |
| 3 | D2 | A negative delta (counter reset) shows `0.00`, the placeholder, or resets the baseline | yes |
| 4 | D1 | Clock injection: `clock=` constructor argument vs monkeypatching `datetime` (hidden tests must control "today") | yes |
| 5 | D1, D2 | Day boundary: wall clock at fetch time vs the reading's `ct` | yes |
| 6 | Left on | The left-on check uses power only vs also requiring state `true` | yes |
| 7 | FR-4 | The tile line appears only after more than 2 h, not as soon as power exceeds standby | yes (most readers agree) |
| 8 | FR-6 | A new period after a clear alerts again (implied by "each left-on period") | yes (most readers agree) |
| 9 | FR-4 | A period that crosses midnight shows `HH:MM` with no date | yes |
| 10 | D3 | `services/plug-watch/` has a hyphen and cannot be imported as a Python package; the codebase uses snake_case modules run with `python -m` | no |
| 11 | D3 | plug-watch uses aiokafka with `REDPANDA_BOOTSTRAP_SERVERS` like `bot.py`, and its dependencies go in `smart_home_center/requirements.txt` | no |
| 12 | What this builds on | plug-watch's CSE originator copies the tile (`C` lookup, then cached `aei`). The top-level README says `CAdmin` | no on the seed, possibly yes live |

## Lint

```
uncovered_fr    spec              FR-5 is not named in any definition-of-done or acceptance section
missing_capture spec § Left on    2 external call(s) with no verbatim response or payload capture in this section:
                                  GET /cse-in/CShelly/power/la, pipeline.smart_home.alert
```

No placeholders found. No missing sections (goal, done-when, non-goals present). Both lint findings stand.
"Same shape as energy" for `power/la` is not a capture, and the alert payload is never shown.

## Next steps, for your backlog

- **Choices to decide** (write each decision into the spec):
  - Standby threshold in W, and strict vs inclusive (#4).
  - Time zone for midnight and for displayed times (#6).
  - What the alert text says and where the period start comes from (#10).
  - What ends a period, and how missing or stale readings count (#11).
  - Dedup across a plug-watch restart (#12).
  - Exact placeholder strings for FR-7 (#13).
  - Config key for the price (#3).
- **Facts to find out** (one experiment each):
  - Live `power/la` write interval and expiry under a steady load (#14).
  - What this plug actually draws in standby, measured on the real device. This informs #4.
  - Whether the CSE's `ct` is UTC or local. It carries no offset (`20261127T194133,099340`).
  - Whether `aenergy.total` resets on a reboot or power loss.
  - How long the live CSE keeps power readings. The PRD's "hours above standby per day" metric needs a full day, and the seed keeps 1 h.
- **Questions for a person:**
  - The electricity price in €/kWh. Recommend one fixed number in config, per the PRD's single-tariff scope (#3).
  - Which Telegram chat gets alerts. Recommend the household group chat id in config (#8).
- **Spec fixes and cuts:**
  - Correct the FR-1/FR-2 example numbers to Wh (#1).
  - Make the currency and Today format one string (#2).
  - Name the plug-watch-to-tile channel and the new `TileData` field (#5).
  - Reconcile D1 with D2 (#7).
  - Say the bot subscribes to the new topic, and capture the payload (#9).
  - Add a Done-when line for FR-5.
  - Drop or correct the PRD's citation of a bot README, since `bot/README.md` does not exist.
  - No scope cuts needed.

## Probes

- Probe A (test writer, spec only): 44 guesses, 3 untestable (the hypothesis metric, FR-4 when the dashboard opens mid-period, FR-3 alone), 3 contradictions (units, currency format, D1 vs D2)
- Probe B (builder, spec + code): 11 questions (6 fact, 5 choice), 23 defaults, 11 conflicts, 0 scope
