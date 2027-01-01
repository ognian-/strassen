# The first label on a surviving product

[Prediction](campaign65_rightsets_predictions.md) · [Classification and static prices](campaign64_rightsets_rank.md) · [Independent retraction](sixtyfive/rightsets_lock.py) · [Term images and cuts](../artifacts/campaign65/rightsets_lock.json)

Take the 387 binary fifteen-term solutions in nine residual spaces. Buy physical product cards before starting. Serve initially, then again after **each** announced single-card loss, for at most $r$ losses. An unused card may stay blank. A surviving card assigned a label on any use retains that label even if set aside. One variant permits changing the labels of at most one surviving card on each loss, anywhere in the inventory. Every service must present a complete optimal list. Here $t=r+1$.

| Rule | Minimum cards |
|---|---:|
| All labels assigned on purchase | $15t$ |
| Locked on first use | $13t+4-2(t\bmod 2)$ |
| One surviving label may change per loss | $13t+2(t\bmod 2)+[t=2]$ |
| All labels may change | $13t+2(t\bmod 2)$ |

Thus at the first loss the four prices are 30, 30, 27 and 26. At three losses they are 60, 56, 52 and 52. All changes are charged on the physical surviving products. There is no advance knowledge of future losses.

## A retraction on labeled terms

A product-only projection could assign different images to one labeled term when it occurs in different lists. We need a map on **terms** commuting with forgetting the label. Use the earlier product components, but take singleton components 7 and 28 to the third and fifth points of the rank-three part. This choice makes the following stronger test pass.

The image consists of eight compulsory singletons, two independent binary planes with all three nonzero points in each, and a rank-three part with points $A,B,C,D,E$ represented in binary by $1,2,3,4,5$. In a plane use any two distinct points. In the last part use any three except $ABC,ADE$. In each part the label of an active point is its dual functional in that chosen basis. The program checks all 51 product images, and shows every occurrence of each of the 109 labeled terms has the **same** image point and dual functional. It constructs a fixed lift on the 36 resulting labeled terms, with a single product address above each of the 19 points, and checks all $3\cdot3\cdot8=72$ basis combinations occur. Thus we can project any play card by card with the same loss schedule and no extra changes. Conversely the section lifts any play, preserving blank cards and first assignments.

A lower bound in one part applies because every loss may occur there. Upper rules can be added because each deletion affects just one part. The eight singletons cost $8t$. For either binary plane the three pairwise sums of capacities must reach $t$. For the last part, writing lowercase for capacities, the necessary and sufficient cuts for unlimited relabeling are
$$
 b+c\ge t,\quad d+e\ge t,\quad a+\min(b,c)+\min(d,e)\ge t .
$$
These are exactly the complements of rank-two flats. In particular its price is at least $2t$. Omitting $A$ leaves four points with any three a basis. For odd $t=2k+1$, give them $k+1,k+1,k+1,k$ copies, totaling $2t+1$. The cut bound alone at equality $2t$ would require $a=0$ and $\min(b,c)+\min(d,e)\ge 2k+1$, impossible. Even $2k$ takes four lots of $k$ freely labeled copies. Each binary plane similarly costs $3k+2$ at odd $t$ or $3k$ at even $t$. This recovers the unlimited column.

## Never rewrite

In either plane at odd $t$ start on the two larger lots. At even $t$ take $k+1,k,k$ and use the larger and one smaller lot. In the last part omit $A$. At odd $t$ start with the three larger lots above. At even $t$ give the four points $k+1,k+1,k,k$ and start on the first three. Serve repeatedly with the same active cards, replacing a deleted active card with a blank from its own lot until some lot is exhausted. No second lot can be exhausted because all pair sums are at least $t$. On exhaustion of an active lot take the only other surviving basis.

At most one card per surviving active point carries its old label. No such card can ever be left alone after a switch. Indeed exhausting one initially active lot and leaving only the old card of another would cost at least $t$ losses because the two active capacities sum to at least $t+1$. Thus blanks suffice through every later loss. Exhausting the initially inactive lot requires no switch.

For the converse only even $t=2k$ needs work. In a plane the only cheaper stock is balanced. Kill one initially active lot and leave only its locked partner's current card in the second. Its dual functional changes, so $2k-1$ losses suffice. In rank three at most $4k+1$ cards leaves, up to swapping the two sides and coordinates within them, only
$$
 (0,k,k,k,k),\quad(0,k,k,k+1,k),\quad(1,k,k,k,k),\quad(1,k-1,k+1,k,k).
$$
Indeed $a\le1$ and the two side sums are at least $2k$. If $a=0$ the two minima must each be at least $k$. With $a=1$ the allowed imbalance is at most one unit in one side.

The archive gives an elementary adversary certificate for every starting basis in these cases. Digit 2 erases a whole lot, digit 1 keeps only the initially chosen card, and digit 0 even permits any label there. A 1 is allowed only on an initially active point. The loss count $u k+v$ obeys $u\le2$, $u+v\le1$, hence is at most $2k-1$ for every $k\ge1$. Each target basis either needs an erased lot or changes the dual of a sole locked card. The erased cards can be withdrawn in any order. If a starting lot has zero capacity at $k=1$ that basis was unavailable anyway. Granting free choices on all digits 0 only strengthens the defender.

## One change after each loss

The odd construction is unchanged. For even $t$ take the unlimited stocks. In a plane the switch changes at most one surviving label. In the four-point circuit the first switch leaves two previously active lots. Both could be down to their sole locked cards only after $k+2(k-1)$ losses, more than $2k-1$ when $k\ge2$. Use blanks when available and rewrite at most one forced card. Thereafter one further loss can force only one more correction. A second lot never disappears.

At $t=2$ the four-point stock has exactly one each. Deleting any active card forces the replacement basis, and both surviving dual functionals change, so one rewrite cannot suffice. Add a single $A$ and start with $ABD$. Loss of $B$ or $D$ invokes the corresponding triangle, changing $A$'s dual. Loss of $A$ uses $BCD$ and changes $B$'s dual. No change is required on a spare loss. This proves sharpness.

The same order of disclosure is tested in the [physical seats](campaign65_issued.md) and [inspection dates](campaign65_rightsets.md). There the object one can keep fixed is respectively a whole seating plan or a covering distribution. A pair of acceptable assignments can be available yet fail when the earlier one is locked.
