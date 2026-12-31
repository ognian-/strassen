# LX · One erased coordinate and one hidden gain

[Question](sixty/rings.md#return-to-the-middle-panel) · [LIX](campaign59_middle.md) · [Exact check](sixty/middle.py) · [Repair witnesses](../artifacts/campaign60/middle.json)

On eight sites the price rises from 15 to **19** if the whole list may be replaced. Keeping the optimal LIX pentagon raises the price to **21**. This compares two different decisions with the same data at readout. The extra cost of keeping a working installation appears before a single reading is purchased.

## Which instrument was used?

Use the integral noncrossing basis from [the middle incidence kernel](campaign58_horizons.md#a-first-nonintegral-coordinate-receiver). Let $p=3,4$. A signed population $x$ on $p$-subsets of $2p$ sites has zero marginals of orders below $p$. Reading $x_J$ or its complement costs one position, since $x_{J^c}=(-1)^p x_J$. Charge each occurrence in a list, including repetitions. The target consists of all coordinates. For the six-site Jones and dimension tests pin the first input to one. For the eight-site test use all four membership flags in $J$.

The following gains hold on the entire kernel. The replay evaluates each reading on every state against every oriented basis element, $20\times5$ or $70\times14$ entries per sensor. The first two terms of the Jones union vanish separately. Only the overlap survives. Taking either term after the population sum cannot reconstruct the union from those sums.

| Reading at $J$ | Six sites | Eight sites |
|---|---:|---:|
| Jones mask | $-1$ | $-1$ |
| Octonion dimension | $1$ | $1$ |
| Ordered Collatz offset | $16$ | $64$ |

For the last row put the sites of $J$ last in the parity word. At a one-bit in position $i$ counting from zero update $b\gets3b+2^i$, and at a zero-bit leave $b$ fixed. The $2p$-step accelerated trajectory ends at $(3^p x_0+b)/2^{2p}$. The checker reconstructs the residue and runs both $x_0$ and $x_0+2^{2p}$ through every step, including the parity assertions. For the gain formula see the [original derivation](context/irreducibility.md). The offset is measured before averaging trajectories.


Erase a position and nominate a different one whose gain may have changed amongst the displayed possibilities. Disclose both addresses. Everywhere else keep unit gains with the sign known. A common linear decoder over the integers must annihilate the unknown position. Subtract the equations for two distinct gains and use that this coordinate functional is nonzero on the free population. Thus the exact task is integer reconstruction after **any two deletions**. Ignoring the uncertain reading suffices if those deletions are correctable. Even identifying the gain could be impossible on an input annihilating that coordinate. A gain hidden across *all* readings would conceal the sign of the entire nonzero population. This is a different contract.

## Fresh purchase

The rank $r$ is 5 or 14. For $n$ positions use a basis of the $n-r$ mod-two check relations as rows of a check matrix. Its columns must be distinct and nonzero. A weight-one or weight-two vector in its kernel would give a nonzero binary population supported on the deleted positions. Thus $n\le 2^{n-r}-1$ forces $n\ge9$ or $n\ge19$. The coordinate lattice is primitive, also witnessed by the square minors below. The bound allows repeated purchases.

Number the representatives containing 0 in lexicographic order, starting at **zero**. Take $0,\ldots,8$ on six sites. On eight take

$$
 \{1,\ldots,8\}\ \cup\ \{19\}\ \cup\ \{21,\ldots,30\}.
$$

Every surviving list contains a unimodular basis. The [witness file](../artifacts/campaign60/middle.json) records indices within each list, the pairs of deletions covered and the resulting peak. The verifier uses a floating-point proposal for speed. It certifies each selected inverse by both integral matrix products and checks coverage of all 36 and 171 pairs. The resulting coefficient peaks of 1 and 3 are upper bounds for this particular choice of inverses.


## Retained purchase

The fifteen old readings indexed by the edges of $0,1,7,5,2$ and pairs in $3,4,6$ have one relation with coefficients $\pm1$. In lexicographic order normalize the first fourteen signs so that the last reading is their sum. Each new coordinate has a vector of fourteen signed coefficients on this basis. Append zero at position fifteen. When old positions $a,b$ vanish, the surviving relation leaves one unknown. Its coefficient in the supplement, up to sign, is the difference of entries $a,b$. This includes loss of the fifteenth.

Each supplement therefore cuts apart some of the 105 pairs modulo two. The 35 available binary cuts have sizes 14, 44 and 54. The exact test unions the bit sets for **all** $\binom{35}5=324632$ choices, including purchases of previously installed coordinates. No five suffice. Repeated cuts do not help, as any smaller choice extends to five. Six suffice, at indices

$$
 2,\ 6,\ 9,\ 18,\ 21,\ 26.
$$

For every pair the [table](../artifacts/campaign60/middle.json) names a supplement whose difference is literally $1$ or $-1$. A loss hitting a supplement leaves at least fourteen old readings. This proves sharpness integrally. It also gives a response to [the signed 72-reading trade](campaign60_joint.md). After the first repair relation is available, a second failure asks which **pairs of coefficients** can still be separated. The charge depends on the still-purchasable instruments. Any transfer to geometric cycles requires an integral map of the lattices. The calculation uses the reference noncrossing lattice alone.
