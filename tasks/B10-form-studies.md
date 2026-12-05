---
id: B10
title: Form studies
workstream: B
status: review
owner: agent + Matt
wave: 2
depends_on: B1, B5a
output: models/_studies/, models/_concepts/, models/_bracelets/, models/_hull/, docs/form-studies.md
---

# B10: Form studies

## Goal

A fast taste test that finds Matt's proportions before any real piece is modelled.

## Inputs

- `CLAUDE.md`, `docs/plan.md`
- `spec/params.yaml`
- `references/board.md` if B2 is done

## Output

- `models/_studies/` (the twelve one-variable studies)
- `models/_concepts/` (the broad style concepts)
- `docs/form-studies.md`

## Done when

- [ ] Twelve block studies, each changing one named variable from a baseline: block proportion, bar position, bar length, edge radius, chamfer size on the primary edges, or edge thickness. Include one all-sharp study as a departure from "soft by default".
- [ ] A contact sheet with one render per study, the variable changed and the weight.
- [ ] At least three of the twelve are departures that break a guideline on purpose, each labelled with the guideline it breaks.
- [ ] After Matt marks them: proposed edits to `spec/design-language.md` and `params.yaml` that reflect his choices, with a change-log line.

## Widened on 30 Nov 2026

Matt greenlit this card early and asked for breadth: "variants in a range of different styles ... lots of high quality visual options will allow me to use intuition to pick". So the card now has a second part.

- [ ] A broad set of style concepts in `models/_concepts/`, far apart from each other, each shown as a pendant and as a ring, with studio-quality renders side by side.

## Round 2, 1 Dec 2026

Matt's round 1 feedback is in `feedback/_studies/round-1.md`: rings are better served by B4 and B5b, the pendants did not land, shift to bracelets, show pieces worn, and keep designs simple with considered machined indentations on a flowing body.

- [ ] Twelve bracelet concepts in `models/_bracelets/`, each rendered worn on a wrist form and on its own.
- [ ] Design language 1.2 proposed from the feedback.

## Round 3, 5 Dec 2026

Matt's round 2 feedback is in `feedback/_studies/round-2.md`: Hull is the favourite by a long way; refine its overall shape, keep the single light band on the brushed band; one vision across the cuff and the rings.

- [ ] Ten Hull refinements in `models/_hull/`, each rendered worn, on its own and in profile.
- [ ] Design language 1.3 proposed from the feedback.

## Matt decides

Keep or kill each study, and which proportions feel right.

## Matt's part

Mark all twelve. Give a reason for two or three so the next round learns from it.

## Round 4, 5 Dec 2026

Matt on round 3 (`feedback/_studies/round-3.md`): Dome is the favourite but looks dumpy standing on its own; he asked for a range of Domes at different levels of refinement. Round 4 is twelve Domes in `models/_dome/`, each shown on its own, in profile, worn and close up.

## Round 5, 5 Dec 2026

Matt on round 4 (`feedback/_studies/round-4.md`): Soft ends is the favourite, with a tad more width around the wrist so it does not feel stingy. Round 5 is eight versions in `models/_sweep/`, each shown on its own, worn, from above, in profile and close up.
