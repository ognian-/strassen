# One observable survives the six-release cancellation

[Review](../../campaign57_gln.md) · [Source experiment](../../campaign57_turnarchive.md#the-six-outside-decisions) · [Code](release.py) · [Data](../../../artifacts/campaign57_pilot/gln_release.json)

Among the eight frozen sign tables the row `3.11.shuffle.2` has top contrast zero and changes direction four times on some paths. **Its signed trace under the swap of centers 1 and 3 is $-2$. Dropping just the permutation sign gives zero.** This statement concerns the status table. The two exact single-release cumulants already rule out this swap on the numerical data.

## 1. Which observation is equivariant?

Write $f(S)=1$ if the sign after releasing $S$ reverses the initial sign, and zero otherwise. The labeled centers are $(1,3,4,7,8,9)$ in increasing bit order, the marked triple $(2,5,6)$, the cells $(1,1),(4,6),(7,2)$. The entire support in integer mask notation is
\[
 7,\quad24,\quad36,\quad44,\quad56,\quad60 .
\]
The only permutations preserving it are identity and swapping the first two labels. Both also preserve the entire stored status triple on all 64 vertices. The exact numerical samples for masks 1 and 2 have different rational cumulants, compared without rounding. We lift the **sign decision** to complexes. No physical Frobenius action on a trajectory is assumed.

For a permutation $p$ preserving $f$, the total cofiber shift puts a vertex $S$ in degree $-|Z|$, where $Z=S^c$. Use the determinant line of $Z$. The equivariant Euler trace on these rank-$f(S)$ terms is
\[
  M_p=\sum_{pS=S}(-1)^{|Z|}\operatorname{sgn}(p|_Z) f(S)
     =\sum_{Z\text{ union of cycles}}(-1)^{\#\text{cycles in }Z}f(Z^c).
\]
The sign is the one in [Liu v2, Lemma 12.5(2)](https://jihaoliu.org/pdf/2612.0205.pdf#page=149), with the coefficient permutation on a fixed active vertex acting by $+1$. Here we verify the action on an actual finite complex. For a table without a specified equivariance the last sum is still defined, as a group-release experiment.

Equivalently, set all bits in a cycle equal. $M_p$ is the top multilinear coefficient on this smaller cube, as evaluation on Boolean vertices makes variables idempotent. In terms of the original coefficients it sums those whose supports meet every cycle. For one transposition this is the original top coefficient plus the two coefficients omitting just one of the swapped sites. This row's six degree-five coefficients in omitted-site order are $(-1,-1,0,0,1,0)$ and its degree-six one is zero. This proves $M_p=-2$. The full sign support is fixed pointwise by the swap. Thus retaining fixed vertices but dropping the sign would simply repeat the vanishing ordinary contrast.

## 2. Simultaneous maps matter

Place $\mathbb Z$ at active vertices, zero elsewhere. The only possible nonzero edge maps are
\[
 24\to56,\qquad36\to44,\qquad44\to60,\qquad56\to60.
\]
Giving them all coefficient one is invalid. The two paths beginning at 24 and 36 and ending at 60 each have a missing alternative around a square. With the usual incidence signs the entries of $d^2$ are $-1$ and $1$. Set the **first two** maps to identity and the last two to zero. Now each square commutes, $d^2=0$, and each surviving arrow respects the swap (this holds even on the determinant lines). When an unreleased index is removed its sign is $(-1)^j$, with $j$ its zero-based position among the unreleased indices. This verifies the actual chain action.

Cancel the two unit pairs. The survivors are mask 7 in degree $-3$ with swap eigenvalue $+1$, and mask 60 in degree $-2$ with eigenvalue $-1$. Their ordinary Euler sum is zero but their equivariant sum is $-2$. Tying the labels as one binary release before forming the cofiber reduces the latter degree from two unreleased sites to one. The ordinary Euler sum on that five-cube is $-2$.

These maps are one explicit realization. There is also a map-independent lower bound over characteristic zero. In the required representation on vertices the Euler character of a swap is $-2$. Therefore any such equivariant cofiber has total cohomology dimension at least two. This bound is attained. The nine commuting zero/identity choices give total dimensions $2,4,6$ with counts $3,5,1$. Over a field all nonzero scalar choices on a fixed support normalize to ones by changing bases along a forest. In this example the maps determine how much cohomology survives, and the equivariant Euler trace supplies the common obstruction.

## 3. Decision price and controls

Optimal worst-case cost uses one coordinate query per step. On a nonconstant subcube take one plus the minimum, over unread coordinates, of the maximum of the two residual costs. The constant cost is zero. For the selected row the child pairs for the six possible first reads are
\[
 (5,5),(5,5),(4,5),(5,4),(5,5),(5,4).
\]
Thus exact degree five coexists with deterministic query depth **six**. The folded degree and depth are both five. The two inputs are constrained to agree in the folded experiment. This is a change of legal experiments, with no free access to an arbitrary original history.

| Table | Degree | Depth | Number of symmetry permutations | Signed trace distribution |
|---|---:|---:|---:|---|
| 3.10.original.1 | 6 | 6 | 48 | 24 each at $1,-1$ |
| 3.10.original.2 | 6 | 6 | 2 | $2,0$ |
| 3.10.euler.2 | 5 | 5 | 120 | all zero |
| 3.11.shuffle.2 | 5 | 6 | 2 | $0,-2$ |
| Four constant zero rows | — | 0 | 720 each | all zero |

The Euler row is the pullback ignoring center 4. It is an upper set, so identity along all active edges is valid. Its cofiber is acyclic by the identity factor, checked by rank at every degree. Contrast with the shuffled row where the ordinary trace also vanishes. The two square rows allowing four sign changes have respectively 36 and 8 such orders among 720. Variation, polynomial degree, actual depth, homology and trace are distinct observations.

Run `python3 -B -m composition.lvii_pilot.gln release`. It reads the pinned [512 archived outcomes](../../../artifacts/campaign57/freezepath.json), exhausts all permutations and orders, reconstructs the eight functions, checks the child costs and reports both signed and unsigned readings. It never uses the signs to infer a symmetry of the underlying numerical process.
