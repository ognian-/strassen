# LXI · Which loss erases the factor of two?

[Overview](campaign61_ruler.md) · [Prediction](sixtyone/ruler.md) · [Explicit lifts and representatives](sixtyone/rulercm.py) · [Archive](../artifacts/campaign61/rulercm.json) · [Independent divisor expansion](../test_composition61_rulerpanel.py)

**The integer advantage survives a lost physical reading and both proposed changes of lift. It disappears on losing even one allowed nonconstant harmonic instead.** These conclusions use the same eight elliptic legs and the same common installation at the last date. The last condition removes a synthesis character, a different intervention from erasure of an address.

## Three specified lifts

Use [LVII's common installation](campaign57_jointlifts.md) on the square CM elliptic product $C^8$ with signs $s=(+,+,+,+,-,-,-,-)$. Thus $U+iV=\prod(a_i-i s_i b_i)$, and each quarter turn sends $a\mapsto-b,b\mapsto a$. A signed positive turn on the measured plane sends $U\mapsto V,V\mapsto-U$. Three disjoint reference quartets turn independently by $G=(\mathbb Z/4)^3$. Each reference slot is a four-subset. Integral algebraic analysis rows on the plane have both entries divisible by $M=16$ by the [CM pairing calculation](campaign54_hodge.md). The reference choices, analysis rows on the plane and synthesis cohomology columns must be common to every lift still possible. As before, geometric representatives may be chosen for each lift, with no assertion of a single chain on all quotient varieties.

Number sites from zero and encode binary columns by their eight-bit masks, site zero least significant. A lift of an odd mask uses its indicator vector and adds either zero or two on site zero to make its signed turn one modulo four. Use base masks $(1,31,16)$. The two alternatives separately change the **first** mask by XOR with 63 or 78. They have the same total character. At the second date retain both the old and the first changed lift. At the third retain all three possibilities. This is a sequence of uncertainty sets, without assuming the two alternative placements are composed at the endpoint.

Let $H$ span the all-ones vector and the differences still possible, $T=H+\operatorname{im} L_0$ modulo two. For a pairing between the positive and negative legs let $\pi$ add the two bits in each pair. The effective ranks of unrestricted and single-pairing constructions are $\dim(T/H)$ and $\dim(\pi T/\pi H)$. By [LIX](campaign59_middle.md#an-eight-leg-failure-of-the-best-single-pairing) a single pairing of the legs has price $16\cdot 2^{6-r}$ at paired rank $r$. The same expression at unrestricted rank is a lower bound for any common synthesis. Keeping all columns in the measured plane costs 512.

| Lifts still possible | $\lvert H\rvert$ | $\lvert T\rvert$ | Matching counts at ranks 1, 2, 3 | Best one pairing | All integral synthesis |
|---|---:|---:|---|---:|---:|
|Base|2|16|0, 6, 18|128|128|
|Base and first change|4|32|0, 12, 12|128|128|
|All three|8|64|0, 24, 0|256|128|

The [data](../artifacts/campaign61/rulercm.json) include all three lifts modulo four and a constructive common witness. The rank calculation evaluates all 24 matchings separately at each date. The second uncertainty removes the last pairing of effective rank three, even though unrestricted rank stays three.

## An actual column and its geometric terms

Take the [LIX tags](campaign59_middle.md#an-eight-leg-failure-of-the-best-single-pairing) in site order,
$$
 0000,\ 1110,\ 1101,\ 1111,\ 0100,\ 1000,\ 1100,\ 1100.
$$
Write $A,B,C,D$ for the four columns. On an even word $S$ let $a,b,c,d$ denote their signs, for example $a=(-1)^{A\cdot S}$. Then
$$
 f(S)=\frac{1+a+b-ab(c+d+cd)}4
     =\mathbf1_{a=b=1}-ab\,\mathbf1_{c=d=1}.
$$
Use $W_S=U_S f(S)$ on even words, zero elsewhere, with $U_S=(-1)^{|S|/2+|S\cap\{4,5,6,7\}|}$. There are 48 nonzero entries, each a sign. The [program](sixtyone/rulercm.py) checks all odd infinitesimal rotation equations and all 128 even translation sums. The three nonzero translations on the last quotient are the base-column pairwise differences. Each four-term sum of $f$ is one.

We also construct $W$ from **24 signed products of integral cross divisors**. Each record gives a coefficient, oriented contrasts $a_i b_j-b_i a_j$ and dot products $a_i a_j+b_i b_j$ on disjoint pairs. These are tensor coordinates in increasing leg order. When multiplying in cohomology include the sign for restoring that order from the listed pairs. They are actual divisor classes up to sign by the graph and diagonal construction in [LIV](campaign54_hodge.md). The maximum absolute coefficient in this expansion is four. No minimality is claimed for its length or height.

To obtain the expansion take a surviving word with fewest $b$ factors and largest mask at that level. By the unsigned deletion basis its selected positions can be paired to distinct earlier unselected ones. Use contrasts on those pairs and dot products on the rest. The leading coefficient is one. Subtract the required multiple and continue, increasing level only after the whole level is gone. This is the [LIX integral elimination](campaign59_middle.md#why-the-incidence-kernel-supplies-the-missing-representatives) on the explicit column. The independent test expands all products back to all 256 entries.

On a free orbit place the row $16(1,0)$ and synthesis column $W$ at the origin. At $g=(g_1,g_2,g_3)$ the row cycles through $16(1,0),16(0,1),16(-1,0),16(0,-1)$ by the sum of the turns. Apply the elliptic action to $W$. Every column agrees for all three lifts and the sum of their outer products with the rows returns exactly $128U,128V$. The replay applies the signed permutations directly on each basis word, including the odd ones. This supplies attainment independently of the rank lower bound.

## Physical erasure

An orbit of 64 positions uses one member from each of the three quartets and one fixed label. The analysis value at $g+2e_1$ is the negative of that at $g$, and the transported synthesis column also changes sign. After one announced erasure restore the missing scalar by negating the surviving opposite reading before applying the original decoder. This uses one adaptive linear repair and preserves the 128 multiplier. The program checks all 64 opposite pairs. If no repair is allowed before synthesis and the only operation is permanent deletion, no fixed nonzero return can agree with its own single-deletion return for every address. Each outer product would have to vanish.

A stricter experiment requires whole undamaged equivariant orbits after the erasure and allows the selection of which orbit to use. It costs **128 physical slots** to protect the same multiplier. A nonzero analysis slot has trivial stabilizer since the stabilizer splits over the three reference quartets and every nonidentity power in one quartet rotates the plane nontrivially. Thus every useful orbit has 64 positions, and two are necessary. Install the original orbit and a second one selecting an adjacent pair in the first quartet and one site in each other quartet. Both are free and disjoint. Use whichever survived. This requires an address-dependent choice, common across elliptic lifts. Slot counts and multipliers measure different resources.

## Removing a character instead

Fix all three lifts and delete a whole conjugate frequency from the permitted synthesis on **every** orbit. This means its signed eigenword pair is excluded even when a different generator presentation is chosen. It is stable under every allowed transport. On the even part divided by $U_S$, the balanced characters killing $H$, modulo complement, are exactly
$$
 1,\ a,\ b,\ abc,\ abd,\ abcd .
$$
The test enumerates the sixteen combinations of the four tag columns, comparing the number of positive and negative sites flipped. Here $T_0/H$, with $T_0$ the even part of $T$, is the two-dimensional translation space changing $a,b$ and preserving $c,d$.

The [LIX norm criterion](campaign59_middle.md#a-criterion-for-arbitrary-lifts) says the least multiplier is $128$ times the least positive constant obtainable as the sum of an integer-valued table over each four-element translation fiber. It carries over to the restricted list because selecting even coordinates and taking translates preserve the retained frequencies. Necessity follows by projecting an arbitrary installed return on $U$ to those coordinates and grouping the turns in opposite pairs. Sufficiency uses the same integral expansion and free orbit as above.

For clarity, suppose the table sums to one. At fixed $c,d$ the other three Walsh sums on the $a,b$ square are odd. Their product is one modulo four. Indeed each sum equals one minus twice the table mass on a negative half, and every nonidentity corner is in two negative halves. Deleting $a$ or $b$ makes one sum identically zero. Deleting any of $abc,abd,abcd$ leaves at most two of $c,d,cd$ in the third sum, whereas the first two sums are constant in $c,d$. Some simultaneous sign change of $c,d$ negates both remaining characters in that third sum. This reverses an odd product that was required to equal one modulo four. The obstruction applies to every admissible table. Conversely $(1+a)/2$ or $(1+b)/2$ uses one surviving direction and sums to two. The exact least multiplier after losing **any one nonconstant synthesis frequency** is therefore 256. Deleting the constant instead makes any positive return impossible.

This brings the arithmetic distinction back to [the cone and the 36 readings](campaign61_rulerpanel.md). A unit relation between positions can repair a physically lost scalar. It says nothing about a prohibited frequency or about the Smith index of the surviving map. The next comparison is to erase one of the 24 geometric product types while allowing all other integral decompositions. A missing term of one expansion does not yet certify a missing frequency.
