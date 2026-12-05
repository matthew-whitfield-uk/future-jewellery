# Form studies: round 2 feedback (the bracelets)

Matt, 5 December 2026, in the project thread, after looking at the twelve bracelets in pull request #11.

> hull and twin are my favourites, but hull is my favourite by a long way - its a clean elegant design that fits our aesthetic goals - futuristic, premium, elegant
>
> Its almost like we need to make the design these clean elegant shapes with minimal featuring but the real effort and research and expertise will be in the materials and machining and making its comfortable resistant and lasts.
>
> We are building high quality futuristic jewellery that uses premium materials, well intentioned featuring, elegant designs etc
>
> If anything we might be able to refine the gull to make the overall shape of the piece a little more interesting but keeping the single light band on the matte (brushed?) metal band

The same day, on the rings (B5b, pull request #10), quoted here because Matt asked for one vision across both:

> across, orbit are my favourites here - can we zoom in on those and refine
>
> others are too fussy (slim/sweep) or the detailing is too prominent (wide/diagonal/inset etc)
>
> Aiming, as discussed in other threads for a futuristic premium less-is-more design that is going to last and everything is considered and intentional and we arent adding detail for the sake of it. the single line at this point is serving the purpose of our brand

Later the same day, on the ring concepts and in the project chat:

> could we completely remove the top section to expose skin in the band line? Also the metal lines dont need polished - not sure if we can improve the finishing

> less is more but that doesn't mean everything is single piece of metal, what I mean by that is that if you imagine a graph where detail is X axis and Y is brand/appeal/goal it peaks quite soon and the detailing should be intentional and interesting.
>
> a bland silver bracelet with nothing on it is not what I want, there needs to be some detailing for the brand, to identify us, to demonstrate our commitment to premium materials and machining and to identify us as a futuristic design brand

## Numbered changes

| # | What Matt said | What was done |
| --- | --- | --- |
| 1 | Hull is the favourite by a long way; Twin second. | Applied. Round 3 is the Hull only. The other ten bracelets are retired; nothing rebuilt. Twin is kept on file, not developed, because the single line is the signature (see 4). |
| 2 | Refine the Hull so the overall shape is a little more interesting, keeping the single light band on the brushed band. | Applied. Ten variants in `models/_hull/` change only the band's shape (width, thickness, section, outline). The line is identical on eight of them. |
| 3 | "matte (brushed?)" | Answered: yes. The body is brushed, the line is mirror polished. The renders now brush the cuff round its length, as a maker would. |
| 4 | The single line serves the brand; nothing fussy, no prominent detailing, no detail for its own sake. | Applied. The cuff's line is the ring's line: centred, 1.5 mm wide, 0.8 mm deep, on a body with the same 1.0 mm radius. The Hull's line runs all the way round, as on the Orbit ring. An off-centre variant and a wide-line variant were drawn and dropped before rendering because they repeat what he rejected on the rings. |
| 5 | The real effort goes into materials, machining, comfort, resistance and lasting. | Not done here (outside this card). Proposed as a new card, B13, in this pull request. |
| 6 | Futuristic, premium, elegant; less is more; considered and intentional. | Now in the design and making principles (version 2.0, written in B12 from the same feedback). |
| 7 | The line does not need to be polished; can the finishing be better; could the line expose skin. | Applied as options. "Satin line" leaves the line matte. "Open line" cuts it through over the wrist. Finish itself goes to the proposed card B13. |
| 8 | Less is more is not bare, and not necessarily one piece of metal. Detail should be intentional, interesting and identify the brand; appeal peaks early. | Applied. Four variants add one more considered detail to the Hull: Signature (a break in the line), Dark inlay, Gold inlay, Framed (polished rims). The principles file (2.0) says so. |
