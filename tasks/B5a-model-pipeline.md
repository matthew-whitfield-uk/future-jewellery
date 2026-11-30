---
id: B5a
title: Model pipeline
workstream: B
status: proposed
owner: agent + Matt
wave: 1
depends_on: none
output: tools/, models/_sample/
---

# B5a: Model pipeline

## Goal

One command turns a parametric script into every file a review needs.

## Inputs

- `CLAUDE.md`, `docs/plan.md` (Model rules)

## Output

- `tools/`
- `models/_sample/`

## Done when

- [ ] A single documented command builds a piece from a clean checkout.
- [ ] It writes STEP, STL, GLB, `weight.json` (volume in mm3, grams at 925) and four render views (front, side, top, three-quarter) as PNG.
- [ ] A 10 x 10 x 10 mm test cube reports 10.36 g.
- [ ] Renders are legible on a phone screen.
- [ ] Git LFS is set up for binary model files, with the steps written down.
- [ ] The sample outputs are committed in `models/_sample/`.

## Matt decides

Nothing about design. Confirm the sample STEP file opens and edits in Plasticity.

## Matt's part

Open `models/_sample/sample.step` in Plasticity, move one face, export it to `plasticity/_sample/`, and say whether it worked.
