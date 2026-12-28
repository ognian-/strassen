# LVI · Price of waiting one centre longer

[LV board and 92 sites](campaign55_turnboard.md) · [Plan](campaign56_plan.md) · [Distant charts](campaign55_turnchart.md)

## Before the tests

Use the original zero-based 625-site chronology and its 92-site restriction. Keep the receiver's disclosure clock distinct from an increasing walk. I predict that revealing the next independent centre before requiring the current answer lowers the asymptotic price on the restriction, even with no further lookahead. Test whether the tenable dual at zero delay can still be tight in a two-letter unrestricted fractional colouring. Saturation of independent rectangles gives candidate transfer equations. Try to violate the resulting equations on a genuinely nonrectangular word class. Compare exact two-letter payment with 1,437. On the full board try to obstruct the 189-name fivefold palette by a larger integral weight. Try to improve the 42-letter and 714-path tables while retaining the LV finite scarcity certificates. These are construction and exclusion targets, without a claim about search effort.

## A strict saving at the first increase in delay

Take the 92-destination induced graph $H$ on `joint_sites` in the [LV certificates](fiftyfive/_turnboard.json). Its indices below start at zero **within this list**, until returning to the whole board. Two distinct letters conflict when both can be seen from some strictly earlier centre. Each letter of a word is an independent repetition of the same experiment. The sender knows the entire word, with none of the centres. Give the receiver successively more of its own centre sequence. At delay $d$ the receiver must output destination $i$ after seeing centres through $\min(n,i+d)$. At every delay the encoder is a single message.

Let $a_d$ be the asymptotic alphabet base. Blocking independent codes gives submultiplicativity of the minimum alphabet, hence the limit is its infimum of normalized roots. On these actual sites the first extra centre provably helps.
$$
 a_0=\frac{189}{5},\qquad
 \frac{18509278690684}{500050139999}\le a_\infty\le a_d\le
 \sqrt{\frac{525\cdot756^2-4}{525\cdot20^2}}<\frac{189}{5}
 \quad(d\ge1).
$$
Here $a_\infty$ allows arbitrary joint decoding. The two outside values before this work are the [LV sequential recurrence and positive form](campaign55_turnboard.md). **The strict inequality is new within these campaigns.** It rests on an explicit integer trade. Its size after scaling is small. A physical implementation need not store the expanded table.

### Five sets of actual letters

Use the following disjoint groups, indexed from zero.
$$
 A_0=\{5,35\},\quad A_1=\{39\},\quad A_2=\{15,78\},
 \quad A_3=\{37\},\quad A_4=\{70\}.
$$
Each union $A_i\cup A_{i+1}$ is independent, subscripts modulo five. Their individual weights under `dual` are $4,1,4,1,1$. Use one message on the set of words
$$
 J=\bigcup_{i=0}^4 A_i\times A_{2i+3}.
$$
Two words from different products have disjoint possible first centres if their indices are adjacent. Otherwise their second indices are adjacent, giving disjoint second centres. Within a product either differing letter separates them. Thus $J$ is independent in the strong square of $H$. Its product weight is **26**, exceeding the allowance of 25 for any independent rectangle. A product dual is therefore false for simultaneous disclosure. One can give two words in this very set the same first centre with different first destinations, so a no-delay protocol cannot use it.

Violating this particular dual alone would not prove the price improvement. We need a new *cover*. Here is a sufficient condition for this step in other searches. Start from any exact fractional covering by independent sets whose positive columns saturate a dual. A nonrectangular legal class whose indicator lies in the span of their outer products and whose product weight exceeds the rectangular bound allows a strict price reduction. Express it in that span and subtract a small multiple of the expansion from the product cover. Every column used starts positive. The expansion pays strictly more total weight than the inserted class by evaluation on the product dual. It is the **signed** column span that matters.

### Putting the needed columns into the span

Start with four copies of the 189-name LV cover, each letter occurring exactly twenty times. Index its 65 distinct sets by archive order. In each row below take one instance of each indexed set and replace the two by $X$ and the remaining multiset. The remainder is checked to be a set, and both new sets are independent. Retain at least one of every original set.

| First | Second | $X$ |
|---:|---:|---|
| 11 | 1 | $53,41$ |
| 11 | 2 | $53,43$ |
| 12 | 1 | $22,54,41$ |
| 28 | 11 | $39,53$ |
| 33 | 0 | $67,4,70$ |
| 34 | 32 | $68,71,3,19$ |

Let $M$ have the original indicator columns followed by these six $X$ columns. The [archive](../artifacts/campaign56/ahead.json) contains five integer rows `lift` giving
$$ M b_i=10\mathbf1_{A_i}.$$
They were found by row reduction modulo 211 followed by taking small representatives. Only the displayed **integer equalities** are used. Form
$$ B=\sum_i b_i b_{2i+3}^{t}.$$
Then $MBM^t=100\mathbf1_J$, with the word class in matrix form. The maximum entry of $B$ is 525 and the sum of all entries is 104. Use 525 copies of the product of the new 756-name cover with itself. For the first 71 rows and columns subtract the signed multiplicities $B$ and add 100 copies of $J$. No rectangle receives negative multiplicity. Coverage is unchanged, and the total price drops by four.

This gives a two-letter palette with demand $525\cdot20^2$ per word. For an arbitrary demand $m$, round up the number of such palettes, so the cost is at most $\alpha m+O(1)$ with $\alpha$ the ratio under the square root. To encode $2n$ letters, give the suffix of length $2n-2$ a name and use that name to select a palette entry for the first two letters. The receiver decodes that pair upon seeing its two centres, hence learns the suffix name by the ordering of its own entries. This meets delay one. The affine recurrence gives cost $O(\alpha^n)$, proving the bound. One leftover letter needs only a bounded factor. Greater delays are monotone. No conclusion that these *finite* tables need fewer than 1,437 names for one pair follows by rounding a many-fold cover.

## The full board and a rigidity test for the dual

Can an extra site raise the denominator-five obstruction? A stronger negative test on all 609 reachable destinations uses ordinary **board indices**. Keep the same dual extended by zeros, with independent allowance five. **Any strictly better nonnegative weight assignment has to lower at least eight existing positions**, even if it can raise arbitrarily many by arbitrary real amounts. This constrains the search for a full-board obstruction. It does not assert that the optimal fractional value on the full board is $189/5$.

Enumerate the 634 independent sets of weight five within the positive support. For a potential increase at $x$, retain those compatible with $x$ and remove $x$ from them. If $x$ already has positive weight, these sets necessarily contained $x$. Otherwise one could add it above weight five. Let $\mathcal B_x$ consist of the minimal hitting sets of the resulting family of size at most seven. A strict increase at $x$ requires the decreased positions $R$ to hit every retained set. Thus if $|R|\le7$, some $B\in\mathcal B_x$ lies in $R$.

There are 156 such minimal blockers across all destinations. To enumerate, take a still unhit set and branch on **every** element in it, dropping supersets of solutions already present. Check all 11,256 unions of blockers having size at most seven, including the empty union. This suffices for arbitrary $R$, since taking only the union of its contained blockers preserves every contained blocker, and can only increase the potential demands by deleting the prohibition on increasing positions outside the union.

For each union, try to allocate disjoint subsets $P_x\subseteq R$ to the potential increases, each hitting every blocker for $x$ contained in that union. If this succeeds, the increase at $x$ is bounded by the decreases in $P_x$. Indeed $R\setminus P_x$ fails to contain a blocker, so some compatible saturated set misses that entire difference. Apply its inequality with $x$ included. Summing over $x$ excludes a strict improvement. The allocation recursion takes a blocker with fewest remaining choices and tries each. Giving a position to $x$ meets all obligations at $x$ containing that position and removes it from the other demands' options.

In 60 cases use one combined obligation first. For 59 cases charge the increases at $251,309$ together to $383$. In the last case charge $372,564$ together to $247$. Each triple is itself independent and weighs five, including when a member has zero weight. Remove the two demands and forbid using the charged position again. All residual allocations then succeed. Conversely, for the actual LV **palette**, every new destination can be handled in isolation. Site 381 has exactly five compatible names, and the next scarcest has eight. Simultaneous extension needs a joint check.

This is a transfer in both directions. The missing admissible rectangle at delay one becomes possible by allowing **one** coupled class. In reverse it is the very same need for a joint charge that prevents the short dual obstructions from improving the bound on the larger board. A one-demand-at-a-time accounting would leave those 60 cases unresolved. [Replay](fiftysix/ahead.py) · [Direct word checks](../test_composition56_ahead.py)
