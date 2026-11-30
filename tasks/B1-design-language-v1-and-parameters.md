---
id: B1
title: Design language v1 and parameters
workstream: B
status: in-progress
owner: agent
wave: 1
depends_on: none
output: spec/design-language.md, spec/params.yaml
---

# B1: Design language v1 and parameters

## Goal

The design language gains numbers where numbers help, plus a parameter file every model reads as defaults. It stays a set of guidelines.

## Inputs

- `CLAUDE.md`, `docs/plan.md` (Design language, The first three products)

## Output

- `spec/design-language.md`
- `spec/params.yaml`

## Done when

- [ ] `spec/design-language.md` moves from version 0.1 to 1.0: each guideline has a default value or a plain statement, and says how sure we are.
- [ ] The four fixed constraints stay separate from the style guidelines.
- [ ] `params.yaml` holds the defaults (grid, bar width, bar depth, chamfer, minimum slab edge, finish names, a weight cap per piece) and supports a per-piece override with a reason.
- [ ] Each parameter is marked as a fixed constraint or a style default, so checks know whether to fail or warn.
- [ ] The open questions list names the item that will settle each one.
- [ ] A change-log line records what moved from 0.1.

## Matt decides

The starting values: accept them or change them. They are defaults and will move as you review real models.

## Matt's part

Skim it (about 10 minutes) and change anything that already feels wrong.
