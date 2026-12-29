# The shortest directed cycle gives the first interaction

[Prediction](fiftyseven/turncycles.md) · [Pair law](campaign56_twinturns.md) · [Moment calculation](fiftyseven/_turnmatrix.py) · [Short trails](fiftyseven/turncube.py) · [First populations](../artifacts/campaign57/turncube.json) · [Sharp examples](fiftyseven/turngirth.py) · [Exact laws](../artifacts/campaign57/turngirth.json) · [Tests](../test_composition57_turngirth.py)

**One rectangular turn count at each distinct centre has a complete independence test.** Form the directed graph defined below. The variables are jointly independent exactly when the graph is acyclic. The minimum cardinality of a dependent subfamily is the length of its shortest directed cycle. This works under both sampling laws of the [two-centre study](campaign56_twinturns.md). In particular zero covariance implies independence for any such pair, through all powers of the two counts.

A triple can have pairwise independence and a nonzero third cumulant. For the actual line and square predictors the first example already occurs at **eleven letters**, with cumulant $-1/64$. The same obstruction occurs at arbitrary arity in labelled turn systems.

## The sampling law and the graph

Collapse repeats, keep the sentinel joining the last and first letters, and temporarily label parallel arrows. Match incoming arrows to outgoing ones at each centre. Choose uniformly among matchings that make one cycle. The sentinel fixes the origin. Each unlabelled trail with the same counts has the same number of labellings. With exterior pairings fixed on a complete tour, contract their open paths to arrows with the original first and last labels. Keep the sentinel as a separate degree-one vertex. All paths are distinguishable, even when two have identical endpoints. The same calculation then applies. Changing a three-centre freeze to a two-centre freeze changes the experiment.

For a marked vertex $i$ let $d_i$ be its degree in each direction and choose sets $I_i,J_i$ of incoming and outgoing arrows. The variable counts matched pairs in the rectangle $I_i\times J_i$. A predictor cell takes the arrivals giving one forecast and the departures to one real outcome. In the repeated-letter experiment the visit must have at least one of the $n_i$ deleted loops. Loop counts are placed uniformly over weak compositions at the respective centres, independently of the matching. A same-letter outcome counts excess loops at arrivals of that forecast and is independent of the variables at every other centre. Remove these cells, constants and empty cells. If one side of a rectangle includes every arrow, the raw count is fixed. With loops its conditional law given all pairings is still fixed, so that variable can also be handled independently.

Take the outgoing Laplacian with sentinel row and column removed and write $A$ for its inverse. A path from a vertex to itself cancels from the Laplacian but counts in its degree. Use $e_0=0$ at the sentinel. Define
\[
 G_{ij}=\sum_{\substack{f=(i,u)\in J_i\\g=(v,j)\in I_j}}
  \left({\bf1}_{f=g}-(e_i-e_u)^T A(e_v-e_j)\right).
\]
The equality in the first term means the **same occurrence**. Draw $i\to j$ for distinct marked centres with $G_{ij}\ne0$. At an exposed cell take $q_i=n_i/(n_i+d_i-1)$ and at an unthinned turn take $q_i=1$.

For $k\ge2$ distinct vertices in $S$, the joint cumulant is
\[
 -\prod_{i\in S}\frac{q_i}{d_i-1}
 \ \sum_{\pi\text{ a single cycle on }S}\ \prod_{i\in S}G_{i,\pi(i)}.
\]
At order three the two oriented products enter with the same sign. Independent local pairing has no such terms. Its unthinned mean at a centre is $|I_i||J_i|/d_i$.

## All factorial moments

Write $(x)_r=x(x-1)\cdots(x-r+1)$, $a_i=|I_i|$, $b_i=|J_i|$. Use $r_i\ge0$. For an exposed cell put $s_i=(n_i)_{r_i}/(n_i+d_i-1)_{r_i}$ when $r_i\le n_i$, and zero otherwise. For an unthinned cell take $s_i=1$. At $1\le r_i\le\min(a_i,b_i)<d_i$ set
\[
 U_i=s_i\frac{(a_i)_{r_i}(b_i)_{r_i}}{(d_i-1)_{r_i}},
 \qquad
 V_i=s_i\frac{r_i(a_i-1)_{r_i-1}(b_i-1)_{r_i-1}}{(d_i-1)_{r_i}}.
\]
For order zero use $(U_i,V_i)=(1,0)$ and above the support use $(0,0)$. For a full side take $(s_i(\min(a_i,b_i))_{r_i},0)$. Then
\[
 \boxed{\mathbb E\prod_i(K_i)_{r_i}=
 \det\left[\delta_{ij}U_i-V_iG_{ij}\right].}
\]
Uniform weak composition gives $s_i$ by first placing a loop in each specified box and counting the remaining placements. It does not require independent boxes at one centre.

### Proof

Fix $r_i$ ordered pairs with no repeated incoming or repeated outgoing slot at each vertex. Temporarily index all chosen pairs by $l$. Write $x_l=e_v-e_i$ for the incoming displacement and $y_l=e_i-e_u$ for the outgoing one. Their columns form $X,Y$. Let $P_{lm}$ indicate that the outgoing arrow at $l$ is the incoming arrow at $m$. This matrix is a partial permutation.

When the chosen links are open chains, contracting them changes the tree matrix by
\[
 X(I-P)^{-1}Y^T .
\]
Indeed, along a chain each incoming displacement is paired with all later outgoing displacements including its own. This follows by appending one arrow at a time and using the single-turn update. Since $P$ is nilpotent, the tree determinant ratio is $\det(I-P+Y^TAX)$. If a proper cycle occurs, the indicator of its indices is killed by $I-P$ and by $X$, the latter by telescoping. Thus the same determinant gives zero. The sentinel prevents a selected cycle from being the whole tour. The [last-exit count](campaign55_motiontraffic.md#lists-trees-and-a-positive-remainder) divides the remaining factorial contribution by $\prod_i(d_i-1)_{r_i}$.

Expand by principal minors of $Y^TAX-P$. A minor with two selected indices at one centre cancels in the sum over ordered links. Swapping their outgoing choices exchanges rows of the minor and leaves its columns fixed. Rectangularity is what makes this a bijection. Thus at most one index per centre can remain in the minor. For an absent centre the choices number $(a_i)_{r_i}(b_i)_{r_i}$. For a present one there are $r_i$ slots for the retained index and $(a_i-1)_{r_i-1}(b_i-1)_{r_i-1}$ choices after fixing its incoming and outgoing arrows. The minor is separately linear in each remaining outgoing row and incoming column, including the shared-arrow indicator. Summing them gives the minor of $-G$. This proves the formula.

At first powers the permutation expansion groups by disjoint cycles. Moment-to-cumulant inversion retains just a single cycle, giving the displayed sign at every order. On an acyclic subgraph every principal minor is diagonal after reordering. All mixed factorial moments then factor, proving joint independence on finite supports. Conversely a shortest directed cycle admits no extra directed chord between its vertices, since that chord would give a shorter cycle. Only one product survives there. This rules out cancellation on a minimal dependent family. Longer cumulants may cancel.

## Sharp length and physical controls

A nonzero third interaction involving a vanishing pair needs at least two visits and one loop at each of three centres. Through total length ten, there are six or seven runs. At most one run is exterior, so there is no freedom at an exterior vertex. Up to renaming by first appearance there are five and sixty possible run words. Every active degree is at most three. A nontrivial incoming forecast is a singleton incoming name or the complement of one. Complementing the arrival set negates the directional entries into that centre from other centres because their sums vanish. Thus it suffices to check singleton names and real outcomes, even if a different deterministic forecast is used. There are 96 and 960 nonzero third terms over these representatives, each with **all three pair covariances nonzero**. More loops only change positive multipliers. The short archive cross-checks the formulas by direct record counts.

At length eleven insert one loop at each displayed centre of a run word and take all trails with the same directed counts, placing each loop on either of that centre's visits.

| Predictor | Run word | Centres in order | Cells as (forecast, outcome) |
|---|---|---|---|
| Line | 32431254 | 3, 2, 4 | (2,1), (1,4), (3,3) |
| Square | 12413254 | 1, 2, 4 | (2,2), (1,4), (3,1) |

For both experiments there are 32 records. The vector of three indicators has counts $14$ at $000$, four at each singleton, two at each double and zero at $111$. Each marginal is $1/4$, every pair has joint success $1/16$, and joint success of all three is impossible. The third cumulant is $0-(1/4)^3$. Both exterior vertices have forced pairings, so freezing or averaging gives the same answer.

In the line example replace the run word by $23425354$ and use centres $2,3,4$ with cells $(1,3),(2,4),(3,2)$. The shared exterior 5 now has two visits. Freezing gives the earlier 32-record law. Releasing it gives 48 records, a single success at $111$, two zero covariances and third cumulant $-1/144$. For the square at $14213432$ the third cumulant also becomes $-1/144$ and the triple success stays impossible. Neither effect follows from the individual pair tables.

## Why the orders can be arbitrarily high

Put two distinguishable arrows along each successive side of an oriented ring of $r\ge2$ centres. Each local matching is one bit. Fix the origin by marking an arrow, or subdivide it with the sentinel. A single circuit occurs exactly at odd total swap parity. Each proper sublist of bits is uniform and independent. Match slot zero to slot zero at each centre. The joint centered product of these indicators is $-2^{-r}$. If one independent loop per centre exposes just one of its two visits, the centered product becomes $-4^{-r}$. These are also the spanning cumulants, since the proper subfamilies are independent. This is a geometric source of the [hidden parity interaction](campaign57_nivenclock.md). The eleven-letter examples supply actual predictors at arity three. The arbitrary ring statement uses labelled turns.

## How rectangularity can fail

With three labelled arrows in each direction between two vertices, call the matchings $f,g$. A complete circuit requires $gf$ to be a three-cycle. Count fixed points of $f$ and agreements of $g$ with the transposition $(01)$. These two readings are sums over three separate cells at each vertex. The twelve legal assignments give $(0,1),(1,0),(1,3),(3,1)$ with multiplicities $4,4,2,2$. Both means and the mean product equal one. Simultaneous threes are impossible even though each three has positive probability. Zero covariance is insufficient for these unions of cells. As a positive control on larger rectangles, the archive checks 81 joint factorial moments on 144 legal pairings at degree four.
