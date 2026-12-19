# Campaign XIV assessment · Copying the direction in Theory 150

19 December 2026 · [XIII pilot](campaign13_labels.md) · [XIII results](campaign13_math.md) · [Independent checker](wire_powers.py) · [Evidence](../artifacts/campaign14/wire_powers.json) · [Tests](../test_wire_powers.py)

**Accept the submitted theorem as the control for Campaign XIV.** It closes both open two-copy allowances in [XIII](campaign13_math.md#products-with-arbitrary-mixing-inside-sites). It also supplies a sharp benchmark for joint processing, including an exponential separation between the two site conventions. The next research question is how much information to keep about a direction in the first place.

The supplied follow-up *Copying the direction in Theory 150 — An integer decoder for arbitrary tensor powers* gives the higher-difference basis, arbitrary-power decoder, fusion comparison, rate and odd-prime generalization reviewed below. The partial-label theorem in section 3 is an additional consequence derived here. The original matrix and single-copy controls are credited in the [pilot](campaign13_labels.md). No priority claim is made.

## 1. Decision and numerical checks

Use the [pilot definitions of $T,U$](campaign13_labels.md#2-theory-150-checked-at-two-and-three-sites). The target is $7^b U^{\otimes n}$, with one scalar on the whole target. The input is $T^{\otimes n}$ with one size-$s$ identity wire on $XY$. Maps integral at seven may mix copies inside a site. Fusion permits a joint map on $YZ$. Wire cost means dimension, with $\log_2 s$ the logarithmic cost.

| Copies | Allowance $b$ | Usable direction rows | Independent separate copies | Joint separate sites | Fused |
|---:|---:|---:|---:|---:|---:|
| 2 | 0 | 1 | 1,296 | 1,296 | 1,296 |
| 2 | 1 | 51 | 72 | **26** | **9** |
| 2 | 2 | 696 | 4 | **2** | **2** |
| 2 | 3 | 1,196 | 2 | 2 | 2 |
| 2 | 4 | 1,296 | 1 | 1 | 1 |
| 10 | 10 | 337,725,333,187,976 | 1,024 | **11** | **2** |

The independent column minimizes products of the one-copy costs $36,2,1$ over splits of the allowance. At $b=n$ the joint separate cost reaches 60 at 20 copies and 1,323 at 40. The fused cost stays at two.

### Why the proof works

1. **Legal changes of basis.** The direction and level differences act separately. For total order $a>0$, write $a=6e+l$ with $1\le l\le6$. The relation $(1+D)^7=1$ gives $D^7=-7D H(D)$ with $H(0)=1$. The initial seven and $e$ reductions give exactly the required divisibility. The normalized functions modulo seven have leading $u$-terms proportional to $y^iz^j u^{6-l}$. For each $l,i,j$ the level order is unique modulo six. At $l=6$ the constant monomial cannot come from positive order with $i=j=0$. This proves independence by descending degree. The pilot's Smith index and prime-power Gram determinant give a second check.
2. **Actual inverse.** With $C=AF_*^\top D_w^{-1}$, the proposed $R$ satisfies $RC=7^4I$ since $(I+J)(7I-J)=7I$ in dimension six. The checker constructs $L_0$ modulo $7^4$, corrects it, and verifies both $LC=I$ and $LAF_*^\top=D_w$ over the integers. The largest absolute entry for this pivot order is 3,608. The marked block has a unit triangular minor in the proposed order. Its left inverse is archived.
3. **Common level.** For every direction row $R$ and level word $H$, $d(R)=w(R,0)\le w(R,H)\le d(R)+q(H)$. Pulling back the output zero-level contraction through any joint level map leaves at most $sN_n(b)$ image generators modulo $7^{b+1}$. Subgroups and quotients cannot increase this number for finite abelian seven-groups. The target needs $36^n$ generators. Conversely each usable row and wire label can serve a whole direction, including every level word, since the missing exponent is nonnegative. Thus
   $$
   s_{\rm sep}(n,b)=\left\lceil\frac{36^n}{N_n(b)}\right\rceil,\qquad
   N_n(b)=\sum_{j=0}^b [z^j]\,(1+25z+10z^2)^n.
   $$
4. **Fusion.** With cumulative counts $A_n,B_n$ of $(1+80z+125z^2+10z^3)^n$ and $(36+180z)^n$, the answer is $\max_{0\le j\le n}\lceil B_n(j)/A_n(b+j)\rceil$. Each threshold gives a generator bound. Sorted matching attains all thresholds together. At $b=n$ the proposed involution pairs ten input threes with ten ones within the output-two class. Every paired total is at most twice the target exponent. A fixed point is usable, and each orbit of size two has at least one usable input. One state fails at modulus $7^{2n+1}$ since input weight $3n$ exists.
5. **Asymptotics.** Exponential tilting at $z=1/\sqrt{10}$ gives the upper growth bound $25+2\sqrt{10}$ for $N_n(n)$. The equal counts of zero- and two-cost rows in the submitted multinomial argument attain the same exponential growth by Stirling's formula. Rounding the wire count preserves the rate $\log_2(36/(25+2\sqrt{10}))=0.200702877\ldots$ bits per copy. At fusion the rate is zero.

### Other grids

For an odd prime $p$ and $\ell$ direction coordinates, the argument uses difference orders zero through $p-2$ and the same monomial independence. The normalized inverse correction uses modulus $p^{\ell+2}$. The check covers $(p,\ell)=(3,1),(3,2),(3,3),(5,2),(7,2),(11,1)$. In section 6 of the contribution the column formula should read $p\,\mathbf1_{x+\sum a_i y_i=r}-1$. The comma in the pasted expression is typographical. The grid proof assumes the complete set of directions and exactly one omitted level.

## 2. ATG interpretation

Under the [December 14 tensor-functional rules](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L127-L179), two-site direct sums at unit distance have log-sum-exp price. The two independent wires multiply. Adjusting each joint column at $X$ only by nonnegative powers is integral. With $t=7^{-\lambda}$ and $f(t)=1+25t+10t^2$ this gives
$$
 f(t)(1+5t)\le e^{P_\lambda(T)}
 \le \min\{6f(t),(1+35\sqrt t)(1+5\sqrt t)\},\qquad
 e^{P_\lambda(U)}=36(1+5t).
$$
The first upper bound is the contribution's integer construction. The second is the pilot bound over the algebraic closure, stronger near $t=0$. The marked mass exceeds the first bound by $30(1-t)(1+2t)$. Maximizing $\log(36t/f(t))$ gives the separate-site rate in natural units. This is a match between an optimized bound and the independently proved rate. It does not evaluate $P_\lambda(T)$ exactly or give a lower bound for unmarked matrix multiplication.

## 3. Additional consequence for every retained partition

Let $\mathcal P$ be any partition of the directions, retained at $X$ as in XIII. Different copies may use different partitions. Let $V_\mathcal P$ be the matrix of the level-zero slice with its group marks, with one column per original direction. Define $g_\mathcal P(z)$ to count its Smith valuations at seven. **The separate-site cost for a product of marked sources is**
$$
 \left\lceil \frac{36^n}
 {\sum_{j=0}^b [z^j]\prod_{\nu=1}^n g_{\mathcal P_\nu}(z)}\right\rceil .
$$
This includes unequal group sizes. The decoder may mix the groups within $Y$, as the task permits. A requirement to preserve external records would need its own analysis.

**Proof.** Change the level basis by $F$. Apply the full normalized left inverse $L$ independently in each marked block at $X$. Leave directions in their original basis at $Y$. For each group $C$, let $B_C$ be the columns indexed by $C$ in $(F\otimes F)^{-\top}$. In the $X$ block for level $h$ the resulting matrix is
$$
 V_{C,h}=\operatorname{diag}(7^{w_{ijh}}) B_C .
$$
The inverse on this image is integral by the full-grid normalization. The $h=0$ blocks therefore have the same nonzero Smith factors as $V_\mathcal P$. Every $B_C$ has a unit maximal minor because it is a column subset of a triangular unimodular matrix. All nonzero Smith factors of $V_{C,0}$ are powers of seven.

Each $V_{C,h}$ is an integral diagonal left multiple of $V_{C,0}$. Hence **any** contraction on the level leg factors on the left through the zero slice, using the vertical stack of the scaled level blocks. The same is true after tensor products, because the common right factor is the product of the zero slices. Applying the generator argument to this factor proves necessity.

Conversely, an integral diagonal map at $X$ multiplies row $ij$ of each block by $7^{d_{ij}+q_h-w_{ijh}}$. All level blocks become $7^{q_h} V_{C,0}$. The result is a direction matrix times an independent level wire. Smith-reduce the common direction matrix and apply the same assignment to its usable directions. This attains the stated cost with integer maps. The same factorization works for the other prime grids with the corresponding direction count and valuation.

| Retained label from XIII | Zero-slice polynomial |
|---|---|
| None | $1+25z+10z^2$ |
| Lines or parabolas | $6+30z$ |
| Checkerboard | $2+34z$ |
| Strips | $2+32z+2z^2$ |
| Pairs of lines | $3+33z$ |

For one strip copy and one paired-lines copy the product is $6+162z+1062z^2+66z^3$. At $b=1$ there are 168 usable rows, so **eight states** suffice and seven fail. The fused cost is two. Over $b=0,1,2,3$ the separate costs are $216,8,2,1$ and the fused costs $216,2,1,1$. This fills the missing intermediate allowance in XIII. The archive includes every allowance through the one-state threshold for the mixed family through six copies.

## 4. Recommended scope change

Keep the other [XIII next experiments](campaign13.md#next-experiments). Replace the two-copy search in line G with these priorities.

1. **Optimize what is retained.** At fixed group count and group-size profile, classify the attainable zero-slice polynomials. Start with balanced bipartitions of 36 directions. Bound the attainable ranks of the degree-at-most-six evaluation rows on both halves. Include the checkerboard and strip as controls. Compare the resulting separate curves with the full-packet fused curves.
2. **Locate the effect of constraints on the maps.** Compare unrestricted within-site mixing with maps required to preserve an external direction record. The current assignment reuses the input direction labels as slots. Prove a new lower bound before applying it to any record-preserving implementation.
3. **Trace the whole rate curve.** For $b=\lfloor\alpha n\rfloor$ compare separate and fused rates and finite-size effects. Use the exact $\alpha=1$ result as a regression check. In line H test these direction profiles as additional clock controls. Equal direction profiles can coexist with different full-packet slopes, as the two six-way partitions show.

### Reproduction

The referenced `check_wire_powers.py` was unavailable in the supplied materials. This repository implements an independent audit. It checks every reduced output slot at one and two copies for all allowances through the one-state threshold, sorted matching at the proposed optimum and one below, and the central allowance through forty copies. The tests also compare original level-zero columns with the weighted basis calculation. The general claims rest on the proofs above.

~~~sh
python -B -m composition.wire_powers
python -B -m composition.wire_powers --copies 20
python -B -m unittest -v test_wire_powers test_label_pilot test_composition13
~~~
