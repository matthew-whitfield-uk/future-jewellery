# The design loop

How a piece gets from an agent's first model to a design Matt has frozen. Every design item in workstream B follows this loop.

## One round

1. **Agent proposes.** A pull request with the model script, STEP, STL, GLB, `weight.json` and four renders. The description shows the renders inline, a weight table, what changed and why, and the one decision being asked for.
2. **Matt reviews on the PR.** Three ways to respond, any mix:
   - Comment in plain words ("block is too tall, bar should stop 2 mm short of the edge").
   - Mark options keep or kill where the item offers several.
   - Open the STEP file in Plasticity, change it, and export it to `plasticity/<piece>/`.
3. **Agent revises.** Comments become numbered changes. Each is applied, or answered with the reason it was not. The PR is updated with new renders and weights.
4. **Matt merges** when the round is good enough to build on. Merging marks the item done.

## Who owns the geometry

| Stage | Master file | Agents may |
| --- | --- | --- |
| Before Gate 1 (exploring) | Code in `models/<piece>/` | Change anything, regenerate any variant from parameters |
| After Gate 1 (one concept chosen per piece) | Matt's export in `plasticity/<piece>/` | Measure, check and render it; list changes for Matt; never edit it |
| After Gate 2 (frozen) | The frozen export, tagged in git | Nothing without a new card |

## Where feedback lives

- Quick reactions: comments on the pull request.
- Anything longer, and all wear-test notes: `feedback/<piece>/round-N.md`, written by Matt in whatever form is fastest. An agent turns it into numbered changes in the same file.

## The gates

| Gate | Matt decides | Recorded in |
| --- | --- | --- |
| 1 | One concept per piece | `docs/gate-1.md` |
| 2 | Designs frozen, maker quotes accepted | `docs/gate-2.md` |
| 3 | Silver samples are worth showing | `docs/gate-3.md` |
| 4 | Scale, revise or stop after the market test | `docs/gate-4.md` |

Agents work up to a gate and stop.
