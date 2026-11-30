---
id: B11
title: Plasticity round trip
workstream: B
status: proposed
owner: agent + Matt
wave: 3
depends_on: B5a, B7
output: tools/ingest.py, docs/plasticity-round-trip.md
---

# B11: Plasticity round trip

## Goal

Matt's Plasticity tweaks flow back into the repo without any agent overwriting them.

## Inputs

- `CLAUDE.md`, `docs/plan.md` (Master file rule)
- the sample file Matt exported in B5a

## Output

- `tools/ingest.py`
- `docs/plasticity-round-trip.md`

## Done when

- [ ] One command takes a file from `plasticity/<piece>/` and regenerates STL, GLB, weight, renders and the check report.
- [ ] It prints what changed against the previous version: volume, weight and bounding box.
- [ ] It never writes into `plasticity/`.
- [ ] The naming convention and the master file rule are written down in one page.
- [ ] Tested on the sample file from B5a.

## Matt decides

The file naming convention for your exports.

## Matt's part

Export one tweak and run it through.
