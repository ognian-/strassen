# The exact physical condition for every saving-33 family at 572

[Movement](campaign60_movement.md) · [Prediction log](sixty/movement.md) · [Distances and window counts](campaign60_movement_forest.md) · [Construction](sixty/movement_lift.py) · [Split certificates](../artifacts/campaign60/movement_lift.json) · [Independent check](../test_composition60_movement_lift.py)

**Once the positive distances are distinct, the only way physical placement can fail is already visible inside one path.** A whole path of span 285 fails. So does a path containing both a length 286 and a length 285 incident to one of its ends. There are no other failures.

More precisely, take any eleven nonempty paths partitioning the gaps $1,\ldots,33$. The sites of each path are its partial sums including zero. Assume that **all** positive distances between sites in the same path are distinct across the family. Write $c$ for the number of occurrences of 286, plus the number of end incidences of 285. Count a whole path of span 285 twice. A single cyclic order and orientation passing the [ordered marked observations](campaign54_rulers.md#1-the-distance-condition) on all 163,306 pairs exists **if and only if $c\le1$**.

This addresses all 1,389 original palettes. A [further exclusion through twelve gaps](campaign60_movement_twelve.md) shows that in this range even the two listed obstructions are impossible. Existence of even one distance family passing this test at saving 33 is still open. The bound for the fixed price at 572 stays $539$ to $540$.

## Why this test is necessary

The paths occupy $561+11=572$ dates. No slack remains. Every path has a compulsory occupied neighbor on either side. A 285 from one of its ends pairs the far site with that end's neighbor to make an antipode. Each such pair and each internal 286 must be paid. A whole span of 285 gives two different pairs. The distance 285 occurs at most once and so does 286. If both occur their gap runs intersect, since $285+286>561$. Thus $c>1$ has precisely the two descriptions above. This is the [earlier lower bound](campaign59_jacobiforest.md#two-obstructions-that-survive-splitting-the-tail).

A second fact used below is that any two different paths contribute at most one antipodal pair between them. Two would give equal positive distances or two distances summing to 572. The distance condition forbids the first. Their combined spans are at most 561.

## Splitting a movable tail

Call a path long if it has more than one gap. The [degree calculation](campaign56_tailguard.md#the-forced-palettes) gives $b=1,2,3$ long paths and every long path has at least three gaps. Let $G$ be the singleton gap inventory, $H=\sum_{g\in G}(g+1)$ its total width, and $D$ the 22 distinct sums of adjacent gaps in the long paths. Every member of $D$ is at least 34.

For $b=2,3$ fix one long path $X$ of span $x$. Give the complement of $X$ the coordinates $0,\ldots,N-1$ with $N=571-x$. Put the other long paths together in a block of width $M=N-H$, with internal coordinates $0,\ldots,M-1$. Split the singleton paths before and after the block with widths $s,H-s$. We use only $2\le s\le H-2$. Both pieces are nonempty. The block starts at $s$. Its sites together with the two neighbors at relative positions $-1,M$ form the **moving set** $B$ in block coordinates. Meanwhile the two sites at $0,N-1$ remain occupied for every split.

An internal boundary in a piece of singleton paths at local offset $u$ occupies $u-1,u$. The split certificate allows every such boundary to miss the marks opposite other long paths under the following conditions.

* Marks supplied by a single long path have successive distances outside $G$. Each three have span at least 34.
* In the two-piece test the sorted marks may split at any point into two lists of the first kind. Neither list has to come with a known realization.

For each width $s$ counted below, the certificate gives one specific partition of the inventory. On the first side use the indicated test and on the second use the single-path test. Both inventories can be ordered internally against **every** permitted set of marks. These guarantees concern only internal boundaries. The four exterior sites of the two pieces must be handled separately.

| Long paths | First side sees | Inventories | Certified widths in total | Minimum per inventory | Mark search visits |
|---|---|---:|---:|---:|---:|
| 2 | One path | 40 | 2,238 | 51 | 101,201 |
| 3 | One path | 4 | 169 | 41 | 3,986 |
| 3 | Two pieces | 4 | 161 | 39 | 32,760 |

In the middle row **every** width $2,\ldots,H-2$ is certified, giving $H-3$ choices for each inventory. In the last row two widths are unused per inventory.

Here is the finite proof of the table. The archive stores the subset before the block with bit $g-1$ denoting gap $g$. For each subset or complement, start without marks. Find one order avoiding the current marks by the [boundary recurrence](campaign56_tailguard.md#the-placement-theorem). Any adversary that defeats every order must mark at least one of its occupied internal boundary sites. Branch on the first such site, excluding earlier choices, and continue. Both mark tests pass to subsets. When a point is deleted any newly neighboring pair spans at least 34 within the original piece. Thus rejection of an illegal attack loses no adversary. Every counted side exhausts this recursion without a defeating mark set. The test file also builds the orders from the right and attacks the boundaries in the reverse direction on all three-path certificates and the shortest two-path inventory.

## A long span of at least 284

The case 285 is already excluded for feasibility. Choose $X$ of span at least 286, or of span 284. The other paths together occupy $N\le285$ dates in the former case. In the latter $N=287$ and there is exactly **one compulsory pair outside $X$**, the two sites $0,286$. The 284 case has $c=0$ because both $X$ and the remaining paths have spans below 285. The permitted single antipode pays for this outside pair.

In either case all other interactions involve $X$. The pair costs between its sites and $0,N-1$ are exactly its end incidences of 285. The internal boundary sites on the singleton sides see marks from $X$ alone. It suffices to translate $B$ past the opposites $A$ of the sites of $X$ in the complement. The preimage of this interval on $X$ is contiguous because $x=284$ or $x\ge286$. Hence consecutive sites of $A$ come from consecutive sites of $X$. A pair $(a,p)\in A\times B$ forbids the one shift $s=a-p$ if it lies in $[2,H-2]$. Write $m$ for the number of these pairs, counting repeated shifts, and $W=H-4$ for the width of that interval.

### Two long paths

Here $54\le H\le61$. The two largest endpoint gaps and the ten largest members of $D$ together sum to less than $568$ on every two-path palette. Since twice a path's span is the sum of its adjacent payments and its two end gaps, $X$ must have at least twelve gaps. At most twelve remain for the other long path. Thus $|B|\le15$, including its two neighbors.

Each moving site sees at most four sites of $X$ over the shift interval. Five would span at least $34+35$. A fourth requires a three-gap span at most $W$. Every integer from 34 through $H-6$ belongs to $D$, as checked directly on all 375 palettes. Thus the three-gap span is either $W-1$ or $W$. Each occurs at most once. A specified four-site group of span $d$ can occur against at most $W-d+1$ integer moving positions. Consequently $m\le3\cdot15+2+1=48$, below 51.

### Three long paths

Now $H=44,45,46$, $W=40,41,42$, and all long-path gaps are at least seven. The palette contains every payment 34 through 53. Four consecutive sites on any one long path span at least 54. There are 25 gaps on the three long paths, so $|A|+|B|\le25+3+2=30$.

Count the forbidden pairs from **both sides**. For a fixed site on one side, all opposite candidates lie in an interval of width $W$ on the other. If there are $q$ of them, they include $\max(0,q-2)$ consecutive triples. Thus

$$
2m\le 2(|A|+|B|)+E
$$

where $E$ counts triples on either side together with a site on the other side seeing all three. The key saving is that **both directions spend the same short distances**.

1. For a triple on a single path its span $d\in[34,W]$ occurs only once, across both sides. Charge one for each such triple, at most $W-33$. Its aligned sites on the other side fit in width $W-d\le8$. Each consecutive pair of those sites at distance at least seven costs one extra. There can be at most one such pair per triple, and only if $d\le W-7$. This adds at most $W-40$.
2. The remaining consecutive pairs in these short intervals are unit neighbors in $B$. There are three, two flanking the block and one at its join. Each costs at most one extra. A particular site of $B$ can see at most three sites of $X$ in width $W$, hence only one such triple.
3. Exactly four triples in $B$ contain a unit step. A flanking step belongs to one triple and the middle step to two. Their spans are at least eight, so each sees sites of $X$ in width at most $W-8$. This allows at most two sites, with a possible third only at $W=42$ and span eight. Only one gap seven exists and it can adjoin only one of these steps. This adds at most $8+[W=42]$.

It follows that $m\le39,40,41$ at the three widths. Each bound is smaller than the corresponding $41,42,43$ certified shifts. Choose any unblocked certified split. The single-path tests on its sides complete the common placement.

This argument even gives the exact minimum count for any span of at least 284. At span 284 the outside pair is compulsory and sufficient. At span 285 the complement has 286 dates, still too short for an internal antipode. Both compulsory end contacts remain and the same translation proof avoids every extra contact. For spans at least 286 all fixed contacts likewise remain, even if $c=2$. Thus the minimum is one for 284 and exactly $c$ above it.

## Three shorter spans

Suppose now that all three spans are at most 283. Change the anchor. Take as $X$ a path with the fewest gaps, at most eight. Even the eight largest distinct gaps total just 236. Thus $x\le236$ and $M=571-x-H\ge289$. Pack the other two paths in order $Y,Z$ of spans $y\ge z$, with the freedom to reverse either one. Each span is at least 54, and $x+y+z=569-H$, so $z\le235$.

First control pairs internal to the moving set $B$. In block coordinates the left flank $-1$ would hit position 285. This is strictly inside $Z$, at distance $284-y$ from its start. At most one orientation of $Z$ occupies that site, by uniqueness of the positive distance $284-y$ inside $Z$. Likewise reverse $Y$ if needed so that the right flank $M$ misses its site at distance $284-z$ from the end of $Y$. The two flanks cannot meet each other. Only one possible contact between $Y$ and $Z$ remains.

Enlarge $X$ by the fixed exterior sites $0,N-1$. In complement coordinates their opposites together with those of $X$ form $A$ in the interval $[284-x,286]$, including a unit flank on either side. The enlarged path has span below 286. There are at most eleven sites in $A$. For any allowed shift every opposite candidate for $A$ belongs to $Y$ or $Z$. Indeed

$$
284-x-(H-2)\ge4,\qquad 286-2=284<M-1.
$$

A fixed site of $A$ sees at most three moving sites if these belong to one path. To see both $Y,Z$ its interval must contain the joint $y,y+1$. The eligible sites of $A$ thus lie in $[y+3,y+H-2]$, of width at most 41. This contains at most four sites, since it can include only one flank of $X$ and at most three ordinary sites. A window crossing the joint can see at most five sites. Five require a split two and three, costing at least $7+1+34=42$. This is possible only for $W=42$ and an exact fit. The unique gap seven fixes the side and the five sites. An exact fit allows only one aligned site in $A$. Therefore

$$
m\le 3\cdot11+4+1=38.
$$

The 39 or more certified shifts with the two-piece guarantee suffice. To see why that guarantee is the right one, the first singleton piece faces the block in its interior, possibly across the join. The last singleton piece faces only $Y$. Its opposing interval begins at $s+M-286$ and ends at $N-1-286\le s+y$, since $z+H-s\le285$. The singleton pieces cannot face one another. Order them independently after selecting the common shift. This proves sufficiency even when the remaining $Y,Z$ contact spends the entire price.

## Shorter two-path case and the single path

When both spans $x,y$ are at most 283, put $X,Y$ consecutively followed by the whole singleton tail. Reverse $X$ to miss distance $284-y$ from its end and $Y$ to miss distance $284-x$ from its start. Both target sites are strictly internal since $x+y=570-H$. These choices avoid both tail end contacts. The [contiguous tail theorem](campaign56_tailguard.md#the-placement-theorem) avoids every further tail contact. The two paths themselves contribute at most one. For a single long path that same theorem gives exactly $c$.

## Constructing and checking the order

The function **lift** in the [panel](sixty/movement_lift.py) accepts proposed long paths, validates the positive distances and checks the forced incidences. With a split it suffices to try both orientations for each shorter block member and at most $2^{11-b}-2$ assignments to the two singleton pieces, testing the four fixed exterior sites before arranging the interiors. It then invokes the original ordered observation verifier. The assignment for all pairs is the same.

The eleven branch controls deliberately repeat distances. They exercise the placement step separately, including the 284 outside contact, the failed span 285, a single 286 and a simultaneous 285 and 286. The public distance check rejects all eleven. The [actual successful placement at saving 32](campaign60_movement_forest.md#applying-the-physical-panel) remains the physical control.

This reduction removes a whole layer of existential choices from the next distance search. Reject a component as soon as both contacts are forced, counting a 285 endpoint only if the corresponding end will stay exposed. In return ask the [gain experiment](campaign60_movement_phase.md) to use the same two-sided count on a menu of translated phase probes. For each fixed rival and each chosen probe count the settings it spoils, charging a shared short difference only once where the observed incidence geometry proves uniqueness.
