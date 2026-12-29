# One mark, two scalar pairs and the exceptional circles

[Design](fiftyseven/freecells.md) · [Two marks and the pivot lemma](campaign57_scalarcells.md) · [No marks](campaign57_voidcells.md) · [Two-variable test](fiftyseven/_oneaxis.py) · [Tests](../test_composition57_freecells.py)

At dimension sum sixteen the **eight plus eight profile must be unmarked on both sides**. For seven plus nine, if the only mark is on the span-nine side, that side has **exactly one pure pair**. In the latter case the remaining scalar groups on that side include a triple. These are restrictions on minimal rational solutions of the four-site equation. They leave the side of span seven with one mark a separate question.

## What a single mark measures

Put the marked column at zero by translation and normalize its coefficient to one by reciprocal scaling. Each scalar row component now sums to one. Send a selected pure column pair to $(1,2)$ by a binary linear change and its inverse transpose. Its coefficients are $((s+t)/2,(s-t)/2)$ with $s\ne\pm t$. Its reading $T$ at a row address has the values $(s,-t,t,-s)$ in low-bit order. Write $K=(-t,-s,s,t)$ in the same order. For row pair $i=(a,b)$ let $A=1-T(a), B=1-T(b), v_i=A-B$.

If the pair is not entirely in the level $T=1$, the two scalar equations with nonzero weights require $ABv_i\ne0$. They give the weights $(-B,A)/v_i$. Put
\[
  g_i=A H_{b,*}-B H_{a,*},\quad
  f_i=A H_{a,*}+B H_{b,*},\quad u_i=A K(a)+B K(b).
\]
Here $g_i(0)=v_i$ and $u_i$ is the pairing of the scaled row relation with the column relation. For an additional scalar component with support $Y$ and projective weights $q$, restrict to $Y$ and require
\[
 \begin{split}
 W_i\cdot q&=0,\qquad W_i=v_0g_i-v_ig_0,\\
 F_i&\in\mathbb Qq,\qquad F_i=u_0f_i-u_if_0,\\
 g_0\cdot q&\ne0,\qquad q_j\ne0 .
 \end{split}
\]
The last reading fixes the scale. Requiring $q$ to sum to one here would be unjustified. The common pivot proof gives the second line even if the chosen $u_0$ vanishes. No step divides by it. We may choose a nonzero one in a univariate test whenever available.

## Four distinct values, none equal to one

Assume $st(s^2-1)(t^2-1)\ne0$. All row pairs cross projections and are determined. Choose three. Their 62,016 disjoint choices reduce to 47 representatives under translations and the 192 changes fixing the two column addresses as a set. A row translation changes the signs of the two installed column weights, so it only permutes and changes the signs of $s,t$. This is why the noncentral condition has to be invariant under all these changes.

For a second column pair $Y$ impose rank at most one on both restricted arrays $F,W$ and $F W^\top=0$. In two variables, factor the equations over the integers. Retain every common irreducible curve and all remaining rational points. To find the latter, pair each factor of the first polynomial that is not common with the factors of one polynomial missing it. Use a resultant, then direct substitution and rational root tests. Exclude forbidden parameters and parallel translated row pairs carrying the same weights up to exchange. Use a nonzero row of $F$ or a perpendicular to a row of $W$ for $q$. If the scale, the nonzero weights or the translate test fails on a curve, also check every specialization where the representative itself vanishes. Recursing on those two zero entries handles an identically vacuous system too. This is a covering test and may retain extra points.

The [triple census](../artifacts/campaign57/freecells.json) retains 44 choices of $Y$ on ten representatives. There are nine different curve equations and the two isolated possibilities $(3/5,1/5)$ and $(1/5,3/5)$ in these coordinates. For two additional disjoint column pairs only two representatives have even overlapping parameter sets, with 1 and 108 placements.

Extend each surviving restriction by the action of the same group, transporting $Y$ by the **dual** linear map. A fourth pair must pass every triple restriction. Of 28 [compatible extensions](../artifacts/campaign57/fourcells.json), ten survive the full equations. There is no fifth extension. This already rules out a noncentral first pair when the unmarked side has span seven and the marked side has two or more pairs.

In span eight on both sides at least four row pairs and two column pairs are available. For each of the ten extensions the only remaining possibility lies on a circle
\[
               s^2+t^2=2s,\qquad s^2+t^2=\pm 2t.
\]
Use $(s,t)=(2,2z)/(1+z^2)$ on the first, $(2z,\pm2)/(1+z^2)$ on the other two. Only the excluded origin may be omitted. On the marked side five scalar components include the mark and the two pairs. A conic needs at least five addresses. The remaining two scalar groups together cost at most six. So one must find another pair, or two disjoint triples. Test the same corrected restrictions for each, allowing an unresolved family when no vector is forced. For triples use the cross product of two independent $W_i$ when necessary. The [circle results](../artifacts/campaign57/rings.json) have neither possibility, including at the rational zeros of all polynomial branch tests.

## A zero or signed unit

Every pair on the marked side must therefore have a zero or signed unit reading in the two situations under study. This conclusion requires at least two such pairs. The argument for the span-seven row side used the failed fifth extension.

* With a unit, translate to $s=1$. At most two row pairs fit in $T=1$, the four addresses with both low bits zero. The remaining pairs cross two of the other three projections and are determined. If there are exactly two determined pairs among four, the two others partition the four-address plane. Otherwise start with three determined pairs. This uses the 9 and 38 layout lists from the two-mark calculation and keeps $t=0$.
* With a zero and no unit, every row pair is determined. Take three using the 47 orbits with translations. Try both $(s,t)=(z,0)$ and $(0,z)$. Repeated heights cannot serve a pair because its weights sum to one and its reading must be one.

For each second column support $Y$ use the same projective rule, scaling by $v_0/(g_0\cdot q)$. Reject forbidden translates. Require the second pair itself to admit a zero or signed unit. Return the two readings to every possible additional row pair, using either one to determine its weights. Retain an undetermined family if necessary. Check both scalar responses, every complementary minor between determined rows and every duplicate translate. At two determined pairs require both extra rows in the partition of the plane. Across [141 lists](../artifacts/campaign57/unitcells.json) this takes 674 exceptional rational values counted with list multiplicity. No generic choice survives. In particular no unresolved family contributes.

The six surviving choices have a zero channel and the other channel of magnitude two. Each fixes a **unique** fourth row for the supplied three and the specified $Y$. Readings of this type have no level one, so a fifth row would give two choices on that same restriction. This excludes the case of five row pairs. For span eight, [all six](../artifacts/campaign57/sixcells.json) have actual weights of absolute value one on both column pairs, and each lacks even one additional column pair or triple. The tests verify directly that the two-pair restrictions themselves succeed.

Finally, with a mark and just one pair on the span-nine side, a nonscalar of span four and rank two would cost at least six slots plus a mark, a pair and three groups of at least three. This exceeds sixteen. A rank-three span-five component instead needs seven slots and forces two triples. Two conics need ten slots and force one triple. Both use every address. The argument for four plus two above cannot be reapplied by treating a triple as two of its slots.
