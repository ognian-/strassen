# Campaign LI · Marks, cyclic order and incoming histories

[Report](campaign51.md) · [Source assessment with pinned links](campaign51_connections.md) · [Pilot](campaign51_pilot.py) · [Replay](fiftyone/protocol.md)

## 1. Paying for the observer in note 194

Write $F/N$ for the four-relator group in the [assessment](campaign51_connections.md#1-the-missed-braid), and $G$ for its quotient by $a^2$. The [relation-module argument](https://github.com/anthropics/crypto-notes/blob/a9d52cd52f439085d5bcb306a8c318cd258878e9/notes/000194-wall-d2-counterexample/tex/module.tex) from Anthropic note 194 concerns the normal subgroup $R$ defining $G$. In the module the fifth relation is generated. There is a direct local test of what fails on deleting it.

First amalgamate two three-strand braid groups over $ab^{-1}=u$. The first element has infinite order since its Work 65 image has determinant one and trace three. The second has infinite order by exponent sum. Both braid groups inject by reduced normal form. Now adjoin $t$ identifying $\langle a\rangle$ with $\langle(uv)^3\rangle$. Both are infinite by exponent sum, so HNN normal form embeds the amalgam. This is exactly $F/N$. In particular $a^2$ survives, although it is invisible after passing to the module. This argument proves necessity relative to these **four specified** relations. The stronger lower bound on arbitrary presentations uses the note's own topological argument.

Before imposing the fifth relation $(ab^{-1})^3$ still has the integral reading 16 on the first braid group, by the explicit commutator calculation in the pilot. In $G$, $a,b$ are involutions and the braid relation kills this cube. The marked action of $a$ remains nontrivial. These are three different tests.

Fix the eight-point action of $a,b,u,v$ in the pilot. There are exactly $4!2^4=384$ intertwiners $t$ matching the transposition pairs of $a$ to those of $z=(uv)^3$. [Enumerating them](fiftyone/marked.py) gives image orders 20,160 and 40,320, 192 times each. These are $A_8$ and $S_8$ respectively, since an index-two subgroup of $S_8$ contains every three-cycle. The second vertex alone has order 24. A choice of the intertwiner changes the cost of full recovery.

* One named input point and its image distinguish the identity from any conjugate of $a$, since these involutions move every point. Without point readings the two possibilities have identical empty transcripts.
* Five such point images determine an unknown conjugate among 105 perfect matchings. After five marks at most three points can remain unpaired, hence at most two. Four marks can be paired internally leaving three matchings on the remaining four points. Even permutations already realize every matching since an odd permutation in the stabilizer can correct parity. The pilot has 99 distinct readings at four fixed marks. This is a fixed-panel cost. With adaptive choice of the next unpaired endpoint, three queries suffice, and two leave at least four points.
* The full pilot image takes six fixed point images because parity fixes the last two. Five leave a three-cycle. For the other image type the answer is seven.

These counts concern point-image observations. A free cycle-type observation would change the binary test. None of these actions on $G$ detects $a^2$.

## 2. Arbitrary permutations on a complete return

Use the [Campaign L words](fifty/knots.py). On a full return let $A_i$ be a commutator of two private letters carried along a stem. Let $B_i$ carry commutator $p(i)$ along stem $i$. The stems have one exceptional position $r$ and otherwise coincide. Put
$$
 X=(\prod A_i)^{-1}\prod B_i,\qquad Y=\prod(A_i^{-1}B_i).
$$
For a word $g$ use the cyclic class of $(M(g)-1)^2$, where $M$ is the integral Magnus expansion. Cyclic class means **sum** coefficients over rotations of each spelling, counting each spelling once. The empty reading agrees for the identity permutation. Otherwise the first separating degree is seven if $p(r)\ne r$ and eight if $p(r)=r$.

Here is the calculation. Denote the degree-two private brackets by $T_i$. The linear part of the exceptional stem minus that of a common stem is $S$, a nonzero difference of letters outside the private alphabets. The degree-two terms cancel. Both degree-three parts equal $D=[S,T_{p(r)}-T_r]$, since the intrinsic cubic parts are permuted. Interchanging the factors to pass from $Y$ to $X$ gives the degree-four difference
$$
 Z=\sum_{i<j}[T_{p(i)}-T_i,T_j].
$$
The degree-four term of $X$ on setting the stem letters to zero is the sum of $-[T_i,T_j]$ over inversions of the inverse permutation. This follows by reordering the two full products, with all private single-factor fourth-degree terms cancelling. If $i$ is the first moved position and $j=i+1$, the coefficient of $[T_i,T_j]$ in $Z$ is
$$
 [p^{-1}(i)<j]-1-[p^{-1}(j)<i]=-1.
$$
This coefficient in $X$ is zero or minus one, so exactly one of the two degree-four parts has that bracket.

If the mark moves, the degree-seven difference is twice the cyclic class of $DZ$. Rotating to the unique stem letter gives $[T_{p(r)}-T_r,Z]$, up to the stem sign. In the free algebra on the brackets this cannot vanish. Make the nonzero linear factor a generator by a change of basis. A homogeneous quadratic commuting with that generator must be a scalar times its square, by comparing words. A nonzero sum of brackets cannot be that square. Substitution of the private brackets is injective by reading each private pair in forward order. If the mark stays fixed, restrict to the two private pairs of the first moved position and its successor. At degree eight the cyclic square of their commutator is nonzero. The class of $T_iT_jT_iT_j$ has coefficient two before expanding private brackets. After expansion a forward spelling with alternating private pairs still has nonzero coefficient since the adjacent distinct alphabets force the boundaries. All earlier differences vanish in each case.

Changing the common base by conjugation preserves the cyclic reading exactly, since $M$ is multiplicative and cyclic projection kills additive commutators. Changing a single stem changes the problem. [The finite tests](../artifacts/campaign51/marked.json) check the coefficient test through eight positions and recompute the cyclic series on an adjacent transposition before and after base changes and a stem edit. This does not assert invariance under changing the marking or taking a topological closure.

## 3. What is required from the first-visit estimates

The main conditional statement and definitions of the pair and minority counts are [in the assessment](campaign51_connections.md#2-a-stronger-conditional-result-for-the-rival-component). We audited the two reductions independently at their interfaces. The following identifies exactly what is used upstream.

### Fixed odd prime support

In the [L14134 argument](https://github.com/plasma-ai/collatz/blob/356812b5f350b4c518d42897b2b8d17495ff7754/wiki/theory/models_computation/tao_power_rate/L14134_first_visits_in_growing_residue_classes/_proof.md) one may take **just** the fixed-time supply estimate with one prescribed odd bit and odd modulus $3^{r+2}$. The first shortcut maps
$$
 6c+3+2\cdot3^{r+2}k\quad\longmapsto\quad9c+5+3^{r+3}k .
$$
Here $0\le c<3^{r+1}$. The transformed class is prime to three, the initial parity balance error is one, and removing that bit and its odd departure preserves the exponent margin exactly. With $\theta=\log_2 3$, $W=2^H/3^n$ the residual margin is
$$
 (H-1)-\theta(n-1)-(r+3)\theta=\log_2 W-\log_2(2\cdot3^{r+2}).
$$
No uniformity over changing prime sets is needed. The fixed-time estimate, including the first-visit guard, is still a premise.

For clarity, take $\gamma=1-\theta/2$, $L=\log_2(Q/z)$, $Q=3^t$. Select $n$ with $\theta(n-L/(2\gamma))$ between $-5\sqrt L/3$ and $-4\sqrt L/3$ and $\{L+\theta n\}\in(0,1/4)$. Irrational rotation visits that interval in every sufficiently long block uniformly in the initial phase, by taking a fixed small nonzero multiple modulo one and its successive translates. Thus there are order $\sqrt L$ choices. Take $H=\lfloor L+\theta n\rfloor$. The time lies in the prescribed negative window for large $L$, $|H-2n|=O(\sqrt n)$ and $W>2^{-1/4}Q/z$. With $\zeta=1/4$ the supplied interval $((z-\zeta)W,zW)$ lies in $(Q/2,Q]$. The exponent margin is uniform for $r\le(1-\eta)t$ at fixed targets. Each choice supplies order $Q/(z\,2\cdot3^{r+2}\sqrt L)$ starts. First visit plus actual odd count makes these sets disjoint. The shortcut-to-ordinary conversion in the assessment applies unchanged. No general-modulus theorem beyond this special supply estimate is needed for the deduction. This audit leaves its local-limit estimate and finite-place dependency conditional.

### Explicit alternative

The [L13795 proof](https://github.com/plasma-ai/collatz/blob/356812b5f350b4c518d42897b2b8d17495ff7754/wiki/theory/models_computation/tao_power_rate/L13795_explicit_first_visit_bound/_proof.md) uses two different inputs. Its routing estimate supplies a nonperiodic first inverse predecessor and a height $\ell=\log_2(t_0/z)$ with $10(s+1)<\ell$ and $\ell+13<3749381030+13122+13<D=3750000000$. The counting estimate from $t_0$ must count **distinct starts**, retaining both clocks through the first $s+1$ inverse steps. At $m=\log_2(Q/z)\ge D+2^{27}$ one has $m-\ell>2^{27}$ and the required exponent $r+2\le(m-D)/2048$ suffices. Substituting $t_0=2^\ell z$ into $2^{-13}Q/(t_0 3^{r+2})$ recovers the claimed smaller constant. This argument takes oddness from the count. The first-visit guard, route and count remain upstream premises. The [local audit](fiftyone/audit.py) checks the margin with rational arithmetic and compares ordinary and shortcut visit masks on the actual upper half interval at eight growing precisions. Neither route proves a rival exists or proves convergence.

## 4. Simultaneous allocation without equal cell quotas

For a fixed population let $A,B$ denote the label sets and $U$ their union. At four layers the common quota cannot exceed
$$
 \left\lfloor \min(|A|,|B|,\lfloor |U|/2\rfloor)/4\right\rfloor .
$$
[The construction](fiftyone/allocation.py) uses only directed arcs $i\to i\pm3^r$ modulo 81. A cell pays separately for outgoing capacity, incoming capacity and total distinct starts. These three inequalities suffice locally. Consume private starts first, then shared ones in any order. The [integer witnesses](../artifacts/campaign51/allocation.json) meet the unrestricted upper bound in all nine rows. Thus optimality does not depend on the solver's lower bound or on assuming those arcs are exhaustive. At one layer separately, sum the same capacity over each parent, also capping by the number outside its largest child. Every edge needs a start outside that child. All 36 individual bounds are attained.

| Population | $t=8$ | $t=9$ | $t=10$ |
| --- | ---: | ---: | ---: |
| Minus, visits to 1 and 5 | 446 | 1,299 | 3,823 |
| Plus, visits to 1 and 5 | 447 | 1,341 | 4,003 |
| Delayed affine control | 809 | 2,429 | 7,289 |

Each entry counts pairs **per layer**, using the same physical supply on all layers. At $t=9$ the minus labels have empty intersection, the plus labels overlap on 9,124 starts, and the affine control has zero minimum equal quota in the 81 cells. Thus a saturated matching does not imply classwise supply.

## 5. Incoming paths and costs of cyclic probes

Given candidate state $y$ at date $i$ with $j$ odd departures, compute the smallest possible positive start by reversing one step. The always available predecessor $2y$ preserves $j$. When $y\equiv2\bmod3$, $(2y-1)/3$ is an odd predecessor reducing $j$ by one. Minimize over valid branches, rejecting $j<0$ and $j>i$. At $j=0$ the start is $2^iy$. Multiples of three with $j>0$ are impossible since only even predecessors remain. This proves the recurrence by induction. Comparing its minimum to the reference start is exact. A depth-first traversal needs $O(i)$ states along a branch with at most $\log_2 y+i+1$ bits per integer. Memoization trades memory for time. The [small audit](fiftyone/histories.py) finds 1,796 genuine positives and rejects all 482 additional local positives in the certified range, with a maximum cache of 31 states. Another 1,362 cases lie outside the two-lag bound. In particular the spurious suffix from 17 cannot supply its prior odd departure. Sixteen binary spacings, three odd multipliers and eight reference starts give 384 additional checks of the exact prefix rule.

Using the [window definitions](campaign51_connections.md#4-a-direct-bridge-between-cyclic-braid-readings-and-collatz), collapse the marker into either other letter and compare with the full three-letter reading. The third binary partition isolates the unique marker and is cyclically uninformative. A one-letter reading sees only length. The following are the cheapest cyclic degrees among the three binary partitions and the full ternary degree, for depths zero through four. A dash means censored at degree 11 for binary or 8 for ternary.

| Characteristic | Binary | Ternary |
| --- | --- | --- |
| 2 | 8, 8, 10, –, – | 6, 7, –, –, – |
| 3 | –, –, –, –, – | –, –, –, –, – |
| 5 | 4, 4, 6, 6, 8 | 3, 4, 5, 6, 7 |
| 7 or 19 | 4, 4, 6, 6, 8 | 3, 4, 5, 6, 7 |

For characteristic five, at even depths tested the additional marker saves exactly one degree. At odd depths a binary test already attains the lower bound. Counts are computed by appending letters in descending degree and reducing modulo the product of the five primes. A cyclic coefficient sums over distinct rotations. Each [first witness](../artifacts/campaign51/histories.json) includes the degree, base-alphabet index and residue. These window observations concern finite trajectories.

For the [join graph](fiftyone/rival.py), encode the identity of a singled-out trit or the constant predicate in two bits, the number of cuts through four in three bits and the subset by its enumerative index. We search this codebook, including all smaller counts. The projection to the old trit is unchanged under a lift of both moduli. Readdressing the predicate to the new trit is a different observation. No winning shortest transcript survives that change. This distinguishes positional dependence from a loss caused merely by refining the source.
