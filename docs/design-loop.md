# The design loop

How a piece gets from an agent's first model to a design Matt has frozen. Every design item in workstream B follows this loop.

## One round

1. **Agent proposes.** A pull request with the model script, STEP, STL, GLB, `weight.json` and four renders. The description shows the renders inline, a weight table, what changed and why, and the one decision being asked for.
2. **Matt reviews on the PR.** Three ways to respond, any mix:
   - Comment in plain words ("block is too tall, bar should stop 2 mm short of the edge").
   - Mark options keep or kill where the item offers several.
   - Open the STEP file in Plasticity, change it, and export it to `plasticity/<piece>/`.
3. **Agent revises.** Comments become numbered changes. Each is applied, or answered with the reason it was not. The PR is updated with new renders and weights.
4. **The language learns.** The agent works out what the feedback says about taste in general, not only about this piece, and proposes the edit to `spec/design-language.md` in the same PR. Matt can accept it, change it or strike it.
5. **Matt merges** when the round is good enough to build on. Merging marks the item done.

When a piece has gone a few rounds without moving in one direction, the agent says so plainly and suggests a break or building it (a print or a sample). See "Call the peak" in [`spec/design-language.md`](../spec/design-language.md).

## Taste comes first

The design language is a record of what Matt has liked so far. It is not a test the designs must pass.

- Review is visual. Renders lead every PR, and a reaction like "too fussy" or "this one, but heavier" is enough to act on.
- Every set of options includes at least one that breaks a guideline on purpose, labelled as a departure, so the direction keeps being tested.
- If Matt likes a departure, the guideline changes. If he tweaks a model in Plasticity in a way the guidelines would not allow, the guidelines are what get updated.
- Only four things are fixed: makeable, wearable, hallmarkable, and free of other people's marks.
- Pieces may differ from each other. If the line stops reading as a line, the agent says so and shows it side by side; Matt decides whether that matters.
- When the direction shifts enough to change the work ahead, the agent proposes new or changed task cards. Nothing in the backlog is locked.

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
