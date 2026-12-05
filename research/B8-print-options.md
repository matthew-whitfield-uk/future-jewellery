# B8: Prototyping options for the ring and bracelet

Research for card B8, widened at Matt's request (5 Dec 2026) from "print options" to every realistic route for holding the ring and bracelet. UK. All sources read **5 December 2026**. Figures marked **(est.)** are mine, not a source's. Nothing has been ordered and nobody has been contacted.

## The answer

Two steps per piece, in order (Matt, 5 Dec: print at home first; no silver until the prints are right):

1. **Plastic print for fit** (resin): size, comfort, how the slot and edges sit on the finger or wrist. Cheap, fast, as many sizes as you like. Says nothing about weight, finish or strength.
2. **Silver cast for feel** (printed wax, lost-wax cast in sterling): weight, temperature, strength, and the only way to judge brushed silver with the line. A UK caster turns it round in 2 to 3 weeks.

Matt has bought an Elegoo Saturn 4 Ultra 16K and a Mercury Plus 3.0 (5 Dec). Print rounds at home until size and feel are right, then cast. Allow 2 to 3 weeks for the cast: Cooksongold quotes 10 to 13 working days.

CNC from solid bar is the production question, not a prototype route: no UK service has confirmed it will mill silver for one-offs (see `makers/makers.md`, section 2). Park it until Gate 2.

## Routes

| Route | Tells you | Line and brush? | Cost, both pieces (est.) | Lead time | File |
| --- | --- | --- | --- | --- | --- |
| **Home resin printer** (e.g. [Elegoo Mars 5 Ultra](https://www.ypc.co.uk/product/elegoo-mars-5-ultra-9k-resin-3d-printer-150mm-h-high-speed-printing-smart-automatic-leveling-intelligent-detection-wifi-transfer-printing-size-of-153-36-x-77-76-x-165-mm%c2%b3/), 9K, £285; [Anycubic Photon Mono M7 Pro](https://uk.anycubic.com/products/anycubic-photon-mono-m7-pro-14k-resin-3d-printer-170mm-h-fast-printing), 14K, 16.8 x 24.8 µm, £449 to £459) | Scale, fit, comfort. Unlimited sizes | No. Grey plastic | About £400 (Mars 5 Ultra) to £600 (Saturn 4 Ultra 16K, heated tank) all in with resin, wash and cure, gloves, IPA **(est.)**; then about £1 a print | Printer 1 to 2 days to arrive; prints in hours | STL |
| **Online resin print** ([JLC3DP](https://jlc3dp.com/3d-printing-quote): walls over 1.2 mm; [3D People UK](https://felix-manley-n4jm.squarespace.com/get-a-quote): minimum order £40 + VAT + delivery) | Same as above | No | £15 to £60 an order **(est.)** | 1 to 2 weeks **(est.)** | STL |
| **Steel print** ([JLC3DP SLM 316L](https://jlc3dp.com/blog/drastic-material-price-cuts-and-adjusted-post-processing-service-fees): $0.21/g; features at least [1.5 mm](https://positron96.gitlab.io/2026/02/24/metal-printing.html)) | Metal feel at about 75% of the silver weight. You can brush it yourself | Brush feel only; grainy surface, wrong colour | £20 to £50 **(est.)** | About [10 days](https://positron96.gitlab.io/2026/02/24/metal-printing.html) plus shipping | STL |
| **Silver cast, UK caster** ([Cooksongold](https://www.cooksongold.com/precious-metal-casting/frequently-asked-questions), Birmingham: no minimum, hallmark £6 optional; [DBC London](https://designbuildcast.co.uk/), Clerkenwell, instant quote) | Weight, warmth, strength, finish. The real thing | **Yes.** Arrives semi-finished: brush it yourself, or pay for polish | Ring £60 to £110, bracelet £110 to £190 **(est.)**; metal alone is about £20 and £40 at today's [£1.14/g spot](https://goldpricez.com/silver-rates/uk/gram) | Cooksongold [10 to 13 working days](https://www.cooksongold.com/precious-metal-casting/frequently-asked-questions) | Watertight STL (Cooksongold also takes 3DM). Max 30 x 50 x 70 mm, walls at least [0.8 mm](https://www.cooksongold.com/precious-metal-casting/design-guidelines) |
| **Silver cast, online** ([Materialise OnSite](https://www.materialise.com/en/industrial/3d-printing-services/online-3d-printing?origin=imaterialise), Belgium; i.materialise now redirects here) | Same as UK cast | Yes | Not published; quote on upload | Not published | STL |
| **CNC from bar** | Production-grade edges and line | Yes | No UK quote found | n/a | STEP |

Nine prints (three pieces, three rounds), as the card asks: home printer about £400 to £600 once **(est.)**; JLC3DP about £60 to £150 in three batched orders **(est.)**; 3D People about £170 with VAT and delivery **(est.)**.

Shapeways is left out: it went bankrupt in July 2024 and relaunched, but I found no source that it casts silver today ([3DPrint.com](https://3dprint.com/314952/shapeways-relaunched-with-all-assets-under-one-roof/)).

## Recommended sequence

**Ring (Across Rail Fine and Rail Slim)**

1. Get your ring size (below).
2. Resin print the Rail Fine family side by side at your size: 8 mm band (Fine), 7 mm (Fine Mid) and 6 mm (Fine Slim), plus Fine Slim Deep. The 8 mm Rail Fine is the lead (Matt, 5 Dec: the sturdiest, feels like it won't break); the 6 and 7 mm are comparisons. Add one size either side of the 8 mm if your size is uncertain. Check the 1.5 mm slot does not pinch, and how the face sits. STEP files are in the project's `monolith/plasticity-handoff/` folder; I'll export STLs at your size.
3. Once the prints are right, cast **Rail Fine (8 mm)** in silver at Cooksongold, unpolished. Brush it yourself with a fine abrasive pad (about £5 to £10 **(est.)**). Press the open rails gently with your fingers: if they move, the band needs to be thicker or hardened, which is the maker question that's still open.

**Bracelet (Hull Dome, Soft)**

1. Measure your wrist (below).
2. Resin print at your size and 5 mm larger. Resin snaps if bent, so judge the opening by sliding it on side-on, as you would a rigid cuff.
3. Cast in silver once the prints are right. The Soft cuff is 63 x 48 x 12 mm, just inside Cooksongold's 50 mm limit. A larger wrist may go over it; DBC London is the fallback.

## What Matt must do

- **Ring size:** a plastic ring sizer from Cooksongold or Amazon (a few pounds **(est.)**), or any jeweller will size you free. Give the UK letter and the finger. The models are built at UK P.
- **Wrist:** measure round the wrist bone with a soft tape or a strip of paper, snug, in mm.
- Send the sizes; I'll prepare a print plate for the Saturn.

## The decision

**Buy a home resin printer (about £400 to £600 est.) or use a print bureau.** I recommend **the printer**, and of the printers, the [Elegoo Saturn 4 Ultra 16K](https://www.ypc.co.uk/product/elegoo-saturn-4-ultra-16k-resin-3d-printer-with-flip-up-lid-smart-tank-heating-at-30-c-150mm-h-high-speed-printing-large-printing-size-of-211-68-x-118-37x-220-mm%c2%b3/) (about £415, listing dated Mar 2026): its heated tank matters in a cold UK winter room, and its plate fits a cuff and a row of rings. Use a tough resin; castable resin is not needed. Your focus week (14 to 20 Dec) needs fit loops in hours, not weeks. Rings and cuffs need several sizes each round. The printer costs about as much as six to eight bureau orders **(est.)**, but each round takes hours instead of one to two weeks. Done: Matt bought the Saturn 4 Ultra 16K and the Mercury Plus 3.0 on 5 Dec. Silver casting waits until the prints are right.

## Questions for a professional

- Will an as-cast sterling ring with a 1.5 mm through slot and a 6 to 8 mm band hold its shape, or does it need age-hardening or a harder alloy?
- Can the line be finished differently from the body on a casting (polished slot walls, brushed body), and at what cost?
