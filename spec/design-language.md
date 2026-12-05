# Design and making principles

**Version 2.2, 5 December 2026.** One living document for the whole line: what the pieces should look like, how they are made, and how we work on them. Matt reviews it and changes it as the pieces are explored. These are guidelines, not rules. When Matt's eye and this file disagree, this file is what changes.

The numbers live in [`params.yaml`](params.yaml), which every model reads as its defaults.

Each statement says where it came from: **(Matt)** means Matt said it, with the date. **(Inferred)** means an agent read it out of his feedback or out of making practice, and he has not confirmed it. Strike or change anything marked inferred.

## The brand in one paragraph

High quality, futuristic jewellery in silver. Clean, elegant shapes with very little on them, and the real effort spent on materials, machining, comfort and how long a piece lasts. (Matt, 5 Dec 2026)

## Design principles

1. **Futuristic, premium, elegant.** Modern, not legacy. Old brutalism reads as old-fashioned and depressing; light-made architecture and Grand Seiko finishing read right. (Matt, 5 Dec 2026, reference board)
2. **One line is the signature.** Each piece carries a single line that contrasts with a brushed body. The line is how people recognise us. (Matt, 5 Dec 2026: "the single line at this point is serving the purpose of our brand")
3. **The line contrasts, it does not have to shine.** The body is brushed or matte. The line takes a different finish, picked by eye: satin, bead-blasted or mirror. It does not need to be polished. (Matt, 5 Dec 2026)
4. **Clean forms with generous radii.** Bodies flow on soft, generous curves. Crisp edges are kept for the line and the few places that need to read sharp. (Matt, PR #3 and 1 Dec 2026)
5. **Less is more, but never plain.** Picture a graph of appeal against detail: it peaks early. So each piece carries a few intentional, interesting details that identify the brand and show off the material and the machining, and then stops. A plain silver band with nothing on it is wrong, however well made. Detail for its own sake is also wrong. (Matt, 5 Dec 2026)
6. **Every detail is considered.** If a detail cannot say why it is there, it goes. Fussy shapes and prominent detailing are out. (Matt, 5 Dec 2026, on the ring: Slim and Sweep "too fussy"; Wide, Diagonal and Inset "too prominent")
7. **Built to last.** A piece should look as right in ten years as on day one: forms that will not date, finishes that wear well. (Matt, 5 Dec 2026, "going to last"; the ten years is inferred)
8. **One family.** The ring and the bracelet must look like they came from the same hand: same line, same finishes, same radii. (Matt, 5 Dec 2026)
9. **Our own, not someone else's.** Nothing that reads as an existing product (the nearest so far is the All Blues Line ring square) and no film names, logos or props. (Matt, 5 Dec 2026, and the fixed rules)

## Making principles

Where the real effort goes. Most of this is inferred from Matt's direction and from how silver is made; little of it has been checked with a maker yet.

| Area | Principle | Source |
| --- | --- | --- |
| Material | Sterling silver (925) today. Alternatives that tarnish less or wear harder (for example Argentium, or a harder alloy) are worth a look before samples. | 925 from the plan; the alternatives are inferred |
| Machining | Pieces should look cut from one solid block, with machined detail that shows care: crisp, even, deliberate. Whether a piece is truly milled from solid or cast and then machined is open, and is a maker question. | Look (Matt, board); method inferred |
| Finishing | Grand Seiko's Zaratsu finishing is the standard to aim at: flat planes, a sharp ridge, a clean change from one finish to the next. The finish is part of the design, not an afterthought. On screen a satin or bead-blasted line on a brushed body is nearly tone on tone: the line then reads by its shadow and edges. A finish trial on metal has to settle it. | Matt, 5 Dec 2026 (board #25-26, "Keep ++ 100% on brand"); the on-screen note is inferred |
| Comfort | No sharp edges against skin; rounded insides; a weight that feels solid but not heavy over a day. A line cut right through a ring, so skin shows, must still feel smooth inside. | Edges from the fixed rules; the rest inferred |
| Durability | Brushed and matte surfaces hide wear better than mirror, and can be refreshed. Walls stay thick enough not to bend. Any cut-through line needs enough metal either side to hold the ring's shape. | Inferred |
| Hallmark | Every piece is over 7.78 g, so every piece gets a hallmark on a flat hidden face, designed in from the start. A line cut through a ring's face takes the flat under it, so on that ring the mark moves to the inside of the band. | Fixed; the move is inferred |

## Where each piece stands

| Piece | Direction | What is being explored | Source |
| --- | --- | --- | --- |
| Ring | The **Monolith signet**: a square 12 mm face with the 1.5 mm line cut right through the face and both shoulders, so skin shows and the ring is two rails joined at the palm (**Across rail fine**), on the 8 mm band, which Matt leads with because it feels the most stable (6 and 7 mm bands are built beside it as alternatives). | The screen has said what it can. Next is seeing it in person: a print of the 6, 7 and 8 mm bands, and a maker's view on strength and on whether a 1.5 mm slot pinches. Then the hallmark's place and the line's finish. | Matt, 5 Dec 2026: "across rail fine I like - lets go with that for an initial design"; "keep it thinner"; "fine/slim I like - need to see it in person now I feel. Lets move this to next steps" |
| Bracelet | The **Hull** cuff: a soft flat band with one line running all the way round. Clear favourite; **Twin** (two fine lines) second. | Making Hull's overall shape a little more interesting while keeping the single line on a brushed band. | Matt, 5 Dec 2026 (PR #11 thread) |
| Third piece | Open. The slab pendants did not land; a bracelet or a more intricate piece may take the slot. | Not started. | Matt, 1 Dec 2026 |

## How the design threads add to this file

- Every design pull request ends with an edit to this file that says what the latest round of Matt's feedback means for the whole line, not only for that piece, plus a change-log line. "No change" is fine.
- Mark each new statement **(Matt, date)** or **(Inferred)**. Quote Matt's words where they are short.
- If the edit concerns making rather than looks, put it under Making principles.
- Keep it short. If a principle stops being true, change or delete it rather than add a new one beside it.
- Matt approves an edit by merging the PR. Where two open PRs edit this file, the second to merge brings in main first and keeps both sets of changes.

## How we work together

- **Feedback, then new options.** Matt reacts to what he sees; the next round answers with fresh variants built from his comments, and he picks again. (Matt, 5 Dec 2026)
- **Show, don't argue.** Renders first, shown worn as well as on their own. A 3D preview he can spin on his phone where possible. (Matt, 30 Nov, 1 Dec and 5 Dec 2026)
- **Always include one departure**, labelled with the guideline it breaks, so the direction keeps being tested.
- **Call the peak.** When an idea stops getting better, say so plainly. The signs: the last few rounds have not moved in one direction, Matt is choosing between near-identical options, or changes are being undone. Then suggest one of two things: a break from that piece, or building it (a 3D print or a silver sample) because the screen has reached its limit. (Matt, 5 Dec 2026: "we are iterating here but not trending in a direction like we have for the last 5 iterations, now we are moving in circles - have a break or start building the item")

## Fixed rules and detailed guidelines

The sections below hold the detail behind the principles: the fixed rules nothing may break, and the guideline numbers models use as defaults.

### How sure we are

| Word | Means |
| --- | --- |
| Strong | Matt has said it. |
| Reasoned | Argued from the plan or from making practice. Nobody has seen it in a render. |
| Untested | A starting guess. Expect it to move. |
| Assumed | A fixed-constraint threshold waiting for a maker or the assay office to confirm it. |

### Fixed constraints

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

### Current direction

The mood: futuristic and architectural. Single-block materials, bar lights, heavy and quiet. Modern, not legacy: 1960s-70s brutalism reads as old-fashioned and depressing, so the architecture that counts is where light makes the form (sun through a slot, light in a dark mass), not raw concrete. Precision finishing at the level of a Grand Seiko case is the clearest picture of the brand so far. Checks against these only **warn**, and a warning never blocks Matt's own file.

| Guideline | What it means today | Default | How sure | Settled by |
| --- | --- | --- | --- | --- |
| One block | Each piece reads as cut from a single billet; no visible joins, bails, jump rings, claws or applied parts. The Core's chain passes through the body. | A plain statement | Strong | |
| One line | A single line per piece is the brand signature: a straight channel or slot, constant width, the same width on every piece. On the ring the line is cut right through, showing skin (Matt's pick, 5 Dec 2026) | 1 line, 1.5 mm wide | Strong (Matt, 5 Dec 2026: "the single line ... is serving the purpose of our brand"); width untested | B3, B5b, B10 |
| Bar depth | A recessed channel deep enough to catch light, shallow enough to leave the wall | 0.8 mm (a through slot ignores this) | Untested | B3 |
| Where the bar stops | Short of the edge, so the block stays whole. The Monolith and the Hull override this: their bar runs edge to edge. | 2 mm from the edge | Untested | B10 |
| Two finishes | The body and the line take contrasting finishes, so the line reads against the body. The line does not have to be mirror polished (Matt, 5 Dec 2026). The bar for quality is Grand Seiko's Zaratsu work: crisp planes, a sharp ridge, finishing that shows machining care | Body `brushed` (fine, one direction, along the longest side); line and chamfer in a contrasting finish, chosen by eye (`satin`, `bead-blasted` or `mirror`) | Strong as an idea (Matt, board #25-26: "100% on brand"); which contrast is untested | B3, C6 |
| Soft by default, sharp where it matters | Rounded edges and flow are the default. Crisp angled edges are kept for the primary features (the lips of the bar and the edges framing the face that carries it), so they read against the soft edges | Edge radius 1.0 mm; inside corners 0.5 mm; primary chamfer 0.4 mm, one size across the range | Strong as an idea (Matt, PR #3); sizes untested | B10, C2 |
| Shared grid | Main dimensions are multiples of one step, so the pieces share proportions | 0.5 mm | Untested | B10 |
| Visible mass | Any slab seen edge-on looks structural, not sheet-like | At least 3 mm | Reasoned (Matt asked for mass; the number is a guess) | B10 |
| Marks designed in | Hallmark and serial number on a hidden face at a fixed place | Inside the ring block's underside; back of the Core; inside of the Hull | Untested | B5b-d, C7 |
| Weight | Heavy enough to feel solid, capped so the margin holds | Caps: Monolith 20 g, Core 24 g, Hull 50 g | Reasoned (10% over the plan estimates) | C3 |
| Not bland | Less is more, but not plain. Every piece carries intentional, interesting detail that identifies the brand and shows premium material and machining. The value of detail peaks early: a little, done with intent, then stop. A plain band or box with nothing to catch the eye is out, however well made | A plain statement | Strong (Matt, 5 Dec 2026; he killed Le Gramme and the Beogram 1202 as bland) | B10 |
| Not already on sale | The line must not read as an existing signet with a line across it. The nearest one found is the All Blues Line ring square (board #38) | Compare each study against it by eye | Strong (Matt: "depressingly similar to my v1 designs") | B10 |
| Not this | Skulls, creatures, circuit traces, blackened recesses, cable texture, charms, anything that looks decorated | A plain statement | Strong (Matt confirmed the avoid list) | |

Finish names used in renders and maker briefs: `brushed`, `mirror`, `satin`, `bead-blasted`. `brushed` is the default body; any of the others can be the contrasting line finish.

### Per-piece starting points

From the plan. Any piece can override any default with a one-line reason in `params.yaml`.

| Piece | Nominal size | Weight estimate | Cap | Overrides today |
| --- | --- | --- | --- | --- |
| Monolith ring | Square face 12 x 12 mm on a tapering band (Matt's pick; the plan said about 10 x 14) | 15-18 g | 20 g | Bar runs across the whole block face |
| Core pendant | Slab about 30 x 12 x 5 mm | 18-22 g | 24 g | None |
| Hull cuff | One flat bar bent open; size set in B5d | 35-45 g | 50 g | Bar runs the full length |

### Open questions

Things nobody has seen yet, so nobody knows. Each is settled by Matt looking at options.

| Question | Settled by |
| --- | --- |
| How the bar is made: polished channel, through slot, or inlay | B3 |
| Which material: 925 sterling, or an alloy that tarnishes less or wears harder | A maker conversation, before samples |
| Whether a piece is milled from solid or cast and then machined, and what each costs | C2 |
| Proportions: how tall, how thick, how much bar, where the bar stops | B10 |
| Whether every piece needs a bar, or some carry the line by mass alone | B10 (one study without a bar), then Matt at Gate 1 |
| Whether curves ever appear. Leaning yes: Matt kept the flowing Heydar Aliyev Centre and Sophie Buhai's soft pieces | B10 (at least one study with a flowing, curved form, not only a curved edge), then Matt at Gate 1 |
| Colour, stones and inlay are out today. That is a starting position, not a verdict. | B3 (the inlay variant) |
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
| 1.2 (B2) | 5 Dec 2026 | Takes the next version number when merged, since PRs #10 and #11 also propose a 1.2. Mood made explicit as modern, not legacy brutalism, with Grand Seiko finishing as the clearest brand picture. "Two finishes" raised to strong as an idea, and the line no longer has to be mirror: any finish that contrasts with the body. Added "Not bland" (intentional detail, peaking early) and "Not already on sale". "Not this" confirmed. Curves now lean yes, and B10 must show a flowing form. | Matt's marks on the reference board (B2, PR #4): killed brutalist and bland references, kept Grand Seiko ++, kept Hadid and Buhai, found All Blues too close to his v1. Then, 5 Dec in the project chat: detail should be intentional and interesting, and the metal lines don't need polishing. |
| 2.0 (B12) | 5 Dec 2026 | The file becomes the one living document for design and making. New sections on top: the brand in one paragraph, nine design principles, making principles (material, machining, finishing, comfort, durability, hallmark), where each piece stands, how design threads add to the file, and how we work together, including calling a creative peak. "One bar" became "One line", the brand signature. Two open questions added on material and making method. Every statement is marked as Matt's or inferred. The guideline tables and numbers below are unchanged. | Matt, 5 Dec 2026, project chat: asked for one document of the brand's design and manufacturing principles that every thread feeds into; picked Hull and the Across/Orbit signet; defined the detail curve; asked to be told when an idea hits a creative peak. |
| 2.1 (B5b) | 5 Dec 2026 | Ring only. "Where each piece stands" lists what round 3 explores. The Monolith's starting size is the square 12 x 12 mm face. Under Finishing: on screen, a satin or bead-blasted line on a brushed body is nearly tone on tone, so the line then reads by its shadow and edges, not by its finish (inferred from the round 3 renders; needs a real finish trial). Under Hallmark: a line cut through the ring's face removes the flat under it, so the mark moves to the inside of the band (inferred). | Matt, 5 Dec 2026: kept Across and Orbit, discarded the rest; asked for the line cut through to the skin and said the line need not be polished. |
| 2.2 (B5b) | 5 Dec 2026 | Ring only. "Where each piece stands" names Across rail fine as the ring's initial design (the line cut right through the face and shoulders), on the 8 mm band as the lead with thinner bands as alternatives, and says the ring has reached what renders can settle: a physical sample is next. "One line" notes that on the ring the line is a through slot. No numbers changed. | Matt, 5 Dec 2026: "across rail fine I like - lets go with that for an initial design"; "keep it thinner"; "need to see it in person now I feel. Lets move this to next steps"; on the band widths, "maybe 1 is the best just for the fact that it gives the ring more stability" (1 is the 8 mm band). |
