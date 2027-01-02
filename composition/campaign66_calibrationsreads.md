# LXVI · Reading through an odd interaction and an interior pivot

[Predictions](campaign66_calibrations.md) · [Earlier nonlinear and late controls](campaign65_calibrationsreads.md) · [Independent checks](../test_composition66_calibrations.py)

## Two inputs agreeing on the whole nonlinear contribution

Keep the common ternary encoder, the same 703 public lists, twenty positions, one announced erasure and arbitrary nonlinear readers with positions fixed before the answers. Write $F=L+N$ with $L$ one global linear encoder. Suppose on **each** list the supports of the nonlinear monomials that survive on the list admit a two-coloring in which each support meets both colors. The coloring may depend on the list. There is no bound on the number, output vectors, degrees or parities of these interactions. The minimum worst read count is **four**, even with unlimited writes. This includes any single mixed cubic $x_i^2 x_j$ which escaped the preceding odd-part argument. Per-letter nonlinearities are excluded by this condition.

Indeed for any difference vector $h$ on the list write $h=x-y$ with $x$ on the red positions and $y$ on the blue. Then $N(x)=N(y)$. On any selected positions $S$, the equation $(Lh)_S=0$ therefore forces $h_j=0$ for the letter being decoded. This gives linear decoding on precisely those positions. The [unlimited-write proof](campaign64_calibrationsreads.md) excludes three, and its linear upper works. The argument even allows any $N$ whose same-value differences exhaust the input subspace on each list.

This last sufficient test can fail on the smallest odd cycle. On three co-occurring inputs take $N=(x_1^2x_2,x_2^2x_3,x_3^2x_1)$ and $h=(1,1,1)$. Equality at $x,x+h$ would forbid a 1 at each position. A zero requires the following letter to be $-1$ and conversely. This is impossible around the cycle. This failure does not supply a three-read service. Conversely in the [signed placement comparison](campaign66_calibrationsgold.md) a bipartite graph is available **after** ordinary readings. Here the two-color choice can vary with public support but must validate the entire fixed reading set.

## An adaptive menu reaching the middle of the prefix

Keep $h$ ordinary prefix bits, the original four suffix positions, $2h+7$ replies and a single flip or invalid reply. Fix a positive constant $\delta<1$ and a bounded number $b$ of distinct pivot indices $p>\delta h$. At each pivot offer one paid bit
$$
          x_p+f_p(x_{\lceil\delta h\rceil},\ldots,x_{p-1})\pmod2,
          \qquad f_p(0)=0.
$$
The menu is public at the outset. The user can choose adaptively even to test **all** these bits repeatedly. Then
$$
                  5R(h)=2h+\sqrt{8h}+\tfrac12\log_2 h+O_{\delta,b}(1).
$$
Thus a preselected parity of arbitrary width extending from a quarter of the way through to the middle, or ending $\lfloor\log_2 h\rfloor$ before the end, preserves even the bounded-error remainder of the sharp bound. The previous trailing-window estimate gave no such conclusion for these endpoints. This leaves a single interior support chosen freely from an unbounded menu, and supports anchored at the very first bits, open.

**Proof.** Restrict to the subfamily on which every offered bit is zero, solving for pivot values successively. On the $H=h-b$ free bits each ordinary query now tests a prefix cylinder, empty or constant allowed. A query ending on a removed pivot may test a prefix ending in zero. This last possibility requires care.

Use the [height, slack and second-subtree argument](campaign63_calibrationslimits.md#lower-bound-by-retaining-a-clean-subtree) with $S=2h+7+5R-4H$. It uses the geometry of cylinders regardless of which child is tested. To recall the needed steps, a batch of $m$ calls losing $k$ levels of maximum embedded height has slack $m+5-4k\ge0$. Total slack is at most $S$. On nontight batches lost height costs at most four times the slack. Tight batches have $k=2,3$ and $2^k-1$ distinct proper tests. On the first batch of a tight run retain a clean depth-$k$ subtree and a second subtree one flip away. On each later step retain a clean depth-$k$ subtree with all negatives. The untouched second subtree gives $4d\le S-j$ for the later height loss $d$ in a run beginning at cumulative slack $j$. Thus we may assume $S=O(\sqrt h)$ by the old upper bound which ignores the new menu.

It suffices to sharpen only the runs starting through $j=\lfloor\log_2 S\rfloor$. Even the preceding bound limits total height loss by the ends of these runs to $O(S\log S)=o(h)$. In each such run the longest literal positive prefix $p$ just after its first batch lies **before** the support of every new query, since it fixes at most the cumulative loss $K$ in free bits. Its completion by free zeros is therefore also its actual completion by literal zeros. It satisfies all earlier ordinary answers and the subsequent negative answers in this run. This follows directly for any cylinder ending in 1. A projected cylinder ending in 0 could arise only from a literal question ending in 1 at a removed pivot, where this completion has 0.

Along the truthful continuation of this word, for each first changed free bit after $p$ at least two ordinary calls must catch a candidate with that first difference. These classes are disjoint since every later literal test hitting the reference past $p$ would have to end in 1. The [earlier clean-subtree charge](campaign65_calibrationsreads.md#the-negative-continuation-need-not-be-a-true-word) through height loss $|p|$ is at least $3(|p|-4j-3)/2$ outside these classes. A charged tight cut with a later first divergence would cut inside its own retained clean subtree or miss the embedding. In the later tight batches of this run charge $k-1$ proper tests inside the embedded right child that miss a common leaf. There are at least $2^{k-1}-1$ available by height loss there. Of three distinct proper subcylinders some two fail to cover the child. These charges can be avoided by one candidate for each affected first difference, using a missed leaf in the last such right child as in LXV. Thus $d/2$ more calls are outside the necessary two per class.

Combining the charges gives $d\le K+12j+O(b+1)$. Iterating yields cumulative loss $O_b(2^j)$ in this initial range. Replacing the first $\log_2 S+O(1)$ summands of the total quadratic height bound by these estimates gives $H\le S^2/8-S\log_2 S/4+O_b(S)$ as in LXIII. This proves the claimed lower bound. If a pivot instead depends on a very early positive letter, literal zeros can fail to complete the reference, which is exactly why this is a restricted interior result.
