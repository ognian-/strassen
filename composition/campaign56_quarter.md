# Campaign LVI · When three marked turns cost eight or thirty-two

[Prediction](fiftysix/measurement_protocol.md) · [Square CM product](campaign54_hodge.md#proposition) · [Two labels](campaign55_twolabels.md) · [Calculation](fiftysix/quarter.py) · [Evidence](../artifacts/campaign56/quarter.json) · [Tests](../test_composition56_quarter.py)

On the rank-two CM sector a single effective turn can hide many labelled turns. **Every number $k$ of independently moving elliptic labels costs a factor $2^k$ above the static multiplier, or $2^{2k-1}$ if the synthesis columns must stay in the target.** The reference has $k$ disjoint independently moving quartets and enough fixed labels. Only one label on each elliptic coordinate is moved. At least $k$ slots must fit in the reference degree. Sharing the lift can remove the additional cost altogether.

## Independent turns

Take the [earlier integral cycles](campaign54_cm.md#shared-installations-and-minimum-representatives) on the square elliptic product $X=C^{2p}$. Write $s_j=(-1)^{j+1}$, $\beta=\prod_j(a_j-i s_j b_j)=U+iV$, $P=\mathbb ZU+\mathbb ZV$ and $M=2^p$. Number factors starting at one. On moved factor $j$ the quarter turn $g_j$ sends $a\mapsto-b,b\mapsto a$. On $P$ it acts by $J^{s_j}$, where $JU=V,JV=-U$. The free base cover is the fourth-power map on $k$ copies of the punctured line. Use its independent deck generators on the selected elliptic factors and separately on the $k$ labelled quartets of projective lines. Require an integral correspondence through degree-$p$ point slots of this reference returning the same positive multiple on every fibre.

The earlier Hodge pairing implies each analysis row is divisible by $M$. A nonzero row needs trivial stabilizer on each quartet since no nontrivial power of $J$ fixes a nonzero row. The stabilizers are products. If $p<k$ there are no such rows. Otherwise each contributing orbit has $4^k$ elements. Project to one degree-one leg per elliptic factor. Each independent square negates both the row and this part of the output. The resulting repeated terms force divisibility by $2^k M$. If the columns must lie in $P$, all $4^k/2$ elements giving the same turn modulo two give identical terms, forcing $2^{2k-1}M$. The unit minor of $P$ in the full coordinate lattice makes both divisibilities literal. Translates of $U$ and the $M U^*$ probe on one free orbit attain the latter multiplier.

### A smaller multiplier by changing the matching

For $k\le p$, pair each moved leg with an unmoved one of opposite sign. Exactly the right number of partners is available since at most $p$ legs moved. Pair the remainder by opposite sign. Order exterior products with the sign giving positive all-$a$ coefficient. On a moved pair write $R_j=aa+bb$ for the cross divisor. Then
\[
 R_j+i s_j g_j R_j=(a-i s_j b)_j(a+i s_j b)_{\rm partner}.
\]
Use $W_0=\prod R_j$ on these $k$ pairs, $\beta'$ the remaining complex product. Choose one moved leg $h$. Install the integral column
\[
 W=\Re\big((W_0+i s_h g_h W_0)\beta'\big).
\]
All terms are cross divisors from graphs and diagonals with their coordinate faces removed, or actual translates. Use one label from each quartet and $p-k$ fixed labels, translating the column and the original $M U^*$ probe around this free orbit.

Indeed let $K$ be the kernel of the total turn $\chi(u)=\sum_j s_j u_j\bmod 4$. Its parities are exactly the even subsets $A$ of the moved legs. Each has $2^{k-1}$ lifts. On the projected tensors every lift acts by $(-1)^{\sum_{j\in A}s_j/2}\prod_{j\in A}g_j$. This coefficient is $i^{|A|}\prod_{j\in A}s_j$. Summing the translates of $W_0$ over $K$ therefore gives $2^{k-1}$ times the real part of the moved complex product. Applying $s_h g_h$ gives its imaginary part. Thus $\sum_{g\in K}gW=2^{k-1} U$. Summing the remaining four translates against the corresponding rows returns $2^k M I$. A free orbit descends by taking the union of translates with the given multiplicities, with no division on the quotient. This gives the predicted $8M$ and $32M$ at $k=3$ also when those three legs have the same eigenform sign.

## One meridian and its reverse

Let a single fourth-root lift act on the elliptic factors with the windings below. It moves one reference quartet by the resulting total turn and fixes all other slots. Permit at least two fixed degree-$p$ slots when needed. Use the first two or three elliptic factors and $p\ge2$.

| Windings | Effective order | Minimum, also for synthesis in $P$ |
|---|---:|---:|
| $(1,1)$ | 1 | $M$ |
| $(1,-1)$ | 2 | $2M$ |
| $(1,0)$ | 4 | $2M$ |
| $(1,1,1)$ or $(1,-1,1)$ | 4 | $2M$ |

At order one, simultaneous rotation of the first factor pair preserves the diagonal, the graph of $i$ and the two coordinate faces. Hence both probes and the two synthesis representatives descend to fixed slots. Reversing the second winding makes both coordinates change sign. A contributing slot must move. Each pair of slots now gives twice an integral term. Use two orbits of size two with one label from the quartet and $p-1$ fixed labels. The square rotates both elliptic factors by the common half turn, preserving the same divisor representatives. The two orbits carry the two target columns and their respective probes. At order four use a single orbit as in the one-loop construction, where an opposite pair gives the lower bound. Keeping the two lifts independent costs $4M$ or $8M$ instead. This is a calculation with specified meridian windings. It does not identify a general braid action with its winding numbers. A new comparison should keep the reference permutations fixed when testing two pure histories of equal windings.

## Three varying areas on the projective product

There is a separate three-label transport law for the [primitive lattice](campaign55_twolabels.md#two-areas-on-the-reference-product) of $(\mathbb P^1)^{2p}$, $p\ge3$. At reduced rational areas $a_i/b_i>0$ the specified diagonal synthesis $D$ scales the row with selected moved indices $S$ by $w_S=\prod_{i\in S}a_i\prod_{i\notin S}b_i$. Define
\[
 d_i=\gcd(w_{\{i\}},w_{\{i\}^c}),\quad
 l=\gcd_i d_i,\qquad
 h=\mathop{\rm lcm}_{i<j}\gcd(d_i,d_j).
\]
The quotient of the saturated image by the prescribed integral image is
\[
   (\mathbb Z/l\oplus\mathbb Z/h)^m,\qquad
   m=\binom{2p-3}{p-2}-\binom{2p-3}{p-3}.
\]
Thus $h$ is the least multiplier of the integral return, attainable by splitting the saturated lattice as in LV. A single equal area $a/b$ repeated on all three gives $l=h=ab$. The areas $(2/3,4/5,8/7)$ give $l=2,h=4$.

**Proof.** Write $x_S$ for the remaining coordinates of a rational primitive vector $x$ with $Dx$ integral. Complementation preserves coordinates up to $(-1)^p$. Hence $d_i x_{\{i\}^c}$ and $\gcd(w_\varnothing,w_{123})x_{123}$ are integral. Deletion on the old legs sends each double component to $-x_{123}$. The gcd of all eight weights is one. Thus $x_{123}$ is integral. It is primitive under deletion, and lifts integrally by pairing the three free labels in each partial matching with the three new ones. Subtract this lift. Now both extreme components vanish.

The double components $y_i=x_{\{i\}^c}$ belong to the old degree-$(p-2)$ primitive space and sum to zero. This last assertion follows by complementation from the empty-component deletion equation. Conversely any such triple works with the prescribed complementary entries. To see the single-component equations, for old primitive $y$ let $C$ denote complementation. Then $\partial Cy=(-1)^{p-2}y$. On a product of $p-2$ disjoint differences, complementation gives that signed product times the unique unused label and deletion removes it. These products span by the partial matching basis. Thus $\partial x_{\{i\}}=y_i$, as required.

In each integral primitive coordinate there remains the kernel of addition $\bigoplus_i(\tfrac1{d_i}\mathbb Z/\mathbb Z)\to\mathbb Q/\mathbb Z$. Any residue triple summing to zero lifts to one summing literally to zero by adjusting an integer. In every primary component solve for the coordinate of largest order. The other two are freely chosen. Combining the least and middle exponents gives $l,h$ as above. The proof uses the prescribed diagonal correspondence. Replacing it by a free choice of basis changes the question.

**Checks and reverse test.** The [archive](../artifacts/campaign56/quarter.json) uses every distinct set of moving legs at $p=2,3$, plus the initial, all-odd and all-even choices at $p=4$. It evaluates the whole composite including coordinates outside $P$, tests the shared lifts through $p=5$ and takes direct Smith forms at six area choices through $p=5$. Next pick a common lift with equal effective action but with both changed factors carrying the same complex sign. Test whether a fixed-slot representative still exists at multiplier $M$. A doubled pairing ideal would distinguish geometries even when the displayed monodromies coincide.
