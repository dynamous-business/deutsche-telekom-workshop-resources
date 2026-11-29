# Work order: Plug watch

**Source:** `release/plug-watch-spec.md`, resolved by `release/SPEC_CHECK.md` (2026-11-29, NOT READY, 13 blocking,
12 defaults). Finding numbers below ("SC n") are the blocking findings of that file. "Default n" is the n-th line of
its "Defaults a builder would pick" list.
**Items:** 5 · **Rulings pending from a person:** 2 (R1 gates the release only; R2 must be in before item 3 is planned) · **Facts pending:** 2 (both
release gates, no item waits on them)
**Lands on:** proposed `release/plug-watch`. Each item has its own branch, `plug-watch/<n>-<slug>`, and merges into
`release/plug-watch` after review. `release/plug-watch` merges to `main` only after the release gates at the end of
this file pass. This folder is not a git repo yet, so every branch name is a proposal.

Where this order and the spec differ, **this order wins.** The spec file is left as it is.

Goal: the plug tile shows what the plug used today and what it cost. A small always-on service, plug-watch, decides
when the plug has been left on, sends one Telegram message per left-on period, and tells the tile, so the tile can
say "Left on since 14:05". Everything stays read only toward the plug and the CSE.

---

## Decisions this order assumes

Tags: **[SC n]** SPEC_CHECK recommended it in finding n. **[default n]** SPEC_CHECK listed it as a builder default
and this order keeps it. **[order]** SPEC_CHECK left it open or gave an either/or, and this order made the call.

### Corrections to the spec

| # | Decision | Source |
|---|---|---|
| C1 | The energy counter is in Wh, as the code and the spec's own tile example already treat it. The FR-1/FR-2 Done-when numbers are wrong. Corrected: a baseline of `89329.211` and a latest reading of `90169.211` (840 Wh) give `0.84 kWh`, and at a test price of 0.30 EUR/kWh, `0.25 EUR` (0.252 rounded). The spec's `83.54 kWh` / `€25.06` are void. | [SC 1] |
| C2 | One cost format: two decimals, a space, `EUR`, e.g. `0.25 EUR`. `€25.06` is void. | [SC 9] |
| C3 | D1 and D2 are replaced. plug-watch, which always runs, records the daily baseline (see A6). The dashboard no longer keeps a baseline of its own. | [SC 5] |
| C4 | Alert text gives elapsed time at send: `The plug has been on since 14:05 (2 h 1 min).` for a period that opened at 14:05 and alerted at 16:06. Start is 24 h `HH:MM` local, elapsed is `H h M min`, minutes floored. | [SC 11] |
| C5 | New Done-when for FR-5: after a left-on period, one reading at or below standby makes `/status` report `left_on: false`, the tile's second line disappears on its next fetch, and no further message is sent for that period. | [SC 3], lint `uncovered_fr` |

### How it works

| # | Decision | Source |
|---|---|---|
| A1 | plug-watch is the one source of left-on state and of the daily baseline. It serves both on `GET /status`. The tile reads it. No left-on logic and no day boundary in the tile. | [SC 3], [SC 5] |
| A2 | `/status` contract, fixed here so items 4 and 5 can build against it before item 2 lands: `200` with `{"left_on": bool, "since": "HH:MM" \| null, "baseline_wh": number \| null, "day": "YYYY-MM-DD"}`. `since` is non-null exactly when `left_on` is true. `baseline_wh` is the raw Wh counter value, null until a reading has arrived today. `day` is plug-watch's local date, for logs and debugging only; the tile ignores it. Any change to this contract comes back to this order first. | [order] |
| A3 | plug-watch serves `/status` on `127.0.0.1:${PLUG_WATCH_PORT}` (default `8093`) with FastAPI + uvicorn, already dependencies here. | [order] |
| A4 | Time zone: plug-watch owns it, from its own clock, never from `ct`. Zone is `PLUG_TZ`, default `Europe/Berlin`. The tile never computes a date or a time; `since` arrives already formatted. | [SC 8] for config; zone owner and default [order] |
| A5 | Standby is `PLUG_STANDBY_W`, default `5` W. "On" means strictly greater than standby. | [SC 6] |
| A6 | Baseline: the first energy reading plug-watch gets on a poll after local midnight becomes today's baseline, whatever its `ct` (a reading written before midnight is accepted, not waited out). A reading lower than the baseline replaces it (plug reset). After a mid-day restart the first reading becomes the baseline, so today undercounts until midnight. That is accepted and goes in the README. | default 3; default 4 picked as "accept" [order]; restart [order] |
| A7 | Left-on period: it opens at the first successful poll with power above standby. `since` is that poll's local time from plug-watch's clock. Elapsed time is wall-clock time since then. The alert is due at the first poll, successful or not, where elapsed is strictly more than 120 min, and fires once per period. One successful reading at or below standby ends the period. A failed read (404, unreachable, http_error, parse_error, or an unparseable or non-finite `con`) neither ends nor resets the period, but time keeps running. This matters because the local `power` container expires readings after 1 h (`mia 3600`), shorter than the threshold. | [SC 10]; "alert can fire on a failed poll" [order] |
| A8 | `left_on` in `/status` is true from the moment the alert is due until the period ends. Before 2 h the plug is "on", not "left on". | [order] |
| A9 | State is in memory. A restart mid-period opens a new period and may send a second message for the same real-world period. Accepted, because nothing may be written to the CSE. | [SC 12] |
| A10 | Alert delivery: plug-watch publishes JSON `{"chat_id": "<PLUG_ALERT_CHAT_ID>", "message": "<C4 text>"}` on `pipeline.smart_home.alert` with aiokafka. `bot/bot.py` adds that topic to `PIPELINE_RESPONSE_TOPICS`. The chat ID is config only. | [SC 4]; default 11 |
| A11 | Known limit, accepted: the bot consumes with `auto_offset_reset="latest"` (`bot/bot.py:145`), so an alert published while the bot is down is lost. Not fixed in this release. It goes in the plug-watch README. | [order] |
| A12 | Price: `ELECTRICITY_PRICE_EUR_PER_KWH`, read by the tile at construction (env var or constructor argument). It has **no baked-in default**. 0.30 is a test fixture only. Unset, the tile shows kWh and `U+2014 EUR` (see A15). | [SC 2]; unset behaviour [order] |
| A13 | Rounding is half-up to two decimals with `decimal.Decimal` built from the string, not `round()` on a float. Cost is computed from the unrounded kWh, then rounded. | default 1, default 2 |
| A14 | Originator: plug-watch uses its own `CseClient` with `X-M2M-Origin: ${PLUG_WATCH_ORIGINATOR}` (default `CAdmin`, which the local hub accepts per `README.md`). It does **no AE lookup**. SPEC_CHECK's default 12 said "its own plug ID lookup", but the lookup's originator `C` gets 403 on the local hub (`tools/seed_shelly.sh:17-18`, SC 7), so the lookup part is dropped. The live value is fact F1. No item touches the tile's own lookup (`LOOKUP_ORIGINATOR` in `shelly_plug.py`). | default 12 changed [order] |
| A15 | The tile's value strings, one per row of the `apps/README.md` outcome table. Everywhere in this order, `U+2014` inside a string means the single character U+2014 (the existing `PLACEHOLDER`), never the six-character text. | FR-7 placeholder [SC 13]; error state default 6; rest [order] |
| A16 | The second tile line is a new optional field `TileData.detail: str \| None = None`, not a newline in `value`. It only ever holds the fixed text `Left on since ` plus a `since` value that matched `^\d{2}:\d{2}$`. | default 5 |
| A17 | The tile treats plug-watch as optional. `PLUG_WATCH_URL` unset, unreachable, non-200, a 1 s timeout, or a body that fails validation (`left_on` not a bool, `since` not `HH:MM`, `baseline_wh` not a finite number or null): the tile shows `Today: U+2014` and no second line. That is never a tile error, and the constructor does no I/O. | [order] |
| A18 | Stale power readings (old `ct`) are used as current. `Left on since HH:MM` carries no date, even across midnight. | default 7, default 8 |
| A19 | Layout: the spec's path is kept. `smart_home_center/services/plug-watch/` holds a `plug_watch/` package, `main.py`, `requirements.txt` and `tests/`. It runs from `smart-home/` as `python smart_home_center/services/plug-watch/main.py`. `main.py` puts the repo root on `sys.path`, so `smart_home_center.cse_client` imports. `tests/conftest.py` puts `services/plug-watch/` on `sys.path`. Tests run with `python -m pytest smart_home_center/services/plug-watch/tests -q`. | default 9; how it imports and runs [order] |
| A20 | Poll every `PLUG_WATCH_INTERVAL_S` (default 60) with a plain sleep that may drift. The clock and the sleep are injected. | default 10 |
| A21 | The Kafka producer copies the bot's setup: aiokafka, `REDPANDA_BOOTSTRAP_SERVERS`, JSON. aiokafka goes in `services/plug-watch/requirements.txt`, not the dashboard's. plug-watch refuses to start if the broker or the chat ID is unset. | default 11 |
| A22 | Tests never name a real host. Use `*.test` hosts and `httpx.MockTransport`, as `smart_home_center/tests/test_shelly_plug.py` does. No test opens a socket. | [order] |
| A23 | The PRD's success measure (hours per day above standby) is **cut from this release**. The CSE keeps 10 power readings for 1 h and nothing may be written to it, so nothing can count it. If the owner wants it back, the cheapest route is plug-watch logging each period's start and end locally. That is a separate item. | SC "Other findings", cut [order] |
| A24 | `AlertSink` is async: `async start()`, `async send(message: str)`, `async stop()`, run in the service's event loop. This lets item 3's aiokafka producer plug in without reopening item 2. | [order] |
| A25 | A failed `send` (it raises) is logged and the alert is **dropped** for that period, not retried. The poll loop keeps running. This favours FR-6's "exactly one" over delivery when the broker is down. | [order] |

**A15 strings** (power `12.3W`, energy `90.169kWh`, state `ON`, baseline `89329.211`, price 0.30):

| Situation | `value` | `error` | `detail` |
|---|---|---|---|
| All present | `12.3W \| 90.169kWh \| ON \| Today: 0.84 kWh, 0.25 EUR` | none | none, or `Left on since 14:05` |
| Price unset | `12.3W \| 90.169kWh \| ON \| Today: 0.84 kWh, U+2014 EUR` | none | as above |
| Energy container 404 (FR-7) | `12.3W \| U+2014 \| ON \| Today: U+2014` | none | as above |
| plug-watch unavailable, or `baseline_wh` null | `12.3W \| 90.169kWh \| ON \| Today: U+2014` | none | none |
| Latest below baseline (reset not yet seen by plug-watch) | `12.3W \| 90.169kWh \| ON \| Today: U+2014` | none | as above |
| AE `CShelly` not registered (404) | `U+2014 \| U+2014 \| U+2014 \| Today: U+2014` | none | none |
| Tile error (unreachable, parse error, other HTTP) | `U+2014` (no Today segment) | unchanged strings | none |

### Pending rulings and facts

| Id | What | Kind | Touches | Blocks |
|---|---|---|---|---|
| R1 | The household's electricity price per kWh (SC 2) | ruling from a person | Item 4, as a config value only | Release (gate G1), not the build |
| R2 | The Telegram chat ID for alerts (SC 4). This order assumes one chat. If the owner names several chats, item 3 changes shape, so ask before item 3 is planned. | ruling from a person | Item 3 | Planning item 3, and the release (gate G2) |
| F1 | Live captures (SC 7): `GET /cse-in/CShelly/power/la` and `energy/la` verbatim from the live CSE with `PLUG_WATCH_ORIGINATOR`, the power `con` format, and how often the live IPE writes `power` (every interval, or only on change). | fact, needs the home network | Item 2 (local half in its acceptance) | Release (gate G3). If the IPE writes rarely and a gap should end a period, A7 changes in a follow-up. |
| F2 | Is the live `ct` UTC, and what is the household's zone (SC 8)? | fact | No item. A4 never reads `ct`. Only the `PLUG_TZ` value depends on it. | Release (gate G4) |

---

## Items

### 1. Left-on rule
**Branch:** `plug-watch/1-left-on-rule` · **Covers:** the "Left on" rule behind FR-3, FR-5, FR-6 · **Size:** ~350-500 lines, mostly tests

**Brief.** A pure module, `smart_home_center/services/plug-watch/plug_watch/left_on.py`, with no I/O and no clock
of its own. A `LeftOnTracker(standby_w, threshold=timedelta(hours=2), tz)` takes `observe(power_w, now)` and
`observe_failed(now)`. After each call it reports: period open or not, the period's start, whether the plug is left
on (A8), and whether an alert is due (true exactly once per period). It implements A5, A7 and A8 exactly. It also
holds the two formatters: `since_hhmm(start)` gives `14:05`, and `alert_text(start, now)` gives the C4 sentence. Both
use `tz`, 24 h, minutes floored.

**Acceptance**
- 60 W every 60 s from 14:05 to 16:06: exactly one alert due, at 16:06, text `The plug has been on since 14:05 (2 h 1 min).`
- Exactly 2 h 0 min above standby: no alert due.
- 1.4 W for 3 h: no period opens. 5.0 W: no period opens. 5.1 W: a period opens.
- 90 min on, one 1.4 W reading, then 60 min on: no alert.
- After an alert, one standby reading ends the period and left-on is false (FR-5). A new period can alert again.
- Failed reads in the middle of a period neither end it nor delay the alert.
- 60 W for 30 min, then only `observe_failed` every 60 s until 2 h 1 min: exactly one alert due, at the first call
  past 2 h. This is the steady heater whose readings expired (`mia 3600`).
- `observe_failed` before any reading opens nothing.
- Formatters across the 2026 DST change in `Europe/Berlin` give the local wall-clock `HH:MM`.

**Context:** spec § Left on; decisions C4, A4, A5, A7, A8.
**Files:** `plug_watch/__init__.py`, `plug_watch/left_on.py`, `tests/conftest.py`, `tests/test_left_on.py` (all new,
under `smart_home_center/services/plug-watch/`).
**Depends on:** none.

### 2. plug-watch service: poll, baseline, `/status`
**Branch:** `plug-watch/2-plug-watch-service` · **Covers:** FR-3, FR-5 (service side), FR-6 (one alert handed to a sink per period), C3 · **Size:** ~800-1100 lines, about half tests

**Brief.** The always-on service from D3. Every `PLUG_WATCH_INTERVAL_S` it reads `CShelly/power/la` and
`CShelly/energy/la` through `CseClient.retrieve()`, with the A14 originator and no AE lookup. Power feeds the item 1
tracker. Energy feeds a `DailyBaseline` (A6) that resets on plug-watch's first poll after local midnight. When an
alert is due, it hands the item 1 text to an injected `AlertSink` (A24). On a raising `send` it follows A25. This item
ships only a logging sink. Item 3 adds Kafka.

It serves `GET /status` per A2/A3. The poll loop and the HTTP server run in one process: an asyncio background task
in the FastAPI lifespan, with the blocking `CseClient` calls run in a thread.

Config: `CSE_URL` is required. The service refuses to start without it, so it never falls back to
`DEFAULT_CSE_URL`. Also read `PLUG_WATCH_ORIGINATOR`, `PLUG_STANDBY_W`, `PLUG_TZ`, `PLUG_WATCH_INTERVAL_S` and
`PLUG_WATCH_PORT`. GETs only toward the CSE. Clock, sleep and sink are injected. `main.py` per A19.

**Acceptance**
- With `httpx.MockTransport`, a fake clock and a fake sink: 60 W from 14:05 to 16:06 gives exactly one `send` with
  the exact C4 text. `/status` then returns `{"left_on": true, "since": "14:05", ...}`.
- 1.4 W for 3 h: no `send`, and `left_on` stays false.
- After a drop to standby: `left_on: false`, `since: null`, no further `send` (FR-5).
- 60 W for 30 min, then `power/la` answers 404 on every poll until 2 h 1 min: exactly one `send`.
- A fake sink whose `send` raises: the error is logged, the loop keeps polling, `/status` still reports `left_on: true`, and no second `send` is attempted for that period (A25).
- Unreachable, 403 and unparseable `con` mid-period do not end the period, and each is logged.
- Baseline: the first energy reading of the day is `baseline_wh`. A lower reading replaces it. The first poll after
  local midnight takes a new baseline and changes `day`. Energy 404 all day leaves `baseline_wh: null`.
- Every request leaving the client is a GET, with `X-M2M-Origin` equal to `PLUG_WATCH_ORIGINATOR`.
- It refuses to start with no `CSE_URL`.
- `/status` is tested through FastAPI's `TestClient`, with no socket.
- F1 local half: run it once against a local ACME CSE seeded with `tools/seed_shelly.sh`, and paste the verbatim
  `power/la` and `energy/la` responses with the chosen originator into the PR.
- `services/plug-watch/README.md` states the A6 restart undercount, the A9 restart repeat, and how to run.

**Context:** spec D3, § Where the data comes from, § Left on; `smart_home_center/cse_client.py` (`retrieve()`
result kinds); decisions A1-A9, A14, A19-A22, A24, A25.
**Files:** `services/plug-watch/{main.py,README.md,requirements.txt}`,
`plug_watch/{service.py,baseline.py,status_api.py,config.py,sinks.py}`, tests (all new).
**Depends on:** item 1 implemented.

### 3. Alert delivery to Telegram
**Branch:** `plug-watch/3-alert-delivery` · **Covers:** FR-6 (delivered), D4 · **Size:** ~250-400 lines, plus a one-line bot change

**Brief.** A `KafkaAlertSink` in `plug_watch/sinks.py` publishes the A10 JSON on `pipeline.smart_home.alert` with
aiokafka (A21). It is wired into `main.py` as the production sink. The logging sink stays for local runs, chosen by
config: `PLUG_ALERT_SINK=kafka|log`, default `kafka`. With `kafka`, the service refuses to start if
`PLUG_ALERT_CHAT_ID` or `REDPANDA_BOOTSTRAP_SERVERS` is unset. Also:
- Add `"pipeline.smart_home.alert"` to `PIPELINE_RESPONSE_TOPICS` in `bot/bot.py` (`bot/bot.py:72-79`). Nothing else
  changes in the bot. Its consumer already delivers any `{chat_id, message}` record (`bot/bot.py:155-159`).
- Document the A11 offset limit in `services/plug-watch/README.md`.

**Acceptance**
- With a fake producer, one due alert gives exactly one record on `pipeline.smart_home.alert`. Its JSON has exactly
  the keys `chat_id` and `message`, with `chat_id` from config and `message` the C4 text.
- It refuses to start with `kafka` and no chat ID, or no broker.
- No test opens a socket.
- The bot line is verified by review only, because `bot/bot.py` cannot be imported here (no Telegram stack). The live
  proof is release gate G2.

**Context:** spec D4; `bot/bot.py` `consume_pipeline_responses`; decisions A10, A11, A21, A24, A25; ruling R2.
**Files:** `plug_watch/sinks.py`, `plug_watch/config.py`, `main.py`, `services/plug-watch/requirements.txt`,
`services/plug-watch/README.md`, `bot/bot.py`, tests.
**Depends on:** item 2 implemented (the `AlertSink` seam) and R2 ruled. It is the last wave, so waiting costs nothing.

### 4. Today's energy and cost on the plug tile
**Branch:** `plug-watch/4-today-energy-cost` · **Covers:** FR-1, FR-2, FR-7 · **Size:** ~500-700 lines, about half tests

**Brief.** A small read-only `PlugWatchStatusClient` in `smart_home_center/plug_watch_status.py` does
`GET ${PLUG_WATCH_URL}/status` with httpx, a 1 s timeout and an injectable transport. It never raises. It returns a
validated status or "unavailable" (A17). `ShellyPlugApp` takes it, plus the price (A12), as optional constructor
arguments, read from env when not given. The constructor still does no network I/O. The tile adds the fourth
segment exactly per the A15 table: today = (latest energy Wh minus `baseline_wh`) / 1000. kWh and cost are rounded
per A13. In every string below, `U+2014` is the single placeholder character. The status call happens after the CSE reads and only when they succeeded. A CSE failure still short-circuits
as today, with no Today segment.

**Acceptance**
- Baseline `89329.211`, latest `90169.211`, price 0.30: value `12.3W | 90.169kWh | ON | Today: 0.84 kWh, 0.25 EUR` (C1, C2).
- Baseline `89329.211`, latest `89374.211` (45 Wh), price 0.30: `Today: 0.05 kWh, 0.01 EUR`. Half-up, where
  banker's rounding would give `0.04`.
- Same reading as the baseline: `Today: 0.00 kWh, 0.00 EUR`.
- Energy 404: `12.3W | U+2014 | ON | Today: U+2014`, and power and state still show (FR-7).
- Each other A15 row, including price unset, plug-watch unreachable or timing out, `baseline_wh` null, a body with
  `since: "<b>"` or `baseline_wh: "NaN"` (rejected as unavailable), latest below baseline, AE not registered, and a
  tile error.
- `PLUG_WATCH_URL` unset: no request is made, `Today: U+2014`.
- The tile still never raises (`test_never_raises_on_non_httpx_exception` covers the status client too).
- The existing whole-value tests in `tests/test_shelly_plug.py` are updated to the four-segment format.
- `apps/README.md`: the value format, the outcome table (A15) and the new env vars are updated. Its stale
  `smart_home_center_baseline/` and `demo/` paths are fixed in the lines you touch.

**Context:** `apps/base.py` contract (never raise, no I/O in constructors); `apps/README.md` innerHTML rule (only
formatted numbers and fixed strings reach `TileData`); `tests/test_shelly_plug.py` `FakeCse`; decisions C1, C2,
A2, A12, A13, A15, A17, A22.
**Files:** `smart_home_center/plug_watch_status.py` (new), `apps/shelly_plug.py`, `tests/test_shelly_plug.py`,
`tests/test_plug_watch_status.py` (new), `apps/README.md`.
**Depends on:** none to build. It builds against the A2 contract with a `MockTransport` fake. Before merging, run it
once against the item 2 service if item 2 has landed; if not, that check moves to gate G3.

### 5. "Left on since" line on the plug tile
**Branch:** `plug-watch/5-tile-left-on` · **Covers:** FR-4, FR-5 (tile side) · **Size:** ~250-400 lines, about half tests

**Brief.**
- Add `detail: str | None = None` to `TileData` (`apps/base.py`), per A16.
- `ShellyPlugApp` sets `detail = f"Left on since {since}"` when the item 4 status client returns `left_on: true`.
  Otherwise `detail` is `None`, including on any tile error and when plug-watch is unavailable.
- `web/app.js` renders `detail` as a second line under the value only when it is non-null (`<div class="tile-detail">`),
  with a style in `web/style.css`.
- `server.py` serialises tiles with `dataclasses.asdict`, so `detail` reaches `/api/tiles` with no server change.
  `cse_clock.py` is unaffected.

**Acceptance**
- Status `{"left_on": true, "since": "14:05", ...}`: `detail == "Left on since 14:05"` (FR-4).
- The next fetch with `left_on: false`: `detail is None` (FR-5).
- Plug-watch unavailable, or a tile error: `detail is None`.
- `since` failing `^\d{2}:\d{2}$`: `detail is None`, and nothing from the body reaches the tile.
- `GET /api/tiles` (FastAPI `TestClient`) returns `detail` for every tile, `None` for the clock.
- All existing tile tests still pass with `detail` defaulting to `None`.
- `apps/README.md` documents the second line.

**Context:** decisions C5, A1, A8, A16, A17; `web/app.js` (innerHTML render); `apps/README.md`.
**Files:** `apps/base.py`, `apps/shelly_plug.py`, `tests/test_shelly_plug.py`, `web/app.js`, `web/style.css`,
`apps/README.md`.
**Depends on:** item 4 merged (same status client, same `_fetch`, same tests). It is not logically blocked on item 2,
because the contract is A2.

---

## Why each split

| Cut | Reason |
|---|---|
| 1 / 2 | The rule is the riskiest logic (2 h boundary, strict `>`, one dip ends it, failed reads, DST). Proving it pure, with no clock or I/O, makes item 2 a thin wiring job. |
| 2 / 3 | Kafka and the bot line are the only part this repo cannot run or import. They get their own review, and R2 can change their shape. |
| Service (1-3) / tile (4-5) | Separate components with separate outcomes, joined only by the A2 contract. Fixing the contract here lets them run in parallel. |
| 4 / 5 | Separate outcomes: today's numbers ship without any left-on work. Both edit `shelly_plug.py`, so they are sequenced, not merged. |

**Not split, on purpose**
- **Cost from energy.** The price is a value (R1), not code. Cost ships in item 4 with no baked-in price and a
  defined unset behaviour. R1 gates the release instead.
- **Baseline from the service.** It is a ~60-line pure class whose only reason to exist is `/status`. It lives in item 2.

## Waits on

| Item | Blocking (cannot start or merge without it) | Only nicer after |
|---|---|---|
| 1 | none | none |
| 2 | 1 implemented | none |
| 3 | 2 implemented; R2 ruled | none |
| 4 | none (builds against A2) | 2 merged, for one real end-to-end check |
| 5 | 4 merged (same file and tests) | 2 merged |
| Release | all items merged; gates G1-G4 | none |

"Implemented" means merged into `release/plug-watch`, not only sliced. Plan a dependent item after that, not before.

## Suggested execution order

- **Wave 1, in parallel:** item 1, item 4.
- **Wave 2, in parallel:** item 2 (after 1), item 5 (after 4).
- **Wave 3:** item 3 (after 2 and R2).

```
service:  1 -> 2 -> 3      (3 also waits on R2)
tile:     4 -> 5
contract: A2 joins 2 and 4/5; checked end to end once 2 and 4 have merged
release:  all items + G1 (R1) + G2 (R2, alert capture) + G3 (F1 live) + G4 (F2)
```

## Release gates (before `release/plug-watch` merges to `main`)

- **G1 (R1):** the household's price is set as `ELECTRICITY_PRICE_EUR_PER_KWH` in the deployed dashboard env.
- **G2 (R2, lint `missing_capture`):** `PLUG_ALERT_CHAT_ID` is set to the owner's chat. One real record on
  `pipeline.smart_home.alert` is captured verbatim, and the matching Telegram message arrives in that chat. This is
  also the only proof of the `bot/bot.py` change.
- **G3 (F1, lint `missing_capture`):** verbatim `GET /cse-in/CShelly/power/la` and `energy/la` from the live CSE with
  `PLUG_WATCH_ORIGINATOR`, plus the live IPE's write cadence for `power`, pasted into the release PR. This needs the
  home network, so a person runs it or approves it. If the cadence shows a gap that should end a period, A7 is
  revised in a follow-up item before release. Also one end-to-end check that the tile reads the running service's
  `/status`.
- **G4 (F2):** the live `ct` zone is noted, and `PLUG_TZ` is set to the household's zone.
