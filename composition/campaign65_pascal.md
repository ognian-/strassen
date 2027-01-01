# Changing honest replies cost at most one extra visit

[Moment model and clean decision](campaign63_pascal.md) · [Seven with a fixed record](campaign64_clock.md#pascal-with-one-corrupted-visit) · [Prediction](campaign65_forecasts.md)

Keep the positive measures, error $V$, two low moments $A,B$ at indices 0 and 1, two high moments $U,W$ at $k-1,k$, and the gate $w_1\ge\alpha w_0$. An honest reading may move **every time** within its specified closed interval. At most one visit is arbitrary. With exact real comparisons the optimum number of visits is **seven or eight**, down from seven through nine. The old six-visit adversary uses only fixed honest answers, hence still applies. Maximum physical height stays $2k+1$ by the old opposing-law bound. The proof below works for any binary gate on the two low answers with a common valid answer interval for the target after a clean triple. The intervals of honest replies must be convex. The final seven-visit shortcut uses linearity of the threshold.

## The compatibility test

An explanation consists of a possible measure and a position to excuse. One may declare an honest reply excused as well. Attach the acceptable interval $[(1-V)L,(1+V)L]$ to each explanation. A conflict is a disjoint pair. A pair having a common honest reply at both lows and at the high selected by those replies cannot conflict. The common replies may be any values in both uncertainty intervals. In particular with two visits to a moment they have one in common unless both excuses fall there. With three visits the median is honest for every explanation.

A class with an internal conflict cannot coexist with an internal conflict among explanations each compatible with the entire class. Indeed every interval meeting two disjoint intervals contains the gap between them. Once there are no conflicts the intersection of **all** intervals is nonempty, even for an infinite family, by taking the supremum of the lower endpoints. This is a feasibility decision. For example fix each possible excused position, normalize to the probability measure $d\mu/((1+t)L)$, and use the convex hull of $( (1+t)t^i )_i$ on the measured indices with variable $1/L>0$. Carathéodory gives at most five atoms. Interval feasibility and comparisons of two targets are real polynomial tests for algebraic constants. No computation of an entire noisy infinite record is assumed.

## Two purchases at each low

Mark the $2\times2$ table of gate decisions on the four received pairs. Keep equal replies as separate positions.

**Case 1.** Some high $U$ occurs in every row and every column (exchange the names if needed). Visit it twice. Any explanation excusing a low and one excusing a high are compatible. Indeed fix a common reply at the affected low and choose a reply at the other low giving $U$. The high has a common reply.

If two high excuses conflict, buy $U$ a third time. All lows are honest for these explanations, so the median settles every such pair. No low conflict can have been present by the interval test. If high excuses have no internal conflict, visit $W$ once instead. Now explanations excusing **different** lows are compatible by the two available high replies. Thus at most one low has an internal conflict. Buy that low a third time if necessary. Its median and either other low reading choose an honest high for the remaining pair.

**Case 2.** Neither high has that property. One row or column is all $U$, another all $W$. Opposite constants cannot cross, so they are parallel. Call the low indexing these two lines $A$, regardless of physical order. Buy $U,W$ once each and $A$ a third time. This uses seven visits.

* Explanations excusing $B$ are compatible with all other **types**. Against an $A$ excuse use the two honest highs and common lows. Against a high excuse use the common $B$ reply and the choice of either original $A$ to select the unexcused high.
* If there is a conflict within $B$, all other types together are conflict-free. Buy $B$ a third time, settling its internal conflicts.
* Otherwise use the median of $A$ and the first $B$ to select a high to buy again. For every explanation outside $B$ these two low values are honest. Any pair now shares the selected high unless both excuse that very high. In that case both original $A$ values are honest and can select the opposite high. This resolves every remaining pair.

When adding a visit, an explanation excusing **only that new visit** previously needed no excuse. It was included with any artificial excuse, and is compatible with every earlier explanation whenever the earlier comparisons require this. More explicitly, in Case 1 it can be assigned a low excuse against any earlier high excuse or a high excuse against any earlier low excuse. In Case 2 assign it an $A$ excuse against $B$ and a $B$ excuse against all other types. It therefore introduces no conflict. The same monotonicity applies to an artificial excuse between visits. For the all-equal gate table even seven suffice, since with two readings of the selected high every pair with different excuse types already shares the needed triple. Only one type can have an internal conflict, so buy that address a third time. A low median stays between its two original values and the linear gate therefore gives the same choice.

The construction replaces a comparison of repeated scalars by a comparison of **which branches are still available**. Conversely the two possible constant lines force the extra test in this particular procedure. They do not prove an eight-visit lower bound for all strategies.
