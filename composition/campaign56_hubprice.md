# LVI · Price a common incident block before projecting it away

[Prediction](campaign56_leafprice.md#choice-before-the-cross-tests) · [LV localization](campaign55_offtarget.md#localizing-a-smallest-obstruction) · [LIII maps](campaign53_tradeoff.md#the-single-product-and-block-calculations) · [Tests](fiftysix/hubprice.py) · [Binary ranks](fiftysix/_hubprice.cpp)

For a first binary example of a changed zero in $2\times2$ by $2\times m$ multiplication, minimize $D=7R+6k-24m$, then the number of blocks $m$. Here $R$ counts products and $k$ differing tensor cells. By [the simultaneous pivot result](campaign56_leafprice.md), $D\ge4$. **The changes form a partial permutation also for $D=4,5$.** In particular one violating block, even with arbitrarily many ordinary exterior blocks, cannot attain four.

## Localization with the crossing cells retained

By LV, for $D\le5$ outside the partial permutation case, $g=2(R+k)-7m=2$. All edits of original zeros must meet every violating block. We can choose one such block, the hub, whose deletion leaves only genuine deletions on distinct blocks. Indeed LV separately excludes the exceptional situation in which no such choice exists. Keep as one local group the hub and all its neighbours. All other blocks are intact or have just one genuine deletion.

Each diagonal or crossing cell in a block pair has number $4(2i+j)+s$, where $i,j$ are the long output and input bits and $s$ the short bit index. Use the [LV table](campaign55_offtarget.md#localizing-a-smallest-obstruction) including the input and output rank test. At most two crossings each way are possible. A neighbour can receive one and send one without violating. List unordered collections of such neighbours, matching any subset of the two sets of crossings to common neighbours. If a neighbour has a genuine deletion or has two crossings the same way, it too violates. Then it must be the **only** neighbour, every wrong cell crosses between it and the hub, and we apply the table also there. Repeated cells on the same pair of blocks are forbidden. This includes some equivalent descriptions with opposite choices of hub, which cost nothing in a lower bound.

Identify cases under the eight simultaneous flips and transpositions of LIII. This gives 20,603 representatives with a distinguished hub. For each, the checker retains the entire local tensor including all unedited zero cells. It evaluates 72 observations on the group before deleting anything in it. The order $9o+j$ is that of [LV](campaign55_offtarget.md#what-survives-at-three).

## Exterior accounting

Let $n,e$ be the number of blocks and edits in the local group. If there are $t$ intact exterior blocks and $p$ exterior deletions, then
$$
p=t+14-2D+n-2e,\qquad
R-2p=4t+4n+8-D-2e .
$$
Here $m=n+t+p$, $k=e+p$, and each exterior deletion pays for two leaf substitutions. Equivalently $p-t=14-2D+n-2e$. On a nonnegative weighting of observations let $a$ be a product upper price, $b$ the intact price, and $f$ a lower price for the remaining center. For $b+f=4a$ the required local price must be at most
$$
 (4n+8-D-2e)a-(14-2D+n-2e)f.
$$
This is independent of exterior size. Only the inequality $b+f\ge4a$ is needed for the same upper bound. With $\delta=2b-6a$ and $f=4a-b$ the allowance is $bn-\delta e+a(D-6)+\delta(7-D)$.

Apply the two LIII prices, the LIV price on six maps and all eight orientations of each LV weighting. **No group survives at four.** Fourteen survive at five. For the latter, use further nonnegative prices `EXTRA` recorded as dictionaries of observation indices. The search for them used a linear program with all fifteen short product charges bounded by one and $b+f\ge4$. Only the resulting integer coefficients and inequalities matter. Ten further groups fail. For a surviving group with $p-t<0$ the lower price for the centers is still multiplied by $p\ge0$ before eliminating $t$.

## Descend through the incident group

The four remaining arrays are supported on two blocks. Use $A,B,X,Y$ for short unit vectors of indices $0,1,2,3$, respectively. Long coordinates are ordered by block and then bit. In all four, the only crossing is at the lower-left group, the satellite's output and the hub's input.

| Hub deletions | Crossing in lower-left block | Satellite deletions |
|---|---|---|
| $A$ | row 0 column 1, short $X$ | none |
| $A$ | row 0 column 1, short $X$ | $Y$ |
| $A,B$ | row 0 column 0, short $X$ | none |
| $A,B$ | row 0 column 0, short $Y$ | none |

In the first two, the ordinary input and output leaves of every genuine deletion are still usable, since the crossings touch only the surviving coordinates in deleted blocks. Eliminate those leaves as well as the exterior leaves. Use $a=40,b=136,f=24$. In the first row $p=t+2$ and the residual group price must be at most $5\cdot40-2\cdot24=152$. In the second $p=t$ and at most one product remains locally in the same accounting, so the bound is 40. The second and first LV lists respectively give **154 and 44**.

For the exact computation let $G$ denote the lifted local matrix, $P,Q$ its observation maps and $U,V$ the submatrices of eliminated columns and rows, including all internal coordinates of their images. Their intersection vanishes, and the original leaf inputs and outputs are individually independent on the respective sides. After quotienting by the columns of $U$, restricting to the kernel of $V$ and keeping the observations that descend, the rank cost is
$$
 \operatorname{rk}\binom{PG}{V}-\operatorname{rk} V
 +\operatorname{rk}(GQ\ \ U)-\operatorname{rk} U
 -\operatorname{rk}\begin{pmatrix}PGQ&PU\\VQ&0\end{pmatrix}.
$$
Indeed the observed-row term is the first difference less $\operatorname{rk}(PU)$, as the columns of $U$ already come from $\ker V$. The observed-column term similarly loses $\operatorname{rk}(VQ)$. Both subtractions cancel against the corresponding terms for the doubly observed matrix. The [independent check](../test_composition56_hubprice.py) takes explicit kernels.

### The two last rows

Here $p=t$. Before substitution the nonzero local rows are
$$
 \begin{pmatrix}
 X & Y & 0 & 0\\
 S & 0 & A & B\\
 0 & 0 & X & Y
 \end{pmatrix},\qquad S\in\{X,Y\}.
$$
Substitute out the second input together with the exterior leaf inputs. They are independent on disjoint rows. In addition to the usual freedoms this adds an arbitrary row of multiples of $Y$ on the first local output. Eliminate the exterior leaf outputs in the usual way. These were unchanged by the input substitution. Then descend only at exterior centers. We are left with $4t+4$ products, a price of at most 160 beyond the diagonal exterior charge. In the first local row **keep the coefficients** of the added multiples. Otherwise the quotient could eliminate the obstruction.

For the three local columns, the new first row is
$$
         (X+\alpha Y,\ \beta Y,\ \gamma Y)
$$
with bit index $\alpha+2\beta+4\gamma$. The added row over the exterior is specified by one binary vector $q$. The exterior-to-local entries in this convention occupy the upper-right rectangle of the lifted matrix. Its lower-left rectangle is zero after descent. To see the exact effect on each of the three ranks, write it as
$$
                    \begin{pmatrix}M&U\\0&E\end{pmatrix}.
$$
Its rank in excess of $\operatorname{rk}M+\operatorname{rk}E$ is the rank of the map from $\ker E$ to $\operatorname{coker}M$ induced by $U$. The latter has nonzero rows only in the first local output, and there it uses just the observed or descended version of $Y$ times the coefficients of $q$. For transposed probes the code first transposes and exchanges their observation maps, bringing the matrices back to this upper triangular convention.

The exterior is block diagonal. For each of the four center types only the presence of a nonzero component of $q$ matters, since an image included twice is unchanged. For the intact copies only the span of their two-bit coefficient rows matters. Indeed each copy contributes the image of its kernel under the corresponding linear combination of two maps. A linear combination of previously present coefficients cannot enlarge the sum of those images. There are exactly five such subspaces, giving $16\cdot5=80$ possibilities, independently of $t$. Include even the ones that would need more blocks. The score for the local group is its ordinary observed price plus the first two rank excesses less the third. The intact and center scores already paid above do not include these excesses.

The first LV weighting gives the following **minimum over the 80 exterior profiles**.

| $S$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $X$ | 168 | 168 | 166 | 170 | 162 | 170 | 164 | 168 |
| $Y$ | 170 | 168 | 172 | 166 | 168 | 170 | 174 | 164 |

Every entry exceeds 160. For a control, just quotienting the row by $Y$ after that input pivot gives first-LV prices 156 and 158. The gap is caused by sharing the substitution across entries, independent of how its exterior support is distributed among the blocks. The tests also compare whole matrices including explicit exterior blocks against the rank excess calculation.

## Conclusion

**Both four and five require a partial permutation in a smallest binary counterexample.** The first slack for a changed zero remains in 4–6, with the [integral example at six](campaign55_offtarget.md#small-exact-exclusions). By LV, the only remaining budgets have $g=1$ at four and $g\in\{1,2\}$ at five. This is a localization result for a first example. It does not exclude arbitrary partial permutations or assume any general additivity of edited multiplication costs. The next price test should retain the free row coefficients at the ends of the residual paths, comparing the supports they must share at the two ends of a cycle.
