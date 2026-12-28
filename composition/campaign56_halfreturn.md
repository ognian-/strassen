# LVI · Elimination with a one-dimensional complementary pairing

[Question](campaign56_plan.md) · [Zero pairing](campaign56_fullspan.md) · [Implementation](fiftysix/halfreturn.py) · [Record](../artifacts/campaign56/halfreturn.json) · [Direct tests](../test_composition56_halfreturn.py)

**In a minimal $X_{7,7}$ solution a pair of singleton readings cannot have equal absolute values.** This finishes the equal-mark problem, including coupled components. Two ingredients were needed. A single invertible cell fixes which combinations of contrasts retain the earlier blockwise equations. A second test works even when no such cell is guaranteed.

## The remaining profiles

Use the notation of [the full-sum proof](campaign56_fullspan.md#equal-marks-and-independent-positive-positions) and the [two equal halves](campaign56_twohalves.md). Two marks on either side at equal magnitude force exactly two on both sides. The ordered span pairs now satisfy $7\le d_P\le d_Q$, $d_P+d_Q\le16$. The fully scalar case was excluded already.

At dimension seven the nonmark scalar groups are a pure pair and four triples. At dimension eight there must be a pure pair, two scalar triples and a conic. At dimension nine with a pure pair, the remaining four residual ranks have either two conics, one $(3,5)$ component and a scalar triple, or one $(2,4)$ component and two scalar triples. These counts use the positive half of rank seven. Once the pure pair consumes its one spare slot, each remaining component of rank $r$ must use $r$ positive and $2r$ negative slots by the intersection argument. At dimension nine without a pair the only possibility is two scalar triples and a $(3,5)$ component with four positive and four negative slots.

Write $\lambda$ for the weight on row address 2 and $1-\lambda$ for the weight at 4. With distinct projections the corresponding column pair is at $2,4$ or $2,6$ as in [the two normalizations](campaign56_twohalves.md#the-fully-grouped-case), called cases one and two. Repeated projections were excluded by trace when both pairs are pure and by the three aligned readings when the column pair is auxiliary. Every scalar triple with one positive and two negative entries is now fixed by its support and $\lambda$ via weights $(1,A/B,-A/B)$ with $A,B$ affine. Require each numerator and denominator nonzero on every selected triple.

For clarity all tests below use one common value of $\lambda$ per candidate. Univariate equations are obtained after clearing denominators. Intersect the rational roots of the first nonzero polynomial with the zeros of every later one, dropping forbidden values. An identically zero system leaves every rational value outside the finite forbidden set.

## Restoring a rank-one complement

At dimension sum 16 the complementary pairing has rank one. Suppose first that both pairs are pure. Let $p$ and $q$ denote their coefficient relations, using the two weights in reversed order and negating the second, with denominators cleared. Write $[r,s]=r^\top H s$. The pivot $[p,q]$ is nonzero since the pair sign cell has determinant $\pm2$ and the original weighted pairing is one. For every $r\in\ker P$ the **corrected** contrast
$$
                 r^*=[p,q]r-[r,q]p
$$
annihilates $\ker Q$ under this pairing. Therefore $H^\top r^*$ is an evaluation on $Q$. This reestablishes equation (1) of the full-sum proof on each column component individually.

### When there is a scalar column triple

For each candidate row and column triple, enforce the scalar cell and the four equations $[r^*,s]=0$ with both relations $(0,1,1),(A,-B,0)$ on each triple. Across all choices of the two single positive slots and their two negative partners on each side, the scalar test gives 2,168 and 2,648 admissible individual cells. The rank-one correction leaves zero and eight respectively. No common column triple works with two disjoint row triples in either case. This excludes $(8,8)$ and $(7,9)$ with both pairs pure and a column triple.

At $(7,8)$ one cannot use that correction since the complementary rank is two. Instead require **all four row triples** before scoring one column triple. The 1,440 row layouts per case give 224 and 480 passing choices respectively, with no possible second disjoint column triple at a common parameter. This calculation uses just the original scalar cells.

At $(7,9)$ with **no** pure column pair, the [three aligned positive readings](campaign56_fullspan.md#why-at-least-three-positive-readings-must-align) give an auxiliary pair with no relation assumed. With the third aligned positive slot selected there are 224 ways per case to realize the four scalar row triples subject to alignment. Test every column triple disjoint from all three selected positives. None gives the four scalar cells at a parameter preserving alignment. Even one was necessary.

### When there are two column conics

This leaves $(7,9)$ with two pure pairs and the column conics. For each of the 1,440 row layouts take one conic support $D$ with two residual positives and four negatives. Include the first residual positive, giving $3\binom84=210$ supports after exchanging the two conics. Take the eight relations from the four row triples and correct them as above. Write $g$ for each of the five row readings supplied by the pure pair and four triples. On $D$ require
$$
         \sum_{y\in D} (H^\top r^*)_y(1-g_y)=0
$$
using the singleton at zero as the comparison. The panel multiplies affine coefficients, producing polynomials of degree at most four. Of 302,400 combinations in each normalization **none** survives. The independent tests evaluate the corrected contrasts directly on all sixteen addresses for several rational specializations, including the pivot contractions. This completes the equal case.

The distinction between auxiliary and actual pairs is essential. The former supplied the readings needed to solve triples even with a coupled block. Only the latter supplied an actual relation for cancelling a rank of the complementary pairing. At rank two a next test is to find two disjoint cells whose complementary minor is forced nonzero, correct every remaining contrast against that minor and retain the cases where it vanishes separately.
