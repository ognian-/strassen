# Campaign LIV · Which probes should meet an unlabelled product?

[LIII joint equations and general grids](campaign53_search.md) · [Measured traffic and order reversals](campaign54_reuse.md) · [Prospective choices](fiftyfour/prospective.md#unlabelled-product-tests-and-paid-reservations)

**Result.** Of the $2^{36}$ addresses on the four-row chart, exactly **71,793** admit a basis of products. Every set of six distinct reduced tests decides the question. Every set of five fails, even along the all-pass branch of a yes/no adaptive test. At sizes three and four the geometry of the prefix can change the number of survivors by a factor approaching four. In contrast, ordering by the actual misses after a lookup saves at most four individual probes on either of the long mixed streams at any of the three tested capacities.

## 1. What the observer receives

The input gives four slices spanning a binary four-space of $4\times4$ matrices. Read row $i$ as the map $A_i$ on coefficients, with its values treated as columns. LIII gave the simultaneous linear test
$$
          A(v)C A(v)=A(v),\qquad A(v)=\sum_i v_i A_i ,
$$
for one common unknown $C$ and every nonzero $v$, assuming full row support. It is equivalent to the product-basis question. In the general experiment we solve this system incrementally. The 280 nine-point grids and 168 inclusion-minimal ten-point exceptions of [LIII](campaign53_search.md#why-nine-combinations-suffice-and-eight-can-fail) all work without any distinguished invertible combination. We retain the example with no such combination and the support failure.

On the chart, projection onto the **first physical row** is invertible and the all-ones matrix belongs to the space. The generating slices have lost their tags. In particular the policy cannot ask whether a special generator from the construction is a product. Before each test the generator applies five reversible additions to present the same space in a different basis. Elimination gives the graph in which $A_0=I$ and $A_1,A_2,A_3$ each fix $e=(1,1,1,1)$. Their first three columns are the 36-bit address. The equation for $A_0$ forces $C=I$. If another invertible row combination is known, change coordinates to that combination first. The exact address count below uses the stated first-row and all-ones conditions.

Adding $I$ to a binary operator leaves its idempotence test unchanged. Write $T_i=A_i+I$ so $T_i e=0$. We have seven nonzero directions of the three-space, numbered by binary mask from 1 to 7, and test
$$
                T(x)^2+T(x)=0 .
$$
Each entry on the left has Boolean degree at most two and vanishes at zero. Its sum at all eight points is therefore zero. Six tests imply the seventh.

Given two omitted nonzero directions there are independent linear functions $x,y$ simultaneously one exactly there. In the basis $1,2,4,15$ of four-bit vectors take $P$ to project onto the first coordinate and $Q$ to send the second vector to the sum of the first two, killing the others. Both annihilate $e=15$. The map $xP+yQ$ has nonzero defect exactly on the two omitted directions, since $P,Q$ are idempotent and $PQ+QP$ is nonzero. The [21 physical examples](../artifacts/campaign54/chartmasks.json) also fail the direct product test. The zero triple supplies a positive all-pass control. This proves sharpness with yes/no answers about idempotence. The argument does not count returning the full matrix as one binary answer. In the general panels, projection to the seven directions covers six in every grid and in 112 of the ten-point exceptions. The other 56 cover all seven. Reading a known inverse itself is a distinct setup operation.

## 2. All addresses by inclusion and exclusion

Let $N(S)$ count triples passing every test in $S$. An arbitrary invertible change in the three-space of combinations preserves the family of all triples of endomorphisms killing $e$. Thus ranks below three need only single tests, pairs of independent tests, and a complete line. For three independent tests enumerate the passing operators on a basis first. The size of one alphabet is **177** idempotents among $2^{12}$ maps. The direct computation of all further sums on these $177^3$ triples gives $N(S)$ for every spanning $S$.

As a check, on a complete binary line the two generators are commuting idempotents. Their number is **5,233**. With $b=2^j$ simultaneous eigenvalue labels on a $d$-space, the corresponding full count for $j$ generators annihilating the same nonzero vector is
$$
 \sum_{n_0+\cdots+n_{b-1}=d}
 \frac{|\mathrm{GL}_d(2)|}{\prod_i|\mathrm{GL}_{n_i}(2)|}
 \frac{2^{n_0}-1}{2^d-1}.
$$
Indeed, split along all images and kernels. Count ordered decompositions by dimensions, then use transitivity on nonzero vectors to impose the specified vector in the zero eigenspace. This independently gives the complete count for $j=1,2,3$.

| Probes | Survivors | How many subsets |
|---:|---:|---:|
| 0 | 68,719,476,736 | 1 |
| 1 | 2,969,567,232 | 7 |
| 2 | 128,323,584 | 21 |
| 3, independent | 5,545,233 | 28 |
| 3, line | 21,434,368 | 7 |
| 4, complement of a line | 555,633 | 7 |
| 4, contains a line | 926,241 | 28 |
| 5 | 187,489 | 21 |
| 6 | 71,793 | 7 |
| 7 | 71,793 | 1 |

The [full enumeration](fiftyfour/chartmasks.py) inverts $N(S)=\sum_{M\supseteq S}H(M)$ on the seven-bit cube. Exactly 121 pass masks occur. The only omissions are the seven masks of weight six. Thus no other logical implication about the remaining binary answers follows just from a partial list unless it rules out one of these seven masks.

For uniform addresses minimize the expected stopping time by minimizing the sum of survivors before each test. The order $1,2,4,7,3,5$ attains every separate minimum. Its total is 71,823,655,907 questions. The increasing order $1,2,3,4,5,6$ costs 71,839,915,650. This computation gives an order for the full input class. Its unit of work is the binary test, before charging elimination, comparisons or physical writes.

## 3. Transfer to new keys

For a panel $P$, if $a$ is the last probe, add the number surviving $P\setminus\{a\}$ to the optimal predecessor cost there and minimize over $a$. Apply this dynamic program to the reduced tests and separately to all 32,768 ordinary panels, restricting the final set to a grid or a minimal exception. An ordinary survivor means **joint consistency**, even on partial panels.

On the [84 shear types](../artifacts/campaign54/chartlearn.json) the optimal reduced sequence chosen by the tie order is $4,2,1,6,3,5$, with successive populations before each test of $84,34,13,4,0,0$. The grid and ten-point optima both start with $1,8,4,2,12$ in four-space. Their costs on the failures are both 219, including the first answer that supplies the inverse.

Freeze these orders. The [new keys](../artifacts/campaign54/chartfresh.json) exclude the 132,944 distinct chart keys of all 84 tag types in the prior experiment. Draw the nine free nibbles by seeded uniform sampling. One draw was discarded. None of the 4,096 accepted draws was positive. Add 256 different positives by repeating the distinguished tag 7 on another eigenvector. The added group is a **separate** test of the acceptance branch. Every answer is checked on the actual subspace, on the linear system and by the reduced test.

| Question family on 4,096 negatives | Increasing control | Frozen | Fitted on these answers |
|---|---:|---:|---:|
| Six on the chart | 4,298 | 4,283 | 4,256 |
| Nine on a grid | 8,591 | 8,379 | 8,352 |
| Ten without a grid | 8,593 | 8,379 | 8,352 |

The 27-question loss of the frozen order in each row is real. Only **one** negative survives the first three reduced questions. The control orders use the first lexicographic panel with its elements increasing. Each positive pays for the whole final panel in this model. A filter may stop early upon rejection. Accepting a surviving prefix would invalidate the full-chart guarantee.
