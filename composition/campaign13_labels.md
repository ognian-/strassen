# Campaign XIII proposal · What does it cost to restore a label?

**19 December 2026** · [Campaign XII](campaign12.md) · [Coverage calculations](campaign12_math.md#i3-pricing-distinct-work) · [Pilot](label_pilot.py) · [Evidence](../artifacts/campaign13/label_pilot.json) · [Tests](../test_label_pilot.py)

**Include both examples as controls for the compiler, RDIC and inclusion–exclusion experiments.** The sixty histories separate the price of a fixed tensor from recovery with a retained record. Theory 150 shows precisely how the coefficient ring changes a restoration task. A test on XII's own circuits already gives a reason to include them. Three requests have identical aggregate intersection counts at every order and require three different compiler decisions.

The supplied note *ATG and missing labels* gives the history example on page 1 and the direction example, including the three-site extension, on pages 2–4. The stronger three-site bound and the experiments in sections 3 and 4 are additions from this pilot. The [December 14 manuscript, §1][atg] supplies the functional rules. These finite checks assume those rules and make no claim to verify the existence theorem.

## 1. The control where the price misses a label

Apply [Work 898][w] and the [finite label theorem](../poly_complex_atg.md#when-is-a-missing-label-already-supplied) to the two lists. For endpoint matrix $E$ the columns are the endpoint unit vectors. Write $D=EE^\top$. I enumerated all sorted positive four-tuples summing to 60. A sum of squares of 1,418 and product of 9,900 leave exactly these two.

| Fibre sizes | Smith factors of $E$ | Smith factors of $D$ | Largest fibre | Fixed-length bits |
|---|---|---|---:|---:|
| 2, 10, 15, 33 | Four units | 1, 1, 30, 330 | 33 | 6 |
| 3, 5, 22, 30 | Four units | 1, 1, 30, 330 | 30 | 5 |

The dimensions, Frobenius norms and all the two-site local values of these two measured matrices agree across systems. A *single* mixed divisibility count distinguishes them. The number of fibres divisible by both 2 and 11 is zero versus one. At each prime the valuation histogram forgets the pairing of the primes on the same fibre.

Keep the tasks separate.

* **Exact history given the endpoint.** The sender knows the history, the receiver knows its endpoint. The largest fibre forces the alphabet size and a within-fibre ordinal attains it. The same worst-case increment holds in the explicit-record theorem with arbitrary auxiliary data. For $n$ copies the log-cost difference is $n\log(33/30)$.
* **One fixed tensor, unrestricted local maps.** With uniform entries and no auxiliary record, the starting matrix has four unit factors. Appending the exact history gives 60 unit factors. The exact wire size is **15** in either example, by rank below and Smith equivalence to identities above. Arbitrary local linear maps between these fixed tensors can change the record basis. They need not preserve each history in a separately chosen context.

This is why each trial should specify what the receiver already has, whether the sender retains the input, and whether the map must work for every extension.

## 2. Theory 150 checked at two and three sites

Use [Theory 150, §5][t], its [Smith distribution][smith] and [cross-block index][gap]. For $k=(1,a,b)$ with $a,b\in\mathbb F_7^\times$ and $r=0,\ldots,5$ set $c_{kr}(I)=7\mathbf1_{k\cdot I=r}-1$ on $\mathbb F_7^3$. The level 6 column is redundant. Put
$$
 T=\sum_{k,r}c_{kr}\otimes[k]\otimes[r],\qquad
 U=\sum_{k,r}([k]\otimes c_{kr})\otimes[k]\otimes[r]
$$
at sites $X,Y,Z$. Let $A,B$ be their $X\mid YZ$ matrices. A direction mark at $X$ is erased by summing its blocks. A wire of size $s$ is the identity tensor between $X$ and $Y$. Allow one local linear map per site, exact equality and no other shared resource.

The pilot reconstructs the columns from the field formula. Distinct directions meet in seven points at any pair of levels. The common Gram matrix has 36 blocks $343(7I_6-J_6)$ and zero cross terms. Its determinant is $7^{828}$. This proves full column rank and rules out any other Smith prime. The squared column norm is 2,058. The squared Frobenius norm is 444,528.

| Matrix | Size | Rank | Multiplicities at $1,7,49,343$ | Index exponent |
|---|---|---:|---|---:|
| Joint $A$ | $343\times216$ | 216 | 1, 80, 125, 10 | 360 |
| Marked $B$ | $12{,}348\times216$ | 216 | 36, 180, 0, 0 | 180 |

Start modulo $7^4$. At each step eliminate unit pivots, then divide the remaining rows and the modulus by 7. Each new pivot records a Smith valuation, and all 216 are accounted for. The marked matrix is a direct sum of 36 isomorphic blocks, so a single integral block reduction suffices.

Over the rationals, $B(A^\top A)^{-1}A^\top$ at $X$ sends $A$ to $B$. It works integrally away from 7. Modulo 7 the two ranks are 1 and 36. A wire multiplies the first rank by $s$ and local maps cannot increase it. At size 36 the $Y$ map keeps only a wire label matching $k$, leaving exactly the desired mark at $X$. Thus the exact minimum is $36^n$ for $n$ copies over $\mathbb Z_{(7)}$, even with joint local maps across copies. This proof keeps the three sites separate.

### Two sites at unit distance

Fuse $Y,Z$. With $t=7^{-\lambda}$, use the [two-site Smith rule][atg]. Logarithms are natural. Both geometric values are $\log216$. The difference of losses is
$$
 \Delta=L_7(A)-L_7(B)=P_\lambda(B)-P_\lambda(A)
 =\log\frac{36+180t}{1+80t+125t^2+10t^3}.
$$
The difference of the two polynomial masses is $(1-t)(35+135t+10t^2)$. Differentiating gives $216\Delta'(0^+)/\log7=360-180=180$. Thus the extra lattice index is $7^{180}$. The large-scale limit is $\log36$ from the unit counts. The rank lower bound and matching decoder establish its operational meaning here. No general identification of a price gap with a minimum code size is needed.

### Three sites at unit equilateral separation

The marked direction allows a separate point permutation in each block. This factors $U$ as a 36-state $XY$ wire times a single-direction $XZ$ matrix. Thus $P_\lambda(U)=\log[36(1+5t)]$ and both geometric values equal $\log216$ by rational equivalence. The PDF's bound from $T=-J+7Q$ uses width $3/2$ on the triangle. It proves separation for $\lambda\ge2$ and the limiting gap $\log36$.

**Strengthening in this assessment.** Every allowed local functional on the algebraic closure separates these tensors at **every positive scale**. Use $u=7^{-\lambda/2}$. In each of $Y,Z$ replace one basis vector by the sum of all the basis vectors, keeping the others. Both changes and inverses are integral. The new $X$ columns are one original column, first differences along either axis, and mixed differences. Every difference is divisible by seven because all the original columns agree modulo seven.

Start with two diagonal wires, of dimensions 36 on $XY$ and 6 on $XZ$, each with first entry 1 and the remaining entries $\sqrt7$. To obtain the changed tensor at $X$ divide a first difference by $\sqrt7$ and a mixed difference by 7. These maps are integral at any place over 7. Undo the basis changes. The two wire prices and a unit-entry lower bound give
$$
 0\le P_\lambda(T)\le\log[(1+35u)(1+5u)].
$$
After exponentiation the marked value exceeds this upper bound by
$$
 36(1+5u^2)-(1+35u)(1+5u)=5(1-u)(7-u)>0.
$$
As $u\to0$ the upper bound tends to zero. This proves strict separation and the full limiting gap without determining the exact finite-scale price of $T$. The square root is used only for the ATG inequality. The wire constructions below use integer maps.


## 3. What the slope alone misses

**New pilot calculation.** For each direction use the six columns
$$
 D_{kr}=\mathbf1_{k\cdot I=r}-\mathbf1_{k\cdot I=6}.
$$
Within that direction an integral point vector in the rational span is constant on levels, with its seven level values summing to zero. The $D_{kr}$ are a basis of this saturated lattice. Write $D$ for their concatenation and $D^+$ for the version with direction marks. The original columns are obtained by right multiplication within each block by $7I_6-J_6$. If $H$ sums over levels 0 through 5 in each direction, then $HD=49I$. In particular the cross-block quotient has exponent at most 49.

The computed Smith multiplicities of $D$ at $1,7,49$ are $56,140,20$. Consequently the group accounting for the extra $7^{180}$ is
$$
 \operatorname{sat}(\operatorname{im}A)/\operatorname{im}D
 \ \cong\ (\mathbb Z/7)^{140}\oplus(\mathbb Z/49)^{20}.
$$
This concerns the **coefficient lattice**. The original [cycle-map obligation][t] remains separate.

### An exact tradeoff with three distinct sites

Ask for $7^bU$ from $T$ and an $XY$ identity wire, with all maps integral at 7. The scalar is applied to the **whole output once**. For $b>0$ this changes the target. Equivalently, one can allow a denominator $7^b$ at $X$ in the decoder for $U$.

| Target | Minimum wire size | Lower certificate | Construction |
|---|---:|---|---|
| $U$ | 36 | Ranks modulo 7 | Copy the direction |
| $7U$ | **2** | Image generator counts modulo 343 | Send one bit selecting a half |
| $49U$ | 1 | Nonzero target | Use $D^+H$ at $X$ |

For the middle row reduce the $X\mid YZ$ matrices over $\mathbb Z/343$. The minimum number of image generators counts the Smith factors of valuation less than three. This number is 206 for $A$ and 216 for $7B$. Precomposition takes a subgroup of the image and postcomposition takes a quotient. Neither can increase the generator count of a finite abelian 7-group, as seen from its order-seven subgroup for inclusions and its reduction modulo seven for quotients. Thus a single state cannot suffice.

For attainment partition the directions by parity of $a+b$ using representatives 1 through 6. In each half $C$ the 108 columns of $D_C$ have 53 units and 55 sevens. The pilot constructs an integer $L_C$ with $L_C D_C=7I$. It first solves $L_0D_C\equiv7I\bmod49$ from the stored pivots, then sets
$$
 L_C=L_0+\frac{7I-L_0D_C}{49}H_C.
$$
At $Y$ keep only the bit matching the half of $k$. At $X$ apply $D_C^+L_C$ for the supplied bit. This marks each original column with factor seven, since its six coordinates belong to its own block. The $Z$ map is the identity. The tests verify the decoders directly on the original columns. For $49U$ use the full $H$ without a wire. As a result,
$$
 P_\lambda(U)-P_\lambda(T)
 \le \min\{\log36,\ \log2+\lambda\log7,\ 2\lambda\log7\}.
$$
This complements the strict lower bound from section 2.

### Same number of retained labels, different slopes

Retain one of six group labels at $X$, keeping the complete direction at $Y$. Partition the directions either by $a$ or by $b/a^2$ in $\mathbb F_7$. Each partition has six equal groups. Rescaling a point coordinate identifies the six groups within each family. For either mark, going from $T$ to the partial tensor costs six states by reduction modulo 7 and copying the group. Going from that tensor to $U$ costs six by the same rank ratio and a within-group code.

| Retained label | Packet multiplicities at $1,7,49,343$ | Index exponent | Scaled initial gap slope from $T$ |
|---|---|---:|---:|
| $a$ | 6, 150, 60, 0 | 270 | 90 |
| $b/a^2$ | 6, 186, 24, 0 | 234 | 126 |

Both fused gaps tend to $\log6$. Their slopes after multiplying by $216/\log7$ differ by 36. This is a useful control for separating the lattice index from the alphabet size.

## 4. A transfer test on Campaign XII

Let a sender know the nonempty output request $R$, a subset of the nine matrix entries, indexed from zero. The receiver gets only a summary of the request on **reference program 74** and must choose a host. Compute all 128 exact pruned prices from [XII's programs](../artifacts/campaign12/compiler.json) and verify each minimum and first attaining ID against the [archived choices](../artifacts/campaign12/reuse.json). A price is a distinct-node count including products. Write $W_i$ for the reference dependency cones. For order $j$ the summary includes
$$
 S_j(R)=\sum_{\substack{A\subseteq R\\|A|=j}}\left|\bigcap_{i\in A}W_i\right|.
$$
All summaries include the request size. A code may reuse symbols across different summaries.

| Information supplied to the receiver | Different summaries | Largest fibre | States for first cheapest ID | States for any cheapest ID |
|---|---:|---:|---:|---:|
| Request size alone | 9 | 126 | 20 | 10 |
| Exact reference price | 168 | 12 | 8 | 6 |
| $S_1$ | 173 | 12 | 8 | 5 |
| Through $S_2$ | 479 | 3 | 3 | 3 |
| Through $S_3$ | 504 | 3 | 3 | 3 |
| All orders | 505 | 3 | 3 | 3 |
| Every intersection in inherited position order, omitting output IDs | 509 | 2 | 2 | 1 |
| Through $S_3$ plus the count below | 511 | 1 | 1 | 1 |

For the first cheapest ID use the maximum number of distinct answers in any fibre. When a tie is acceptable, a receiver needs a menu of hosts meeting the set of optimal IDs for every request in that fibre. Necessity follows from listing the possible decoder outputs. Sufficiency follows by sending the index of a valid menu entry. Minimize each menu exactly by branching on every possible choice for one unmet request, then take the maximum size. This is a one-shot decision task. Producing the selected outputs would also require the request itself.

**A sharp three-state witness.** The following requests all have $(S_1,S_2,S_3)=(58,10,0)$ and reference price 48. Even the sorted lists of individual intersection sizes at each order coincide. The optimal host sets are pairwise disjoint.

| Mask | Entries | Best price | Optimal IDs | Extra label |
|---|---|---:|---|---:|
| 25 | 0, 3, 4 | 40 | 106, 107, 110, 111 | 0 |
| 49 | 0, 4, 5 | 45 | 80 | 1 |
| 97 | 0, 5, 6 | 46 | 79 | 2 |

The label $|R\cap\{5,6\}|$ resolves all six remaining collisions after the triple totals. It is optimal in alphabet size. With pair totals, an arbitrary three-state code still suffices since the largest fibre has size three. But **no linear code** $\sum_{i\in R}w_i\bmod3$ works even for any cheapest host. Across $3^9=19{,}683$ weights, none separates all 23 pairs of equal-summary requests with disjoint optimal sets. Adding a constant leaves those collisions unchanged. This distinction between existence and simple implementation is worth tracking on fresh circuits.

## 5. Proposed inclusion in XIII

1. **Compiler and coverage, A and I.** Freeze program 74, the triple totals and the two-entry count as an in-sample control. Refit the reference on a fresh host and test the same count before learning another. Compare the smallest message for a fixed choice and for any optimum. Charge summary construction, dispatch and implementation. A label that uniquely identifies a request may still cost more to compute than sending its nine bits.
2. **RDIC, G.** Keep the two six-way partitions as controls with equal wire cost. Test extra denominator allowances on new partitions and on products where local maps mix copies. A decisive result would be an attainable tradeoff or a case where the fused Smith bound underestimates the separate-site requirement.
3. **Fox H, H.** Use the two-site polynomials as exact derivative controls. Test which labelled correlations survive a common clock. Retain the three-site inequalities as bounds. There is no need to reopen general histogram recovery.
4. **Other lines.** Require a proof that the implementation must restore the chosen label before transferring a lower bound to matrix multiplication, Walsh, execution or lift transport. A wire dimension does not directly count additions or machine operations.

### Reproduction

The pilot uses Python's standard library and the checked-in campaign data. Run from the repository root.

~~~sh
python -B -m composition.label_pilot | diff -u artifacts/campaign13/label_pilot.json -
python -B -m unittest -v test_label_pilot test_composition12
~~~

The supplied PDF is identified by SHA-256 `47655119f02b9af65735ee589dceb55a2debd3d02c4cd109176519377878ef6d`. The pilot implements the checks independently. It reads no PDF data or external Smith table.

[atg]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L127-L268
[t]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-150.md#5-integral-fermat-coefficient-lattice
[smith]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory150-Smith-full-distribution.md
[gap]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory150-Smith-local-global-gap.md
[w]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-898.md
