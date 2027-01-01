# The price of knowing which reading disappeared

[Assessment](campaign62_atc.md) · [Original contract, §4](lxii_atc/note.md) · [LXI reference prices](campaign61_renewal_references.md)

Fix $t=D+1$, $S=t(t+1)/2$. Buy a fixed ordered list of honest direct sums of the marks. Each returns one exact scalar and costs its dimension, including a lost or corrupted reading. Recover all $t$ traces. Allow $d$ deletions and up to $e$ arbitrary wrong values among survivors, preserving their order. The locations of the wrong values are hidden. No adaptive change of panel or unknown gain is included.

| Disclosure of deletions | Least readings | Least total when length is free | Peak attainable at this total |
|---|---:|---:|---:|
| Positions given | $t+d+2e$ | $(d+2e+1)S$ | $t$ |
| Positions hidden, $d\ge1$ | $2t+d+2e-1$ | $(d+2e+1)S$ | $t$ |

These are separate optima. Every bound is for arbitrary data of the [local model](campaign62_atc.md), which contains a real neighborhood of zero in $C$ coordinates. Use two conjugate unit phases on every length and vary the angles independently to obtain the neighborhood in $h$, then apply $G$. A homogeneous collision can always be scaled into it. If the gain is also unknown and common, even perfect data at any number of marks cannot distinguish a small rescaling of the subject with the inverse rescaling of the gain.

## Necessary observations

Named deletions and substitutions require injectivity after removing any $d+2e$ rows. Otherwise delete $d$ of them and split remaining disagreements between two corruptions of size at most $e$. For hidden positions keep $2e$ common initial rows in reserve, remove $d-1$ fixed other positions and consider one unknown deletion in the rest. Any collision there can be made into a full collision by splitting the discrepancies in the reserved prefix. If fewer than $d+2e$ rows exist even the named bound fails.

For one hidden deletion among $L'$ readings, the maps deleting the first or the last must each have rank $t$. Their images in dimension $L'-1$ intersect in dimension at least $2t-L'+1$. For every common output the two inputs must coincide, hence that input's full word must be constant. Consequently the intersection has dimension at most one. This proves $L'\ge2t$.

Each coordinate $C_{w-1}$ must occur in $d+2e+1$ rows. Each touch costs at least $w$, even allowing marks above $D$ which touch only the last coordinate. To attain the bound repeat each coordinate consecutively that many times. In the received list read the first $2e+1$ positions of each block **at its original start**. Each received index has moved by at most $d$ slots toward the front, so the sources of those positions remain within the block. Majority works. Peak $t$ is necessary to buy the last coordinate.

## Achieving the reading minima

For named loss take rows $(1,s,\ldots,s^{t-1})$ at distinct positive integers. Independence of any $t$ suffices. For hidden loss it suffices to handle $d+2e$ deletions, since two explanations of the same received word agree on at least $L-d-2e$ aligned good entries. Take $L=2t+d+2e-1$ and rows $(1,X_i)$ with $t-1$ initially free entries. For $t=1$ use repetition.

For two lists of $2t-1$ increasing indices $a,b$, equal reports imply
$$
 c+X_{a_i}u-X_{b_i}v=0 ,
$$
where $c$ is the difference of the first input coordinates. With $t$ aligned equal indices generic row independence suffices. Otherwise the directed matching $a_i\to b_i$ consists of isolated loops and disjoint paths. Strict monotonicity rules out longer directed cycles.

The square matrix on $(c,u,v)$ is generically invertible. To see this, fix a nonzero real projective vector of these unknowns. For $u\ne v$ the $2t-1$ linear conditions on the rows are independent. Each loop has a nonzero coefficient. Peel each path from the starting end if $u\ne0$, or the other end otherwise. The unknown varies in dimension $2t-2$, one too few to fill row space. More explicitly, on each normalized coordinate chart choose any invertible pivot minor and solve for those row entries. The smooth parametrizations have dimension at most the ambient dimension minus one, hence images of measure zero. For $u=v\ne0$ without loops the same argument applies. With loops we have $c=0$, at least $t$ independent path conditions and only $t-2$ projective parameters. The case $u=v=0$ forces $c=0$.

Thus every required determinant is a nonzero polynomial. Their product including all needed row minors is nonzero, so successive univariate interpolation gives a positive integer specialization. The same determinants work over the complex numbers. All coefficients can therefore be realized by direct sums. This existence argument can consume large dimensions.

## The single loss and the next price question

For $d=1,e=0$ the note attains its three simultaneous optima in each row. A named loss admits the incidence path of edge weights $t,1,t-1,2,\ldots$ with vertex readings and peak $t+1$ for $t\ge2$. Leaf elimination toward the lost vertex works over the integers. With only peak $t$, two rows containing the last coordinate are identical, impossible at minimum length. Anonymous loss uses two consecutive copies with peak $t$. At $t=1$ the peak is always 1.

More generally, at the named reading minimum the peak is at least $t+\min(d+2e,t-1)$. A peak $t+c$ with $c<t-1$ confines all rows touching the last coordinate to its span with the first $c$ coordinates. Independence of every $t$ rows allows at most $c+1$ such rows. The [path checks](../artifacts/campaign62/atc.json) cover every deletion through $t=20$. For the next experiment compare sparse paths and stars under bounded numerical error, and find the minimum peak at the hidden reading minimum for two losses with three or more coordinates. Count integral multiplicities and calibration readings explicitly.


### An exact two-loss test at $t=2$

Write $X=C_0,Y=C_1$. With two named deletions the minimum four readings cost at least 10 in total and peak at least 4. Use $X,Y,X+Y,X+rY$, where the last is $S_0+S_2$. Any two span. Total 9 would force three occurrences of each coordinate with no multiplicity or higher charge, so two sums coincide. At peak 3 only three row directions are available.

With hidden losses the minimum five readings cost **14 in total and 5 at peak**, both sharp. Buy $X+zY$ with
$$
 z=(r,0,r^2,0,1).
$$
The five costs are $4,1,5,1,3$. For nonconstant reports the quotient of the second minus first by the third minus first identifies the surviving coefficient triple. The possible ratios, including infinity, are
$$
 (1-r)^{-1},1,-r/(1-r),1-r,-r,\infty,r^2,0,-r^2/(1-r^2).
$$
Only the same triple $(r,0,1)$ repeats. The positive ambiguity $r^2=1-r$ is impossible since $r^2$ is rational. No triple is constant, so constant reports identify $Y=0$.

For the converse every four-row subpanel has a nonzero constant output by the intersection argument. Normalize it to one. The system for constant output one on all five is consistent, since any inconsistency of affine equations in two variables has a witness on at most three rows by elimination. Thus physical rows lie on one affine line missing the origin. Readings are arbitrary affine functions of the row positions on that line. No position can occur three times. If one occurs twice, each region before, between and after its copies can contain at most one other distinct position. Otherwise two different two-valued triples have identical repetition patterns and an invertible affine map carries one to the other, producing a collision. Two repeated positions leave no room for a third. In order $ABAB$ the triples $ABA,BAB$ collide. In $AABB$ a third would have to precede the second $A$ and follow the first $B$. In $ABBA$ it must lie outside the $A$ pair and inside the $B$ pair. At least four distinct rows are necessary.

Write each row $(a,b)$ in the $X,Y$ coordinates. Four distinct first coefficients cost at least $0,1,2,3$ sorted, four distinct second coefficients at least $0,2,3,4$. A constant first coordinate must be positive, giving total at least $5+9$, peak at least 5. A constant second costs at least $10+6$ with peak at least 5. Otherwise four distinct points already cost at least $6+9$. Peak 4 would require $(3,0),(2,1)$ among them since the distinct integral first coefficients must have a maximum at least 3 and only one row type can have zero second coordinate. Collinearity forces $(1,2)$ at cost 5. This proves sharpness. One extra reading drops the total to 9 and peak to 2 by repetition.


### How the minimum-length surcharge grows

At $t=2$, fixed $q,j$ and $d\ge1$ hidden deletions without errors, let $N=d+3$ be the minimum length. At that length the least peak dimension is $\Theta((\log N)^2)$ and the least total is $\Theta(N(\log N)^2)$. This quantifies the difference from the linear total at free length. It uses the higher marks even though the subject stops at $S_1$.

No row may repeat three times, since any triple can be all that remains. The number of direct sums costing at most $P$ is bounded by the number of partitions of all integers through $P$. For $s>0$ its logarithm is bounded by
$$
 sP+\sum_{k\ge1}\frac{1}{k(e^{ks}-1)}\le sP+2/s.
$$
Expand the logarithm of the partition product at $e^{-s}$ and use $\sum k^{-2}<2$. Taking $s=\sqrt{2/P}$ and counting the cheapest half of the rows forces both lower bounds.

Conversely choose increasing nonnegative integers with distinct ratios $(v-u)/(w-u)$ over all increasing triples. With $k$ already chosen, equality of a new triple ratio and an old one excludes at most one possible next integer. Two new ratios with different initial pairs can agree at most once too, by cross multiplication. Skipping the $O(k^5)$ forbidden integers each time keeps the maximum $O(N^6)$. Divide every integer by a common $Q^h$ where $Q=q^j$ and $h=O(\log N)$ makes all the values $z$ less than one. Buy $X+zY$. Each base-$Q$ digit in place $\ell\ge1$ needs at most $Q-1$ copies of $S_{2\ell+1}$ because $C_{2\ell+1}=Q^{-\ell}Y$. Thus each reading costs $O(h^2)$ including $S_0$. Any three surviving reports either identify the triple by its ratio or reveal $Y=0$. This proof directly links digit geometry and the probe price. The spacing shrinks with $N$, leaving a separate stability problem.
