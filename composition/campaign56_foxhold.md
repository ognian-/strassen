# Campaign LVI · When a protected Fox reading obstructs the other takeover

[Two losses](campaign55_twin.md) · [Prediction](fiftysix/decision_protocol.md) · [Calculation](fiftysix/foxhold.py) · [Exact contact choices](../artifacts/campaign56/foxhold.json) · [Checks](../test_composition56_foxhold.py)

Protect one of the two forced upgraded readings. The adversary loses two **other** purchases, with old-bank fallback as before. **The second upgrade can now have a strictly larger guarantee than predicted by the two individual gain limits.** The controlling event is whether the protected value exceeds the fourth mandatory floor at every worst contact of the other upgrade. Becoming a largest reading somewhere is a different test.

## A corrected two-branch law

Fix any of the [667 ban cases](campaign55_twin.md#no-first-joint-change-of-optimum), retaining the two specified forced purchases and allowing reoptimization of the remaining five. Write $a$ for the protected position and $b$ for the other. The 18 mandatory magnitudes have ordered values $D\ge \cdots \ge C_3\ge P$ through fourth. Write $W_i=|R_i|+t_i C(\sigma_i(x-y))_+$ with $C$ and the square as in LV. A retained upgrade pays $g_i W_i$, $g_i\ge1$. There are still 104 adversarial baseline banks. A position appears at most once.

Let $p$ be the old optimized price, attainable by a purchase containing both labels. Form
\[
 M_i=\max W_i/P,\qquad
 P_a=\min(C_3,\max(P,g_aW_a)),\qquad N_b=\max W_b/P_a.
\]
Thus $P_a$ is the fourth mandatory magnitude **after** including the protected reading. The quantity
\[
 v=\min\{1/(g_aM_a),\;1/(g_bN_b)\}
\]
is an upper bound on the new optimized guarantee and is **exact whenever $v\le p$**. Every old winner then attains the new optimum. The low-gain floor is strictly above $p$ when both bounds are strict against $p$.

For a proof take any old winning purchase. If the denominator remains $D$, every upgraded value that stays in service is at least the old magnitude. At equality $p$, the [old contact ledger](campaign55_twin.md#no-first-joint-change-of-optimum) would require both originally forced labels to be lost. That is impossible. When $a$ becomes top the fifth is at least $P$, and when $b$ becomes top it is at least $P_a$. These statements include denominator ties. Compactness on each of finitely many loss and bank choices makes strict improvement uniform when both limits exceed $p$.

For the converse, throughout the square every ordinary optional magnitude other than position 1 lies strictly below $P$. The checker compares them on all fourth-order cell vertices. On a cell the signed fourth is linear and each optional magnitude is convex. Pick an old bank without 1. At a maximizer of $W_a/P$ lose $b$ and lose 1 if purchased, filling unused losses away from $a$. The fifth is at most $P$. At a maximizer of $W_b/P_a$ keep both upgrades, lose 1 if purchased and fill to two other losses. The fifth is at most $P_a$. The denominator is at least the corresponding upgraded magnitude. This works against **every** purchase of the required two positions. If both upgrades are erasable the [earlier answer](campaign55_twin.md) uses $P$ in both places and the old cap $p$. Protecting $b$ instead exchanges the two indices.

## First event and equality chords

For a fixed fee and signs let $F_b$ be the full set where $W_b/P=M_b$. If $C_3=P$ anywhere on $F_b$, the protection never changes $N_b$. Otherwise put
\[
 g_*=\big(\min_{F_b} W_a/P\big)^{-1}
\]
with infinity at zero. Then $N_b=M_b$ through $g_*$, including equality, and $N_b<M_b$ above it. This follows by compactness, since a maximizer of the old ratio must remain a maximizer with unchanged denominator to keep the value. In particular at the old switching gain $g_b=1/(pM_b)$, whenever admissible, a protected gain strictly between $g_*$ and $1/(p M_a)$ forces a strict score improvement above $p$. This locates an effect before having to reoptimize the entire protected low-gain floor.

The computation reconstructs each fourth-order polygon by naming a signed fourth row and three signed higher rows. At ties enumerate all such choices before taking the convex hull. Every edge or interior vertex is among the mandatory crossing vertices of [LIV](campaign54_fox.md). Each polygon is given by linear inequalities and the total doubled area is two. Cut each polygon at $R_a=0$ and $x=y$ so that $W_a$ is affine. The signed derivative may point either way. On each piece scale the homogeneous vector $u$ to $u/P(u)$. This preserves convex hulls up to reweighting, makes $W_a/P$ linear, and makes $W_b/P$ a maximum of affine functions. Its maximum is obtained at a vertex. The entire maximizing face for any one affine term is spanned by vertices at equality. Thus the least $W_a/P$ on the whole locus is found on the retained vertices, **including any new kink along a contact segment**. For the $C_3=P$ test use the three signed higher rows on this same piece. A nonnegative linear gap can vanish on the face only if it vanishes at a generating vertex. This handles both isolated ties and closed equality chords.

For an arbitrary protected gain the exact remaining search is
\[
 N_b=\max\left(\max W_b/C_3,\quad\max\frac{W_b}{\max(P,g_aW_a)}\right).
\]
Use third-order mandatory vertices for the first term. For the second, on each cut polygon add just the new edge intersections $g_a W_a=P$. On either side of that line the denominator is positive affine and the numerator convex. The vertex argument therefore still applies. The implementation uses exact homogeneous interpolation and verifies every new contact against the original mandatory and upgraded values.

## Which edge first moves the answer?

There is an exact one-sided rule, even at tied derivative prices. Write $\lambda=1/g_a$ and normalize vertices by $P$. Let $A_i=W_a/P$, $B_i=W_b/P$ there and $h=1/g_*$. Start from **all** vertices $i$ with $(A_i,B_i)=(h,M_b)$. Assume $h>0$ and $C_3>P$ on $F_b$. For $\lambda$ just below $h$,
\[
 N_b = M_b-(h-\lambda)
 \min\left(\frac{M_b}{h},
       \min_{i\to j,\ A_j<h}
       \frac{M_b-B_{ij}}{h-A_j}\right).
\]
Here $B_{ij}$ is the affine extension to $j$ of $B$ on departure from $i$ along the edge, including the correct absolute-value sign. An empty inner list costs infinity. Indeed the constant third-order bound is strictly below $M_b$. The only original vertices still competitive near the change are the specified starting points. Keeping one stationary gives slope $M_b/h$. Every other candidate is a new edge intersection $A=\lambda$. For it to remain competitive as $\lambda\uparrow h$, the limiting edge point has to satisfy $B=M_b$. An interior maximum of a convex function on an edge makes the entire edge maximal. The endpoint with $A<h$ rules that out by the definition of $h$. Thus the limit is a listed starting point. On that initial segment linear interpolation gives the displayed slope. Finiteness of the edge list makes the rule exact on some nonempty interval. A lower slope means a moving contact beats every stationary one. This describes the mathematical contact even when the gain constraint $g_a\ge1$ skips over the first segment.

## The physical tests

Six unordered pairs, four sign choices and two choices of protected label give 48 directed tests at each price. For each also include **every** fourth-order transition price of $b$ with its prescribed side. There are 39 full polygons before cutting and between 64 and 75 vertices after cutting for each $a$. The event counts below use the raw threshold $g_*$ before enforcing $g_a\ge1$. Visibility means that the protected reading could become largest somewhere, at gain $g_{\rm vis}=1/\max(W_a/D)$.

| Common normalized price | Tests | $g_*<g_{\rm vis}$ | Finite $g_*$ | Unique first moving edge |
|---|---:|---:|---:|---:|
| 0 | 48 | 48 | 48 | 48 |
| 100 | 48 | 37 | 48 | 48 |
| Fourth-order switches | 96 | 62 | 93 | 93 |

The three exceptions to finite onset all have $a=15$ on the negative side and $b=23,26,35$ on the positive side. At the final switches of these three profiles the protected reading can vanish on the contact locus. Hence even unbounded gain on that reading leaves $N_b=M_b$. In the other direction, at price zero protection modifies the branch **before** the protected value can possibly be largest. Across the 48 tests at 100, fifteen thresholds are already below one. This refutes using visibility as a substitute for testing the service floor.

At zero derivative price the checker also verifies
\[
 1<g_*<\min\left(g_{\rm vis},1/(p M_a)\right)
\]
for all 30 ordered price and label classes covering the 667 bans with either choice of survivor. The strict lower bound follows from the optional-row comparison. Pick $g_a$ strictly in the resulting interval. For every $g_b$ between $1/(pM_b)$ and $1/(pN_b)$, excluding the upper endpoint, the joint guarantee strictly exceeds $p$. Giving both rows the old erasure risk would cap each single upgrade at $p$ or less. This gain includes the value of protection itself.

A second check keeps protection fixed in both controls. For a concrete joint price use
\[
 g_a=\max(1,2g_*),\qquad
 g_b=(1+\max(1/p,g_aM_a))/N_b.
\]
At zero derivative price $g_aM_a<1/p$ for the following two tests. With the protected reading alone upgraded the price strictly exceeds $p$. With only the second upgraded and the first still protected at unit gain it is $1/(g_b M_b)$. The **joint** price lies strictly between those two. The first moving edges use the indices of the sorted vertices in the respective protected meshes, starting at zero.

| $a,b$ | $g_*$ | Initial edge | Slope multiplied by $h/M_b$ | $g_a,g_b$ | Joint | Second alone |
|---|---:|---:|---:|---|---:|---:|
| 23,35 | 8.435011 | 27 to 40 | .570299 | 16.870023, 194.983124 | .02409473 | .01527393 |
| 35,23 | 3.440943 | 15 to 59 | .747748 | 6.881886, 221.833506 | .02409473 | .01508634 |

Indeed the first example moves on to edge 40–68 by twice the onset. Protecting 23 at price 100 changes the raw onset across the four sign orders $++,+-,-+,--$ to $2.977466,8.435011,4.183719,0.653896$ respectively. The same visibility threshold $7.184528\ldots$ is later than the onset at $++$ and earlier at $+-$. For the reversed roles the onsets become $2.965838,2.978158,4.160797,0.572567$. At $++$ the new worst contact for the reversal at the tested gain is already limited by the third mandatory value.

The [ledger](../artifacts/campaign56/foxhold.json) reconstructs all 2,588,383 old winners with repetitions by the earlier exact counting formula. It evaluates one physical plan from each price and label class at zero and at all four signs for 100. In all 150 trials the stated gain test survives literal substitution of the old bank, the two distinct losses and the ordered magnitudes. Both rows of the table lose purchases 0 and 4. At zero the near-edge formula is additionally verified for each ordered pair at $\lambda=(255/256)h$ by full clipping. Event records contain ordered labels and signs, common price, equality vertices, raw onset, visibility, $N_b/M_b$ at the tested $g_a$, a contact, all first directions and normalized departure slope. The contact $(-1,-1)$ denotes the third-order bound, equal nonnegative indices a stationary vertex and two different indices a cut edge. A null onset denotes infinity. Prices and ratios are floored in units of $10^{-18}$. The exact low-gain optimum when $v>p$ remains open. In particular no strict gain over **both** singly upgraded plans at fixed protection in that region is asserted.
