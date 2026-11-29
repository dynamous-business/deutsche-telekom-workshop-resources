# Plug watch: what the plug used today, what it cost, and when it's left on

A deliberately imperfect PRD and spec for the next release of the smart home dashboard in this folder. Every
exercise in the workshop uses it. In Exercise 2, run `/spec-stress-test` on it against the code, then write down for
each blocking finding: you decide it, you take the agent's recommendation, or you'd check with someone else. In
Exercise 5, `/settle-or-ask` settles what it can and writes every decision into a Decisions section at the end.

---

## PRD

**Problem.** The dashboard has a tile for the smart plug. It shows what the plug draws right now and the plug's
lifetime energy counter. Neither answers what people ask about a plug: what did it use today, what did that cost,
and did I leave it on? Today you find out a heater was left on when you get home, or when the bill comes.

**Evidence.** The plug tile shows a lifetime total that only grows (`89.329kWh` in the tile's own README example),
so "today" is not on screen anywhere. The bot can't answer smart home questions yet. The complaint about things left on is invented for this exercise.

**Hypothesis.** If the dashboard shows today's energy and cost, and the bot sends a message when the plug is left
on, people will switch things off sooner, and the hours per day the plug spends above standby will go down.

**How we'd know we were wrong.** We count the hours per day the plug spends above standby, from the power readings
in the CSE. If that number doesn't go down after the release, the alert isn't changing what people do.

**Out of scope.**
- Switching the plug on or off. The release stays read only toward the device.
- More than one plug.
- Tariffs that change with the time of day.
- A history chart.
- Nothing new is written to the CSE.

## Spec

### What this builds on
- The plug tile has landed: `smart_home_center/apps/shelly_plug.py`, reading through `CseClient.retrieve()`.
- The CSE holds the AE `CShelly` with three containers, `power`, `energy` and `state`. On the live system the plug's
  IPE writes them (a separate piece of work). On a laptop, `tools/seed_shelly.sh` writes them into a local ACME CSE.

### Decisions already made
- D1. "Today" means since midnight.
- D2. The dashboard keeps the first energy reading it sees each day, and today's energy is the latest reading minus
  that one.
- D3. The left-on check runs in a small service, `smart_home_center/services/plug-watch/`, so it works when nobody
  has the dashboard open. It reads the plug's power once a minute.
- D4. Messages go to Telegram through the existing bot. plug-watch publishes each alert on a new Kafka topic, and
  the bot's pipeline consumer delivers it like any other pipeline message.
- D5. Cost uses the household's electricity price per kWh.

### Where the data comes from

The energy reading is the plug's lifetime counter (`aenergy.total` in the plug's status message), stored as text.
The counter only goes up. Read the latest one with `GET /cse-in/CShelly/energy/la`. Captured on a local ACME CSE
seeded with `seed_shelly.sh` (27 Nov), verbatim, headers trimmed:

```
HTTP/1.1 200 OK
X-M2M-RSC: 2000
{"m2m:cin": {"cnf": "text/plain:0", "con": "89329.211", "cs": 9, "pi": "cntWIfeqcBbhO", "ri": "cinFCpGQZJePb",
 "rn": "cin_buAL6oxKFL", "ty": 4, "ct": "20261127T194133,099340", "lt": "20261127T194133,099340",
 "et": "20261128T194133,100874", "st": 1}}
```

A container with no readings yet, same CSE, verbatim, headers trimmed:

```
HTTP/1.1 404 NOT FOUND
X-M2M-RSC: 4004
{"m2m:dbg": "no instance for <latest>"}
```

Every reading carries its creation time in `ct`, for example `20261127T194133,099340`.

Both captures come from a stand-in CSE. Nothing here was captured from the real plug or the live CSE.

### Left on

The power reading is in watts: `GET /cse-in/CShelly/power/la`, same shape as energy.

- The plug counts as left on when its power stays above standby for more than 2 hours.
- plug-watch publishes the alert on topic: `pipeline.smart_home.alert`. The message says
  "The plug has been on since 14:05 (2 h 10 min)."
- One message per left-on period, not one a minute.
- When the power drops back to standby, the warning clears.

### Behaviour

| # | Requirement |
|---|---|
| FR-1 | The plug tile shows today's energy in kWh, two decimals. |
| FR-2 | The plug tile shows today's cost in euros. |
| FR-3 | plug-watch decides when the plug is left on (see "Left on"). |
| FR-4 | While the plug is left on, the plug tile shows a second line under its value: "Left on since 14:05". |
| FR-5 | When the plug drops back to standby, the warning on the tile clears and no further message is sent. |
| FR-6 | Each left-on period sends exactly one Telegram message. |
| FR-7 | If the energy reading is missing, today's energy and cost show the placeholder and the rest of the tile still works. |

The tile's value reads like this: `12.3W | 89.329kWh | ON | Today: 0.84 kWh, 0.25 EUR`.

### Done when
- FR-1: with a first reading of `89329.211` today and a latest reading of `89412.75`, the tile shows `83.54 kWh` today.
- FR-2: the same readings show a cost of `€25.06`.
- FR-3, FR-6: a plug drawing 60 W for 2 hours and 1 minute sends exactly one Telegram message.
- FR-3: a plug drawing 1.4 W never alerts.
- FR-4: during that period the tile shows "Left on since" and the time it started.
- FR-7: with the energy container empty, the tile still shows power and state.

## Decisions

Settled 2026-11-29 from `release/SPEC_CHECK.md`. Where this section and a line above disagree, this section wins.

## Asked you
- **Electricity price (2)**: 0.30 EUR/kWh, read from `ELECTRICITY_PRICE_EUR_PER_KWH` with default `0.30`. (recommended)
- **Which chat gets the alert (4)**: one chat, read from `PLUG_WATCH_CHAT_ID`; no default value in code. If it is unset, plug-watch logs a warning and publishes nothing. (recommended)

## Decided by the agent
- **How the tile learns the plug is left on (3)**: plug-watch serves `GET /status` returning `{"left_on": bool, "since": "HH:MM" | null, "today_baseline_wh": float | null}`; the tile reads it. If `/status` is unreachable, the tile shows no second line and the rest of the tile still works. FR-5 Done when: after the plug drops to standby, the next `/status` has `left_on: false`, the tile has no second line, and no further message is published. Why: nothing may be written to the CSE and the local power container keeps only 1 h, so the tile cannot rebuild 2 h itself.
- **Where "today" starts (5)**: plug-watch, which always runs, records the first energy reading whose `ct` falls on or after local midnight and serves it as `today_baseline_wh`. The tile computes today = latest minus that. This replaces D2's "the dashboard keeps"; D1 (since midnight) stands. Why: the tile only reads while a browser is open, so it cannot see midnight.
- **Standby threshold (6)**: a named setting `STANDBY_WATTS`, default 5 W; strictly above counts as on. Why: covers 1.4 W standby and 60 W heater with room either side; trivially tunable.
- **Start and end of a left-on period (10)**: a period starts at the first poll strictly above standby; the alert fires once power has stayed strictly above standby for more than 120 min of polls; one poll at or below standby ends the period; a failed read (404, unreachable, parse error) changes nothing. Why: makes FR-6 testable and one flaky read can't cause a second message.
- **Alert text (11)**: `The plug has been on since HH:MM (H h M min).`, start time 24-hour local, duration = elapsed at send. The 2 h 1 min Done-when case reads `(2 h 1 min)`. The clock must be injectable for tests. Why: the message should say what is true when it is sent.
- **Repeat after restart (12)**: plug-watch keeps state in memory; a restart during a left-on period may send one repeat message, and that is accepted. FR-6 holds within one run. Why: nothing may be written to the CSE, and one extra message is cheap.
- **Cost format (9)**: `0.25 EUR` (two decimals, ` EUR` suffix), as in the tile example. The FR-2 `€25.06` line is replaced below. Why: matches the tile's line style.
- **FR-7 placeholder (13)**: `Today: —` (U+2014). Why: the tile's existing placeholder.
- **Bot change and payload (4, the mechanical part)**: add `pipeline.smart_home.alert` to `PIPELINE_RESPONSE_TOPICS` in `bot/bot.py`; plug-watch publishes JSON `{"chat_id": "<PLUG_WATCH_CHAT_ID>", "message": "<alert text>"}`. Alerts published while the bot is down are lost (`auto_offset_reset="latest"`), accepted for this release. Why: that is the only shape the bot delivers (`bot.py:155-159`).
- **Builder defaults from the spec check**: all twelve kept as listed there: half-up rounding to 2 decimals; cost from unrounded energy; counter going down resets the baseline to the new reading; a reading with `ct` before midnight is not a baseline, wait for a fresh one; second line as optional `TileData.detail`; error state omits the Today segment; stale power readings used as current; `Left on since HH:MM` with no date; `services/plug-watch/` holds a `plug_watch` package run as `python main.py`; poll every 60 s; Kafka producer copies the bot's setup with its own requirements file; plug-watch has its own `CseClient` and plug lookup. Why: none changes what a person sees in a way they'd care about.

## Already answered
- **Energy unit (1)**: the energy reading is Wh; the tile divides by 1000 (`smart_home_center/apps/shelly_plug.py:36-39`, `smart_home_center/apps/README.md:28,39`). Corrected Done when FR-1: first reading today `89329.211`, latest `90169.211`, the tile shows `Today: 0.84 kWh`. Corrected FR-2: the same readings at 0.30 EUR/kWh show `0.25 EUR` (0.84 × 0.30 = 0.252, rounded half-up).
- **Originator for reads**: read as `CAdmin` for the AE lookup, then as the AE's `aei`; origin `C` gets 403 on the default ACME image. Source: `tools/seed_shelly.sh:17-18`, `README.md` (last line).

## To find out
- **Live captures (7)**: capture `GET /cse-in/CShelly/power/la` and `/energy/la` on the live CSE, and one published `pipeline.smart_home.alert` record, verbatim, into this spec. Until then: power `con` is a decimal string in watts, same shape as energy; payload as decided above.
- **Time zone (8)**: compare a live reading's `ct` with wall-clock time at creation to see whether `ct` is UTC. Until then: treat `ct` as UTC and convert to `HOUSEHOLD_TZ`, default `Europe/Berlin`, for midnight and every `HH:MM` shown.

## For your policy
- Every number shown to a person or used in a test states its unit, and a Done-when example is checked against the code's unit before the spec ships. (spec writing / spec-stress-test stage)
- Household-specific values (prices, chat IDs, time zone, thresholds) are config with a named env var, never hardcoded. (implementation stage)
- A new service that needs to tell the bot something publishes `{"chat_id", "message"}` on its own topic and adds that topic to `PIPELINE_RESPONSE_TOPICS` in the same change. (implementation stage)
