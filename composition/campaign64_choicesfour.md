# Four odd runs and two private stopping lengths

[Prediction](campaign64_choicesforecast.md) · [Earlier two runs](campaign63_choicescal.md) · [Calendar enumeration](sixtyfour/choicesfour.py) and [labelled coverage](../artifacts/campaign64/choicesfour.json)

## The charge at four odd runs of slots

Put $n=h+1$ marks before $2h$ ordinary slots, in **four** odd paths separated by closed names. Keep the [same all-premium assignments](campaign61_choiceswrite.md). A common reply must identify a partial matching covering every ordinary adjacency by a named slot and every mark adjacency by a named mark. Those two conditions also suffice in this cell.

For each inclusion-minimal ordinary vertex cover $S$ of size at most $n$, put $r=n-|S|$ and let $L(S)$ consist of omitted slots that can be added **without** removing the last private edge of any member of $S$. An edge is private if its other endpoint is omitted. Put $D_r=\binom{n-r+1}r$. The exact alphabet size is
\[
 \boxed{\sum_S (n-r)!\left[D_r+
          \left(\binom nr-D_r\right)|L(S)|\right].}
\]
The term pays for one reply per assignment if the remaining marks are independent, and for **each individually safe position** otherwise. Blindly charging every unassigned position can overcount.

| Ordinary slots | Four odd lengths | Alphabet |
|---:|---|---:|
|4|1,1,1,1|4|
|6|1,1,1,3|44|
|8|1,1,1,5|434|
|8|1,1,3,3|494|
|10|1,1,1,7|4,656|
|10|1,1,3,5|5,856|
|10|1,3,3,3|6,096|

For comparison an even run of six cost 120 and two odd runs cost 102. The verifier retains full mark permutations and positions through eight slots, with private-edge and formula tests through fourteen, one representative per unordered set of lengths.

**Upper bound.** The minimum ordinary cover $B$ has size $h-2=n-3$, uniquely the even positions in one-based order on each path. Thus $r\le3$. For fixed $S$ choose the $r$ unused labels and assign the others bijectively to $S$. The usual subtract-the-index bijection counts $D_r$ choices without adjacency. Otherwise the remaining path on at most three marks has a one-vertex cover. For three consecutive marks choose the middle one. For just one edge choose its lower mark. Post one reply with the chosen mark on each slot in $L(S)$.

Every physical assignment contains a minimal ordinary cover. Choose one of **smallest size** and, among those, minimizing the sum of its assigned labels. Only the case $r=2$ could require a mark whose slot is outside $L(S)$, since $B$ is safe at every single extension. Suppose the unused marks are $a,a+1$ and the slot of $a$ would destroy the last private edge of a slot carrying $b$. Replace that slot by the one carrying $a$. The new set covers and must be minimal by smallest size. If $b>a$, it contradicts the minimum sum. If $b<a$, the newly omitted $b,a+1$ have no adjacency and the replacement's reply works. This exchange is why paying only for safe slots is enough.

**Necessity.** Fix the labelled $S$. Force every member by extending the matching while leaving one private edge at each required vertex. A reply to such a transaction has to contain the labelled $S$. It cannot also contain a different minimal ordinary cover as an indispensable set of another transaction, since every selected member of $S$ is mandatory already among all assigned slots. Equality of the underlying minimal covers forces equality of the labels too.

For $r=1$ there is an odd path at minimum, where any one free slot is safe. For $r=2$ three paths are at minimum and $|L|\ge3$. When $|L|\ge4$ use the cyclic pairs $i,i+2$ on the increasing list $L$. Two safe slots can remove a private edge only when they are the two omitted neighbors of the same selected slot. Such slots are consecutive on this list. When $|L|=3$ each is from a different minimum path and the cyclic pairs $i,i+1$ work. This gives $|L|$ assignments disagreeing on both residual marks. If those marks are adjacent, no reply can be shared. Otherwise one assignment suffices to force $S$.

At $r=3$ the free list of $B$ has size $n+1$. When there is one residual edge, place its two marks in the cyclic pairs above. For two residual edges put the middle mark and either one of its neighbors on those two slots. Two transactions then disagree at the middle and at one end, excluding both ways to meet the two edges. Add the third mark at any remaining position that preserves the private edges. For length at least six take the cyclic offset four. At lengths four and five there is at most one pair of forbidden neighbors in the whole free list, so an extension always exists. If all three marks are independent use a single such transaction. There is no adjacency to cover at $r=0$. This proves all contributions separately.

The placement of an added response is a free choice only while every prior obligation keeps a witness. In [the two-date reservation](campaign64_choicesstock.md) deleting a parent can remove all witnesses to several marks together. In the reverse direction the calendar's exchange argument shows how changing which obligations are carried forward can save an address without making the lost date interchangeable with its neighbor.


## Truthful depth on the six-action interrogation

[Lower test](campaign63_choicesroot.md) · [Earlier installed trees](campaign56_bookbounds.md) · [Negative retimings](sixtyfour/choicesheader.py) and [blocked subtrees](../artifacts/campaign64/choicesheader.json) · [New three-bit book](sixtyfour/choicesbook.py) and [full receptions](../artifacts/campaign64/choicesbook.json)

At the quoted bill 17 on $(3,3,2)$ the least maximum truthful depth is **eleven**. With three exposed header bits, a maximum protected width of **five** is both sufficient and necessary at this depth. The header fee is separate. This does not claim the same depth at sixteen with the third bit.

* The earlier negative test already applies to **any** valid interrogation of truthful depth ten. It relaxes spent-only deadlines entirely. All 28 negative children fail, independently of the payload book. The two-bit price of 17 is unchanged.
* Under the [one address per length](campaign56_paidlength.md) rule, at most two protected lengths fit on three exposed bits. Four data bits can protect at most two action words. After translating one to zero, two other words of weight at least three would be at distance at most two. Shorter lengths are no better by padding. With six singleton obligations, at least five bits are therefore necessary.
* The 3,423-node **n6e** interrogation from LVI has maximum honest depth eleven and maximum spent-only depth thirteen. On honest leaves and every other transcript still consistent with honesty use header 000, width four, words 0 and 7 for actions 0 and 1. Use 111, width five, words 0,7,25,30 for the others. On certified spent-only leaves use header 000 and width four, with words $0,7,9,10,11,12$ in action order. The four newly introduced words lie outside both protected radius-one balls at length four. Only the exposed stop needs to be decoded first. All 5,148 receptions pass, including each header, payload or interrogation flip. The same tree at two header bits has 5,364 receptions. The fourteen-action control still costs sixteen on its own tree.

Why return to an earlier tree? On the three successful [LVIII prefixes](../artifacts/campaign58/choicesprefix.json), keep every question and action reachable truthfully but allow arbitrary rewrites in the spent-only subtrees. Maximally shorten those branches by an ordinary binary recursion on their remaining clients, stopping only on a common action and trying every physical equality splitting the current clients. The counts of first spent-only subtrees that **still cannot** finish by the stated depth are

| Installed nodes | 12 | 13 |
|---:|---:|---:|
|3,413|36|4|
|3,499|43|6|
|3,549|44|6|

These failures apply to a uniform spent-only length of four. A mandated change of header therefore cannot be assessed just by looking at the old 17 or at its truthful depth. A paid continuation that one tree could safely defer to fourteen has to finish earlier on the other one.
