# Campaign LV · An independent final elimination for rational product fifty

[Primary argument](campaign55_lastmarks.md) · [Second verifier](fiftyfive/recheck.py) · [All 38 provisional matchings](../artifacts/campaign55/recheck.json) · [Exact tests](../test_composition55_recheck.py)

The two remaining support profiles for the rational four-copy $X_{5,10}$ problem both fail a second elimination. This check shares the [structural reduction](campaign55_sevenaxes.md) and the [layout generator](fiftyfive/lastmarks.py) with the primary argument. It regenerates the 1,167 representatives of 39,824 layouts. From there it constructs the graphs in a different order, solves different necessary equations and checks the reserved slots directly. It reads no archive. Its scope is the final elimination, conditional on those common inputs.

## Choose a space of centres before pairing the frequencies

Use the notation of the primary argument. The Walsh matrix is $H_{yx}=(-1)^{y\cdot x}$, the marks are $M=(0,1,2,4)$ and $B$ is the seven-address conic support. Take a basis matrix $S$ of $\ker H_{M,B}$ after reversing the address order on $B$. Write $s_x$ for the transposed rows of $S$ and $n_y$ for the transposed rows of $H_{:,B}S$ with the same reversal. Projecting the conic coefficients modulo the identity gives $LS^\top$ for a rank-two $L$ with centre $\rho=\mathbf P(\ker L)$. A matched pair requires
$$
u n_i+v n_j\in\ker L,\qquad uv\ne0.
$$

Build a graph on the twelve unmarked frequencies for each possible linear space of centres. Allow a pair freely when both vectors vanish or when both are nonzero and proportional. One zero forces the point of the other vector. Independent vectors force their line excluding its two endpoints.

* The plane graph uses free edges only.
* A line graph adds edges forcing that line. Require the matching to use at least one.
* Point graphs cover every forced point and every intersection of distinct candidate lines. Remove centres coincident with an $[s_x]$ and those failing the five-point conic bound from the primary argument. Keep the free edges, edges forcing the point, and edges on incident lines whose endpoints permit the point. Require a point edge or edges on two different lines.

This assigns each possible perfect matching to the smallest space it forces. For positive-dimensional spaces, remaining exclusions can be relaxed. The tests compare all 24,537 geometric matchings and their spaces with the primary implementation, including equality of the projective coordinates after changing basis. If the reversed basis written in original order is $NR$ for the primary basis $N$, points transform by $R^\top$ and line equations by $R^{-1}$.

## Add scalar equations from the annihilator

Take a basis of forms $w$ vanishing on the forced space. There are zero, one or two such forms. Append to the scalar readings $F_k(y)$ one row per form,
$$
F_1(y)+w^\top n_y .
$$
The pair must read one on every row with the same nonzero $u,v$. Subtraction of the first row imposes $w^\top(u n_i+v n_j)=0$. This enforces the full linear constraint at a fixed point. On a line or the plane it allows different pairs to use different centres in the same space. The primary argument instead relates the directions obtained from scalar differences across pairs.

For two augmented columns let $x,y$ be their first entries and $U,V$ the lists of differences from those entries. If both lists vanish, feasibility requires $(x,y)\ne(0,0)$. Otherwise the lists must both be nonzero and proportional with $xV_k-yU_k\ne0$ for some $k$. Indeed the differences determine the ratio of the two weights and the first row fixes their scale.

Each test has at most one affine parameter. For two independently moving rows, omit each in turn and require both relaxations to pass. Retain the whole parameter family for a generically feasible pair. Otherwise take all rational roots of a nonzero minor of $(U,V)$ and retest. If all minors vanish identically, generic failure can be repaired only by simultaneous vanishing of both lists. A nonzero entry supplies the candidate roots. If both lists vanish identically and generic feasibility fails, both columns are identically zero. Intersect the necessary parameter sets across all six pairs with the layout exclusions.

| Forced space | Geometric matchings | After augmented rows |
|---|---:|---:|
| Plane | 195 | 2 |
| Line | 21,516 | 36 |
| Point | 2,826 | 0 |
| **Total** | **24,537** | **38** |

Eight of these 38 agree with the primary 16 on conic support and matching. The two necessary tests discard different candidates. Every survivor here has a reserved four-address scalar group $A$. Its nonzero weights must solve $H_{M,A}z=T$, where $T$ is the marked reading.

* For 28 matchings the left null vector $(1,0,1,0)$ pairs to $2$ with $T$.
* For eight the unique solution has an identically zero weight.
* For the last two, $A=(6,9,11,13)$ has weights $(1,3,-1,-2)$. Both require the pair $(3,10)$. Stacking the target and the two readings on all three scalar groups gives
$$
\det\begin{pmatrix}1&1&1\\1&-3&-3\\1&-1&-3\end{pmatrix}=8.
$$
The target lies outside the span of the readings.

The tests reconstruct these three obstructions directly from the archived supports and marks. This gives supplementary computational evidence for the [rational upper bound of 49](campaign55_lastmarks.md). The $7\times7$ question remains open in this argument.

## Replay

Run from the repository root with assertions enabled.

```sh
python -B -m composition.campaign55 recheck --seconds /tmp/recheck.time > /tmp/recheck.json
cmp /tmp/recheck.json artifacts/campaign55/recheck.json
python -B -m unittest -q test_composition55_recheck
```
