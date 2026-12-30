# Which products survive a premature merge?

[XLIX, deferral lemma](../../../composition/campaign49_proofs.md#deferral-lemma) · [28 archived witnesses](../../../artifacts/campaign49/obstructions.json) · [Replay](binary.py)

Start from the last field of each archived witness, after **both** cuts. In fixed binary coordinates merge two slots equal on two legs by XOR on the third. Delete zeros. Enumerating all paths gives exactly two terminal multisets per witness, one of length three and one of length two. The initial sizes are four in 26 cases and five in two. These are pieces of presentations selected for an order conflict.

Keep all three old scalar products, choose the output leg in advance and allow arbitrary linear readout. Can the two individual optimal products be read separately? This asks whether their two rows are in the old input-product span. The first row below instead asks about the full tensor summands as a diagnostic.

| Output | Equal spans, both dimension 2 | Target span strictly inside old dimension 3 | Fail, old dimension 3 |
|---|---:|---:|---:|
| None, full tensor test | 0 | 0 | 28 |
| A | 1 | 12 | 15 |
| B | 19 | 3 | 6 |
| C | 5 | 19 | 4 |

There are 59 successes in 84 orientations. Only witnesses 14, 15 and 27 pass in all three. Every failure has intersection dimension one. In particular **dimension three permits both outcomes**. The aggregate tensor is already correct throughout. Reading separate products permits a later stage to use them independently, with three multiplications already spent. This does not produce a two-multiplication execution or a legal rewrite. The test assumes unrestricted binary inputs, all products still live and free linear combinations.

## A sharp collision

In case 1 with output B, suppress the common middle mask 5. The old input rows are $(4,34),(11,33),(15,32)$ and the requested ones $(4,2),(11,1)$. At input masks $(5,35)$ all three old products are zero and both requested products are one, taking dot products by parity. Zero inputs give the same three readings with both answers zero. Even nonlinear decoding fails. One additional requested product suffices since the XOR of the two answers is known. With output A instead, the two wanted products are old products 1 and 2 each XORed with 3.

## Why this test generalizes

For **any** two binary terminal presentations of lengths three and two with the same sum, recovery holds precisely when the two optimal output vectors differ. If they differ, dual functionals extract the two products from the sum. Otherwise the two input rows differ in both factors, so their sum has matrix rank two. The three installed input rows are distinct by terminality. Dependence would require one to equal the sum of the others, forcing a shared factor and making every combination have rank at most one. Hence they are independent. Since the total has just one output direction, all three nonzero installed output vectors must equal it. Terminality now makes every pair sum have rank two, as does the triple sum. Only the installed rows have rank one. No two of them can sum to the triple sum. Thus even a different pair of rank-one products for the same computation cannot be recovered in this case. For the full tensor diagnostic, no pair of terminal slots adds to a pure tensor, and the total is likewise non-pure. Again, only the three installed terms are pure.

Run `python3 -B binary.py [path-to-strassen]`. The default path is the enclosing checkout. The replay checks the archive hash and uses literal supports and all subsets of the retained slots.
