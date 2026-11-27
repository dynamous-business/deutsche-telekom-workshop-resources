# smart_home_center/apps

Every tile on the Smart Home Center dashboard is a tile app in this package.

- `base.py` defines the contract: a `TileApp` has a stable `slug`, a display `title` and a `fetch()` that returns
  `TileData(title, value, error=None)`. `fetch()` never raises; failures go in `TileData.error`, and the dashboard
  shows the tile in its error style.
- `__init__.py` holds the registry `APPS`, a plain list of instances in display order. `APPS` is built at import
  time, so constructors do no network I/O.
- Tiles only read. Refresh is driven by the dashboard's global 5 s poll (`web/app.js`), which calls every tile's
  `fetch()` through `/api/tiles`; a tile has no timer of its own.

| Tile | Module | Slug |
|---|---|---|
| CSE Date & Time | `cse_clock.py` | `cse-clock` |
| Shelly Plug S | `shelly_plug.py` | `shelly-plug-s` |

## Shelly Plug S tile

End-to-end data flow:

Shelly Plug (MQTT) → IPE proxy → ACME CSE → ShellyPlugApp → Dashboard Tile

The IPE (separate ticket) writes each reading as a content instance into the `CShelly` AE. The tile reads the
latest instance of each container through `CseClient.retrieve()`:

- `/cse-in/CShelly/power/la` - active power in W
- `/cse-in/CShelly/energy/la` - accumulated energy, stored by the IPE in Wh (the plug's raw `aenergy.total`)
- `/cse-in/CShelly/state/la` - relay state, `true` or `false`

**Origin.** On the first `fetch()` the tile looks up the AE with `GET /cse-in/CShelly` and originator `C`
(spec 2.1) and caches its `aei`. The three `/la` reads use that `aei` as `X-M2M-Origin`. A 403 on a read clears
the cached `aei`, so the next poll looks it up again. Reads are sequential (lookup, power, energy, state) and
stop at the first tile-level failure, so a dead CSE costs one 5 s timeout per poll, not four.

**Value format.** `{power}W | {energy}kWh | {state}`, for example `12.3W | 89.329kWh | ON`.

- Power: `float(con)` shown with one decimal.
- Energy: the stored Wh divided by 1000, shown in kWh with three decimals (`89329.211` -> `89.329kWh`).
- State: `true` -> `ON`, `false` -> `OFF` (case and surrounding whitespace ignored).
- A metric with no content instance yet shows `\u2014` with no unit, e.g. `\u2014 | 89.329kWh | ON`.

**Outcomes.**

| Situation | `value` | `error` |
|---|---|---|
| All three readings present | `12.3W \| 89.329kWh \| ON` | none |
| A container has no instance yet (404) | that metric `\u2014` | none |
| AE `CShelly` not registered yet (404) | `\u2014 \| \u2014 \| \u2014` | none |
| CSE unreachable (transport error) or HTTP 5xx | `\u2014` | `CSE Unreachable` |
| Body not JSON, no `m2m:cin`/`con`/`aei`, or a value that fails validation | `\u2014` | `Parse Error` |
| Any other non-2xx (400, 403, ...) | `\u2014` | `CSE Error (HTTP <code>)` |

The placeholder `\u2014` is the character U+2014.

Power and energy must parse as finite numbers, and state must be exactly `true`/`false`. The dashboard renders
tiles through `innerHTML`, so raw CSE text never reaches `value` or `error`: only formatted numbers, `ON`/`OFF`,
the placeholder and the fixed error strings above.

## Check locally

With a local ACME CSE at `http://127.0.0.1:8080/cse-in`, seed the `CShelly` tree and one reading per container
(the seed script lives in the workshop resources, `demo/seed_shelly.sh`):

```bash
CSE=http://127.0.0.1:8080/cse-in bash seed_shelly.sh 12.34 89329.211 true
CSE_URL=http://127.0.0.1:8080/cse-in smart_home_center_baseline/.venv/Scripts/python -c \
  "from smart_home_center.apps.shelly_plug import ShellyPlugApp as A; print(A().fetch())"
# TileData(title='Shelly Plug S', value='12.3W | 89.329kWh | ON', error=None)
```

Always pass `CSE_URL` explicitly; without it `CseClient` falls back to the production CSE. Unit tests live in
`smart_home_center/tests/` and use a fake transport, never a real CSE:

```bash
smart_home_center_baseline/.venv/Scripts/python -m pytest smart_home_center/tests -q -p no:cacheprovider
```
