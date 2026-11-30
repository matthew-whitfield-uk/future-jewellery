---
id: B7
title: Making checks
workstream: B
status: proposed
owner: agent
wave: 3
depends_on: B5a
output: tools/check.py, docs/making-checklist.md
---

# B7: Making checks

## Goal

An automatic check that a model can be made and sold.

## Inputs

- `CLAUDE.md`, `docs/plan.md` (Model rules)
- `spec/params.yaml`
- `research/A1-hallmarking.md` and `makers/makers.md` if they exist

## Output

- `tools/check.py`
- `docs/making-checklist.md`

## Done when

- [ ] Runs on any STEP file, whether generated or exported from Plasticity.
- [ ] Checks minimum section thickness, weight against the cap, ring inner diameter against size, bar depth against body thickness, and a flat hidden zone big enough for the hallmark.
- [ ] Fixed constraints fail the check. Style guidelines only warn, and a warning never blocks Matt's own file.
- [ ] Writes the report in markdown.
- [ ] Thresholds live in `params.yaml` and are marked assumed until a maker (C2) and the assay research (A1) confirm them.
- [ ] A manual checklist covers what code cannot check, such as sprue position and shrinkage, for the maker to confirm.

## Matt decides

Nothing. This is tooling.

## Matt's part

None until it flags something on one of your files.
