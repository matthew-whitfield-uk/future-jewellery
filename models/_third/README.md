# Third piece candidates (B14)

A taste test across types of jewellery, not finished products. Built against design language 2.0.

The ring and the bracelet each carry the line in their own way. Every candidate here takes one of the two onto a different object:

- **The slot** (from the ring, Across Rail Fine): a line cut right through, leaving two rails.
- **The channel** (from the Dome cuff): a recessed line on a brushed body, filled flush with a dark inlay. Matt picked the flush dark inlay as the line finish on 5 December 2026 ("looked machined and purposeful"). What the inlay is made of (ceramic, enamel, resin, niello) is open.

## Round 1

![On the ear](renders/sheet-ear.jpg)
![On the hand and wrist](renders/sheet-hand-and-wrist.jpg)
![On a shirt](renders/sheet-dress.jpg)

| Code | Type | Name | Line | Size (mm) | Weight in 925 |
| --- | --- | --- | --- | --- | --- |
| T01 | Stud earrings | Tile | dark inlay, 1.0 | 9 x 9 x 2.4 | 1.9 g each |
| T02 | Bar earrings | Rail | slot, 1.0 | 22 x 4.5 x 2.6 | 2.2 g each |
| T03 | Ear cuff | Orbit | dark inlay, 1.0 | 13.2 across, 5.5 wide | 2.7 g |
| T04 | Band ring | Rail band | slot, 1.5 | 6 wide, 2.2 thick, UK P | 6.8 g |
| T05 | Slim cuff | Hull slim | dark inlay, 1.5 | 7 wide, 2.4 thick | 22.0 g |
| T06 | Chain bracelet | Plate (departure: one block) | slot, 1.5 | 34 x 8 x 2.8 plate | 6.6 g without the chain |
| T07 | Cufflinks | Face | dark inlay, 1.5 | 12 x 12 face | 7.7 g each |
| T08 | Tie bar | Slide | slot, 1.5 | 52 x 6 | 7.1 g |

Weights come from the `*.weight.json` files beside each model.

## Things to know

- **The ear pieces use a 1.0 mm line**, not the 1.5 mm of the ring and cuff. On a 9 mm face 1.5 mm reads as a stripe. This is an override of the "same width on every piece" guideline, to be judged by eye.
- **Most of these weigh less than 7.78 g**, the weight above which silver must be hallmarked. `CLAUDE.md` says every piece sold will be over it. A small third piece changes that, and the hallmark zone with it.
- **Earring posts, the chain and its catch are bought-in parts.** The posts are modelled so the renders are honest; in practice they are soldered on.
- **Three STL files are not watertight** (T03, T05, T06). That does not affect the pictures or the weights, which come from the solid. It must be fixed on whichever is picked before it is printed.
- The forms the pieces are worn on (ear, hand, wrist, shirt cuff, shirt and tie) are plain shapes for scale and placement.

## Rebuilding

```
python tools/build.py models/_third          # STEP, STL, GLB, weights
python -m pip install bpy                    # once, for the renders
python models/_third/render.py               # solo, worn and close for each, then the sheets
```

`render.py` uses the studio from `models/_studies/render.py` (the same file as in PR #11).
