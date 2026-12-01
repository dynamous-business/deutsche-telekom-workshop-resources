# The smart home system: the running example

Every exercise in the workshop works on this folder. It's a copy of part of a real smart home system built at
T-Labs, shared for the workshop:

| Folder | What it is |
|---|---|
| `smart_home_center/` | A FastAPI dashboard of tiles. Each tile reads a device through a oneM2M hub (an ACME CSE). There are two tiles: the hub's clock, and a smart plug (power, lifetime energy, on/off). An agent built the plug tile from a spec, with the R-PIV loop. |
| `bot/bot.py` | The Telegram bot's message loop. It sends a message to the chat named inside each pipeline message. |
| `tools/seed_shelly.sh` | Writes plug readings into a local hub, as if the plug had reported them. |
| `release/` | The next release, **Plug watch**: the brief and the spec the exercises use. |

## The exercises, all on this folder

1. **The foundation:** open your agent here, run `/rules-create-global` for a rules file, then `/hooks-create` to turn
   one rule into a hook the agent can't skip.
2. **The spec:** run `/spec-stress-test release/plug-watch-spec.md .` here, and sort the blocking findings.
3. **Factory design:** run `/piv-slice-epic` to slice the release into a work order, and check its cut.
4. **Confidence:** a group discussion: does each finding go back to the builder, or back to the plan?
5. **Human on the loop:** run `/settle-or-ask release/SPEC_CHECK.md`, answer only the big calls, and find every decision
   in the spec's Decisions section.

None of them needs anything running. If you want to see the dashboard with numbers in it, run a local hub:

```bash
docker run --rm -d --name acme-local -p 127.0.0.1:8080:8080 ankraft/acme-onem2m-cse
CSE=http://127.0.0.1:8080/cse-in ./tools/seed_shelly.sh            # one reading per container
export CSE_URL=http://127.0.0.1:8080/cse-in
pip install -r smart_home_center/requirements.txt
python -m smart_home_center.server                                  # then open http://127.0.0.1:8092
docker rm -f acme-local                                             # when you're done
```

The local hub's default settings check access: read as `CAdmin` (the dashboard does).
