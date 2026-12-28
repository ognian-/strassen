# Exactly when a three-point star decides the second record

[First threshold](campaign54_harmonics.md#proof-of-the-edit-threshold) · [LV lower bound](campaign55_supportgap.md) · [Common orbit](campaign56_commonorbit.md) · [Checks](fiftysix/axischarge.py) · [All phases](../artifacts/campaign56/axischarge.json) · [Tests](../test_composition56_axischarge.py)

For the digit and exchange signs at depths six and seven the LV search among adjacent stars already decides **all** second-threshold attainments, including negative answers. The proof classifies the cheap bijections using the possible two-bit permutations on each retained square. It also distinguishes the cyclic step bill among equal directed work prices.

Let $N=2^k=2M$ and $s(x,t)=(-1)^t h(x)$ be the sign on raw addresses, with $t$ the high bit. Count the number of nonzero Walsh coefficients after a bijection. As before $F$ charges every changed address bit over all $kN$ directed raw edits, and $S$ charges the same over the $N$ cyclic increments. Isometries applied on the output preserve both. The baseline is $(kN,2N-2)$. The named prices are
$$
 F_1=kN+4(k-1),\qquad F_e=kN+8(k-2),\qquad F_2=kN+4(3k-7).
$$
Odd and even refer to the number of negative lower signs. For odd signs the initial support is $M$. A record at $F_2$ means a strict improvement over the best support at $F_1$.

## Equality in the work bound

At either parity a strict decrease forces the XOR of all output negative addresses to vanish. Indeed the [balanced congruence](campaign55_supportgap.md#a-congruence-and-a-trap-for-greedy-choices) makes at least $M$ coefficients nonzero when the XOR is nonzero. Its original value is the top unit for odd signs and zero otherwise.

Each output bit costs at least $M$ undirected crossings, with excess at least $2(k-2)$ for every noncoordinate by the [slice bound](campaign54_harmonics.md#proof-of-the-edit-threshold). Call such a bit exceptional. For $k=6,7$ a map of cost through $F_2$ has at most two exceptional bits. Align every retained coordinate by an output isometry.

**One exceptional bit.** The action toggles the missing axis on a set $U$ of lower addresses relative to that axis, costing $4\partial U$ extra on directed edits. The odd case forces that axis to be the original top one and $|U|$ odd. Through $F_2$ the smaller of $U$ and its complement must be either a singleton or three points with two shared edges. A three-point path has boundary $3(k-1)-4$. At sizes five and above up to half, $a(k-1-\log_2 a)$ exceeds this bound by concavity and checking endpoints for $k=7$. For $k=6$ use the elementary boundary recursion in LV at sizes 5,7,...,15. Thus only a star can improve on the best singleton here.

For even signs at $F_e$, the smaller set has at most two points and a two-point set must be adjacent. A single sign-changing swap violates the XOR requirement. With two swaps of lower-axis edges, both must change signs. If both lie in the same half then the transform perturbations have equal absolute values in corresponding frequencies of both halves. Every possible cancellation in the active half creates a new coefficient in the previously zero half. If the swaps lie in opposite halves, adjacency forces them directly over one another. The sign change is then the same as switching the two top pairs on that square.

**Two exceptional bits.** The remaining $D=k-2$ bits index squares. On each square the two output signs are signed nonconstant characters with distinct masks. There are precisely $3\cdot2\cdot4=24$ such choices of ordered masks and signs, accounting for all permutations. Write $q_i$ for the number of squares where output $i$ has the diagonal mask. Write $T_i$ for the number of adjacent squares where its mask changes, and $R_i$ for the number where its mask stays the same and its sign reverses. Half of its undirected excess is
$$
 w_i=q_i+T_i+2R_i.
$$
This counts two extra internal crossings on a diagonal and two or four vertical disagreements across adjacent squares. Each $w_i\ge D$ and $w_1+w_2\le3D-1$.

* A constant diagonal mask would cost $2^D$ by itself. A constant axial mask must vary sign to be exceptional, costing at least $2D$. Both masks must therefore vary. A partition into three nonempty mask classes has $T_i\ge 2D-1$. Indeed the largest class has size between 2 and $2^D-2$ with boundary at least $2D-2$ by the cube cut recursion, and the other boundaries are at least $D$ each. Halve the total. The diagonal then costs at least one more, which is impossible.
* Each mask therefore varies over two classes. If one split has neither part a singleton, that $T_i$ is at least $2D-2$, leaving at most one diagonal square overall. With no diagonal the two splits agree, costing at least $4D-4>3D-1$. With one diagonal its bit is constant in mask outside that square, forcing the other bit to be constant there in mask too. This contradicts the assumed split.
* Each mask changes at a single square relative to its common value. A sign reversal on a common-mask class would cost at least $2(D-1)$ extra, since deleting one vertex leaves edge connectivity at least $D-1$. For the latter, take the smaller side of a cut in the deleted cube. A singleton retains $D-1$ edges. Otherwise the sides together with the deleted vertex assigned to the larger side give boundary at least $2D-2$. If more than $D-1$ edges of it met the deleted vertex, assigning that vertex to the smaller side instead would yield boundary below $D-1$ whenever the deleted-cube boundary were below $D-1$. This violates the ordinary cut bound. Hence after complementing output axes the map is identity except at one or two squares.

On two separate squares, each sole varying mask there must become diagonal. The permutation is an axial transposition on each square. For an odd sign a successful pair changes membership only along the top swap, by XOR. On one common square the altered negative set has even cardinality. To have the required top XOR difference, exactly two altered points differ by that bit. Again its sign effect is a single top swap. For even signs at $F_e$ the two switches must occur on the same square, with both masks axial since $w_1+w_2=2D$. The permutation there exchanges the two axes and may complement them. A nontrivial XOR-preserving sign change must flip all four memberships. This is possible only for a checkerboard, using one of the two quarter-turns. Its support effect is the adjacent top pair. This also accounts for the opposite-half lower swaps above, whose action on the square complements the lower axis and whose work equals $F_e$.

A common saving on an odd and an even phase is impossible through $F_2$. With one varying axis it would require opposite parities of top swaps. Separate squares permit no even improvement. On one square the two possible sign partitions across a top pair have negative pairs with XOR equal to the lower unit or to its sum with the top unit. An even improvement must send its negative pair to its complementary pair, hence preserve its partition. An odd improvement must switch between the two partition types. A permutation cannot both fix one type and map the other into that same type. This is the obstruction used in the [common construction](campaign56_commonorbit.md).

## The short dimension and the two orders of payment

At $k=4$ the 8-bit lower sign with odd count is one change from a signed character as in LV. A second record is impossible. An even lower sign has support one or four. Indeed the transform coefficients are multiples of four with squared sum 64. Support below four on the balanced 16-point cube must also be one. Two or three nonzero terms cannot square to a constant since a pair of different frequencies has no other pair of the same XOR in such a list.

For the nontrivial even case the first charge is at least 80. The driver also resolves failure at that price by checking through 84. Each bit excess is even. At work through 84 there are at most two exceptional bits. With two, the retained dimension is two and $w_1+w_2\le5$. A constant diagonal or a sign-varying constant axial mask would leave less than two for the other. Three mask classes cost at least three crossing edges and one diagonal, again impossible. Thus both vary over two masks, with no same-mask sign disagreement and at most one diagonal across the board. With a diagonal the bit using it is axial off one square, forcing the other bit there and the same split. Otherwise both axial masks switch together. Each split has boundary two, hence both parts connected. Normalize one side by output flips and a possible swap of axes. Enumerating all choices of changed squares and a single common permutation on them suffices.

With only one exceptional axis the retained two-half form is $u\mapsto u+g$ along that axis. For a character target the original sign exponent is affine plus $g$ and must use that axis. If the axis is lower, $g$ must be affine in the top bit with **constant** derivative, since the original exponent has this property. Transferring its nonlinear dependence to the top axis instead, after discarding all affine terms involving either axis, cannot raise the boundary. A top-axis change reaching a character has even weight, so cannot have boundary five. At boundary four, the only nontrivial choice up to complement is an adjacent pair since a four-point minimum cut is an affine face. The driver tries every top change leading to a character and the square cases. Failures through 84 all admit top changes at 88, proving their least directed cost. Its listed cyclic increment count at 88 is for the exhibited witness.

For a top subset $U$, direct cyclic counting gives
$$
 S=2N-2+2\left(\sum_{x=0}^{M-2}|1_U(x)-1_U(x+1)|
   -|1_U(0)-1_U(M-1)|\right).
$$
A single swap pays the minimum $2N-2$ exactly at a seam. At a checkerboard, also compare the two quarter-turns and the lower-axis double swap directly. Thus for $k=6,7$ both the minimum $S$ of a strict drop at each attained threshold and the minimum $S$ realizing its best support are certified. For a control reverse the priorities using the [LIV cyclic Gray construction](campaign54_harmonics.md#reversing-the-priorities) with $S=N$, $F=(2k-1)N$. This is a fixed map, without optimizing over all cyclic Gray labellings.

## Every phase

Keep one representative of each complementary pair, on schedules A = 01133454430 and B = 01022313324 and the eight exchange histories. Each reported result therefore applies to both halves. Use all 11 or 42 repeated phases and every largest contiguous window as in LV. Each odd case reaches its first price and has a successful seam. The fourth column counts successful second records where **no** optimal singleton can be extended to any improving star. The even column uses every relevant first-price shape, including the additional short-dimensional permutations.

| Population | Lower length | Second record at $F_2$ / odd | Cannot extend | First at $F_e$ / even | Fixed Gray saves / total |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 64 | 41/42 | 16 | 64/68 | 42/110 |
| B | 64 | 36/54 | 14 | 50/56 | 54/110 |
| Exchange | 64 | 67/84 | 38 | 84/84 | 84/168 |
| Exchange | 32 | 11/17 | 0 | 22/27 | 16/44 |
| A | 8 | 0/20 | — | 13/20 | 20/40 |
| B | 8 | 0/14 | — | 17/26 | 14/40 |

At length eight, six even cases per schedule already have support one. Among the others one A and three B cases need 88. For instance A message 28 phase zero has no successful adjacent top pair. Swapping the two lower addresses 3 and 6 in both halves reaches one with $(F,S)=(80,26)$. On B message 7 phase zero at length 64 the best first support is 24 while the best star has 26, and the best extending a first optimum has 36. **No** bijection through $F_2$ improves on 24. Conversely for that message at phase one the best singleton reaches 30, the best star 28 and any extension of a best singleton leaves at least 42.

Restoring the contiguous-step price makes the alternate checkerboard actions consequential. On the repeated A, B and exchange cases they lower the best $S$ of a strict even drop on 47,50,59 representatives respectively. On the short exchange board they lower it on nine. For A message 7 phase one, supported size 50 drops to 46. Among adjacent top pairs the best support needs $S=258$, where a lower-axis alternative reaches it at $250$. At exchange phase 24 no common adjacent pair works, which also rules out all alternate square actions at the even threshold. At phase 29 precisely two common pairs work, $(18,26)$ and $(48,56)$. Neither is checkerboard on every label. The common step price at the first successful directed cost is therefore 262.

Archive rows give message, phase, parity, initial support and Gray support. Odd rows then give singleton and strict star results, minimum support among extending stars and among all stars. Even rows give top-only and expanded adjacent results followed by the short-dimensional optimum with a witness. Each threshold result is [least step charge of a strict drop, minimum support, its least step charge, changed lower addresses], null for failure. For the expanded list try both quarter-turns and the lower-axis swaps on the listed square when it is a checkerboard. Failed thresholds at the larger dimensions exclude those work prices only. No optimality claim is made for the expensively mixed maps above them.

Run `python -B -m composition.campaign56 axischarge`.
