# Finishing the marked cases at dimension sum sixteen

[Common pivot and both marks](campaign57_scalarcells.md) · [One-mark equations](campaign57_freecells.md) · [Unmarked rectangles](campaign57_voidcells.md) · [Tests](../test_composition57_jointside.py)

**Any minimal rational solution of the four-site $X_{7,7}$ equation at dimension sum sixteen has no singleton on either side.** The conclusion concerns solutions minimizing the sum and then the number of used slots, as in [LVI](campaign56_fullspan.md). The unmarked lower bound of four invertible sign cells applies to every remaining rectangle at this sum. The argument makes no exclusion at smaller dimension sums.

We already excluded two marked sides and the marked $8+8$ case. Here the marked side $Q$ is one of the two ends of the $7+9$ profile. Keep the notation $s,t,T,g_i,f_i,u_i,W_i,F_i$ from [the one-mark calculation](campaign57_freecells.md#what-a-single-mark-measures), with the mark at zero and the first column pair at $(1,2)$. Call a pair ordinary in this chapter if the four values of $T$ are distinct and avoid one. Otherwise there is a signed unit or there is a zero with no signed unit.

## The additional triple calculation

On three determined row pairs, test a scalar column triple $Y$ among the unused slots. Its projective vector $q$ must be orthogonal to the two $W_i$, and the two corrected $F_i$ must be parallel to it. Require $FW^\top=0$ on $Y$ and all minors of $F$ to vanish. Try a nonzero row of $F$ first, then the cross product of the two $W_i$. In either case check the three nonzero weights and nonzero normalization. Where that representative vanishes, specialize again, retaining ambiguous families. The [equations](fiftyseven/_triplecell.py) and [list](../artifacts/campaign57/triples.json) use the same bivariate rational covering test as for a pair.

For an ordinary first pair only three of $47\binom{13}3$ trials remain. The indices in this chapter start at zero in the corresponding archives.

| Row layout index | Column triple | Necessary parameter set |
|---:|---|---|
|15|5,8,13|$s^2+t^2=2s$|
|17|5,8,13|$s^2+t^2=2s$|
|22|6,10,12|$(5/3,-1/3)$|

Their 6,144 transported restrictions admit **no fourth row pair**, even allowing different parameters on the triples. For a first pair with a signed unit or a zero, use the [univariate calculation](fiftyseven/tripletests.py). It has 38 signed-unit and $2\cdot47$ zero trials, including possible vanishing pivots. The [survivors](../artifacts/campaign57/tripletests.json) are all in the zero case.

## The mark on the span-nine side

There is then exactly one pure column pair and at least one scalar triple by the [first reduction](campaign57_freecells.md#a-zero-or-signed-unit). Five pure row pairs are required. The ordinary first pair has already failed. For a signed unit normalize $s=1$. At most two row pairs fit in the four-address unit plane, so at least three must be determined, which the univariate result rules out.

For a zero with no unit, all five row pairs are determined. Each can meet the zero level in at most one end. At least one must meet it since only eight nonzero addresses are available. On three pairs the number meeting it can only be $0,2,3$ by the preceding calculation. Two disjoint pairs both avoiding the zero level would now give the forbidden count one together with a pair meeting it. Thus **at least four** must meet it. The two rows of the case list with count three have 6,144 transported restrictions, again admitting no fourth pair. This [last count](../artifacts/campaign57/fivecross.json) keeps the column triple fixed while transporting its address by the dual transformation.

## The mark on the span-seven side

Now there are seven scalar components on $Q$, with at least three pure pairs in addition to the mark. On $P$ there are at least three pure pairs. Select any three on each side.

**No ordinary column pair.** If the first one were ordinary, two further disjoint pairs force layout 11 or 38 of the [two-pair test](../artifacts/campaign57/freecells.json). Neither appears on the triple list above. Without any scalar triple, at least five column pairs are needed since a mark, four pairs and two blocks of size four already cost seventeen. Thus at least four further pairs must work together. On layout 11 more than one pair of disjoint supports exists, but only one pair of such supports has a common permitted parameter. There cannot be three simultaneous disjoint supports.

In layout 38 orient the three row pairs as $(0,1),(4,9),(12,5)$. They carry the same two nonzero weights by their projections. Their readings have period 2 under binary addition. At every slot 4 to 15 at least one of the last two readings differs from the first by twice a nonzero weight up to sign, checked directly on the signs. Hence each surviving supplementary column pair has a unique coefficient vector, fixed by a nonzero difference and by its scalar normalization.

Every such pair occurs on just one of two curves. For disjoint supports the common parameter test never permits two different curves. On either curve the twelve possible supports comprise three complete two-by-two bipartite graphs on cosets modulo $\{0,2\}$. Two disjoint edges from one graph are translates by 2 with exactly the same weights, forbidden by the [translate lemma](campaign57_scalarcells.md#a-further-prohibition-from-the-half-argument). At most three further pairs are possible.

**What happens at zero and at one.** Each column pair must consequently have a signed unit or a zero. For each of the 141 row lists of the [earlier one-mark calculation](campaign57_freecells.md#a-zero-or-signed-unit), require two additional disjoint column pairs of either kind. Use the same scalar projection, normalization and duplicate checks between the two additional pairs. Retain every unresolved option. The [test](fiftyseven/_sevenside.py) leaves only seven lists, all with a signed unit and exactly two selected transverse row pairs. This also excludes every orientation with three transverse row pairs, and the zero case without a unit. Balanced pairs with a signed unit are included.

We must justify that two transverse pairs can be selected. A normalized unit plane contains at most two of the three pure row pairs. If two lie in it they are parallel and fill the plane. The third cannot be parallel to them, since then its two heights would agree outside the plane. Thus the two parallel pairs are determined by the row configuration. A second column pair placing two row pairs inside would have to yield the same plane. Its two addresses would again belong to the three nonzero annihilators of that plane's direction space. Two disjoint two-element sets cannot do this. Among the three pure column pairs choose one leaving at least two row pairs transverse. Since three transverse pairs failed, the last pair is inside the plane.

**Return to the internal pair.** Normalize $s=1$ again. On the [seven lists](../artifacts/campaign57/lastaxis.json), the additional disjoint column pairs have determined coefficients whenever both survive. In particular no pair of unresolved options was dropped. Let their scaled readings at row $x$ be $T_j(x)$ with scalar target $d_j$, for $j=1,2$. On a proposed internal row pair $(x,z)$ of weights $(a,b)$ impose
\[
 a(T_j(x)-d_j)+b(T_j(z)-d_j)=0.
\]
Also require the row of three complementary pairings of $(b,-a)$ to have all minors zero against the corresponding row of each known pair. These are homogeneous linear equations in $a,b$. Use any nonzero equation to determine the ratio, keeping a possible family if they all vanish. Require both weights and their sum nonzero. No normalization divides by an unknown polynomial before checking its exceptional zeros.

The [return test](../artifacts/campaign57/readbackpairs.json) leaves only $(1,2),(5,10)$ as transverse pairs, with four possibilities for the two further column pairs and the internal row pair. Each fixes the internal ratio. The final scalar count now matters. The remaining three scalar components have at most nine slots. They must include another pair or three disjoint triples. With the internal ratio in hand repeat the corrected test on all three row pairs and all remaining supports. The [final sweep](fiftyseven/jointside.py) has **no survivors**. The longest [exception list](../artifacts/campaign57/jointside.json) checks $0,\pm1,\pm3,\pm1/3,\pm5,\pm1/5$. This completes the marked exclusions and illustrates why passing a compatible subrectangle alone cannot certify the whole partition.
