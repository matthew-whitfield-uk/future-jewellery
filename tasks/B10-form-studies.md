---
id: B10
title: Form studies
workstream: B
status: proposed
owner: agent + Matt
wave: 2
depends_on: B1, B5a
output: models/_studies/, docs/form-studies.md
---

# B10: Form studies

## Goal

A fast taste test that finds Matt's proportions before any real piece is modelled.

## Inputs

- `CLAUDE.md`, `docs/plan.md`
- `spec/params.yaml`
- `references/board.md` if B2 is done

## Output

- `models/_studies/`
- `docs/form-studies.md`

## Done when

- [ ] Twelve block studies, each changing one named variable from a baseline: block proportion, bar position, bar length, edge radius, chamfer size on the primary edges, or edge thickness. Include one all-sharp study as a departure from "soft by default".
- [ ] A contact sheet with one render per study, the variable changed and the weight.
- [ ] At least three of the twelve are departures that break a guideline on purpose, each labelled with the guideline it breaks.
- [ ] After Matt marks them: proposed edits to `spec/design-language.md` and `params.yaml` that reflect his choices, with a change-log line.

## Matt decides

Keep or kill each study, and which proportions feel right.

## Matt's part

Mark all twelve. Give a reason for two or three so the next round learns from it.
