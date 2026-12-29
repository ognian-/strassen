# Correcting a Gray bit can destroy the inverse

[Registered tests](fiftyseven/switches.md) · [Literal signed obligations](campaign57_northface.md) · [Gray faces](fiftyseven/grayfaces.py) · [All costs](../artifacts/campaign57/grayfaces.json) · [Restoration](fiftyseven/grayjoint.py) · [Changed records and inverse prices](../artifacts/campaign57/grayjoint.json)

Take the [calibrated log switches](campaign56_switchdegree.md) in low-input order. Use either the raw integer or divide by its low odd weight modulo the chosen precision. Use $n$ fractional bits or pay for the log's integer parity as an extra bit. Apply the reflected Gray transformation. In all four cases use the actual circular measurements and the same all-minus reference.

Take the first length admitting a fifth mixed difference odd in a Gray bit, including cases with higher terms. Check **every** five-axis face with every frozen exterior assignment. Count one case per face and responsive bit. Record the signed integer differences as well as their reductions. The two LVI failed fourth-order faces still fail on their old clamps. In the new test take three axes in increasing order for the physical $a,b,c$, holding the other two high. The middle three columns count direct successes out of ten placements per case, allowing neither a correction nor an output complement.

| Chart | First $n$ | Cases | Signed entries | With bill | With exact branch | Fewest lower terms for full product |
|---|---:|---:|---:|---:|---:|---:|
|Raw|7|8|28|0|0|10|
|Raw, paid|7|28|76|34|2|10|
|Unit divided|8|32|74|14|0|6|
|Unit divided, paid|7|16|50|8|0|6|

For one uncorrected hit use the paid raw case at seven with inputs $(0,2,3,4,5)$ and exterior mask 64. Use axes $0,3,4$ for the three edits and keep $2,5$ high. Gray bit seven is exactly the eight-step branch, verified against the physical script. With only three axes required, enumerating all 256 corrected tables and minimizing their differing lower monomials gives the exact repair costs in the archive.

For the stronger requirement use axes $a,b,c,u,v$ and demand $abcuv$ throughout. On a given five-face the unique lower-degree correction is its Boolean expansion with the top monomial deleted. Count the constant if present. Apply those same corrections on all exterior settings, without consulting the exterior. **None** of the corrections on the first responsive faces keeps the map injective, even if a more expensive face is chosen. The number of lost records below is the number of inputs minus the number of distinct reports. It is measured on the entire switch cube. Ties with identical masks and selected bit are evaluated once.

| Chart | Lost on the cheapest choices | Original inverse degree | With one saved old bit | With exterior-dependent repair |
|---|---|---:|---|---|
|Raw|24|5|3|6|
|Raw, paid|20, 28|4|3, 4|5, 4|
|Unit divided|72, 40|5|4, 4|6, 6|
|Unit divided, paid|18, 12|3|3, 3|4, 4|

Saving the original bit as one extra column suffices and is necessary if the corrected word must stay fixed. The reported degrees are the least degrees on legal reports, including the saved bit as an available coordinate. The extra observation sometimes lowers that degree below baseline.

Alternatively require only the selected exterior face. Preserve **every other bit** and minimize changed words. Inside each fixed-other-bits bucket there are at most two available reports. Keep constrained entries already correct, assign all forced changes and move a displaced record exactly when necessary. Each of the seven displayed repairs works with this one editable output position. They change 32, then 26 and 27, then 32 and 24, then 26 and 25 entries respectively. The archive gives every replacement and the inverse degree on that choice. The procedure optimizes the number of movements in each bucket. It does not minimize inverse degree among other possible re-encodings. Inverse tests span the evaluations of all monomials of bounded degree on the actual records.

Finally one can pay for **two readings across a physical sixth axis** at fixed exterior. XOR them to produce a five-input decision. On the first lengths with a responsive sixth face, the minimum additional lower-term prices in the same row order are 0, 11, 1, 1 at lengths 9, 7, 9, 8. The unpaid raw system at nine supplies the exact full product with no correction. This is a separate control wire. It retains the original two complete readings if the inverse is also required.
