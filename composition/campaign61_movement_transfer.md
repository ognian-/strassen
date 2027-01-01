# A fixed reading for two kinds of continuation

[Movement](campaign61_movement.md) · [Prediction log](sixtyone/movement.md) · [Exact comparison](sixtyone/movement_transfer.py) · [Masks and obstructions](../artifacts/campaign61/movement_transfer.json) · [Independent checks](../test_composition61_movement_transfer.py)

On the reservation problem at 572, **one parity bit on the two outer letters of a four-letter start suffices**, provided the first letter uses at least three fixed groups. If the instrument instead accumulates an anonymous function of the number of completions of each triple, it needs six symbols. The very same six-symbol instrument works on every local omission test with up to 65 positive partners. Five suffice on those alone.

These prices apply to a fixed observation, installed before it is known which ambiguity must be resolved. They measure its output alphabet. They do not measure the effort to construct the input list, the storage of the table or the number of possible physical placements.

## Testing the anonymous inverse in reverse

Take all 61 reservation pairs from [the two-four shape at 572](campaign60_movement_forest.md#what-the-long-path-remembers) for which the short paths spend the same gaps and adjacent payments and even permit precisely the same *named* endpoint triples. For every legal triple $(e,x,y)$ let $m$ count the legal choices of $z$ in a local start $(e,x,y,z)$. Preserve the actual endpoint $e$, distinct internal gaps and the outstanding payments until computing this count. In addition to the fresh payment $y+z$, the amounts $x+y+z$ and $e+x+y+z$ must be new longer distances. The two length-three sums cannot be equal since $e≠z$. This recovers the earlier individual witnesses and includes every legal local start, without assuming the path can be finished.

Write $P_j=\sum m^j$. The total $P_1$ alone distinguishes 59 pairs. The other two give the following readings, with the position counted from zero among the stored ambiguities of that palette.

| Palette, position | $P_1$ | Least and greatest positive $m$, left | Same, right | $P_2$, left and right |
|---|---:|---|---|---|
| 0, 5 | 139 | 2, 7 | 2, 6 | 659, 649 |
| 3, 6 | 197 | 1, 8 | 3, 8 | 1,121, 1,103 |

Thus both [three-number observations](campaign61_movement_moments.md) work here too. In fact $P_2$ by itself **always** distinguishes the pair on this panel. It counts ordered pairs of four-letter starts sharing their first triple, with repetition allowed. For the restricted template $P_1+kP_2$ modulo $r$, the first success is $r=17,k=13$, by trying every $0≤k<r$ in order. The coefficient on $P_1$ is fixed at one. Putting an arbitrary common lookup *after* reading the exact square sum needs just two colors. After the specified reduction modulo seventeen it needs four. For each scalar put an edge between the two values on each obligation and color the resulting graph. Try increasing numbers of colors, assigning a most-constrained vertex next and introducing new colors only in order. This visits every legal coloring up to color permutation.

## Turning the first letter into part of the measurement

Retain a partition $g$ of physical endpoint names and a table of bits $B(g(e),z)$. Report the parity over **all** legal starts of this table entry. The start's middle letters play no role after checking legality. This is a fixed list of binary switches, with one final bit for each reservation.

For a fixed partition the two reservations in each pair must differ in parity. Take their symmetric difference, reduce the occurrences of each projected letter pair modulo two, and require dot product one with the installed table. Solve all 61 equations at once. Failure admits an odd list of equations whose left sides sum to zero. The same test applies to other projections.

* The final gap alone fails. So do the sum, absolute difference and signed difference of the outer letters. Marking which of the two remaining ends is physically lower also fails, even retaining the exact last gap.
* Counting triples by their number $m$ of completions fails for parity tables, even if indexed jointly by $m$ and the physical endpoint.
* With the two outer letters retained in order, only first labels 7 through 13 occur in nonzero columns. Below are all partitions of those labels up to renaming groups. Extra labels may be assigned anywhere.

| Groups | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tested | 1 | 63 | 301 | 350 | 140 | 21 | 1 |
| Passing | 0 | 0 | 85 | 230 | 120 | 20 | 1 |

One optimum groups $7,8,9,12$ together, puts 10 alone and joins 11 and 13. The masks in the archive give the exact final-gap switches. If the rule could instead be selected separately for each pair, the earlier single named four-letter witness would already suffice. The simultaneous test measures the cost of retaining one common instrument.

## A common additive instrument

For a fixed finite abelian group $G$ install one value $f(m)∈G$ for each possible count. Report $\sum f(m)$. Subtract $f(0)$ from every entry, since the two lists being compared have the same length after padding. The charge is $|G|$. This use of anonymity differs from the outer-letter reading, where each phase knows the first and fourth letter.

**Return to interval omissions.** At a single marked job compare local lists with given $P_1,P_2$ and up to 65 positive partners, taking $m$ to be the number of valid triples with each other job. The 148 repeated keys in [the earlier census](campaign61_movement_moments.md) give 160 unordered pairs after including every pair in a repeated class. One pair, index zero, includes the abstract class $(N,a,b)=(4,3,1)$, impossible for nonempty intervals. Its lone opposite partner would have to be omitted every time after the marked deletion, whereas a single matched job always extends to a maximum matching there. All 159 other pairs admit [explicit interval boards](campaign61_movement_singular.md#where-the-local-moment-problem-is-singular) of 66 active jobs. The upper tests include the abstract control.

* Index 4 compares $(11,8,3)$ with $(9,4,4)$. All differences of multiplicities are even. This defeats any group of exponent two, including the noncyclic group of order four. At index 20 the shapes $(21,15,1)$ and $(15,1,1)$ give differences divisible by three.
* In the cyclic group of order four write $x_j=f(j)$. On eight actual interval comparisons the following expressions would all have to be nonzero, in archive order $4,46,60,65,70,71,90,98$.
  $$
  \begin{gathered}
  2x_8,\quad 2x_8+2x_{20},\quad 3x_{24}+2x_{28},\quad 2x_{28}+x_{40},\\
  2x_{20}+2x_{28},\quad 2x_{20}+x_{24},\quad 3x_{40},\quad 2x_{24}+2x_{40}.
  \end{gathered}
  $$
  Hence $x_8$ is odd, $x_{20}$ even and $x_{28}$ odd. Each of $x_{24},x_{40}$ is nonzero and cannot equal two. Both are odd, contradicting the last requirement.
* A five-symbol cyclic table succeeds on every pair. The archive supplies it bin by bin. Using just $m^3$ instead needs modulus 37 on the 160-pair panel. The same minimum holds for $\binom m3$, since the lower moments already agree and every smaller modulus fails in a direct comparison. The five-symbol table misses eight of the 61 reservation pairs when sent back unchanged.

**Returning with the cheaper alphabet.** On reservations, index 41 already has all differences even. For each of $r=3,4,5$ test the cyclic group directly. In the 61 differences of completion histograms only $m=0,\ldots,9$ can have nonzero coefficient. For every pair and every residue form the subset of the $r^5$ choices for bins five through nine that produce its negative. For each of the $r^4$ assignments to the first four positive bins, remove the indicated subset for each pair. The survivor count is zero for all three group orders. This proves the lower bound six even allowing a completely new table.

One cyclic table of order six works on **both** populations, checked against all 221 differences. Its entries at counts zero through nine are
$$
 (0,2,0,4,1,1,2,4,5,4).
$$
The remaining entries through 64 affect only the omission comparison. The tables are constructive certificates chosen by searching for weights that repair currently missed pairs. The proof of sufficiency uses direct evaluation of those weights. All impossibility tests are exhaustive or algebraic.

The bounded result has a sharp limitation. With increasing board size even an arbitrary additional *nonadditive* finite reading eventually fails for the [isolated job](campaign61_movement_singular.md). With all jobs available, counting how many partners have positive incidence already suffices alongside ordinary degree. A prospective transfer is therefore to expose the support size of every legal oriented start in one reservation at once, then ask for reconstruction from the collection of degrees over all residual ends, including the other doubled and tripled classes. In reverse test whether distinguishing the site of the first cut rescues parity on the omission board before computing its whole union.
