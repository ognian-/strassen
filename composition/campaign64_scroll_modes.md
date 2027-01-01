# Two missing Fourier amplitudes on the degree-33 scroll

[Forecast](campaign64_product_forecast.md) · [One omission](campaign63_scroll_modes.md) · [Earlier pair tests](campaign62_scroll_omission.md) · [Evaluation](sixtyfour/scroll_modes.py) · [Ranks](../artifacts/campaign64/scroll_modes.json) · [Boxes](sixtyfour/scroll_boxes.py) · [Counts](../artifacts/campaign64/scroll_boxes.json)

Fix a family and a transpose and take any 31 of its 33 full literal lifts. At degree 395, **every** pair of omitted addresses fails on the earlier block where **all 528 pairs of frequency spaces** had positive intersections. The obstruction uses the same two amplitudes at seven modes. It removes 990,896 of the $33^4$ possible blocks for arbitrary address difference, with a second test on omissions differing by eleven. We retain degree 396 for the full list and the earlier unconditional 396 result with one omission. The resulting degree is in **[377,396]** for any choice of 31 addresses, narrowed to **[391,396]** when both omissions come from the same projected triple.

## Two amplitudes in an arbitrary block

Project onto a nonzero component under the kernel of $a=(19,7,13,10,28,22)$ in the diagonal group, which preserves each individual lift. As [before](campaign63_scroll_modes.md#the-assumption-to-test), each frequency has a term
\[
          x^{b_t}P_t(W),\qquad b_t=(b_*+ta)\bmod 33,\quad
          \deg P_t=(395-|b_t|)/33,\quad W_i=x_i^{33}=y_i^2 y_{i+1}
\]
using least residues and $i$ cyclic modulo five in the $W$'s. A coefficient can be zero. After rolling to one original lift, stripping off the $b_*$ phase, the evaluations at the 33 addresses vanish off two positions. Hence inverse Fourier transformation expresses their frequency coefficients as combinations of the same two vectors with multipliers given by the two address characters. At least one vector must be nonzero by [the all-translate lower bound](campaign61_scroll_support.md).

Name the anchor frequency 22 by choice of $b_*$. Absorb a nonzero scalar at each frequency to remove the first character, and absorb the second character at the anchor into the second vector. Thus after division on the torus by $x^b$, with $b$ any integer anchor representative, the frequencies are
\[
                P+c_t B,\qquad c_t=\xi^{(t-22)d}-1,\qquad
                1\le d\le16.
\]
We may interchange the omitted positions, so $d$ ranges over differences up to sign. Here $P$ is the value at the anchor and $B$ a second vector, initially rational on the lift. The chosen exponent total will be 131.

## A corrected Laurent anchor

Let $q_t$ be the following cubics on the cyclic cover and $r_t$ their Laurent exponents on the Fermat torus. Thus $q_t=x^{r_t}$ and $r_t\equiv(22-t)a\bmod33$.

| $t$ | $q_t$ | $r_t$ |
|---:|---|---|
|2|$y_0y_1 w$|$(17,8,-4,2,-1,11)$|
|8|$y_2y_3 w$|$(2,-1,17,8,-4,11)$|
|3|$y_2w^2$|$(-2,1,16,-8,4,22)$|
|9|$y_0w^2$|$(16,-8,4,-2,1,22)$|
|25|$y_0y_1y_4$|$(9,12,-6,3,15,0)$|
|16|$y_0y_1y_2$|$(15,9,12,-6,3,0)$|

Write $E_m$ for the polynomials of degree $m$ in the five $W$'s restricted to the original graph scroll $S$. Use the following **one-sided** box
\[
                   \sum b_i=131,\qquad b\le(30,24,26,24,28,32).
\]
It ensures $b$ and all $b-r_t$ are at most 32 componentwise. They need not be nonnegative. For any one of these representatives $u$, its least residue is $u+33l$ for some nonnegative vector $l$. Thus when we divide by $x^u$ the correction is a **polynomial** multiplier $W^l$, using $x_5^{33}=-\sum W_i$. Each frequency can have a different correction. Keeping the same two amplitudes gives
\[
               P\in E_8,\qquad q_t(P+c_t B)\in E_9                         \tag{1}
\]
for the six cubics. This uses $395-131=8\cdot33$ and $|r_t|=33$. It is safe to enlarge each corrected subspace to the entire indicated space. A component larger than 32 could require a denominator, which this test does not allow.

In particular $B$ descends to a rational section of $\mathcal O_S(24)$ on the torus by solving just one equation with $c_t\ne0$. All other identities then hold on $S$ by dominance. This argument also works if a full lift has several components. The same expression defines $B$ on their common torus domain.

## A pole in the order-three comparison

For $d\ne11$ all six $c_t$ are nonzero. Thus each $q_tB$ is regular. The six multipliers have no common divisorial zero. Indeed $y_0$ and $y_2$ have finite joint zero set on $S$ by [the length-three cuts](campaign61_traces_paired.md#the-remaining-relations-really-are-independent). Thus by $q_3,q_9$ a common divisor would have to lie on $w=0$. In the [scroll coordinates](campaign61_scroll_surface.md) the components of this zero divisor are $m=0,n=0,g=0$, since $w$ is a multiple of $mng$. No $y_i$ vanishes identically on any component. On $g=0$ it has a nonzero linear combination of $mz,nz$ and the coefficients of both terms are nonzero, as confirmed by columns 1 and 2 of the eigenbasis indexed from zero. On $m=0$ and $n=0$ the respective surviving $z$ term suffices. Thus $q_{25}$ eliminates that possibility. Since $S$ is smooth, $B$ is a global section.

For $d=11$, however, $c_{25}=c_{16}=0$. Only the first four multipliers constrain poles, and all four have a factor $w$. Put $D=wB$. This is regular by the same argument using the four multipliers divided by $w$. In particular $q_2/w=y_0y_1$ eliminates components of $w=0$. We must allow all of $H^0(S,\mathcal O(25))$ here. Using only degree 24 would discard a possible solution.

## The simultaneous matrices

Specialize at 331, with the [same graph chart](campaign63_scroll_modes.md#the-rank-obstruction) and $\xi=79,C=80$. A common nonzero factor of each $q_t$ may be dropped, so $w$ in a multiplier is represented by $t'/c$ on the affine chart $m=g=1$ with $n=t'$. The columns of the space $H_j=H^0(S,\mathcal O(j))$ are $z^i(t')^k$ for $0\le i\le j,\ 0\le k\le2j-i$ by the ruling. At 1,055 ordered distinct chart points the evaluation of $E_9$ has full column rank 715. Denote by $T$ the 340 rows after elimination on the augmented evaluation with an appended identity, so $T$ kills $E_9$.

* At $d=11$ stack $Tq_tE_8$ for $25,16$. This has column rank **495**, forcing $P=0$. Stack $T(q_t/w)H_{25}$ on the first four slots. Its rank is **1,001**, forcing $D=0$.
* Otherwise write $M_t=Tq_t H_{24}$ and $N_t=Tq_t E_8$ in evaluation coordinates. The common stack $M$ has column rank **925**. Eliminate it once against the block diagonal with entries $N_t$. The 1,115 remaining rows split into six column blocks $R_t$. The final matrix is $\sum c_t^{-1}R_t$, since we divide each equation in (1) by $c_t$ before eliminating the common $B$. For **each of the fifteen differences**, the final rank is **495**.

In either case this proves full column rank over the finite field on the original system, introducing an independent $E_9$ unknown at each slot. Thus a minor lifts to characteristic zero. In particular (1) forces both amplitudes zero. The [small-integer arithmetic bounds](campaign63_scroll_modes.md#the-rank-obstruction) for the elimination still apply. The extra products sum at most 1,055 products of residues at most 330 before reduction. All partial sums are exact in binary64, and any nonintegral quotient by 331 stays at least $1/331$ from an integer. A preliminary four-multiplier reduction gave only 467 for the first difference. A deficient specialized matrix by itself gives no upper bound in characteristic zero.

The first sign suffices. [Conjugation by a lift of 10](campaign61_scroll_descent_geometry.md#why-forgetting-the-family-halves-the-unordered-price) changes families up to shift and possible transpose. The deck cube $(1,3)$ changes the transpose. Such operations permute addresses, leaving monomial exponents unchanged. [The rotation proof](campaign63_scroll_modes.md#rotating-the-test) permits simultaneous rotations on the first five slots on the same family. These changes permute the allowable differences and harmless scalar factors in the tests. They do not assume invariance under the bare permutation of coordinates.

## How many blocks?

As in LXIII normalize the first slot by subtracting $7b_0a$ modulo 33. The next four residues name the block and the degree fixes the last slot. The block $b_*=32e_4$ where all pair tests passed has $b_{22}=(22,22,22,22,21,22)$, inside the box. Requiring all seven representatives already in $[0,32]$ with total at the anchor at least 131 gives 184,205 starts and 593,728 blocks up to the five rotations together. The case of total 164 in this smaller test can always be lowered to 131 by subtracting 33 in one position before applying (1).

The one-sided box has upper corner of total 164. Thus it suffices to subtract each weak composition of 33 in six parts, for $\binom{38}5$ starts, and rotate. This covers 990,896 of 1,185,921 blocks. The [independent tests](../test_composition64_scroll.py) count the smaller box by inclusion and exclusion and test explicit missed blocks by trying all 33 modes and five rotations. In particular any degree-395 equation passing 31 addresses must have its **entire** character support in the remaining 195,025 blocks.

## A second test when $d=11$

The two Fourier amplitudes now combine with a constant multiplier on each class of $t\bmod3$. Vanishing at one frequency makes the entire class zero. Vanishing on two classes makes both amplitudes zero. Apply the [two multiplier pairs of LXIII](campaign63_scroll_modes.md#the-rank-obstruction) with the same one-sided corrections. At an anchor $t$, use the following relative offsets in frequency.

| Pair | Other offsets | Upper corner |
|---|---|---|
| A | $3,-6$ | $(32,32,26,26,32,32)$ |
| B | $-21,-20$ | $(32,32,28,32,26,32)$ |

At a legal A anchor both other modes are in the same class. The degree-eight test forces this class zero. Two distinct such classes suffice. Alternatively suppose class $j$ has been killed. If an anchor in class $j+1$ allows B, its two additional slots are in classes $j+1,j+2$. Both amplitudes there are proportional to a single remaining vector with known nonzero multipliers, by the zero in class $j$. Thus the earlier rank again applies. Simultaneous cyclic rotation multiplies the frequency offsets by a unit congruent to one modulo three.

For a proposed anchor and a cap, begin at the six least residues. Each slot exceeding its cap must lose 33. Feasibility is equivalent to having total at least 131 after those losses, since further subtractions remain legal. The program tries all 33 anchors. To take the best rotation, count hits over adjacent locations exceeding 26 in A, or over the distance-two locations exceeding 28 then 26 in B. For each block two three-bit masks retain its legal classes. The two-A test excludes 1,135,495 blocks, the A-then-B extension excludes 1,150,385 cumulatively and their union with the seven-mode test excludes 1,178,222.

The [396 equation](campaign61_scroll_support.md#three-upper-bounds-and-two-failed-counts) through all 33 addresses remains a geometric positive control. The reverse conclusion concerns the character support of any attempted cheaper equation. A missed block supplies no equation by itself. The number of literal omissions needed for 395 on the plus list is still between two and nine. A next test would move the shared amplitude to a higher-degree chart in the remaining blocks and impose the mandatory coordinate factors from the negative components instead of forgetting them.

## A converse from lawful continuations in degree

A partial list of failed blocks at 395 produces a **global** bound in lower degrees. In each degree $n$ label a block by the four free slots after making its zeroth residue zero. Indices run in $(\mathbb Z/33)^4$. Multiplying a nonzero usable eigencomponent by a single coordinate gives another nonzero usable eigencomponent, because the homogeneous coordinate ring of the smooth Fermat hypersurface is a domain and the same literal surfaces must remain zeros. The six new labels from label $v$ are
\[
             v,\qquad v+e_i\ (i=1,\ldots,4),\qquad v-7(a_1,a_2,a_3,a_4).
\]
Here the first corresponds to $x_5$, the last to $x_0$. To recover forbidden labels at degree $n-1$, take the union of the six inverse translates of the forbidden set at $n$. This is exact for all monomial extensions into the tested set, since a word in the six actions acts by its total exponent vector. No random samples or choice of one preferred extension enter this implication.

Starting with the 990,896 general exclusions at 395 gives the following unresolved counts.

|Degree|395|390|385|380|379|378|377|376|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Blocks |195025|46454|5703|156|51|11|1|0|

Thus **the minimum degree for 31 literal translates is at least 377**, for every pair omitted, including arbitrary complex coefficients. The precomputed 396 upper bound remains. The stronger forecast of 385 by this route fails for a general difference. The unresolved label $(24,12,18,15)$ in degree 377 avoids the entire seven-mode test on every degree-eighteen monomial extension. This controls the inference alone. It supplies no actual equation.

For difference eleven the initial A and B comparisons together with the seven-mode test leave only one label $(27,30,12,21)$ at 387 and none at 386. In reverse a putative support at 387 would have to be concentrated on that block. The independent tests directly take all six pure-power extensions on each last surviving label. The full backward table records the comparison with all mixed extensions.

## Reverse the last comparison to raise 387 to 391

The [orientation test](sixtyfour/scroll_triangle.py) uses a wider range of cubic pairs. If class $j$ has been killed, an anchor in class $j-1$ can use two slots with relative offsets in $\{0,-1\}\bmod 3$. This is the reverse orientation of B. As before all three readings are known nonzero multiples of one vector if any survives. Also vary the pairs with offsets in $\{0,1\}$ or just $\{0\}$, the last giving the intervention that kills one class without any prior read.

For reproducibility use the original block $b_*=32e_4$ **to name** the multipliers. With its least residue representatives put
\[
  p_{t,i}=\lfloor(2b_{t,i}+b_{t,i-1})/33\rfloor\ (0\le i<5),
  \qquad p_{t,5}=\lfloor b_{t,5}/11\rfloor.
\]
Use differences $p_{22}-p_t$ only when $m_t=9$, the difference is nonnegative, and the Laurent exponent $r_t=(p_{22}-p_t)B$ is at least $-8$ in every slot. The difference is the exponent of $q_t$, since the fractional parts are constant over the block. The test only needs $r_t\equiv(22-t)a\bmod33$, so **all** blocks can use these multipliers. For each pair in the allowed directions take upper bounds $32+\min(0,r_i,r_j)$ componentwise. Skip an already certified pair of cap and direction up to cyclic rotation.

The [sixteen comparisons](../artifacts/campaign64/scroll_triangle.json) all give rank 495 for the two stacked $Tq_tE_8$ readings. In particular $(1,4)$ lets the two 26 caps occur at distance two, increasing the ways to kill a class. $(1,8)$ allows an incoming comparison with only one 31 and one 26 cap. The reversed comparison $(1,27)$ leaves 2,615 unresolved blocks when added to its predecessors. The full list leaves 2,585. Repeating the six-action inverse test gives

| Degree |395|394|393|392|391|390|
|---|---:|---:|---:|---:|---:|---:|
| Unresolved for $d=11$ |2585|1015|330|85|15|0|

Thus for **two omissions in one projected triple** the degree is in **$[391,396]$**. An actual cost below 391 for any 31 addresses would determine something about the withheld choices before either address was named. They must come from distinct projected labels. In particular the 24-address cost 387 afforded by [dropping whole labels](campaign62_scroll_omission.md#twenty-four-addresses) fails when only two addresses can be removed from a single label.
