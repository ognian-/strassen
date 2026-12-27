# Campaign LIV · Which zeros are safe just above the sharp price?

[LIV scope](campaign54_plan.md) · [LIII product price and observations](campaign53_tradeoff.md) · [Exact schemes](campaign54_pencil.md) · [Graphs and controls](../artifacts/campaign54/unitcurve.json) · [Two weightings](../artifacts/campaign54/opposite.json) · [Uniform bound](../artifacts/campaign54/editbound.json)

Use the original coordinates of $2\times2$ by $2\times m$ multiplication. The short coordinates, in row order, are the four entries of the left matrix. A block means one of the $m$ columns. A product costs one and has the form $s\otimes b\otimes w$ with an arbitrary short reading, input reading and output. Let $R$ be the product count, $k$ the number of cells differing from the multiplication tensor and $z$ the number of these that were originally zero. Count actual changes, including in cross blocks. Set
$$
 D=7R+6k-24m,\qquad g=2(R+k)-7m.
$$
Both are nonnegative by [LIII](campaign53_tradeoff.md). We work over the binary field or with integral products and integral changes.

**At $D=1$ the sharp answer is $z=0$. Every change is a deletion.** Write $R=6a+1$, so $g=m-2a$. The entire list of possible supports is as follows. A block with three deletions keeps just one genuine entry.

| Full erasures | Three deletions | One deletion | Intact | Construction after full erasures |
|---:|---:|---:|---:|---|
| $g$ | 0 | $a-1$ | $a+1$ | $a-1$ six-product pairs and an exact seven-product pair |
| $g-1$ | 1 | $a$ | $a$ | $a$ six-product pairs and one isolated product |

Omit a row with a negative count. All choices of named blocks and corners work. For instance $m=3,k=4,R=7$ allows three supports in the first row and 96 in the second. The [counts through thirty blocks](fiftyfour/unitcurve.py) keep physical names. The structural restriction on supports does not force the actual product list to be a disjoint union. See the [projection and recombination test](campaign54_pencil.md).

For arbitrary slack we obtain
$$
                       z\le \min(k,4D,32g).
$$
The [determinant argument](campaign54_pencil.md) gives the $g$ bound and a stronger statement when $g=0$. The constants at general slack are upper bounds. One extra edit costs **six** units and one extra product **seven**. Both already permit changing a zero on just two blocks. The [integral controls](fiftyfour/unitcurve.py) start with a six-product pair. For the edit, change a short coefficient of the product with two coordinate long factors. For the extra product at fixed $k=1$, restore the omitted entry and change a zero at those same long coordinates by adding a single product. Thus the literal one-unit result needs its normalization. For $R_m(k)+1$ on the first branch of the [rounded curve](campaign53_tradeoff.md), $g\le3$ and hence $z\le96$. On the second nonzero branch $D\le13$ gives $z\le52$. At eleven blocks and 22 products, 18 changes would give $D=-2$. The 19-change optimum has $D=4$, outside the classification table.

## The exact bill for reducing to a matching

First work over the binary field. Drop $p$ isolated fully erased blocks, put $q=m-p$, $d=g-p$ and use the [specified-product charge](campaign53_tradeoff.md#specified-products) on the other blocks. Treat changes as edges from input blocks to output blocks, including loops. For a block write $t,u$ for its outgoing and incoming counts and $v$ for the number of genuine deletions. The local allowance for undos is
$$
 x=(t-1)_+,\quad y=(u-1)_+,\quad b=x+y-\min(x,y,v).
$$
Request $\min(x,y,v)$ genuine undos first, then enough on either side to leave at most one edge on that side. Use the original degrees for every request. Let $E$ be the number of distinct undos and $L=\sum b-E$ the number requested at both ends. Genuine undos in the minimum are requested just once. The result is a partial permutation with $h=k-4p-E$ changes.

By [LIII's charge table](campaign53_tradeoff.md#restoring-entries-to-reach-a-partial-permutation), $2d\ge\sum b-S/3$. Here $S$ counts the exceptions with $v=1$, degrees 1 and 3, and two identical supplies of the missing code on the larger side. At each such exception request the two extra edges. They can be undone by one product since their short labels and one long factor coincide. Each proposed pair conflicts with at most two other pairs, one per edge. Greedily choose at least $S/3$ disjoint pairs, say $\eta$ of them. Use one product on each and one on every remaining undo. This proves
$$
 F=E-\eta,\qquad \delta=2d-F\ge L,\qquad
 W=3(R+F)-10q+2h\ge0,\qquad
 D=W+\delta+2\eta.                                                \tag{1}
$$
The inequality on $W$ is the [partial permutation estimate](campaign53_tradeoff.md#four-observations-with-partially-specified-entries). The identity is exact, with $R+F$ an upper budget even if some projected products vanish.

## One unit

Removing any block incident to five or more distinct changes would lower $D$ by at least six, a contradiction. An isolated block with $r=2$ or 3 genuine deletions and no other incident change costs at least $4-r$ products beyond the rest. In the block, choose a long side on which the remaining slices are independent. Substitute on that side to kill $4-r$ products and project away the block on the other side. The cross blocks are zero, so the remaining array is unchanged. The contribution to $D$ is at least $4-r$. This rules out two deletions. Three force equality on the rest and give the second row of the table by [LIII's classification](campaign53_pairing.md). Assume neither occurs below.

If $D=1$, (1) gives $\eta=0$. If $W=0$, the equality argument at the end of [LIII](campaign53_tradeoff.md#equality-and-the-limits-of-the-result) forces $2(R+F+h)=7q$. This gives $d=0$, making $\delta=1$ impossible. Consequently
$$
 W=1,\quad \delta=L=0,\quad F=E=2d,\qquad q=2a+d,\quad h=a-1+2d.     \tag{2}
$$
No smaller set of undos can yield a matching, since paying one product per undone cell would give $W\le0$, again impossible. In particular every choice of minimum undos has the same bill and can be tested.

### First restrict the possible components

Recall the [partial observations](campaign53_tradeoff.md#the-maps). A replacement $M$ sends each short unit to a matrix. Observe specified rows $P$ and columns $Q$ and use the minimum completion rank
$$
 c(G)=\operatorname{rk}(PG)+\operatorname{rk}(GQ)-\operatorname{rk}(PGQ).
$$
Average over the eight square symmetries including transposition of the long axes. For genuine deletions first substitute out the two leaves, then quotient the free row and restrict the free column, all on the same decomposition. Use the LIII weights $(10,17,2,14)$. Each surviving product costs at most 108. Intact blocks demand 360 and genuine deletions 288 including the pivots. The allowance for additional costs is exactly $36W=36$.

For a cycle of length $n\ge2$ the [adjacent pair test](campaign53_tradeoff.md#paths-and-cycles) gives an excess of at least $(132n-\min B)/8$, with $\max B=576$. Test only cycles with all pair entries at least $132n-288$, through length six. A path with $n$ edges already earns $132n/8$, so test only lengths one and two. The [checker](fiftyfour/opposite.py) recomputes the pair array, checks the counts by traces of powers of the threshold graph and uses direct ranks after symmetry reduction.

| Component | Numbers of orbits tested by length | Least excess by length |
|---|---|---|
| Wrong loop | 2 | 1 |
| Path with edges | 3, 36 | 27, 50.5 |
| Cycle starting at length two | 24, 8, 4, 1, 1 | 28, 55, 144, 231.5, 291.5 |

Only three orbits survive. A wrong loop uses the opposite short bit, that is, both indices differ from the position in its long block. A path is one opposite edge. A cycle consists of two identical opposite labels in reciprocal directions. The last two possibilities cannot occur together or twice.

### Which edges can be kept together?

With (2) there is no special consolidation, and the sum of the two LIII charges at each block must equal $b$. The [small table](../artifacts/campaign54/opposite.json) checks that if $v>0$ then $\min(t,u)=v$. Thus only one side can have excess edges beyond the genuine ones. That side can keep **any** one edge by its choice of $b=\max(t,u)-1$ undos. With $v=0$ the two sides can independently keep one each when nonempty.

An off-target edge cannot have degree at least two at both ends in the bipartite graph. Otherwise both ends could request its removal, saving an undo. This applies also to a wrong loop, where the two sides belong to the same block. It follows that **any matching of off-target edges extends to a minimum undo choice**. Prescribe them at their high ends, if any, then fill the unprescribed choices arbitrarily. A degree-one opposite side cannot remove the edge selected.

Two disjoint cross-block edges must therefore be reciprocal. In this case any further cross-block edge would be disjoint from at least one of the two, forcing a parallel copy, which would have high degree at both ends. Neither participating block can also have a true deletion or a wrong loop. All other blocks have at most one change by the isolated-block argument and the degree rules. Thus $d=0$.

If there are cross-block edges but no disjoint pair, they form a star in the bipartite graph. Only the block at the center can require undos. For just one edge either end could play that role. Indeed a wrong loop with no incident cross edge must occur alone, and at a participating block it can increase only the degree of the participating side beyond one. A genuine deletion at a participating block increases only that side beyond one unless the block also has another genuine deletion. In that case the smaller side consists solely of the genuine deletions and still costs no additional undos. Thus $E\le4-1=3$ and $d\le1$. With no cross edge, $d=0$. In particular when $d=1$ one can keep a single cross edge in a matching. The [independent census](fiftyfour/unitcurve.py) checks extensions by enumerating the matchings on 996,459 labelled four-block graphs after the local filters, allowing parallel edges and ignoring bit labels.

### Price the three survivors together

Use two of LIII's tests, the order-twelve $K$ and the scalar all-ones reading $J$, and four new ones. For each new test of order $n$ keep the first $r$ rows and columns. Rows are integers with the low bit first. The images are in short bit order $00,01,10,11$.

| Test | $n,r$ | Four lists of rows |
|---|---|---|
| A | 2,2 | $(0,2),(2,0),(0,1),(1,0)$ |
| B | 4,3 | $(3,12,0,3),(4,0,9,3),(7,15,10,0),(4,12,7,11)$ |
| C | 4,3 | $(13,6,11,5),(7,12,14,8),(14,10,7,1),(9,6,9,1)$ |
| F | 5,2 | $(8,0,30,4,30),(0,8,30,12,2),(6,31,15,5,6),(0,8,25,8,25)$ |

Weight $(K,J,A,B,C,F)$ by $(2,1,1,2,3,1)$. The [exact sums](../artifacts/campaign54/opposite.json) give **29 for every nonzero short label**, 99 for an intact block and 17 for a center after substitution, hence 75 for a genuine deletion. The other costs are

| Pattern | Required | Extra |
|---|---:|---:|
| Opposite loop | 80.5 | 5.5 |
| One opposite cross edge and its two blocks | 186.5 | 12.5 |
| Reciprocal pair | 167.5 | 17.5 |

The entire allowance in (2) is
$$
 29(6a+1+2d)-99(q-h)-75h=5+7d.
$$
For $d=1$ the required cross edge is too expensive by half a unit. For $d=0$ even a wrong loop is too expensive by half a unit. Thus $d=0$ and all $a-1$ remaining changes must be genuine, proving the first row. The additional observations were found by varying small binary matrices with equality on a six-product pair and optimizing weights over the successful choices. Only the displayed finite rank calculations are needed.

### Integer values

Reduction modulo two cannot drop any edit or product at $D=1$. The two support patterns therefore exhaust the integer case. To determine values, work over the rationals. The $2a$ blocks in pairs require all their indicated products even if the remaining one-cell changes have arbitrary values. Adding their missing correction products gives an exact array requiring $7a$ by the dimension bound. Any nonzero entry in a fully changed block would require an additional product by elimination. In the second pattern, first allow for the product required on the extra block. Two nonzero entries there would require at least two by independence on one long side. This also handles $a=0$. Hence all fully changed blocks vanish and the extra block, if present, retains its single one. After elimination and restoration on the $2a$ blocks, each correction is part of an exact $7a$-term scheme. The [trace identity](campaign54_pencil.md) forces every such coefficient to be one. This proves the claimed integer values.

## A uniform estimate at both large and small edit budgets

The matching argument yields a second useful price even without (2). Apply the four tests $K$, the scalar off-diagonal reading (mask 6), C and F with weight one each. Now the [costs](../artifacts/campaign54/editbound.json) are 11 for a singleton short label, 12 for each other nonzero label, 40 for an intact block and 8 for a center, hence 32 with its two pivots. Wrong loops cost 36 or 33.

Each edge in any longer component earns at least one unit above the baseline of $40q-8h$ in total, as follows. In tests with partial observations write $M=PGQ$ for the observed intersection at the diagonal block and $N=PN_e Q$ for an arc, with $P,Q$ here repeated on the two long bits. If $Z$ spans the left nullspace of $M$, the extra rank in the block row is bounded by
$$
 \operatorname{rk}[M\ N]-\operatorname{rk}M=\operatorname{rk}(ZN).
$$
Sum these block row bounds. The ordinary off-diagonal scalar test has invertible diagonal and needs no intersection charge. The other tests have full row and column ranks on the respective observations. After averaging, the intersection charge per edge is at most six, leaving at least two on paths. On a cycle of length $n$ the [pair bound](fiftyfour/editbound.py) for the other two ranks is at most $76/8$ for the whole cycle. To retain one per edge it remains to test cycles with all pair entries strictly above $8n$ through length nine. There are $2,2,4,1,1,1,1,1$ orbits in order. Direct ranks give excesses of at least $3.5,9.5,14,21.5,27.5,33.5,39.5,45.5$ respectively.

Let $z_0$ count the off-target edges still in the matching. Some of the undone off-target edges can be charged a second way. Of those $E$ undos, exclude the $2\eta$ edges merged in pairs and the $L$ requested at both ends. Let $z_1$ count the remaining off-target undos. They are singleton products and **all can be spared as leaf pivots at once**.

Indeed at a block retaining a genuine deletion the local requests must have removed every other incident change. This follows from taking genuine undos first. If some genuine deletion survives, one side had only genuine deletions and the entire local allowance deletes everything except one on the larger side. Therefore no edge counted by $z_1$ joins two blocks with retained genuine deletions. Project the leaf-input slices onto the central outputs at all such blocks. They remain independent and none of these $z_1$ products contributes there, so input pivots can avoid all of them. After substitution the leaf-output slices are unchanged by the zero leaf rectangle. Project them to the central inputs. Any of the $z_1$ products meeting a leaf output had its input outside all these blocks, unchanged by the input substitution. Thus output pivots can also avoid them. Each surviving singleton saves at least one from the per-product allowance, even if a projection kills it.

The result, including (1), is
$$
 z_0+z_1\le 12(R+F)-40q+8h=4W,\qquad
 z\le z_0+z_1+L+2\eta\le4D.
$$
For integer products, if reduction modulo two drops $b$ changes, it drops at most $b$ off-target changes and decreases $D$ by at least $6b$. This transfers the estimate.

The sharper bound near either branch in the statement is useful when the other branch has large slack. Tightening the constants, finding the first $D>1$ that permits an off-target edit, and classifying the smaller integral points away from these faces remain separate questions.
