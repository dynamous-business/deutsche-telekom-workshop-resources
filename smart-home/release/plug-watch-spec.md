# Plug watch: what the plug used today, what it cost, and when it's left on

A deliberately imperfect PRD and spec for the next release of the smart home dashboard in this folder. Every
exercise in the workshop uses it. In Exercise 2, run `spec-stress-test` on it against the code, then sort each gap:
**the agent decides** (a small call it can make and write down), **find it out** (only an experiment against the
real system settles it), or **ask a person** (only someone who owns the home can answer).

---

## PRD

**Problem.** The dashboard has a tile for the smart plug. It shows what the plug draws right now and the plug's
lifetime energy counter. Neither answers what people ask about a plug: what did it use today, what did that cost,
and did I leave it on? Today you find out a heater was left on when you get home, or when the bill comes.

**Evidence.** The plug tile shows a lifetime total that only grows (`89.329kWh` in the tile's own README example),
so "today" is not on screen anywhere. The bot can't answer smart home questions yet: its README lists device skills
as not built. The complaint about things left on is invented for this exercise.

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
