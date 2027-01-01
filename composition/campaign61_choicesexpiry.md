# When one early coloring hurts and three save a purchase

[Predictions](sixtyone/choices.md) · [Punctured graph](campaign60_choiceswheel.md) · [Experiment](sixtyone/choicesexpiry.py) · [Colorings, deadlines and surviving offers](../artifacts/campaign61/choicesexpiry.json)

Require all consecutive two-tip requests on the odd rim of length $n=2m+1\ge5$. Buy exactly $r$ effective colorings before a late announcement. These remain protected. Up to $k$ **nonadjacent** pivots can expire before buying the rest. The objective is worst total purchases, including early ones. A marked pivot is the place where a color occurs just once. The restriction on simultaneous expiry is an external law. It is also exactly the condition that each client still has an available answer without advance purchase.

For $1\le r\le m+1$ the sharp price is
\[
  \boxed{m+1+\min\left(\lfloor k/2\rfloor,\ \lfloor(m-r+1)/3\rfloor\right)}.
\]
Without any advance purchase and $k\ge1$ it is $(n+o)/2$ where $o$ is the greatest odd integer no larger than $\min(k,\lfloor n/3\rfloor)$. With no expiry the price is $m+1$. Thus the minimum is not monotone in the number of early purchases.

| Rim | Up to | Total at $r=0,1,\ldots,m+1$ |
|---:|---:|---|
|5|2|3, 3, 3, 3|
|7|2|4, 5, 4, 4, 4|
|9|2|5, 6, 6, 5, 5, 5|
|9|3|6, 6, 6, 5, 5, 5|

My initial prediction that a single expiry would force a special early place fails. Every pivot can be the sole early purchase. Allowing an adjacent pair to expire changes matters even at five. An unprotected edge without a purchased endpoint can become impossible to cover. Thus at least a full early vertex cover is then necessary and sufficient.

## Why these are the real offers

After puncturing the hub, the old endpoint relation in the [splice](campaign60_choiceswheel.md#a-positive-construction) makes the rim an odd cycle in each completion. For a consecutive pair its complement must use at most two colors to admit the split. This remaining path is alternating. Exactly one of the removed pair uses the third color, since they are adjacent and the cycle is odd. Conversely a singleton color at a pivot gives both incident pairs and no others. Each pivot has one such offer up to relabeling colors. Effective offers therefore give vertex cover on the actual rim. The checker enumerates all normalized proper rim colorings at five, seven and nine, extends each to the free triangle and to each one-edge completion and checks their physical edges. Expiry here disables a pivot class across all copies and completions, leaving no duplicate spelling for the same offer. An arbitrary subset of physical witnesses need not have this effect.

## Deriving the price

Unbought vertices form an independent set. It must include all expired vertices outside the paid set. Before purchases, suppose some vertices expire and count the cyclic distances between them. They are at least two. On a gap $d$ between forced vertices one can include $\lfloor d/2\rfloor-1$ further vertices, also when a single forced vertex serves as both ends. The largest extension has size $(n-o)/2$ where $o$ counts odd gaps. Each odd gap costs at least three, and using only odd gaps with all but one of size three realizes the stated worst case.

Buying $r>0$ vertices cuts the remainder into at most $r$ paths. Any set of nonadjacent losses on these paths is possible. Consider a path of length $\ell$ in **vertices**. Install fictitious forced vertices two steps outside its ends. Their distance is $\ell+3$. For $o$ odd gaps including these boundaries, the largest extension inside has size $(\ell+1-o)/2$ by the same calculation. The odd gap count must have the parity of $\ell+3$. Any positive such count with $3o\le\ell+3$ is attained using $o-1$ actual losses, by again putting the excess in a single gap. Thus an even path of $2u$ vertices can lose up to $\lfloor u/3\rfloor$ units from its maximum independent size, at two expiries per unit. An odd path of $2u+1$ can lose up to $\lfloor(u+2)/3\rfloor$, at just one expiry for its first unit and two per further unit.

Let the number of odd paths be $r-1-2s$ by parity. Before expiry the independent capacity is $m-s$. Summing $u$ over the paths gives $m-r+1+s$. At most $1+2s$ paths are even. Each of these loses at most two in the numerator on rounding down its damage capacity, while the odd paths lose nothing relative to $u/3$. Thus total damage capacity is at least
\[
 \left\lceil(m-r+1+s-2(1+2s))/3\right\rceil
 =\lfloor(m-r+1)/3\rfloor-s .
\]
Each unit can be forced by at most two losses until this capacity runs out. Even including the initial deficit $s$, no choice beats the claimed formula. For equality buy alternate vertices along a single arc, leaving $r-1$ isolated vertices and one path of length $2(m-r+1)$, possibly zero. The formula follows since each lost unit on that path costs precisely two expiries. The checker also extends every forced pattern on paths through length 15 independently.

At five the **other** earlier failure, requesting all nonadjacent doubles, has each pivot serving four of the five. Any two distinct pivots suffice. Through three unrestricted losses no early purchase is necessary to retain cost two. At four losses even a single reservation can leave only itself. Two reservations are then necessary. This law agrees on the size of the installed menu with the adjacent-demand problem and differs on its first common failure.

## Return to a real expiry on 538

Use the [unreduced six clients](campaign57_outwalk.md#the-exact-obstruction-and-its-disappearance) and all 64 on the signed paid program. The posted nontrivial offers are the dated nondominated masks in the LVII list, numbered from zero, with the singleton fallback. A purchase here retains the right to announce one eligible minimum prefix at the earlier date. The announcements need not represent simultaneous journeys on one stock. If disclosure is actually forbidden before the later date, storing an unused label does not make an expired physical prefix usable.

At 42 the list loses just offer 65 on going to 43. It serves the six and two others via the same actual five moves after slot 37, $-59,174,-13,58,-33$. The replay checks every full signed excursion, including its inverse, against the installed 130 actions. Reserving this prefix at 42 can therefore keep price one on the orphaned triple and all six, against two at 43 and three at 44. Exactly 21 subsets of the six change at the first expiry. They are precisely those meeting the three groups of sizes 1, 2, 3. On the full 64 the corresponding prices are **7, 7, 9**. Paying for 65 early and then completing at 44 costs eight. This is optimal with one early purchase by the complete posted-menu comparison, including the other choices at 42. A singleton cannot improve it since it stays available at 44.

For a separate selective failure at 43 withdraw one posted nonsingleton offer at a time. Removing 62, 63 or 64 changes 21, 7 or 3 subset prices respectively. The three whole groups still cost two, as does the actual orphaned triple. They can still use the remaining two pair offers. However 64 raises the 64-client bill to eight, as does 61, an offer whose removal changes **none** of those 64 subset prices on the six clients. These selective failures concern the posted mask list only. A complete later date removes all expired opportunities, whereas withdrawing just one actual realization might leave a different prefix realizing the same mask.

Thus looking for an early reservation by testing only the price of the entire demand misses both effects. The odd rim suggested checking *which* partial demands already use their last shared offer. In reverse, testing the full customer population on the rim after adding its five singleton requests at length five forces all pivots, by their unique singleton colors. Any one unannounced loss then requires **all five** bought early. This changes neither the old consecutive geometry nor the old nonadjacent columns.
