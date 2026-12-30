# Can our cyclic Collatz readings decide the filtered inequalities?

[The five-vertex graph](slopes.md) · [Earlier offsets](../../campaign54_bridge.md#which-coordinate-does-an-offset-read) · [Product and union measurements](../../campaign55_interactions.md) · [Exact check](slopes.py) · [Results](../../../artifacts/campaign57_pilot/gln_slopes.json)

On the original six sites, designate the cyclic starts by their labels 1 through 6. Write $x_T$ for the valuation assigned to the triple $T$, $M=\sum x_T=5$, $n_i$ and $m_{ij}$ for singleton and pair marginals, and $B_t$ for the aggregate affine offset. A triple in chronological positions $0\le i<j<k\le5$ from the chosen start contributes
\[
  x_T(9\,2^i+3\,2^j+2^k).
\]
We ask whether these linear observations decide the inequalities in [the split filtered example](slopes.md). No assumption about convergence of an integer orbit is involved.

## 1. Integer weights have a short test

**Any five cyclic offsets suffice.** This is an exhaustive finite result on all nonnegative integer vectors of total five. Every pattern on five fixed successive roots determines all fifteen pair marginals as well as the sixth offset. Rotation handles the omitted root. The [computation](slopes.py) uses the [existing function](../../lv_pilot/interactions.py#L47-L49). It stores the pair counts as digits in base eight, where no carry is possible. Every repeat must give the same missing offset, the same packed count and the same decision.

| Allowed profiles | Enumerated | Different words of five readings | Admissible |
|---|---:|---:|---:|
| Zero-one | 15,504 | 15,480 | 5,184 |
| All nonnegative integers | 42,504 | 42,464 | 5,184 |

Four cyclic offsets can fail even with all singleton readings. The three types of missing pairs of starts up to rotation have these witnesses.

| Omitted starts | Admissible | Inadmissible | Common readings at remaining starts |
|---|---|---|---|
| 1, 2 | 124 135 235 236 456 | 123 135 245 246 356 | 291 356 283 330 |
| 1, 3 | 123 125 126 134 246 | 123 124 125 126 346 | 300 388 333 214 |
| 1, 4 | 124 125 126 135 236 | 123 125 126 135 246 | 312 468 254 230 |

## 2. A rational obstruction on exactly the same masks

Let $d$ be the signed edge weights of $12-23+34-45+56-16$, zero on the other edges. Use the triple coefficients
\[
 u_T=\sum_{ij\subset T}d_{ij},\qquad
 \sum z_T h_T=(h_4-h_1)(h_2-h_5)(h_3-h_6).
\]
Both have zero singleton marginals. Their six offsets are $56$ and $16$ times the same alternating vector $(1,-1,1,-1,1,-1)$. These constants follow by evaluating at the first start and rotating. Begin with the admissible boundary point having weight $1/2$ on the two triples 124, 356, and $2/9$ elsewhere. Add $(2u-7z)/100$. All entries remain positive. All six singleton readings and all six offsets are unchanged, while $w_{124}$ increases from 1 to $26/25$. This violates the cap. The exact vector is archived in units of $1/900$.

## 3. What the offsets can replace on the rational domain

**With all six offsets, eleven more pair readings are necessary and sufficient.** The proof traces the three linear conditions on the pair counts that survive when primitive variations are allowed.

In each cyclic chart let $i<j$ be the positions of an edge $e$ and put
\[
 a=(-11,-6,4,8,16,32),\qquad
 d_t(e)=a_i+a_j+4\,2^i+16\mathbf1_{i=0,j=1}.
\]
Write $J_t$ for the last three sites. Direct expansion gives
\[
 2B_t=32M+\sum_e d_t(e)m_e+32x_{J_t}.
\]
One way to check the only triple-dependent part is to use
$2^{\min T}=1+(1-X_0)+2(1-X_0)(1-X_1)+4\mathbf1_{T=J_t}$
on chronological positions, where $X_i$ denotes membership. The program checks the whole identity on each of the twenty unit vectors. Combining opposite starts gives
\[
 2(B_t+B_{t+3})=48M+\sum_e c_t(e)m_e,\qquad
 c_t(e)=d_t(e)+d_{t+3}(e)+16\mathbf1_{e\subset J_t\text{ or } e\subset J_t^c}.
\]
This uses $x_{J_t}+x_{J_t^c}$ from the six internal pair counts. The three opposite sums are all the additional constraints on $m$. The pair matrix has rank 15 and the stacked matrix with the offsets has rank 18, while the three sums already lie in the pair row space. Thus changes of the three complementary differences can be cancelled by adding a vector in the kernel of the pair matrix. Equivalently, on that kernel the first three roots select independent last-half coordinates, up to scale.

Omit edges 12, 13, 16, 36. The corresponding four columns, displayed as rows for the total pair sum and $c_1,c_2,c_3$, are
\[
 \begin{pmatrix}
 1&75&53&134\\
 1&85&70&19\\
 1&53&134&75\\
 1&104&36&2
 \end{pmatrix}.
\]
The determinant is 31,720, so the four missing counts can be recovered.

Conversely, any five omitted columns have a dependence in these four rows. Such a variation lifts to a variation on triples, with total and offsets fixed, by the rank calculation. To see it must change some complement total, observe that the kernel of the induced map from pair counts to complement totals consists of additive edge weights $\delta m_{ij}=a_i+a_j$ with $\sum a_i=0$. These have zero total on every split and form a five-dimensional space, the full kernel by surjectivity of the pair map and rank ten of the split map. If $s$ of the $a_i$ are nonzero, at most $\lfloor s^2/4\rfloor$ of the pairs between them join opposite values. The support size is therefore at least
\[
  s(6-s)+\binom{s}{2}-\lfloor s^2/4\rfloor\ge6\qquad(2\le s\le6).
\]
The dependence on five omitted columns cannot be in that kernel. Now apply the [positive cap point](slopes.md#1-the-complement-totals-are-necessary-and-sufficient).

## 4. A partial set of singleton readings

With no offsets and $0\le r\le5$ supplied singleton marginals, the minimum additional pair count is $14-r$ on the rational domain. Collapse all unqueried vertices to one vertex in the graph of omitted pairs, retaining multiple edges and counting loops twice. The exact sufficiency criterion is independence of the corresponding unsigned incidence columns. The measured vertex degrees together with the total recover the degrees of the collapsed graph.

For necessity take a minimal dependence there. Its size is at most $r+2$, since there are $r+1$ rows. For $r\le3$ the six-edge bound just proved excludes an invisible additive variation. For $r=4,5$ additive edge variations would have degree change $4a_i$ at each vertex, hence at most two nonzero $a_i$ and support of size at least eight if nonzero. This too is impossible. The dependence lifts to a hidden variation changing a split, so the cap argument applies. The full collapsed matrix has rank $r+1$ by independence of the original vertex rows, hence that many omissions are attainable. At six singleton readings the sixth was already determined.

The large difference between integer and rational costs in the offset test has a concrete source. A linear kernel calculation tests every sufficiently small perturbation through a positive point. The integer experiment restricts both ends of a perturbation to a small finite set. Which of these problems is intended must be fixed before folding the search.
