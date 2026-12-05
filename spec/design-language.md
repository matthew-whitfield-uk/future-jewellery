# Design language

**Version 1.4, 5 December 2026. These are guidelines, not rules.** They describe where the line is heading today. Matt reviews by eye, and his reaction to what he sees outranks anything written here. When the two disagree, this file is what changes.

The numbers live in [`params.yaml`](params.yaml), which every model reads as its defaults. This file says what they mean and how sure we are.

![Section through a slab at the default values, drawn to scale: rounded body, crisp bar](defaults-section.svg)

## How this file is used

- Agents follow the current direction by default, so the pieces hold together as a line.
- Agents are expected to test it. Any item that offers options includes at least one that deliberately departs from a guideline, labelled as a departure and saying which guideline it breaks.
- Nothing Matt draws, tweaks or asks for is refused or "corrected" because it breaks a guideline.
- After every review, the agent proposes edits to this file that reflect what the feedback implies, in the same pull request. Matt approves them by merging. Each change gets a line in the change log.
- Every design item shows the piece worn, on a hand, wrist or neck form, as well as on its own. A piece on a blank background cannot be judged for size.
- Models are not rebuilt when this file changes unless Matt asks. Each model records the version it was built against.

## How sure we are

| Word | Means |
| --- | --- |
| Strong | Matt has said it. |
| Reasoned | Argued from the plan or from making practice. Nobody has seen it in a render. |
| Untested | A starting guess. Expect it to move. |
| Assumed | A fixed-constraint threshold waiting for a maker or the assay office to confirm it. |

## Fixed constraints

These are not style and do not bend to taste. A design that breaks one cannot be made or sold. Checks against these **fail** the build. The thresholds are assumed until a professional confirms them, so the numbers can move even though the constraint cannot.

| Constraint | Default | How sure | Settled by |
| --- | --- | --- | --- |
| **Makeable.** It passes the making checks and a maker confirms it. | Thinnest wall anywhere 0.8 mm, including under the bar | Assumed | C2, B7 |
| **Wearable.** No sharp edges on skin. | Every skin edge broken by at least 0.2 mm | Assumed | B7, B9 |
| **Wearable.** A ring fits its stated size and holds its shape. | Band at least 1.6 mm thick; size is a parameter, modelled at UK P | Assumed | C2, B9 |
| **Wearable.** A cuff opens enough to put on. | Gap between the ends at least 25 mm | Assumed | B5d, B9 |
| **Hallmarkable.** Any piece of 7.78 g or more has a flat hidden zone for the hallmark. | A flat hidden face at least 8 x 2.5 mm, clear of the bar and chamfers | Assumed | A1, C7 |
| **Clean of other people's marks.** No film names, logos, props or quotes. | A plain statement; checked by eye | Strong | Never moves |

Sterling silver (925) is 10.36 g/cm³. Every piece in the line is over 7.78 g, so every piece needs the hallmark zone.

## Current direction

The aim, in Matt's words: futuristic, premium, elegant. Less is more. Clean shapes with minimal featuring, where everything is considered and intentional and no detail is added for its own sake. Less is more does not mean bare: "a bland silver bracelet with nothing on it is not what I want". A piece carries a little detail that is intentional and interesting, enough to identify the brand and show the commitment to premium materials and machining. Pieces need not be a single piece of metal. The effort goes into material, machining, comfort and lasting.

The mood: futuristic and architectural. Single-block materials, bar lights, heavy and quiet. Modern, not legacy: 1960s-70s brutalism reads as old-fashioned and depressing, so the architecture that counts is where light makes the form (sun through a slot, light in a dark mass), not raw concrete. Precision finishing at the level of a Grand Seiko case is the clearest picture of the brand so far. Checks against these only **warn**, and a warning never blocks Matt's own file.

| Guideline | What it means today | Default | How sure | Settled by |
| --- | --- | --- | --- | --- |
| One block | Each piece reads as cut from a single billet; no visible joins, bails, jump rings, claws or applied parts. The Core's chain passes through the body. | A plain statement | Reasoned; loosened 5 Dec 2026 (Matt: "that doesn't mean everything is single piece of metal"). A second material or part is allowed when it is the detail | |
| One line | The signature of the line: a single, straight channel in a contrasting finish on a brushed body. Centred, the same width and depth on every piece, placed with intent. It is never left bare: the piece must carry enough intentional detail to identify the brand and show the machining. Appeal peaks early as detail is added, so a second considered detail is possible (a break in the line, an inlay, a second material or part) and a third is probably too many. It may stop on a face (the Across ring) or run all the way round (the Orbit ring, the Hull cuff). | 1 line, 1.5 mm wide, 0.8 mm deep, centred | Strong (Matt, 5 Dec 2026: "the single line at this point is serving the purpose of our brand"); width untested | B10 round 3, B5b, B3 |
| Bar depth | A recessed channel deep enough to catch light, shallow enough to leave the wall | 0.8 mm (a through slot ignores this) | Untested | B3 |
| Where the bar stops | Short of the edge, so the block stays whole. The Monolith and the Hull override this: their bar runs edge to edge. | 2 mm from the edge | Untested | B10 |
| Two finishes | The body and the line take contrasting finishes, so the line reads against the body. The line does not have to be mirror polished (Matt, 5 Dec 2026). The bar for quality is Grand Seiko's Zaratsu work: crisp planes, a sharp ridge, finishing that shows machining care | Body `brushed` (fine, one direction, along the longest side); line and chamfer in a contrasting finish, chosen by eye (`satin`, `bead-blasted` or `mirror`) | Strong as an idea (Matt, board #25-26: "100% on brand"); which contrast is untested | B3, C6 |
| Soft by default, sharp where it matters | The body flows: generous radii, swelling and tapering forms, no hard corners on the outside. Crisp edges belong to the machined indentations and their lips, so they read against the soft body | Edge radius 1.0 mm or more; inside corners 0.5 mm; primary chamfer 0.4 mm | Strong as an idea (Matt, PR #3 and 1 Dec 2026); sizes untested | B10, C2 |
| Shared grid | Main dimensions are multiples of one step, so the pieces share proportions | 0.5 mm | Untested | B10 |
| Visible mass | Any slab seen edge-on looks structural, not sheet-like | At least 3 mm | Reasoned (Matt asked for mass; the number is a guess) | B10 |
| Marks designed in | Hallmark and serial number on a hidden face at a fixed place | Inside the ring block's underside; back of the Core; inside of the Hull | Untested | B5b-d, C7 |
| Weight | Heavy enough to feel solid, capped so the margin holds | Caps: Monolith 20 g, Core 24 g, Hull 50 g | Reasoned (10% over the plan estimates) | C3 |
| Not bland | Less is more, but not plain. Every piece carries intentional, interesting detail that identifies the brand and shows premium material and machining. The value of detail peaks early: a little, done with intent, then stop. A plain band or box with nothing to catch the eye is out, however well made | A plain statement | Strong (Matt, 5 Dec 2026; he killed Le Gramme and the Beogram 1202 as bland) | B10 |
| Not already on sale | The line must not read as an existing signet with a line across it. The nearest one found is the All Blues Line ring square (board #38) | Compare each study against it by eye | Strong (Matt: "depressingly similar to my v1 designs") | B10 |
| Not this | Skulls, creatures, circuit traces, blackened recesses, cable texture, charms, anything that looks decorated | A plain statement | Strong (Matt confirmed the avoid list) | |
| Not this either | Anything fussy, or detailing that is prominent: wide lines, diagonal or off-centre lines, insets, several lines. If the line is the first thing you see, it is too much. | A plain statement | Strong (Matt on the rings, 5 Dec 2026) | |

Finish names used in renders and maker briefs: `brushed`, `mirror`, `satin`, `bead-blasted`. `brushed` is the default body; any of the others can be the contrasting line finish.

## Per-piece starting points

From the plan. Any piece can override any default with a one-line reason in `params.yaml`.

| Piece | Nominal size | Weight estimate | Cap | Overrides today |
| --- | --- | --- | --- | --- |
| Monolith ring | Block about 10 x 14 mm on a band | 15-18 g | 20 g | Bar runs across the whole block face |
| Core pendant | Slab about 30 x 12 x 5 mm | 18-22 g | 24 g | None |
| Hull cuff | One flat bar bent open; size set in B5d | 35-45 g | 50 g | Bar runs the full length |

## Open questions

Things nobody has seen yet, so nobody knows. Each is settled by Matt looking at options.

| Question | Settled by |
| --- | --- |
| How the bar is made: polished channel, through slot, or inlay | B3 |
| Proportions: how tall, how thick, how much bar, where the bar stops | B10 |
| Whether every piece needs a bar, or some carry the line by mass alone | B10 (one study without a bar), then Matt at Gate 1 |
| Whether a pendant stays in the first three pieces. The slab pendants did not land (Matt, 1 Dec 2026); a bracelet may take its place | Matt, after B10 round 2 |
| Whether curves ever appear. Leaning yes: Matt kept the flowing Heydar Aliyev Centre and Sophie Buhai's soft pieces | B10 (at least one study with a flowing, curved form, not only a curved edge), then Matt at Gate 1 |
| Colour, stones and inlay are out today. That is a starting position, not a verdict. | B3 (the inlay variant) |
| How the line is finished. Matt, 5 Dec 2026: it does not need to be polished. Mirror, satin, an inlay, or cut through to skin | B10 round 3, B12 |
| Whether 0.4 mm chamfers survive polishing and still read as crisp | C6 finish trial |
| How soft the default radius is, and which edges count as primary on each piece | B10, then each piece in B5b-d |
| Real thresholds for wall, hallmark zone, ring band and cuff opening | A1, C2 |
| Weight caps that keep a 60% margin | C3 |

## Change log

| Version | Date | What changed | Why |
| --- | --- | --- | --- |
| 0.1 | 30 Nov 2026 | First written, from the project plan | Starting point; nothing reviewed visually yet |
| 1.0 | 30 Nov 2026 | Numbers moved to `params.yaml`, marked fixed or style. Fixed constraints given assumed thresholds (wall 0.8, edge break 0.2, hallmark zone 8 x 2.5, ring band 1.6, cuff gap 25 mm). Added defaults for where the bar stops (2 mm), inside corners (sharp), finish names, weight caps and a default ring size. A confidence scale was added and each open question now names the item that settles it. The 0.1 starting values (grid, bar, chamfer, slab edge, finish) are unchanged. | B1. Models need numbers to read and checks need to know whether to fail or warn. Still nothing reviewed visually. |
| 1.1 | 30 Nov 2026 | "Flat planes, right angles" became "Soft by default, sharp where it matters": edges are rounded by default (radius 1.0 mm, inside corners 0.5 mm) and the 0.4 mm chamfer is kept for primary edges only. | Matt on PR #3: prefers border radius on most edges, with angles for the primary items and for contrast. |
| 1.2 | 1 Dec 2026 | "One bar" became "Considered indentations": a simple body with a few machined indentations placed with intent, one by default. "Soft by default" now says the body should flow, with crisp edges kept for the indentations. New review rule: every piece is shown worn. New open question: whether a pendant stays in the first three. No numbers changed. | Matt on B10 round 1: prefers simple designs with considered, well machined indentations and a body that flows on its radii; could not judge a block off the body; not a fan of the pendants. |
| 1.3 | 5 Dec 2026 | From the reference board (B2). Mood made explicit as modern, not legacy brutalism, with Grand Seiko finishing as the clearest brand picture. "Two finishes" raised to strong as an idea, and the line no longer has to be mirror: any finish that contrasts with the body. Added "Not bland" (intentional detail, peaking early) and "Not already on sale". "Not this" confirmed. Curves now lean yes, and B10 must show a flowing form. | Matt's marks on the reference board (B2, PR #4): killed brutalist and bland references, kept Grand Seiko ++, kept Hadid and Buhai, found All Blues too close to his v1. Then, 5 Dec in the project chat: detail should be intentional and interesting, and the metal lines don't need polishing. |
| 1.4 | 5 Dec 2026 | "Considered indentations" narrowed to "One line": a single centred channel on a brushed body, the same on every piece, is the signature, with room for one more considered detail. Less is more is defined as not bare. The line need not be mirror polished; its finish is open. The mood line now states the aim: futuristic, premium, elegant, less is more. New "Not this either" row: nothing fussy, no prominent detailing. No numbers changed. | Matt on B10 round 2 and B5b round 2: Hull is the favourite cuff by a long way; Across and Orbit the favourite rings; the single line serves the brand; the real effort belongs in materials, machining, comfort and durability. |
