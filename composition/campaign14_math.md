# Campaign XIV · Direction records, product clocks and restricted unions

19 December 2026 · [Campaign and reproduction](campaign14.md) · [Direction-copying contribution](campaign14_wires.md) · [Original tensors](campaign13_labels.md) · [Tests](../test_composition14.py)

**On the full direction grid, even a decoder that must keep every direction word attached to its original external record attains the unrestricted separate-site cost.** The same holds for any mixture of unmarked grids and balanced bipartitions. For unequal group sizes, retaining the record can be expensive. The results below distinguish the original three-site conversion from the fused two-site problem throughout.

## G. Direction copying

### The control and the model

The [independent checker](wire_powers.py) replays the submitted higher-difference construction, including integer inverses, all 233,928 output slots for one and two copies over the stated allowances, six prime grids and the central fused comparison through 40 copies. The [audit](../artifacts/campaign14/audit.json) checks agreement with the archived pilot. The higher differences and original unmarked power formulas are from the supplied follow-up. The [assessment](campaign14_wires.md#3-additional-consequence-for-every-retained-partition) proves the separate-site extension to arbitrary retained partitions.

Use the 36 directions $(a,d)\in(\mathbb F_7^\times)^2$, represented by 1 through 6, and the six levels 0 through 5. At $X$ retain a partition group, at $Y$ the full direction and at $Z$ the level. The target also copies the direction to $X$. Allow one identity wire of dimension $s$ on $XY$, maps integral at seven, and **one scalar** $7^b$ multiplying the entire target. Inside a site all copies may mix. Fusion allows $YZ$ to act jointly. The separate cost can be attained with integer entries.

For a partition let $g$ count Smith valuations on the level-zero slice and $A$ count them on the full packet. Write $B=36+180t$ for the target packet. Denote the cumulative coefficients of $P^n$ through degree $k$ by $C_P(n,k)$. Then
$$
 s_{\rm sep}(n,b)=\left\lceil\frac{36^n}{C_g(n,b)}\right\rceil,\qquad
 s_{\rm fused}(n,b)=\max_{0\le j\le n}
 \left\lceil\frac{C_B(n,j)}{C_A(n,b+j)}\right\rceil.
$$
For mixed copies take products of the appropriate polynomials. Necessity follows by counting generators modulo powers of seven. Attainment uses the common zero-level factor for separate maps, and sorted exponent matching after fusion.

### All bipartitions and five balanced profiles

[Enumeration and independent Smith checks](fourteen/wires.py) · [Shapes, masks and costs](../artifacts/campaign14/wires.json)

Write $R_t(S)$ for the rank over $\mathbb F_7$ of evaluations on $S$ of monomials $a^i d^j$ with $0\le i,j\le5$ and $i+j\le t$. In normalized coordinates the level-$h$ block is the direction evaluation matrix in the Newton basis, with row $ij$ multiplied by
$$
 7^{w_{ijh}},\qquad w_{ijh}=\left\lceil(i+j+h)/6\right\rceil .
$$
The Newton rows are $\binom{a-1}{i}\binom{d-1}{j}$, so give the same degree filtration modulo seven. At zero level the constant row is a unit. Pivot on it and divide the remaining rows by seven. The rank gained is $R_6(S)-1$. All valuations are at most two because scaling to a common 49 gives the full evaluation matrix times 49. Thus each nonempty group contributes $(1,R_6(S)-1,|S|-R_6(S))$.

Two elementary facts give a complete finite classification.

1. With $D_t=R_t(\text{grid})$ and $0\le t\le9$,
   $$
   R_t(S^c)=D_t-|S|+R_{9-t}(S).
   $$
   The annihilator of the degree-$t$ space on the full grid is the degree-$(9-t)$ space multiplied by $ad$. The sums of powers in each variable vanish unless both exponents are multiples of six. After the extra $ad$ both are positive and their sum is at most eleven. Dimensions agree by rotating the exponent square. Restricting the first space to $S^c$ loses the dimension of its subspace supported on $S$, which is $|S|-R_{9-t}(S)$.
2. Scan monomials by graded lexicographic order, keeping an evaluation precisely when it increases rank. Rejected monomials have rejected multiples, by multiplying the dependence and reducing sixth powers to one. The kept cells form a lower set in the six-by-six square of cardinality $|S|$, and its counts through degree $t$ give $R_t(S)$. Conversely take the corresponding lower set of grid points in coordinates starting at one. Triangular Newton evaluation realizes those ranks. Its complement rotates to a lower set under $(a,d)\mapsto(7-a,7-d)$, preserving total degree.

The archive lists each attainable zero profile with a witness for every smaller half size 1 through 18. There are $\binom{12}{6}=924$ shapes including the two trivial ones. Exactly 58 have area 18. Every balanced half has $R_7=18$. At positive level $h$ the packet contributes $R_{6-h}(S)$ valuations at most one, by dividing by seven. Since $12-h\ge7$, scaling the rows through that degree to 49 gives full column rank after removing the 49. No exponent exceeds two. Summing over levels gives $\sum_{t=1}^6 R_t(S)$ valuations at most one per half, including the unit.

| Zero profile $g$ | Full packet $A$ | Lower-set heights of one witness | Shapes | Separate rate at $1/2$ | Fused rate at $1/2$ |
|---|---|---|---:|---:|---:|
| 2, 32, 2 | 2, 122, 92 | 6,6,6,0,0,0 | 2 | 1.16713 | 0.32660 |
| 2, 34, 0 | 2, 130, 84 | 6,6,5,1,0,0 | 2 | 1.12619 | 0.27434 |
| 2, 34, 0 | 2, 134, 80 | 6,6,4,2,0,0 | 24 | 1.12619 | 0.24947 |
| 2, 34, 0 | 2, 136, 78 | 6,5,4,3,0,0 | 10 | 1.12619 | 0.23733 |
| 2, 34, 0 | 2, 138, 76 | 6,5,4,2,1,0 | 20 | 1.12619 | 0.22537 |

Entries give coefficients in increasing valuation order. The shape counts describe rank witnesses. Many different partitions can have the same shape. Direct integer filtration verifies one example per row. The strips belong to the first row and the checkerboard to the last. For two strip copies across $b=0,\ldots,4$ the separate answers are $324,10,2,2,1$, versus $324,3,1,1,1$ after fusion.

### Exactly thirty exceptional balanced splits

A balanced split needs two separate states at $n=b=1$ precisely when one half has $R_6<18$. By complement duality this means a nonzero polynomial of total degree at most three vanishes throughout the other half. Suppose it contains $s$ whole vertical lines. Each supplies a linear factor, so its number of zeros is at most $6s+(6-s)(3-s)$. Attaining 18 forces $s=3$ or $s=0$.

For $s=0$ each of the six columns has exactly three distinct nonzero roots. The polynomial is monic in $d$ after scaling. The three lower coefficients in descending order have degrees at most 1, 2 and 3 in $a$. Enumerate the twenty possible root triples in each column. Retain an extension precisely when the new second, third and fourth forward differences of the respective coefficients vanish wherever defined. These tests are sufficient by Newton interpolation at six distinct points. This finite enumeration and the vertical case give exactly the following unoriented splits.

* Choose three values of $a$ and their complement.
* Choose three values of $d$ and their complement.
* Choose three values of $d/a$ in the field and their complement.

Each family contributes $\binom63/2=10$. The checker compares the full mask lists, taking the half containing $(1,1)$, and recomputes all thirty zero slices. The remaining 4,537,567,620 balanced splits cost one state at this allowance. All balanced splits cost one after fusion at this allowance.

### When the original direction must survive

[Wire assignments](../artifacts/campaign14/records.json) · [Construction and replay](fourteen/records.cpp)

Make the extra constraint precise. For each original direction word $K$ and wire label $\ell$, $Y$ sends $[K,\ell]$ to a scalar multiple of $[K]$. Require the decoder to work even with an untouched, arbitrary auxiliary vector $e_K$ attached to each summand of that direction. No direction change is allowed at $Y$. The constructions below use a selector at $Y$ and the identity at $Z$.

**Theorem.** For any product of unmarked grids and balanced bipartitions the minimum under this constraint equals the unrestricted separate minimum at every $b$. For arbitrary partitions at $b=0$ it equals the product of the largest group sizes.

**A lower bound with records.** For any subset of direction words, turn off the other records and contract the zero level. Modulo $7^{b+1}$ the number of selected directions cannot exceed $s$ times the number of usable Smith factors of the zero slice restricted to those columns. This is the generator argument on a smaller source and target. Taking all directions recovers the unrestricted bound. At zero allowance take a single largest group word, which has just one unit. Conversely assign distinct labels within each group word and reuse the labels across groups. At $X$ the retained group and wire determine the direction, and the constant Newton row supplies every level with its required exponent.

**Independent colours.** For a general allowance take the direction evaluation rows of summed zero-level weight at most $b$, on their respective group blocks. Call this matrix modulo seven $E$. Let $N$ be the cumulative coefficient of the product of the zero profiles and $M=36^n$. We show $E$ has a random column basis in which each column has inclusion probability $N/M$.

* On the unmarked grid choose a nested basis of columns for the row filtrations at costs 0, 1 and 2, extending at each step. A uniformly random multiplicative translation of both coordinates preserves all ranks by the monomial description. It acts transitively on the columns.
* On a balanced group, any ordering gives nested bases by taking prefixes of lengths $1,R_6,18$. The only case needing proof is $R_6=17$. The unique dependence is supported on all 18 columns. By duality it is the restriction of $ad$ times a cubic vanishing on the opposite half. The zero count above leaves no further zeros. All 1,080 single-column removals on the exceptional halves are also checked directly. Use independent uniform orders on both groups, whose prefix lengths agree at each cost.
* For products, give a column its first basis cost in each factor. Retain tuples of total cost at most $b$. To see independence, in each factor choose rows in the evaluation span at cost $j$ dual to the entire prefix through $j$, for columns first entering at $j$. Their tensor products are triangular on the chosen tuples ordered by summed cost. Indeed a different tuple of no larger total cost must differ in at least one coordinate of no greater cost. The row space has dimension at most $N$ by choosing a filtered row basis in every factor. This proves equality. Independent choices of the factor orders or translates give the stated uniform marginal.

Consequently any column set $S$ satisfies $\operatorname{rank} E_S\ge N|S|/M$ by averaging its intersection with a basis. For $s=\lceil M/N\rceil$ this implies $|S|\le s\operatorname{rank} E_S$.

Here is a short proof that the columns can be coloured with $s$ colours, each independent. Start with a maximum partial colouring. If any column is uncoloured, allow exchanges that insert an uncoloured column into a colour and release a member of its fundamental circuit. Let $S$ be all columns that can be uncoloured in reachable configurations. In every reachable configuration an uncoloured column lies in the span of each colour, by maximality. Every member of the resulting circuit belongs to $S$ by one exchange. Hence each exchange preserves the span of the $S$ members of the affected colour. These spans therefore contain every column that can ever be uncoloured. Each colour has exactly $\operatorname{rank} E_S$ members in $S$, leaving at least one more in $S$, a contradiction.

**Integer decoder.** Select the matching colour at $Y$. Apply the pilot's level basis and normalized $X$ coordinates while leaving direction columns untouched. For each level word $H$ and retained row $R$ raise its exponent from $w(R,H)$ to $b+q(H)$. This uses a nonnegative difference because $w(R,H)\le d(R)+q(H)$. On a colour the retained evaluation matrix has a unit maximal minor at seven. Its inverse on that minor gives the required direction marking. Different levels occupy disjoint $X$ rows. Undo the marked basis changes, so the two level changes cancel at $Z$.

For integer entries first multiply this decoder by its minor determinant, prime to seven. Full Newton interpolation on the same colour, raising all rows uniformly to the target exponent plus $2n$, gives a second integer solution scaled by $7^{2n}$. A Bézout combination at $X$ removes both multipliers. This can be done separately for each wire label with the same $Y$ selector. Every contribution keeps its own record.

The program constructs colours at all one- and two-copy allowances on the unmarked grid. It rechecks independence using ordinary monomials and reversed order after constructing the assignments with Newton rows. At $(n,b)=(2,1)$ the 26 colours contain 46 to 51 directions each. At $(2,2)$ two colours each contain 648.

**Uneven control.** Split off $(1,1)$ alone. The zero profile is $(2,25,9)$. The unrestricted one-copy costs for $b=0,1,2$ are $18,2,1$. With records the answers are $35,2,1$. For the middle upper bound take the checkerboard colours on the remaining 35 points and place the singleton in either colour within its own block. The archive checks both ranks. Repeating the zero-allowance case gives a gap of $35^n$ versus $18^n$.

### The entire rate curve

[Rate calculation](fourteen/rates.py) · [Exact finite costs and numerical optimizers](../artifacts/campaign14/rates.json)

![Separate and fused wire costs on the unmarked grid and five balanced profiles](../artifacts/campaign14/rates.svg)

For a fixed source let $b=\lfloor\alpha n\rfloor$, $\alpha\ge0$. The limiting logarithmic costs in bits per copy are
$$
 \begin{aligned}
 r_{\rm sep}(\alpha)&=\sup_{0<t\le1}\left(\log_2\frac{36}{g(t)}+\alpha\log_2 t\right),\\
 r_{\rm fused}(\alpha)&=\sup_{0<t\le1}\left(\log_2\frac{B(t)}{A(t)}+\alpha\log_2 t\right).
 \end{aligned}
$$
This applies to the unmarked grid and each retained partition. At $\alpha=0$ include the limit at zero. The variable $t=7^{-\lambda}$ identifies the second objective with a two-site log-mass gap less the scalar cost, in bits. The first uses the zero slice. These formulas follow from the conversion problem and do not require uniqueness of a three-site ATG functional.

**Proof.** For $P(t)=\sum p_i t^i$ with $p_0>0$ the cumulative coefficient exponent at budget $xn$ is
$$
 F_P(x)=\inf_{0<t\le1}\big(\log_2 P(t)-x\log_2t\big).
$$
Indeed $C_P(n,\lfloor nx\rfloor)t^{\lfloor nx\rfloor}\le P(t)^n$. For the reverse bound use a multinomial term with frequencies $p_i t^i/P(t)$ tilted to mean $x$, or the unweighted frequencies once $x$ reaches the ordinary mean. At $x=0$ take the constant term. Round all positive-degree counts down and put the remainder at zero. The budget holds, and Stirling's formula and continuity of entropy on the fixed finite simplex give an error $o(n)$ in the logarithm uniformly in the budget. The floors cost $o(n)$ as well.

The separate formula follows immediately. In the fused formula put $j/n=\beta$. Uniformity and continuity give the limiting supremum of $F_B(\beta)-F_A(\alpha+\beta)$ over $0\le\beta\le1$. This supremum is nonnegative by taking $\beta=1$, and ceilings do not change the rate. Substitute the negative infimum for $-F_A$ and interchange the two suprema. For fixed $t$, the supremum of $F_B(\beta)+\beta\log_2 t$ equals $\log_2 B(t)$, attained at the tilted mean of $B$. This gives the second formula.

For the unmarked grid take $g=1+25t+10t^2$ and $A=1+80t+125t^2+10t^3$. The separate rate first reaches zero at the mean $g'(1)/g(1)=5/4$. The fused threshold is **$5/6$**. With $D=1+5t$,
$$
 5AD-6t(A'D-AD')=(1-t)(5-20t+1105t^2+350t^3).
$$
The cubic is positive on $[0,1]$ by completing the square in the quadratic part. At $\alpha=5/6$ the fused objective increases to zero. At smaller allowances its derivative at one is negative, so a positive value occurs. For $0<\alpha<5/6$ the fused maximum lies inside the interval and $A-gD=10t(1-t)(5+4t)>0$ there. Thus the separate rate strictly exceeds the fused rate for **every** $0<\alpha<5/4$.

| Allowance per copy | Separate bits | Fused bits |
|---:|---:|---:|
| 0 | 5.169925 | 5.169925 |
| 1/4 | 3.195781 | 2.806838 |
| 1/2 | 1.836886 | 1.089085 |
| 0.69 | 1.040306 | 0.104617 |
| 0.70 | 1.003895 | 0.085718 |
| 5/6 | 0.574808 | 0 |
| 1 | 0.200703 | 0 |
| 5/4 | 0 | 0 |

At one the separate optimizer $t=1/\sqrt{10}$ recovers $\log_2(36/(25+2\sqrt{10}))$. Numerically two local maxima exchange order between 0.6906 and 0.6907 in the fused optimization. The code checks the endpoint and stationary candidates instead of assuming unimodality. The decimals and crossover bracket are numerical. The archive has all integer allowances through $2n$ at lengths 1, 2, 10, 40, 120 and 240 for all six profiles.

| Copies | Separate at $b=n$ | Fused at $b=n$ |
|---:|---:|---:|
| 1 | 2 | 2 |
| 2 | 2 | 2 |
| 10 | 11 | 2 |
| 40 | 1,323 | 2 |
| 120 | 152,339,118 | 2 |
| 240 | 3,804,517,893,494,556 | 2 |

A zero rate allows any subexponential cost. The exact two-state result here uses the [matching and one-state obstruction](campaign14_wires.md#why-the-proof-works). At $b=n$ some source exponents reach $3n$ while the target ends at $2n$, so a single state fails.

## F. Moving the short duals

[Section changes](fourteen/digits.py) · [Checks](../artifacts/campaign14/digits.json) · [Original certificates](../artifacts/campaign13/digits.json)

At centre 3,085,553 take the two distinct 44-loop lists represented by deleted component pairs $(14,78)$ and $(70,78)$. The ten- and nine-row combinations in XIII use bases 2, 4, 8, 10, 12 and 16. The full flag dimensions through moduli 2, 4, 8 and 16 are $23,23,23,24$.

At each endpoint give the root coordinate zero and write $e_a$ for a nonroot component. A new loop from $a$ back along $b$ has old coordinates $e_a-e_b$. Exchanging the two representatives of a component leaves the observations invariant by the symmetry of the two increments. Let $P$ have the new loop columns in old coordinates. Every row changes by right multiplication by $P$. The same marked integer combination therefore still divides by eight with functional $fP$ modulo two. Change the test direction by $P^{-1}$, computed by expressing the old loops in the new basis. Its pairing with the functional and its annihilation of the previous flag are preserved. This argument covers all such section changes.

Per list replay the original, every single representative swap on active components, every new root and 32 seeded joint permutations and swaps. Check the integer rows before division and recompute the flags. The two endpoint marking controls retain killed ranks 10 and 14 across all checks.

| Representative deletions | Trials | Transported detections | Missed with old direction |
|---|---:|---:|---:|
| 14, 78 | 159 | 159 | 27 |
| 70, 78 | 159 | 159 | 26 |

The stale errors comprise two root changes in each list and 25 and 24 mixed changes respectively. Single representative swaps alone lose nothing.

## G. Learning additional RDIC rows

[Learning and held-out verification](fourteen/rdic.py) · [Certificates and queries](../artifacts/campaign14/rdic.json)

Start with [XIII's libraries](campaign13_math.md#g-predicting-a-four-way-lift-failure) for four centres at moduli four and eight. In archived order, take each of the 538 missed failures. If no newly added certificate already works, shrink the current rows in two orders and keep a short integer combination giving a functional outside the separate flag span. The resulting 149 additional certificates cover the entire training remainder.

Freeze the libraries. Use twelve unseen extra bases $29,31,33,34,35,37,38,39,40,41,42,45$. On every original eligible mask add the new chart, then separately drop each present row marked by the original library on that extension. The split holds out observation bases on the same centres. It tests transfer across bases and missing observations.

An exact-key certificate requires its marked rows to survive. A second rule permits the same integer row vector anywhere in the current query, keeping all coefficients and signs. Reusing an identical row more than once is valid in a linear combination. In both tests recompute the separate span and require the detected functional to remain outside it. Compute joint elimination independently for every query.

| Held-out family | Queries | Positive gap | Learned by key | With row equality |
|---|---:|---:|---:|---:|
| Extra chart only | 3,672 | 729 | 650 | 664 |
| Also drop one marked row | 29,640 | 4,118 | 3,234 | 3,344 |
| Total | 33,312 | 4,847 | 3,884 | **4,008** |

The original library by key finds 1,544. Every positive report is correct. The 839 remaining failures need a different witness or full elimination. At centre 1,062,599 the transfer rule still catches only 616 of 1,246, accounting for 630 of those misses. Timings separate training, certificate scans on prepared queries and independent truth checks.

## H. Five positive modes

[Exact observation matrix, kernels and bounded search](fourteen/fox.py) · [Data and jets](../artifacts/campaign14/fox.json)

**Three half-order observations determine all product weights on five positive modes. Two suffice if the value of the product at $z=(1,2,3,4,5)$ is also supplied.** This statement is about the recovered quadratic, allowing nonnegative real profiles. It does not distinguish arbitrary rescalings of the two factors.

Use $Q(x)=(u\cdot x)(v\cdot x)$. In lexicographic order on $1\le i\le j\le5$, the fifteen coefficients are the weights. At each order $k$ use the seven formal radical coefficients of
$$
 (i+j)^k(\sqrt i+\sqrt j-\sqrt{i+j}),
$$
after removing the common nonzero order factor. The radicands are $1,2,3,5,6,7,10$. Replaying the rational Fox H jets for each pair checks the normalization. Cumulative ranks are $7,11,14,15$ at one through four orders. Four are needed for unrestricted nonnegative weights, since the nonzero third-order kernel has positive and negative parts with the same observations.

For two orders the [archived kernel basis](../artifacts/campaign14/fox.json) has Hessians $G_1,\ldots,G_4$. The first three kill $z$. The fourth sends it to $(36,-36,0,6,0)$ and has $z^\top G_4z=-12$. Thus equal values of $Q(z)$ eliminate exactly the fourth ambiguity. A single additional scalar suffices despite three remaining linear degrees of freedom.

To check the rank of every nonzero $aG_1+bG_2+cG_3$, restrict to the leading four coordinates. By symmetry there are ten distinct choices of a three-row set and three-column set up to transposition. Evaluate the ten cubic minors at the ten nonnegative integer triples summing to three. The resulting integer matrix has rational rank ten. The minors therefore span the ten-dimensional homogeneous cubic space, including $a^3,b^3,c^3$. They cannot vanish together at a nonzero triple. After three orders the single kernel Hessian kills $z$ and has rank three directly.

In either case two colliding products have the same value and gradient at $z$. A zero value forces the product to vanish by nonnegativity. Otherwise normalize each factor to value one at $z$. The normalized vectors $a,b$ have known sum $\nabla Q(z)/Q(z)$. In
$$
 Q(x)=\frac{Q(z)}4\left(((a+b)\cdot x)^2-((a-b)\cdot x)^2\right)
$$
the first square cancels between candidates. The difference has Hessian rank at most two, contradicting the rank certificate unless the quadratics agree.

Without the additional scalar, two orders gave 522,381 distinct observations on the 523,776 unordered pairs of nonzero profiles in $\{0,1,2,3\}^5$. No observation contained two different weights. Integer packing uses a radix exceeding the full signed coordinate spread. **Two-order sufficiency without the scalar remains open** beyond this box.

### Direction clocks

Pair each direction and full packet profile with one mode of unit exponent. Record integer jets and half-order gaps through order six. For multiplicities $m_j$ the first exponential moment before adjoining the extra mode is $\sum j m_j$. The ordinary balanced direction profile has moment 34 throughout, while the four packets have moments 298, 294, 292 and 290. Hence all four agree on the entire direction clock and separate at first order in the full clock. The exceptional direction moment is 36 and packet moment 306. The six-way lines and parabolas likewise agree at 30 on directions and separate at 270 versus 234 on packets. These are formal clock controls with a common exponent unit.

## I. Restricted inclusion–exclusion

[Query evaluator](fourteen/rdic.py) · [Labelled terms](../artifacts/campaign14/union.json)

For every nonempty chart set $S$ let $I(S)$ count parity classes admitting a separate lift in each chart and $J(S)$ those admitting one common lift. Put $D(S)=I(S)-J(S)$ and $D(\varnothing)=0$. For a query restricted to $M$, substituting common lifts in inclusion–exclusion changes the union count by
$$
 E(M)=\sum_{S\subseteq M}(-1)^{|S|}D(S).
$$
The sign is the substituted value minus the true union. In particular a positive defect at a triple can lower the returned union. The true intersection counts are checked by inverting exact membership patterns.

Use the six original bases followed by each of the twelve held-out bases, on ten centres and two levels. If toggling label $i$ never changes $D$, the signed generating polynomial has a factor $1-x_i$. Store these labels in a neutral mask. A query touching any neutral label gives zero error by cancellation. Otherwise sum the remaining signed terms whose labels are contained in the query. Verify against the full subset transform for every mask, including the empty one.

| Modulus | Panels | Restricted nonzero answers | Full error zero with some restricted error | Stored signed terms |
|---|---:|---:|---:|---:|
| 4 | 120 | 354 | 6 | 51 |
| 8 | 120 | 397 | 14 | 95 |

Among 30,720 queries, 751 have a nonzero signed error. Twenty panels would look exact if only the full set were checked. At centre 3,085,553 with extra base 42, five-chart restrictions at modulus four give six distinct answers. For masks $122,79,91,94,110,124$ they are respectively $0,-402653184,-503316480,-377487360,536870912,503316480$. Six is the largest answer alphabet at fixed panel and cardinality. A receiver given only the panel and cardinality can therefore need three more bits to recover a single signed error. The labelled table supports arbitrary subsequent masks. It stores corrections to the union estimate. The chart data are still needed to form the estimate.
