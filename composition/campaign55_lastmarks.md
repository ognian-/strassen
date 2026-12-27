# Campaign LV · The common centre excludes product fifty

[Five scalar axes](campaign55_fiveaxes.md) · [Conic reductions](campaign55_sevenaxes.md) · [Incidence checker](fiftyfive/lastmarks.py) · [Sixteen terminal matchings](../artifacts/campaign55/lastmarks.json) · [Tests](../test_composition55_lastmarks.py)

**The four-copy rational product lies in $[44,49]$.** This is a computer-assisted exclusion of $X_{5,10}$ in the model of [LIV](campaign54_wires.md). It uses the two preceding reductions. The [44 construction and the finite $6\times9$ replay](campaign55_wirecheck.md) are separate controls. Product 49 would require testing $7\times7$. All conclusions here use rational feasibility.

## One projective point must work for all six pairs

By the [preceding proof](campaign55_sevenaxes.md), there are four marked frequencies $0,1,2,4$ and six scalar column pairs on the remaining twelve frequencies. On the other side the conic occupies seven addresses $B$ and three scalar groups occupy the remaining nine with sizes $2,3,4$ or $3,3,3$. All these groups read the same nonzero scalars $T_y$ at the marks. On the conic this means $T_y e$ where $e$ is the rank-two identity.

Let $H$ have rows $(\chi_y(x))_{x\in B}$ for the sixteen frequencies $y$, and let $V$ select the four marked rows. Then $\operatorname{rank} V=4$. Otherwise the seven positions project to exactly four sign vertices in one plane through the marked vector $T$. Such a plane equates two signed coordinates, hence corresponds to a half of eight addresses. Each scalar group must use at least one address in that half by taking the sum or difference of the two marks with nonzero reading. The seven positions leave room for only one.

Write $P$ for the $3\times7$ matrix of conic coordinates and project $\mathbb Q^3$ onto $\mathbb Q^2$ modulo the line through $e$. The two rows of the resulting rank-two matrix belong to $\ker V$. For a $7\times3$ basis matrix $S$ of this kernel, the projected matrix thus has the form $L S^\top$ with $L$ of rank two. Its kernel is one projective point $\rho=\mathbf P(\ker L)$ in $\mathbf P^2$. Put
$$
 s_x=S_{x,:}^{\top},\qquad n_y=(HS)_{y,:}^{\top}.
$$
Every $s_x$ is nonzero and $[s_x]\ne \rho$, since a nonzero rank-one point cannot be proportional to $e$. Group the $s_x$ by the projective lines joining them to $\rho$. A group of size $m$ contains at most $\min(m,2)$ distinct original conic points. In fact their images under $L$ have the same direction, so the original points are on a line through $e$. The determinant quadratic is nonzero at $e$. The sum of these bounds must therefore be at least five.

For a column pair $i,j$ with weights $u,v$ the full reading is the identity. After projection this forces
$$
 uv\ne 0,\qquad u n_i+v n_j\in\ker L .
$$
If both vectors are zero or if they are proportional and nonzero, no constraint on the centre is needed yet. One zero forces the other vector's point. Independent vectors force their line with the endpoints excluded. The checker enumerates perfect matchings by pairing the first free vertex in turn with each other free vertex. It intersects all line and point conditions by cross products. At a fixed point it tests the forbidden endpoints and the five-point bound above. For a surviving line or the entire plane it simply keeps the matching. No conic has been fitted yet.

## Which scalar readings must be joined?

Use the [four-mark classification](campaign55_fiveaxes.md#unequal-magnitudes-on-four-marks), with two changes. There can be only three triples, and with a pair there need be only one. Hence a repeated projected vertex on a triple needs a fresh check. Among the eight projected addresses $x\bmod8$ each has two lifts. Normalizing signs by translation and permuting the marks gives the following list.

* At unequal magnitudes put $T=(1,1,1,t)$ or $(1,1,t,t)$ with $t\ne0,\pm1$. A pair has projected endpoints $0,d$ with $d=4,6$ respectively. Its lifts can be fixed at those very addresses using a translation by 8 and a shear of the high bit. Solve the marked equations on each triple of distinct projected vertices. Its three columns are independent and hence the weights are unique. A support available only at a special parameter would need a plane equation holding only there. Among planes with two or four signed coefficients, the only such positive ratio beyond equality is $t=3$ in the first family. There the additional projected support is $\{1,2,7\}$. This follows also by solving the 56 systems. Each other triple needs an endpoint. Including signed $t$ in the symbolic pass retains extra candidates harmlessly since the initial normalization permits positive $t$.
* A repeated projection in the unequal case consumes three endpoint lifts. This cannot fit alongside a pair. With three triples it requires the extra support above since there are only four endpoint lifts. At that ratio the two endpoint weights total $2,-1$ respectively. Split either total arbitrarily between its two lifts and use either lift of the other endpoint. The checker includes both possibilities, permitting even zero split weights as a relaxation.
* At $T=(1,1,1,1)$ a pair has lifts $0,8$ with weight sum one and difference $w\ne0,\pm1$. Difference zero violates the ten-frequency support bound. On three distinct projections solve the fixed equations as before. A triple with a repeated projection must have weight one on a lift of zero and weights $w,-w$ on the two lifts of a different vertex, $w\ne0$. At most two such independent parameters occur since the two zero lifts are then used up. A pair prevents either one.

Choose disjoint lifts and the seven conic slots. In the $2,3,4$ case reserve the last four addresses for later. Take representatives under permutations of marked coordinates preserving the whole reading vector, and arbitrary additions of an affine function of the low three bits to the high bit. For a permutation divide the sign vector by its new first coordinate. This multiplies the corresponding row coefficient by that same sign, allowable at every row address. In frequency coordinates the operation permutes the four marks by an affine map and permutes the nonmarks. The affine shift of the high bit can likewise be absorbed into the frequency labels and column signs. Thus the original tensor equation is preserved. The supports determine all scalar coefficient families up to renaming the free split parameters, so they suffice as orbit keys.

## Scalar constraints and their return to the conic

Take all the available scalar rows, leaving the reserved quad untested. With two independent moving rows omit each in turn and require both relaxed problems to pass. In every test all readings are affine in at most one variable. For each matched edge $i,j$ with scalar reading vectors $A,B'$ require $uA+vB'=\mathbf 1$, $uv\ne0$. Use the [scalar edge test](fiftyfive/fiveaxes.py) and intersect its permitted parameter sets over all six edges. In particular a nonzero minor of the two vectors after subtracting their respective first entries must vanish. If all such minors vanish identically, a generically feasible edge is retained. An identically constant column requires the other to specialize to a constant too. Two generically nonconstant but dependent columns must also specialize to constants to become feasible. These conditions give linear or quadratic equations over the rationals. A necessary nonzero polynomial suffices to restrict a parameter to its rational roots. This retains isolated possibilities as well as unconstrained families.

Now subtract any scalar row from the first scalar row. Write $D_i,D_j$ for the differences at the matched pair. Since $uD_i+vD_j=0$, the vector
$$
 Y=D_j n_i-D_i n_j
$$
must belong to the **same** kernel line $\ker L$. This includes the case where both differences vanish. Impose incidence with every forced centre or centre line, and proportionality of all such $Y$ across the full matching. If $Y$ is identically proportional to a forbidden $s_x$, it must specialize to zero. Again it suffices to impose just one nonzero minor per proportionality constraint and one nonzero coordinate for a required vanishing. The [test suite](../test_composition55_lastmarks.py) includes an isolated rational specialization that would be lost under a purely generic test.

| Mark readings | Reserved quad | Layouts | Representatives | Admitting a matching | Matchings | Scalar pass | Common centre pass |
|---|---|---:|---:|---:|---:|---:|---:|
| Extra ratio three | No | 1,360 | 19 | 6 | 630 | 0 | 0 |
| Extra ratio three | Yes | 2,640 | 152 | 60 | 4,182 | 340 | 0 |
| $1,1,t,t$ | No | 384 | 24 | 0 | 0 | 0 | 0 |
| $1,1,t,t$ | Yes | 5,280 | 480 | 136 | 11,304 | 112 | 16 |
| $1,1,1,t$ | No | 2,688 | 28 | 2 | 78 | 0 | 0 |
| $1,1,1,t$ | Yes | 7,920 | 384 | 96 | 6,432 | 268 | 0 |
| Equal | No | 3,712 | 20 | 6 | 498 | 12 | 0 |
| Equal | Yes | 15,840 | 60 | 17 | 1,413 | 0 | 0 |
| **Total** | | **39,824** | **1,167** | **323** | **24,537** | **732** | **16** |

Here a pass means surviving the stated necessary tests. For example, each of the last sixteen still has a unique parameter, among $3,1/3,-3,-1/3$. In each the four marks determine the four remaining weights uniquely. One weight vanishes. Even allowing it, some edge has two reading vectors linearly independent together with the target on the three scalar groups. For the first matching the reserved addresses $4,10,13,14$ get $2,2,0,-3$ and the failing edges are $(3,10),(5,11),(9,13),(12,15)$. The [archive](../artifacts/campaign55/lastmarks.json) records every matching, the forced parameter, all four weights and every failing edge. The tests rebuild all $10,395$ matchings independently before imposing incidences on each terminal conic support, using a reversed basis order. They solve the three scalar systems again for each final obstruction. This closes both support profiles.

## Returning the obstruction to search

A [common decision](campaign55_plan.md) can be a whole projective point. Here the membership constraints arrive on different edges and are individually cheap. Committing to the scalar weights separately from the point leaves 732 candidates, while feeding their differences back to the same point removes 716. In a search with common witnesses, store the intersection of allowed linear spaces together with the excluded points. On these supports the intersection can have positive dimension, so preserving one arbitrary surviving point would need a separate proof. In the reverse direction, test the resulting history classes at $7\times7$ by extending two partial matchings with identical unweighted residual graphs and comparing the existence of completions. A difference falsifies the graph summary. Agreement after adding the intersection would still require checking that scalar parameters and any remaining excluded sets survive every allowed continuation.

To replay from the repository root run `python -B -m composition.campaign55 lastmarks` with assertions enabled. This panel reuses scalar equations and sign transformations from the two earlier panels. It reads no archive. All integer, rational and polynomial tests are exact. No claim is made for unrestricted fields or for formal proof verification.

### Prospective test on the four archived supports

Freeze the incidence test before using any scalar equations. On each of the four terminal seven-sets, take every prefix consisting of two disjoint edges from a surviving perfect matching. Two such prefixes with the same four vertices have the same residual unweighted graph. Predict that at least one such pair has different sets of accepted complete suffixes. The prediction fails if the accepted suffix set is determined by the four vertices alone on all four supports. As a positive control for a valid merge, retain the intersection of point and line requirements and the union of forbidden endpoints along with the vertices. Require exact agreement of suffix sets inside each refined class. This tests future acceptance in the incidence relaxation. Actual tensor feasibility is separately settled above.

[Results and the exact incidence refinement](campaign55_incidencecost.md) include all seven cuts on each support.
