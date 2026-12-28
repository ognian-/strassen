# Campaign LVI · The two-price neighborhood of complementary mark purchases

[Earlier line sweep](campaign55_marginal.md#when-two-paid-marks-are-complementary) · [Prediction](fiftysix/decision_protocol.md) · [Exact calculation](fiftysix/markregion.py) · [Slopes](../artifacts/campaign56/markregion.json) · [Checks](../test_composition56_markregion.py)

Keep the actual anonymous three-game experiment of [LV](campaign55_marginal.md), orders $(2,1,1)$, with the [same internal marks and charge timing](campaign56_latermark.md). Fix $u=21/2,v=12$. Vary $p=65/4+x$ and $d=3/4+y$ **independently**, including both sides of the old one-parameter line. On the entire closed neighborhood
\[
 17|x|+11|y|\le1/4
\]
the exact bills for neither mark, the second alone, the first alone and both with shared flags are
\[
 H=R=L=723/4+5x+2y,\qquad
 S=722/4+5x+2y+\max(y,-x).
\]
Thus $I=R+L-H-S=1/4+\min(-y,x)$ ranges from $5/22$ to $29/112$ before scaling by fees. Every point has positive interaction and a nonempty open set of positive prices $a,b$ with $a+b<I$ for which only buying both pays. Equality ties buying neither. There is a genuine change of marginal price on $x+y=0$. Resetting both flags before each new game gives four identical prices $950/4+10x$ on the same neighborhood. No pair of positive fees pays there.

## Why a finite fan gives the whole result

Expand the finite policies before any Pareto pruning. Each complete bill along a branch is an affine function with integer slopes. The pair-price slope counts paired **requests**, including invalids. The mark-charge slope counts only the potentially charged valid row **replies** while both flags remain. Admissibility of actions uses the current anonymous table, allowance and balance, independent of prices. Each controller must choose the same response tree for the marks still indistinguishable at the corresponding boundary. The optimized bill is a finite minimum and maximum of these affine forms.

The [graph](../artifacts/campaign56/markregion.json) calculation bounds the two nonnegative slopes by $(7,5)$ for order two and $(5,3)$ for order one by adding the corresponding indicator to the largest permitted suffix. This allows mixing maxima from different paths, a safe upper bound even at reset boundaries. Thus the difference of two slopes has magnitudes at most 17 and 11. At the center every path total is an integer multiple of a quarter. Two unequal central totals cannot switch order in the interior, since their difference changes by strictly less than a quarter. Two equal totals can switch only along an integer line through the origin with normal components bounded by 17 and 11.

Take all 508 primitive oriented rays perpendicular to these possible normals. For each $(a,b)$ with $s=17|a|+11|b|$ evaluate the actual game at $(x,y)=(a,b)/(4s)$ in units $1/(4s)$. Use the [simultaneous policy recursion](fiftyfour/_trinity.py) on the last game first. Keep each jointly attainable efficient pair until disclosure permits separate minima. Repeat at the middle boundary, then optimize the first game. Run with the remaining flag balance and again with both flags renewed at each cut. The center and each adjacent pair of ray results determine the unique affine functions in that sector by continuity. The panel checks the exact two-by-two inversions and merges consecutive equal slopes. This proves the formulas even where two or more purchase policies tie.

## Returning it to the gate experiment

The [three-edit gate example](campaign56_sharednodes.md) has precisely the same purchase inequalities with interaction one before rescaling. The two-node five-edit example has negative interaction without an address fee, and becomes complementary again only when a cheap activation address is unavailable. Thus a projected equality of the four prices at one operating point need not determine the effect of an extra node. Conversely the [actual game menus](campaign56_sharednodes.md#the-reverse-test-on-genuine-game-policies) exhibit a price pair admitted under just one of two supplier policies, despite having the same two advertised ceilings. The next test is to allow a fee for disclosing the supplier itself at a cut where the linear current and trace are already retained.
