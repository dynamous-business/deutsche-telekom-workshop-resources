# CLAUDE.md - Smart Home Center

## What this is
A slice of the T-Labs smart home system: a FastAPI dashboard of tiles, each reading one device through a
oneM2M hub (an ACME CSE), plus an excerpt of the Telegram bot that delivers pipeline messages. The next
release (Plug watch) is specified in `release/`. Stack: Python 3.12, FastAPI + uvicorn, httpx, python-dotenv,
vanilla JS front end; the bot uses python-telegram-bot and aiokafka (Redpanda).

## Architecture map
```
smart_home_center/
  server.py          # FastAPI: GET /api/tiles calls every tile's fetch(); serves web/. Loads ../.env BEFORE importing apps
  cse_client.py      # the only door to the CSE. Read-only GETs; never raises, returns result dicts
  apps/base.py       # TileApp protocol + TileData(title, value, error)
  apps/__init__.py   # APPS: plain list of tile instances in display order, built at import time
  apps/shelly_plug.py# plug tile (power | energy | state); the reference implementation for new tiles
  apps/cse_clock.py  # placeholder tile, older style (see ground rules)
  apps/README.md     # tile contract, plug data flow, outcome table. Read before touching a tile
  web/app.js         # 5 s global poll; renders tiles with innerHTML
  tests/             # pytest, fake transport only
bot/bot.py           # EXCERPT: imports agent.py and dialogs.py, which are not in this folder. Cannot run or import here
tools/seed_shelly.sh # writes CShelly AE, containers and one reading each into a LOCAL ACME CSE
release/             # Plug watch brief + spec. Plan content, not rules. The spec is deliberately imperfect
```

## Ground rules (conventions)
- **CSE access:** every CSE read goes through `CseClient.retrieve(path, originator)` and branches on its `kind`
  (`not_found` / `unreachable` / `http_error` / `parse_error`). Do not add a second HTTP client. `get_date_time()`
  is older and returns `{success, error}` with no `kind`; don't copy its shape.
- **Read-only toward devices:** the dashboard and its tiles only GET. Writing to a CSE happens only through
  `tools/seed_shelly.sh` against a local hub.
- **`CSE_URL` always set:** `DEFAULT_CSE_URL` in `cse_client.py` is the production hub (`192.168.2.230`). Any
  local run or ad-hoc script sets `CSE_URL` explicitly, e.g. `http://127.0.0.1:8080/cse-in`.
- **Tiles never raise:** `fetch()` returns `TileData` with failures in `error`, wrapped in a last-resort
  `except Exception` (`shelly_plug.py` `fetch()`). Constructors do no network I/O (APPS is built at import).
- **No raw CSE text in a tile:** `web/app.js` renders `value` and `error` through `innerHTML`, so they hold only
  formatted numbers, fixed strings and the placeholder U+2014. Numbers must parse finite. `cse_clock.py` breaks
  this today (passes `str(exc)` and the raw Date header through `error`); don't extend that pattern.
- **Tests:** unit tests use `httpx.MockTransport` (`CseClient(transport=...)`), never a socket or a real CSE.
  Tile tests follow the `FakeCse` route-table pattern in `tests/test_shelly_plug.py`.
- **Bot messages:** pipeline payloads are JSON `{chat_id, message}`; the bot consumes only topics listed in
  `PIPELINE_RESPONSE_TOPICS` (`bot/bot.py`).
- **Docs drift here:** `apps/README.md` cites `smart_home_center_baseline/.venv` and `demo/seed_shelly.sh`,
  `cse_client.py` cites `.env.example`; none exist in this folder. Trust the code, and fix a stale doc line
  when you touch that area.

## Working principles (agent steering)
<!-- PROPOSED - pending confirmation from the project owner. -->
- **Specs are hypotheses about the CSE:** when a spec claim about CSE behaviour has no capture behind it, find
  out with a local ACME CSE (`docker run ... ankraft/acme-onem2m-cse` + `seed_shelly.sh`) before building on
  it. Precedent: the spec's `mia: 0` and origin `C` were both wrong (comments in `seed_shelly.sh`).
- **Ask, don't decide, owner questions:** anything only the household can answer (price per kWh, standby
  threshold, who gets alerts) is asked, not guessed. Small technical calls: make them and write them down.
- **Scope:** do the ticket. Adjacent problems (the clock tile's raw error text, stale READMEs) get flagged,
  not fixed inline, unless they are in the lines you are changing.
- **Verify:** done means the pytest suite passes and new behaviour has a test that pins it.

## Commands
Run from this folder (`smart-home/`).
- install: `pip install -r smart_home_center/requirements.txt pytest` (pytest is not in requirements.txt)
- test: `python -m pytest smart_home_center/tests -q -p no:cacheprovider`
- run: `CSE_URL=http://127.0.0.1:8080/cse-in python -m smart_home_center.server` then open http://127.0.0.1:8092
- seed a local hub: `CSE=http://127.0.0.1:8080/cse-in ./tools/seed_shelly.sh [power] [energy] [state]`
- lint / type-check: none configured.

## Where new code goes
- **New tile:** a module in `smart_home_center/apps/` with `slug`, `title`, `fetch()`; append an instance to
  `APPS`; add a row to the table in `apps/README.md`; tests with `FakeCse`.
- **New CSE read:** call `CseClient.retrieve()`; extend `CseClient` only for a new read shape.
- **New bot message:** publish `{chat_id, message}` on a `pipeline.smart_home.*` topic and add the topic to
  `PIPELINE_RESPONSE_TOPICS`.

## On-demand context
- Tile contract, plug data flow, outcome table: `smart_home_center/apps/README.md`
- Writing tile tests: `.claude/references/tile-testing.md`
- Bot / Kafka pipeline: `.claude/references/bot-pipeline.md`
