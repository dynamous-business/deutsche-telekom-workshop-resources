<!--
  MISSION.md: the limits a person owns and every agent reads.
  No agent may edit this file. A change to it is a human commit.
  When a system starts deciding what to build, this is the only place your intent enters, so write it down.
  Lines marked EXAMPLE are placeholders: replace them with your own.
-->

# Mission

**Owner:** <name> · **Last reviewed:** <YYYY-MM-DD>

## What this system is
<One paragraph: what it does, for whom, and why it exists.>
EXAMPLE: An internal dashboard that shows each team its usage, costs and alerts, so nobody is surprised by an invoice.

## What it may extend itself to do
Work an agent may propose, specify and build without asking first:
- EXAMPLE: A new read-only view of data we already collect.
- EXAMPLE: A new alert type that only notifies people and never changes anything.

## What it never becomes
Stop and ask a person before going anywhere near these:
- EXAMPLE: Anything that charges money or changes a bill.
- EXAMPLE: A new external service, database or cloud dependency.
- EXAMPLE: Anything that writes to a system outside this repo.

## Rules that are never broken
These belong in code (tests, hooks, CI) as well as here:
1. EXAMPLE: Production data never reaches a test or a sandbox.
2. EXAMPLE: Nothing merges without the full test suite passing.

## Autonomy per lane
| Lane | Rung today | What would move it up |
|---|---|---|
| EXAMPLE: read-only views | 2 · builds what we pick, a person merges | its last several changes merged unchanged |
| EXAMPLE: alerts | 1 · suggests only, in shadow | its picks matching ours for a few weeks |

## Questions that always come to a person
- EXAMPLE: Anything about pricing, privacy or permissions.
- EXAMPLE: Removing a feature someone uses.
