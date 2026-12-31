# LX · Moving between the two density boundaries

[Which places need a node reading?](campaign60_node.md) · [Previous one-count bounds](campaign59_local.md#cubing-the-hidden-discrepancy-sharpens-this-to-1516) · [Local two-count decoder](campaign58_geometry.md#5-at-a-single-place-one-bit-and-two-smooth-counts) · [Checks](sixty/node.py) · [Evidence](../artifacts/campaign60/node.json)

**The old bit can reach the sharp $7/8$ guarantee by upgrading only one quarter of places, chosen independently.** An upgrade can replace it by the new bit or add a quadratic extension count beside it. One needs the full quarter for a uniform guarantee by this random assignment. The lower example involves actual twists over a number field, with a nontrivial field action. Its mandatory smooth failures give a plateau in the selective erasure law.

## What is purchased?

Keep common good places of odd residue characteristic and the [three receivers](campaign60_node.md#three-receivers). The first smooth count is always present. Write $O=[f\in\{1,8\}]$ and $N=[f=4]$. Assign one of the following menus independently at each place, independently also of the arithmetic population. Comparison is between two genus-two Jacobians over a common number field. Count a place once, even if several readings disagree.

| Probability | Additional observation |
|---|---|
| $o$ | $O$ alone |
| $n$ | $N$, or $O$ together with the quadratic extension count |
| $z$ | Quadratic extension count alone |
| $1-o-n-z$ | Nothing |

In the $n$ row either option may be strengthened by any of the other bits or by all smooth extension counts. In the $z$ row all smooth powers may replace the quadratic one. At any place with probability weight $n$ one may choose the version in advance, independently. The statement below also follows for pointwise choices in the $n$ row because $O$ with the quadratic extension recovers $f$.

Among pairs failing the isogeny conclusion after any quadratic twist the **least disagreement density**, over number fields allowed to vary, is almost surely
\[
 \boxed{\quad\min\left(\frac{o+n}{8},\ \frac{1+o+9n+8z}{32}\right).\quad}
\]
Thus agreement strictly above one minus this number forces the conclusion. If after assignment up to density $e$ of places can have their entire additional receipt selectively erased, with no change to the base smooth reading, the sharp least remaining lower density is
\[
 \boxed{\quad\min\left(
       \left(\frac{o+n}{8}-e\right)_+,\quad
       \frac1{32}+\left(\frac{o+9n+8z}{32}-e\right)_+
                   \right).\quad}
\]
Here $x_+=\max(x,0)$. Selective loss is allowed to know the two curves and the realized menu. A calendar chosen **before** the pair was treated [separately](campaign60_node.md#an-erased-set-chosen-before-the-pair).

For example, retain only the old bit independently with probability $p$. The first formula becomes $\min(p/8,(1+p)/32)$ with crossover $p=1/3$. With all old bits initially installed and selective erasure instead, the surviving lower bound is $1/16-e$ through $e=1/32$, then **$1/32$** until $e=3/32$, then $(1/8-e)_+$. With a bit everywhere and upgrade fraction $t$ the disagreement is at least $\min(1/8,1/16+t/4)$. On the completely masked rational family the upgrade alone changes nothing since both bits already detect the entire discrepancy there.

## The gap in the set of possible comparisons

For each pair let $d_S,d_O,d_N,d_2$ denote disagreement densities for the base smooth count alone, with the old bit, with the new bit and with the quadratic smooth count alone respectively. These are total disagreement densities, including the base. We show the following stronger dichotomy.

| Situation without a common twist up to isogeny | $d_S$ at least | $d_O$ at least | $d_N$ at least | $d_2$ at least |
|---|---:|---:|---:|---:|
| $d_O\ge1/8$ | 0 | $1/8$ | $1/8$ | 0 |
| $d_O<1/8$ | $1/32$ | $1/16$ | $5/16$ | $9/32$ |

The first row uses the [new-bit theorem](campaign59_local.md#a-different-single-bit-recovers-the-optimal-seven-eighths-threshold). For the second row, $d_S<1/8$ so the moving modules agree by the [component test](lvii_pilot/gln/density.md#2-what-one-component-detects). On an agreeing smooth reading the absolute node difference is then at most four. The [LIX local obstruction](campaign59_local.md#cubing-the-hidden-discrepancy-sharpens-this-to-1516) adds two restrictions.

1. With equal $f$, the two branch permutations either both have order a power of two, or neither does. Equal traces on the residual orthogonal space give identical spectra in dimension at most three with common determinant. Reducing the exterior spectra modulo two then tests the unipotent condition.
2. The only possible change of $f$ at an old-bit agreement is $2$ versus $4$, and it requires order four versus order two. In particular the apparent order-six versus order-three option fails the divisibility test at the cube in LIX. This is a restriction on geometric Frobenius even when the cube is not purchased.

It follows that there must be a four-versus-two crossing in the finite joint image. Without any such crossing every old-bit agreement would imply a new-bit agreement, contradicting $d_N\ge1/8$. Thus the permutation kernels are different.

### Keeping the common quotient

For each projection $H\subseteq S_6$ of the joint branch image write $K\triangleleft H$ for the image of the opposite kernel. The two quotients $H/K$ are isomorphic. Over each common quotient element the two projections are independent and uniform in their respective cosets. This follows by multiplying a joint lift by the two kernel subgroups separately.

Use the refined classes of the two restrictions. A permutation's label is its $f$ for order dividing four and $20+f$ otherwise. Only labels $2,4$ may merge, and labels of different values with equal $f$ cannot. Under old-bit agreement the resulting classes must coincide. Thus the sum of minority sizes over the cosets must be strictly less than $|H|/8$ on either side. Each minority size is the size of the coset less the largest class count there, even allowing the other side to guess the best class separately on each coset.

The [LIX archive](../artifacts/campaign59/local.json) indexes all 55 nontrivial subgroup classes, with the minimum minority size sum for a coarser partition. Its [generation proof and code](fiftynine/_local_groups.py) cover all 1,455 subgroups. The [new calculation](sixty/node.py) uses the coarser value only to discard groups already too costly. It then generates every normal subgroup by adjoining conjugacy classes, checks the number against the ledger, and retains exact coset contents, quotient orders and centrality. Here is the full list below the strict $1/8$ threshold for nontrivial $K$. Generators use zero-based lexicographic permutation indices.

| Generators | Order of $H$ | Order of $K$ | Quotient size | Refined minority sum | Where order four occurs |
|---|---:|---:|---:|---:|---|
| 1,208 or 3,127 | 24 | 4 | 6 | 2 | nowhere |
| 3,7 or 7,304 | 12 | 4 | 3 | 1 | nowhere |
| 3,126 or 7,322 or 9,316 | 24 | 4 | 6 | 1 | noncentral involution cosets |
| 7,26 | 10 | 5 | 2 | 1 | nowhere |
| 7,32 | 20 | 5 | 4 | 1 | order-four cosets only |
| 7,316 | 12 | 2 | 6 | 1 | nowhere |
| 7,320 | 48 | 2 | 24 | 4 | order-four cosets only |
| 7,320 | 48 | 4 | 12 | 2 | noncentral involution cosets |
| 7,320 | 48 | 8 | 6 | 4 | noncentral involution cosets |

At a four-versus-two crossing the order-four side must lose order under quotient, so its $K$ is nontrivial. Only the rows with order-four lifts over noncentral involutions remain. The quotient is $S_3$ or $S_3\times C_2$. In the order-six case its three noncentral involutions and two elements of order three give $S_3$. In the order-twelve case this is the signed axis group modulo its even flips. In either case the noncentral involutions have mass one half. **Each of their cosets has exactly half label 2 and half label 4.**

In the opposite projection the kernel is trivial or one of the two-groups in the list with matching quotient. Thus the lifts of these same involutions have order two or four. No such opposite coset can contain a label 8. For nontrivial kernels this is the direct coset check in the record. For trivial kernel an 8 would occur on a whole conjugacy class of size three and cost at least $3/12$. The two nominal order-six quotients in the first row are cyclic and cannot be paired with $S_3$. Consequently, regardless of how the quotient is identified, independence inside the cosets forces
\[
     \Pr(\text{one label 2 and the other 4 over a noncentral involution})
                        =\frac12\cdot\frac12=\frac14 .
\]
Each of these places is detected by $N$. Each is also detected by the quadratic extension without a bit. The node counts at the square are $4$ and $16$, exceeding the exterior width of eight. This argument counts disagreements, including any where the smooth base already differs.

### An additional bill on central cosets

These costs are disjoint from the previous quarter. In the identity coset, pairing the identity with a nonidentity necessarily changes the smooth count since $|f_A-f_B|>4$. For common quotient size $q_0$ and kernel sizes $k,l$ this costs
\[
                        \frac{k+l-2}{q_0 k l}.
\]
It is at least $1/32$ in all surviving cases. To check the old and new bits simultaneously count in addition every pair with 4 against 8. Both bits separate such a pair.

For $q_0=6$ the identity coset on the order-four side has size 4 or 8. The possible count multisets for sizes $1,2,4,8$ are, respectively, $(16),(16,4),(16,4,4,4),(16,4,4,4,4,8,8,8)$. The total forced cost on this coset, with its density included, is

| $k$ against $l$ | 1 | 2 | 4 | 8 |
|---|---:|---:|---:|---:|
| 4 | $3/24$ | $4/48$ | $6/96$ | $19/192$ |
| 8 | $7/48$ | $8/96$ | $19/192$ | $38/384$ |

For $q_0=12$, $k=4$ and $l=1$ or 4. At $l=1$ identity alone costs $3/48$, and the nonidentity central coset contains both 4 and 8 against a single value, adding a positive cost. At $l=4$ the identity coset costs $6/192$ and the other central coset on both sides has entries $(4,8,8,8)$, adding $6/192$. This proves the claimed $1/16$ for both bits in the central cosets. Together with the quarter it proves the second row, including $9/32=1/32+1/4$ for the unmarked quadratic extension.

### What the equality cases require

At $d_O=1/16$ the joint branch image must be one of the following types.

* Two order-24 images from the three specified rows over their common $S_3$, with both order-three classes having the same label. The first embedding, generated by 3 and 126, has cycle shape $3,1,1,1$. The other two have $3,3$. Mixing the first with either of those would already cost $1/3$.
* Two full order-48 signed axis images over their common $S_3\times C_2$.

At the level of projected permutation constraints there are no other cases. The observation must also agree off the forced cells. These necessary conditions do not equate compatible permutation groups with actual Jacobians. The following realizations cover both different density vectors at the boundary. The first order-24 embedding and the possibility of pairing two different compatible embeddings are left open as geometric realizations.


## Realizing the bounds with geometric twists

Use the [simultaneous descent](campaign60_node.md#four-unknown-pairs-over-one-field) of the Bolza curve. Take all pairs of octahedral rotations with the same permutation $\pi$ of the three axes, and a common field sign $c$. The raw branch action on each side is inversion to power $c$ followed by its rotation. Take first $c=0$, then $c$ equal to the sign exponent of $\pi$, and finally $c$ free. Each prescription is a subgroup. The realization over a number field may change the field between examples. No inverse Galois assertion over $\mathbb Q$ is required.

The two determinant terms of the normalized exterior trace agree at every power. It suffices to compare the rotation trace plus $f$. Conditional on $(\pi,c)$ the two rotations are independent and uniform among four choices.

| Axis action | Rotation trace | Multiplicity | $f$ for $c=0$ | $f$ for $c=1$ |
|---|---:|---:|---:|---:|
| Identity | 3 | 1 | 16 | 4 |
| Identity | $-1$ | 3 | 4 | 8 |
| Transposition | $-1$ | 2 | 4 | 4 |
| Transposition | 1 | 2 | 2 | 2 |
| Three-cycle | 0 | 4 | 1 | 1 |

A transposition has two half-turns and two quarter-turns. At different types the first sum is three on both sides. The quarter-turn squares to a nonidentity half-turn and the half-turn squares to the identity, so the quadratic reading differs. Above the identity with $c=1$, the two distinct rotation types give $3+4=-1+8$. Only a node bit sees it since both square to the identity. With $c=0$ the difference is already visible on the base, although both old bits vanish. The [exact check](../artifacts/campaign60/node.json) gives the following discrepancy counts. Each receiver except the singular one includes the first smooth count.

| Field sign | Group size | Base | Base plus $O$ | Base plus $N$ | Base and square | Both counts and $O$ | Singular alone |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zero | 96 | 6 | 6 | 30 | 30 | 30 | 30 |
| Axis parity | 96 | 6 | 6 | 30 | 30 | 30 | 30 |
| Free | 192 | 6 | 12 | 60 | 54 | 60 | 60 |

The last row attains every lower bound of the second density vector simultaneously. For unmarked smooth extensions beyond the square, no additional disagreements appear. Three-cycles have identical powers, and every other matched rotation type stays matched. A positive density of different exterior coefficients rules out quadratic twist up to isogeny. Counting with the opposite correction sign gives 60 disagreements in the last row, another test of the actual geometry. These examples need the [semilinear action](campaign59_maskednodes.md#the-two-errors-in-composing-lifts). Treating the inversion on branch points as a free central sign on the double cover would not justify descent.

The [completely masked rational twins](campaign59_nodecurves.md) attain every bound of the first row simultaneously. If smooth extension counts are required to agree everywhere before the experiment, only that first row can occur. The older $15/16$ extremizer necessarily spends some disagreement on a mandatory smooth reading.

## From the two density vectors to the prices

For a fixed choice of menus, ordinary component densities handle each unthinned receiver. Independent assignment gives the weighted density almost surely. For example, on any specified arithmetic event the centered selection variables weighted by inverse place norm have summable variances. Independent convergence and partial summation give bounded centered error in the Dirichlet series as the exponent decreases to one. The density denominator diverges, so the error disappears. Intersect the probability-one statements over the countable set of curves over a fixed field. At a place with both $O$ and the square, the [two-count local decoder](campaign58_geometry.md#5-at-a-single-place-one-bit-and-two-smooth-counts) determines $f$, so this is at least as strong as $N$ for the comparison.

Averaging the two lower vectors gives the two expressions in the minimum. Under erasure the total can fall by at most $e$, never below its base component. Each example leaves just that maximum after removing up to $e$ of its extra disagreements. Partial erasure of any positive-density optional event can be realized by independent thinning restricted to that event. This proves sharpness, including the breakpoints.

**Two returns to the other experiments.** At the $15/16$ boundary the first hidden order change is exposed by a square, while at the $7/8$ masked boundary even every power leaves the same local ambiguity. Acquiring extra powers before knowing the type of loss cannot replace node receipts in general. Conversely the [private band controller](campaign60_receive.md#learning-without-a-promised-frequency) suggests scheduling changes independently of a hidden instrument. The quarter-upgrade guarantee is of precisely this independent kind. A selective assignment after the sign cell is known is a different purchase. A fixed rule assigning upgrades only to the old base failures on the 96-element example gains nothing because those six places have already separated.

The sharp uniform prices above allow variation of the number field. Apart from the already rational completely masked family, they give no sharpness assertion over $\mathbb Q$ alone. No comparison with an unpriced extra invariant of the residue curve is assumed. The finite computation reuses the LIX subgroup ledger and the group generation theorem there. It does not rerun an independent enumeration of all subgroups.
