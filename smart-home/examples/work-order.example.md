# Work order: Plug watch

**Source:** `release/plug-watch-spec.md`, resolved by `release/SPEC_CHECK.md` (2026-11-27).
**Items:** 6 (one may close with no code) · **Rulings pending from a person:** 2 · **Facts pending:** 2 that touch an item
**Lands on:** `release/plug-watch`, cut from `main`. Each item has its own branch, `plug-watch/<n>-<slug>`, and
merges into `release/plug-watch` after review. `release/plug-watch` merges to `main` only after the release gates
at the end of this file pass. None of these branches exist yet.

Where this order and the spec differ, **this order wins.** The spec file is left as it is.

Goal: the plug tile shows what the plug used today and what it cost. A small service sends one Telegram message
when the plug has been left on for more than 2 hours, even when nobody has the dashboard open. Everything stays
read only toward the plug and the CSE.

---

## Decisions this order assumes

Each is tagged with its source. **[SC]** means SPEC_CHECK recommended it. **[order]** means SPEC_CHECK gave no
pick and this order made the call. **[assumed]** means it is a person's question that was not named as a pending
ruling, so the recommended value is assumed.

| # | Decision | Source |
|---|---|---|
| A1 | The counter is in Wh. The corrected example: a first reading of `89329.211` and a latest of `90169.211` give `0.84 kWh`, and at 0.30 EUR/kWh that is `0.25 EUR`. The spec's `83.54 kWh` / `€25.06` are wrong (SC #1). | [SC] |
| A2 | One cost format, `0.25 EUR`: two decimals, then a space, then `EUR` (SC #2). | [SC] |
| A3 | D2 wins over D1. Today = latest reading minus the first reading the dashboard sees after local midnight. The baseline is held in memory and lost on restart. The day boundary comes from the dashboard's clock, not `ct`. The first fetch of the day shows `0.00 kWh, 0.00 EUR`. A counter that goes backwards resets the baseline (SC #3, defaults 1, 2, 3, 5). Known limit: opening the dashboard at 18:00 shows only what was used since 18:00. | [order] |
| A4 | The tile learns left-on state by applying the same rule itself to the CSE power readings it already fetches, through one shared function. No Kafka consumer, no call to plug-watch (SC #7). | [SC] |
| A5 | Timezone is `Europe/Berlin`, and times are 24 h `HH:MM` (SC #9). | [SC] |
| A6 | The alert text gives the elapsed time at send, minutes floored: `The plug has been on since 14:05 (2 h 1 min).` for a period that started 14:05 and alerted at 16:06 (SC #13). | [SC] |
| A7 | One reading at or below standby ends the period. No debounce (SC #14). | [SC] |
| A8 | FR-7 string: with the energy container empty, the value is `12.3W \| U+2014 \| ON \| Today: U+2014 kWh, U+2014 EUR`, where U+2014 is the existing `PLACEHOLDER`. The segment stays, so the shape never changes (SC #15). | [order] |
| A9 | The second line is a new optional field `TileData.note: str \| None = None`. It is `None` when the plug is not left on. It holds only the fixed text plus a formatted `HH:MM`, so the innerHTML rule holds (SC #16). | [SC]; field name [order] |
| A10 | The service lives in `smart_home_center/services/plug_watch/` (underscore) and runs as `python -m smart_home_center.services.plug_watch` (SC #17). | [SC] |
| A11 | The bot change is in scope: add `pipeline.smart_home.alert` to `PIPELINE_RESPONSE_TOPICS`, with payload `{chat_id, message}` (SC #8). | [SC] |
| A12 | Standby is 5 W, compared with a strict `>`. It is configured as `PLUG_STANDBY_W`. Who sets it is a household question (CLAUDE.md), but it was not named as a pending ruling, so 5 W is assumed. | [assumed] |
| A13 | "Left on" means power has been above standby for strictly more than 2 h, timed from the tracker's clock at the first sample above standby, not from `ct`. Relay state is ignored (defaults 7, 8). | [SC] |
| A14 | The PRD's success metric (hours per day above standby) is cut from this release. No FR backs it, and the CSE does not keep enough history. | [SC] |
| A15 | The remaining SPEC_CHECK defaults are kept as written: 4 (format with `:.2f` on unrounded values; cost from unrounded kWh), 6 (only a 404 counts as missing), 9 (plug-watch state in memory), 10 (bot starts at `latest`), 11 (env var names), 12 (clock, price and sink are injected), 13 (60 s poll, configurable), 14 (aiokafka). | [SC] |

### Pending rulings and facts

| Id | What | Kind | Touches |
|---|---|---|---|
| R1 | Electricity price per kWh | ruling from a person | Item 1 only as a value (`PLUG_PRICE_EUR_PER_KWH`). It blocks the release, not the build. |
| R2 | Which Telegram chat gets alerts, and whether it is one chat, several, or a group | ruling from a person | Item 4. The answer can change what gets built (one id or a list), so item 4 waits on it. |
| F10 | Is `ct` UTC or local? | fact | No item. A3 and A13 use the service's or dashboard's own clock, never `ct`. |
| F11 | How often the live IPE writes `power`, and whether it writes only on change | fact | Item 6. |
| F12 | What `GET /cse-in/CShelly/power/la` returns with plug-watch's originator, on the local and the live CSE | fact | Item 3 (the local check is part of its acceptance). The live capture is a release gate. |

---

## Items

### 1. Today's energy and cost on the plug tile
**Branch:** `plug-watch/1-today-energy-cost` · **Covers:** FR-1, FR-2, FR-7 · **Size:** ~400-600 lines, about half of them tests

**Brief.** `ShellyPlugApp` (`smart_home_center/apps/shelly_plug.py`) shows a fourth segment,
`Today: <kWh> kWh, <cost> EUR`. Today's energy is the latest energy reading minus a baseline. The baseline is the
first energy reading the tile sees after local midnight in `Europe/Berlin`, held in memory on the instance. The
counter is in Wh, so divide by 1000. Show kWh with two decimals. Cost = unrounded kWh times
`PLUG_PRICE_EUR_PER_KWH`, with two decimals, followed by ` EUR`. The price is read at construction from an env var or
a constructor argument, with no baked-in default. If no price is set, the cost shows U+2014 and the tile still
works. The clock is injected. The constructor still does no network I/O.

**Acceptance**
- First reading `89329.211`, then latest `90169.211` the same day, price 0.30: the value is
  `12.3W | 90.169kWh | ON | Today: 0.84 kWh, 0.25 EUR`.
- The first fetch of the day shows `Today: 0.00 kWh, 0.00 EUR`.
- After local midnight, the next reading becomes the new baseline.
- A reading lower than the baseline resets the baseline.
- Energy container 404: `12.3W | U+2014 | ON | Today: U+2014 kWh, U+2014 EUR`, with power and state still shown (FR-7).
- No price set: the cost shows U+2014, and kWh is still shown.
- Unparseable energy `con` is still a parse error. Only a 404 counts as missing.
- The existing whole-value tests in `tests/test_shelly_plug.py` are updated to the four-segment format.
- `apps/README.md` outcome table is updated. Fix its stale paths in the lines you touch.

**Context:** CLAUDE.md ground rules (CSE reads, no raw CSE text, tiles never raise, `FakeCse` tests),
`.claude/references/tile-testing.md`, `apps/README.md`. Decisions A1, A2, A3, A8, A15.
**Files:** `apps/shelly_plug.py`, `tests/test_shelly_plug.py`, `apps/README.md`.

### 2. Shared left-on rule
**Branch:** `plug-watch/2-left-on-rule` · **Covers:** the "Left on" rule behind FR-3, FR-4, FR-5 · **Size:** ~350-500 lines, mostly tests

**Brief.** A pure module, `smart_home_center/left_on.py`, with no I/O. Both the tile (item 5) and plug-watch
(item 3) use it, so the tile and the alert cannot disagree on the rule. It provides a tracker fed with
`observe(power_w, now)` and `observe_missing(now)`. It reports:
- whether a period is open
- the period's start time
- whether the plug is left on (elapsed time strictly more than 2 h)
- whether an alert is due (true exactly once per period)

Above standby means strictly greater than `standby_w`, which is a constructor argument, with 5 W as the default
caller value. One reading at or below standby closes the period, and the next reading above standby opens a new
one. `observe_missing(now)` never ends or resets a period, but it does advance time: an open period whose elapsed
time passes 2 h makes the alert due on a missing read too. That is the interim rule, and it is not a no-op (item 6
may revise it). The module also holds the two formatters, both in `Europe/Berlin`, `HH:MM`:
`Left on since 14:05` and `The plug has been on since 14:05 (2 h 1 min).` (elapsed time at the moment of the call,
minutes floored).

**Acceptance**
- 60 W sampled every 60 s for 2 h 1 min: exactly one alert is due, at the first sample past 2 h.
- At exactly 2 h 0 min, no alert is due.
- 1.4 W for 3 h: no period ever opens.
- 90 min on, one 1.4 W reading, then 60 min on: no alert.
- A drop to standby clears the left-on state. A new period can alert again.
- Missing samples in the middle of a period do not end it or delay the alert.
- 60 W for 30 min, then only `observe_missing` calls every 60 s until 2 h 1 min: exactly one alert is due, at the
  first call past 2 h. This is the steady heater whose readings expired (`mia 3600`).
- The formatters return the exact strings above. Test them across a DST change.

**Context:** spec § Left on; decisions A5, A6, A7, A12, A13.
**Files:** `smart_home_center/left_on.py` (new), `smart_home_center/tests/test_left_on.py` (new).

### 3. plug-watch service: decide and emit
**Branch:** `plug-watch/3-plug-watch-service` · **Covers:** FR-3, FR-5 (no further message), FR-6 (one alert per period, emitted) · **Size:** ~600-900 lines, about half tests

**Brief.** A package, `smart_home_center/services/plug_watch/`, with a `__main__` entry point. Every
`PLUG_WATCH_INTERVAL_S` (60 by default) it reads `CShelly/power/la` through `CseClient.retrieve()` and feeds the
item 2 tracker. When an alert is due, it hands the item 2 message text to an injected `AlertSink` (a protocol with
`send(message: str)`). This item ships only a logging sink. Item 4 adds the Telegram one.

How it reads the CSE:
- It reads with its own originator, `PLUG_WATCH_ORIGINATOR` (default `CAdmin`, which the local hub accepts per the
  README).
- It does no AE lookup, and it does not import or change `LOOKUP_ORIGINATOR` in `shelly_plug.py`. That is the known
  hazard in CLAUDE.md. Leave it alone.
- `CSE_URL` is required. The service refuses to start without it, so it never falls back to the production hub.

Read results:
- 404: `observe_missing`.
- Other failures (unreachable, http_error, parse_error): log them, then `observe_missing`. This is the interim
  rule, see item 6.
- Unparseable or non-finite `con`: treated as missing.

State is in memory. The clock, the sleep and the sink are injected. It sends GETs only.

**Acceptance**
- With `httpx.MockTransport`, a fake clock and a fake sink: 60 W for 2 h 1 min gives exactly one `send` with the
  exact A6 text.
- 1.4 W for 3 h: no `send`.
- After a drop to standby: no further `send` for that period.
- A failed read mid-period does not end the period.
- 60 W for 30 min, then `power/la` answers 404 on every poll until 2 h 1 min: exactly one `send`.
- Only GET requests leave the client.
- It refuses to start with no `CSE_URL`.
- F12 local half: run once against a local ACME CSE seeded with `tools/seed_shelly.sh`, and paste the verbatim
  `power/la` response with the chosen originator into the PR.

**Context:** CLAUDE.md ground rules (CSE reads, `CSE_URL` always set, read-only, known hazard); spec D3,
§ Left on; decisions A10, A12, A13, A15.
**Files:** `smart_home_center/services/__init__.py`, `services/plug_watch/{__init__,__main__,service}.py` (new),
tests (new).

### 4. Alert delivery to Telegram
**Branch:** `plug-watch/4-alert-delivery` · **Covers:** FR-6 (delivered), D4 · **Size:** ~250-400 lines, plus a one-line bot change

**Brief.** A `KafkaAlertSink` for plug-watch publishes `{"chat_id": ..., "message": ...}` as JSON on
`pipeline.smart_home.alert` with aiokafka. The chat comes from `PLUG_ALERT_CHAT_ID`. **Build only the shape R2
rules**: one chat id (the SPEC_CHECK recommendation), or, if R2 names several chats, a list with one record per
chat. Do not build both. Do not plan this item before R2 is in. The broker comes from `REDPANDA_BOOTSTRAP_SERVERS`. It must be set explicitly, because the bot's default
is the production broker. The service refuses to start if the chat or the broker is unset.

Also:
- Add `pipeline.smart_home.alert` to `PIPELINE_RESPONSE_TOPICS` in `bot/bot.py`.
- Add `aiokafka` to `smart_home_center/requirements.txt`.
- Add the topic and its payload to `.claude/references/bot-pipeline.md`.

**Acceptance**
- A unit test with a fake producer: one alert gives exactly one record per configured chat, on the right topic,
  with both keys.
- It refuses to start with no chat id or no broker.
- No test opens a socket.
- The bot line is verified by review only. `bot/bot.py` cannot be imported here. The live proof is release gate G3.

**Context:** CLAUDE.md "Bot messages" and "New bot message"; `.claude/references/bot-pipeline.md`;
`consume_pipeline_responses` in `bot/bot.py`; decisions A11, A15; ruling R2.
**Files:** `services/plug_watch/` (sink, config), `bot/bot.py`, `smart_home_center/requirements.txt`,
`.claude/references/bot-pipeline.md`.

### 5. "Left on since" line on the plug tile
**Branch:** `plug-watch/5-tile-left-on` · **Covers:** FR-4, FR-5 (tile side) · **Size:** ~400-600 lines, about half tests

**Brief.**
- Add `note: str | None = None` to `TileData` (`apps/base.py`).
- `ShellyPlugApp` owns an item 2 tracker. It feeds it the power reading from each `fetch()`, or `observe_missing`
  on a 404.
- While the tracker says left on, set `note` to `Left on since HH:MM`. Otherwise `note` is `None`.
- `web/app.js` renders `note` as a second line under the value only when it is non-null, plus a style in
  `style.css`.
- `cse_clock.py` and the other tiles are unaffected.

Under A4 the tile only samples while the dashboard is open (every 5 s). Its "since" time is when the tile first saw
power above standby, so it can be later than the time in the Telegram alert, or missing if the dashboard was
opened less than 2 h ago. If the dashboard is closed mid-period, the tile sees no samples, so a start time can
survive an off/on cycle it never saw and be wrong, not only late. That is accepted for this release. Say so in
`apps/README.md`. `server.py` serialises tiles with `dataclasses.asdict`, so `note` reaches `/api/tiles` with no
server change.

**Acceptance**
- Tests drive the tile's own fetches with a fake clock. Above standby for 2 h 1 min of fetches:
  `note == "Left on since 14:05"`.
- At or below standby: `note is None`.
- A drop clears it on the next fetch (FR-5).
- 60 W for 30 min of fetches, then power 404 on every fetch until 2 h 1 min: `note == "Left on since 14:05"`.
- A tile error still leaves `note` as `None`.
- `GET /api/tiles` returns `note` for every tile (`None` for the clock).
- All existing tile tests still pass with `note` defaulting to `None`.

**Context:** CLAUDE.md "No raw CSE text in a tile", "Tiles never raise"; `apps/README.md`; tile-testing
reference; decisions A4, A9.
**Files:** `apps/base.py`, `apps/shelly_plug.py`, `tests/test_shelly_plug.py`, `web/app.js`, `web/style.css`,
`apps/README.md`.

### 6. Missing-read policy, once F11 is known
**Branch:** `plug-watch/6-missing-read-policy` · **Covers:** what a missing or failed power read means · **Size:** 0-200 lines. **This item may close with no code.**

**Brief.** Interim rule from items 2 and 3: a missing or failed read leaves the period unchanged. That is required,
because the seeded `power` container has `mia 3600`, shorter than the 2 h threshold. A plug drawing a steady load
from an IPE that writes only on change would otherwise look like it switched off.

Once F11 is answered:
- If the IPE writes at least every poll interval, or only on change, the interim rule is correct. Close the item
  with the F11 evidence in it.
- If the evidence shows a gap that should end a period, for example no reading for N minutes means unplugged, put
  that limit into `observe_missing` in `left_on.py` and pin it with tests in both callers.

**Acceptance:** the F11 observation is pasted into the item. Either the item is closed citing it, or the new limit
is pinned by tests in `test_left_on.py`, the service tests and the tile tests.
**Files:** possibly `left_on.py` and the tests of items 2, 3 and 5.

---

## Why each split

| Cut | Real reason | Note |
|---|---|---|
| 1 / everything left-on (2-6) | separate outcomes | "What did it use and cost today" ships and is useful with no left-on work at all. |
| 2 / 3 and 2 / 5 | must land and be used first | One rule, two consumers. Proving the boundaries (2 h, strict `>`, one dip ends it, DST) once, in a pure module, is what keeps the tile and the alert in agreement. |
| 3 / 5 | separate outcomes | Alert without the dashboard vs a warning on the dashboard. Different components, different tests. |
| 3 / 4 | waits on its own decision (R2) | R2 can change what gets built (one id or a list). Also, the delivery end holds the only part this repo cannot verify (the bot), so it gets its own review. |
| 2+3 / 6 | waits on its own decision (F11) | The interim rule is safe to ship. Only the evidence can say whether it needs to change. |

**Not split, on purpose**
- **Cost from today's energy.** R1 is a number. It sets a config value and changes no code, so splitting would make
  a ~40-line item. Cost ships inside item 1 with no baked-in price and a defined unset behaviour. R1 gates the
  release instead.
- **The bot line from delivery.** It is one line and means nothing without the publisher.
- **"Too many parts to review as one"** is not the main reason for any cut. It would apply if 2 and 3, or 3 and 4,
  were merged, but each of those cuts already has a stronger reason above.

## Waits on

| Item | Blocking (cannot start or merge without it) | Only nicer after |
|---|---|---|
| 1 | none | none |
| 2 | none | none |
| 3 | 2 implemented | none |
| 4 | 3 implemented (the `AlertSink` seam); R2 ruled | none |
| 5 | 2 implemented | 1 merged. This is sequencing, not logic: both edit `ShellyPlugApp._fetch` and the same whole-value tests, so going second avoids a conflict on the same lines. |
| 6 | 2, 3 and 5 implemented (its tests pin all three callers); F11 answered | none |
| Release (`release/plug-watch` to `main`) | all items merged; gates G1-G3 | none |

"Implemented" means merged into `release/plug-watch`, not only sliced. Plan the dependent item after that, not
before.

## Suggested execution order

- **Wave 1, in parallel:** item 1, item 2.
- **Wave 2, in parallel:** item 3 and item 5, both after item 2. Start item 5 after item 1 has merged if you can.
- **Wave 3:** item 4, after item 3 and R2.
- **Wave 4:** item 6, after items 3 and 5 and F11. It may close with no code.

```
blocking:     2 -> 3 -> 4 (also waits on R2)
              2 -> 5
              2, 3, 5 -> 6 (also waits on F11)
nicer after:  1 ..> 5 (same lines, sequencing only)
independent:  1, 2
release:      all items + G1 (R1), G2 (F12 live), G3 (alert capture)
```

## Release gates (before `release/plug-watch` merges to `main`)

- **G1 (R1):** the household's price is set as `PLUG_PRICE_EUR_PER_KWH` in the deployed env.
- **G2 (F12, live half):** a verbatim `GET /cse-in/CShelly/power/la` from the live CSE with `PLUG_WATCH_ORIGINATOR`,
  pasted into the release PR. This needs the home network, so a person runs it or approves it.
- **G3 (lint, missing capture):** one real record on `pipeline.smart_home.alert` with `{chat_id, message}`,
  captured verbatim, and the matching Telegram message received in the R2 chat. This also checks the bot change
  that could only be reviewed in item 4.
