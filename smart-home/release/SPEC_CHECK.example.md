# Spec check: Plug watch

**NOT READY** · 13 blocking · 12 defaults recorded
Spec: `release/plug-watch-spec.md` · Code: `smart-home/` (`smart_home_center/`, `bot/`, `tools/`) · 2026-11-29

## Blocking: settle these before anyone builds

1. **The "Done when" energy and cost numbers treat the Wh counter as kWh.**
   One build divides by 1000 like the existing tile and shows `0.08 kWh`, the other matches the test and shows `83.54 kWh`.
   Recommend: keep Wh (the code and the spec's own tile example use it) and rewrite the FR-1/FR-2 examples, e.g. `89329.211` to `90169.211` gives `0.84 kWh`. *Fix the spec*

2. **The electricity price is never given.**
   One build hardcodes the 0.30 EUR/kWh implied by `€25.06 / 83.54`, the other reads a setting with some other default.
   Recommend: the household states the price; the spec names it as an env var (`ELECTRICITY_PRICE_EUR_PER_KWH`) with that value. *Ask*

3. **Nothing says how the tile learns that plug-watch has flagged the plug as left on.**
   One build adds an HTTP status endpoint on plug-watch, another re-runs the detection in the tile, so FR-4/FR-5 tests need different setups.
   Recommend: plug-watch serves `GET /status` (`{"left_on": bool, "since": "HH:MM"}`), the tile reads it; add a Done-when line for FR-5. *Decide*

4. **The bot will not deliver the alert as the spec claims, and no chat is named.**
   One build changes `bot.py` and sends `{"chat_id", "message"}`, the other publishes plain text the bot drops as malformed.
   Recommend: the spec lists the `bot.py` topic change and that payload; the owner supplies the chat ID as config. *Ask*

5. **"Since midnight" (D1) and "first reading the dashboard sees" (D2) disagree.**
   The tile only reads while a browser is open, so one build counts from the first page view and the other from midnight.
   Recommend: plug-watch, which always runs, records the first energy reading after local midnight and serves it with `/status`. *Fix the spec*

6. **The standby threshold is never defined.**
   The spec only says 1.4 W never alerts and 60 W does, so one build uses 2 W and another 10 W, and a 5 W load alerts in only one.
   Recommend: 5 W, strictly above counts as on, as a named setting. *Decide*

7. **Nothing was captured from the live plug, live CSE or Kafka.**
   Builders guess the power `con` format, the alert payload, and the originator to use against the live CSE (the seed script found `C` gets 403).
   Recommend: capture `GET /cse-in/CShelly/power/la` and the energy reading on the live CSE, plus one published alert, verbatim in the spec. *Find out*

8. **The time zone for midnight, "14:05" and `ct` is never fixed.**
   ACME `ct` looks like UTC, so one build shows "Left on since 14:05" and the other shows UTC 13:05, and the day rolls over at different times.
   Recommend: check whether the live `ct` is UTC, then convert everything to the household's local zone, set as config. *Find out*

9. **Cost has two formats: `€25.06` in Done-when and `0.25 EUR` in the tile example.**
   Two builds render different strings, and an exact-match test fails one of them.
   Recommend: `0.25 EUR`, matching the tile line style, and fix the Done-when line. *Fix the spec*

10. **What starts and ends a left-on period is unstated.**
   One build lets a single low reading or a failed read (404) reset the period, the other ignores it, so the number of messages differs.
   Recommend: alert when power has been strictly above standby for more than 120 min of polls; one standby reading ends the period; failed reads change nothing. *Decide*

11. **The alert text "(2 h 10 min)" does not match an alert sent right after 2 hours.**
   One build writes the elapsed time when it sends ("2 h 1 min"), the other always writes the threshold.
   Recommend: elapsed time at send, format `H h M min`, start as 24-hour `HH:MM` local. *Decide*

12. **Whether plug-watch alerts again after a restart is unstated.**
   An in-memory build sends a second message for the same period after a restart, which breaks FR-6 in a restart test.
   Recommend: accept a repeat after restart, and say so in the spec (nothing may be written to the CSE). *Decide*

13. **The FR-7 placeholder layout for the Today segment is unstated.**
   One build shows `Today: —`, the other `Today: — kWh, — EUR`.
   Recommend: `Today: —`, using the tile's existing placeholder. *Decide*

## Defaults a builder would pick

Each is a choice made for you. Keep it or change it, but write it down. One line each.

- Rounding: half-up to 2 decimals, not Python's banker's rounding (a test can tell: yes)
- Cost computed from unrounded energy, then rounded (a test can tell: yes, on edge values)
- Counter going down (plug reset): take the new reading as the baseline (a test can tell: yes)
- A pre-midnight reading as the first one seen today: accept it as the baseline or wait for a fresh one (a test can tell: yes)
- Second tile line as a new optional `TileData.detail` field, not a newline in `value` (a test can tell: yes)
- Tile in an error state: omit the Today segment (a test can tell: yes)
- Stale power readings (old `ct`): used as current (a test can tell: yes)
- `Left on since HH:MM` with no date, even across midnight (a test can tell: yes)
- `services/plug-watch/` holds a `plug_watch` module started as `python main.py`, since a hyphenated path can't be imported (a test can tell: yes)
- Poll every 60 s with a drifting sleep (a test can tell: no)
- Kafka producer copies the bot's setup (aiokafka, `REDPANDA_BOOTSTRAP_SERVERS`, JSON), new requirements file for plug-watch (a test can tell: no)
- plug-watch uses its own `CseClient` and plug ID lookup (a test can tell: no)

## Details

### Evidence for each blocking finding

1. Done when FR-1/FR-2 vs `smart_home_center/apps/shelly_plug.py:37-39` and `apps/README.md:28,39` (energy stored in Wh, shown /1000). 89412.75 - 89329.211 = 83.539 Wh = 0.08 kWh. The spec's tile example `89.329kWh | ... Today: 0.84 kWh` uses Wh. Found by: both.
2. D5 names no value. Probe A had to back-calculate 0.30. Probe B: question 2. Found by: both.
3. FR-4/FR-5 with D3. `TileData` has only title, value, error (`apps/base.py:15-19`); the page renders one value line (`web/app.js:13-16`); "Nothing new is written to the CSE" rules out the CSE as the channel. The local power container keeps 10 readings for 1 h (`tools/seed_shelly.sh:27`), so the tile can't rebuild a 2 h history. Lint: FR-5 is in no Done-when line. Found by: both.
4. D4 vs `bot/bot.py:72-79` (fixed topic list, `pipeline.smart_home.alert` missing) and `bot/bot.py:155-159` (drops messages without `chat_id` and `message`). `auto_offset_reset="latest"` (`bot.py:145`) loses alerts sent while the bot is down. Found by: both (A guessed the subscription and payload schema).
5. D1 vs D2. The tile fetches only while a browser polls (`web/app.js:21-22`). The in-memory baseline is also lost on restart. Found by: both.
6. §Left on "above standby", Done when "1.4 W never alerts". Found by: both.
7. Lint: `GET /cse-in/CShelly/power/la` and `pipeline.smart_home.alert` have no capture. The spec says both captures come from a stand-in CSE. Originator: `shelly_plug.py:17,76,90`, `cse_client.py:27`, `seed_shelly.sh:17-18`. Probe B: questions 6-9. Found by: both (A guessed the power format and payload).
8. D1, the "14:05" text, and `ct` `20261127T194133`. Nothing in the code sets a time zone. Found by: both.
9. Done when FR-2 vs §Behaviour tile example. Found by: both.
10. §Left on "stays above standby for more than 2 hours". Probe A T3.2, T3.5, T3.9; probe B defaults 11-14. Found by: both.
11. §Left on message example. Probe A T3.1; probe B conflict 9. Found by: both.
12. FR-6. Probe A T3.8; probe B default 18. Found by: both.
13. FR-7 "the placeholder". The code's placeholder is `—` (`shelly_plug.py:18`). Found by: both.

### Other findings (not blocking)

- **Out of scope:** the PRD's "How we'd know we were wrong" counts hours above standby per day from CSE power readings. The local power container keeps 10 readings for 1 h, and nothing new may be written to the CSE, so nothing can measure it. Decide where that count comes from (plug-watch could log it locally) or cut the measure. Found by: probe B (A marked the hypothesis untestable).
- Power and energy have different expiry in the seed (3600 s vs 86400 s, `seed_shelly.sh:27`), so a 404 is more likely for power than "same shape as energy" suggests. Covered by findings 7 and 10.

### Lint

```
uncovered_fr     spec            FR-5 is not named in any definition-of-done or acceptance section
missing_capture  spec § Left on  2 external call(s) with no verbatim response or payload capture in this section:
                                 GET /cse-in/CShelly/power/la, pipeline.smart_home.alert
```

The project has no spec validator of its own.

### Probes

- Probe A (test writer, spec only): 37 open values, 2 untestable (the hypothesis; the 2 h 1 min case with no injectable clock), 3 contradictions (energy unit, cost format, D1 vs D2)
- Probe B (builder, spec + code): 12 questions, 23 defaults (20 a test can tell apart), 11 conflicts, 3 out of scope
