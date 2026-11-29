# Decisions: Plug watch

Settled 2026-11-29 from `release/SPEC_CHECK.md`. Every agent that builds from the spec reads this first.

## Asked you
- **Electricity price (finding 2)**: 0.30 EUR/kWh, read from env var `ELECTRICITY_PRICE_EUR_PER_KWH` with default `0.30`. (A: recommended)
- **Who receives the left-on alert (finding 4, recipient)**: the household group chat. Its ID is read from env var `PLUG_WATCH_CHAT_ID`, which has no default; the owner fills it in. One message per left-on period goes to that one chat. (A: recommended)

## Decided by the agent
- **How the tile learns plug-watch's left-on state (3)**: plug-watch serves `GET /status` returning `{"left_on": bool, "since": "HH:MM" | null, "today_baseline_wh": float | null}`; the tile reads it. FR-5 is covered by: after the plug drops to standby, `/status` returns `left_on: false` and the tile shows no second line. Why: nothing may be written to the CSE, and the tile cannot rebuild 2 h of history from a 10-reading container.
- **Today's baseline, "since midnight" vs "first reading seen" (5)**: plug-watch, which always runs, records the first energy reading whose `ct` falls after local midnight and serves it via `/status`; the tile computes latest minus that baseline. D1 (since midnight) wins over D2. Why: the tile only fetches while a browser is open, so D2 would count from the first page view.
- **Standby threshold (6)**: 5 W, setting `PLUG_WATCH_STANDBY_W`; power strictly above it counts as on. Why: it puts the spec's 1.4 W case clearly below and the 60 W case clearly above, and it is one env var to change.
- **Cost format (9)**: `0.25 EUR`, two decimals, matching the tile example; the FR-2 Done-when line should read `0.03 EUR` for the corrected readings (0.083539 kWh x 0.30 = 0.0251). Why: it matches the existing `value | unit` tile style.
- **Start and end of a left-on period (10)**: the period starts at the first poll strictly above standby. It alerts once the power has stayed above standby for more than 120 min. One reading at or below standby ends the period and clears the warning. A failed read (404, unreachable, parse error) changes nothing. Why: this is the simplest rule that keeps FR-5 and FR-6 deterministic.
- **Alert text (11)**: `The plug has been on since HH:MM (H h M min).`, where the elapsed time is measured when the message is sent and the start is 24-hour local time (for example `since 14:05 (2 h 1 min)`). Why: the elapsed time is true when it is sent, and a test can check it with an injected clock.
- **Repeat after restart (12)**: plug-watch keeps its state in memory, so after a restart it may alert once more for a period that is still running. The spec should say so. Why: no CSE writes are allowed, and a duplicate message after a rare restart costs little.
- **FR-7 placeholder (13)**: `Today: —`, using the tile's existing `PLACEHOLDER` (`shelly_plug.py:18`). Why: it reuses the existing convention.
- **Builder defaults from the spec check**: keep all 12 as listed in `SPEC_CHECK.md` under "Defaults a builder would pick", with these choices where the list left an option open:
  - Rounding is half-up (`decimal`), and cost is computed from the unrounded energy.
  - If the counter goes down, the new reading becomes the baseline.
  - A reading from before midnight is not accepted as today's baseline. Wait for one created after midnight.
  - The second line is a new optional `TileData.detail` field.
  - The tile shows the start time only, with no date.
  - Polling is every 60 s.
  - plug-watch has its own `CseClient` and its own aiokafka producer, copied from the bot's setup.
  - The code lives in an importable `plug_watch` module under `services/plug-watch/`.
- **Out-of-scope hypothesis measure (non-blocking)**: plug-watch logs each left-on period (start, end, duration) to a local log file. That log is the source for the "hours above standby per day" measure. Why: the CSE only keeps 1 h of power readings, and nothing new may be written to it.

## Already answered
- **Energy unit (1)**: the energy counter is in Wh; the tile divides by 1000. The Done-when examples are wrong: `89329.211` to `89412.75` is 83.539 Wh = `0.08 kWh`. The spec's own tile example (`89.329kWh ... Today: 0.84 kWh`) uses Wh. Source: `smart_home_center/apps/shelly_plug.py:36-39`, `smart_home_center/apps/README.md:28,39`.
- **Alert payload and bot subscription (4, delivery)**: the bot only consumes the topics in `PIPELINE_RESPONSE_TOPICS` and drops anything without `chat_id` and `message`. The build must add `pipeline.smart_home.alert` to that tuple and publish JSON `{"chat_id": "<id>", "message": "<text>"}`. Because of `auto_offset_reset="latest"`, alerts sent while the bot is down are lost, and the spec should say this is accepted. Source: `bot/bot.py:72-79`, `bot/bot.py:142-159`.

## To find out
- **Live CSE, plug and Kafka formats (7)**: on the live CSE, capture `GET /cse-in/CShelly/power/la` and `/energy/la` verbatim with the dashboard's originator, plus one message published on `pipeline.smart_home.alert`. Paste them into the spec. Until then: assume power `con` is a decimal string in watts, the same shape as energy; use the AE's `aei` as the originator, as the tile does; and use the payload above.
- **Time zone of `ct` (8)**: compare a live reading's `ct` with the wall clock at write time to see whether it is UTC. Until then: treat `ct` as UTC and convert everything (midnight, `HH:MM`) to the zone in setting `HOUSEHOLD_TZ`, default `Europe/Berlin`.
