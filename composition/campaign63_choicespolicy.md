# LXIII · A deadline that cannot be replaced by any finite lookahead

[Forecast](campaign63_choicesforecast.md) · [Earlier projection theorem](campaign61_choicesboxes.md#all-projections-are-forced-by-prefix-geometry) · [Paid inverses](campaign62_choicesreverse.md) · [Computation](sixtythree/choicesonline.py) and [rounds](../artifacts/campaign63/choicesonline.json) · [Extraction](sixtythree/choicespolicy.py) and [families](../artifacts/campaign63/choicespolicy.json)

## An exact test with arbitrary memory

There are $m+1$ jobs. Placements assign each job its position. Legal placements put job zero first. Each public step names the old and new unrestricted placement, a contiguous window with maximum displacement, and optionally a bill (any allowed set containing that new placement). Starting at the same legal placement, an operator must make a legal step in the same window and satisfy that bill. At an interior billed visit the operator may **immediately undo the actual step for free**, continuing from the previous legal placement. The visited order remains on the record. The ending step is announced and the unrestricted legal endpoint must be matched. We allow unrestricted path length, repetition and memory.

**Theorem.** For any fixed finite preview of future steps, even allowing an inverse on every bill, there is a strategy for all words precisely when a single comparator priority order preserves every bill. Thus the largest minimal incompatible family has exactly $m!$ members. Four jobs already admit a singleton family which fails for every bounded preview yet succeeds on every fully named word.

A comparator order gives a strategy without preview or inverses by the [prefix geometry](campaign61_choicesboxes.md). Here is the converse.

**Forced tests.** On $[0,1]$ with displacement one, an unrestricted path may stay put while **every legal step is the identity**. Insert arbitrarily many such unbilled steps between decisions. Present a move unbilled and follow it with such waits, then test any applicable bill on a stationary step in this window. Even with preview the operator had to choose its legal image before knowing which test was coming. Reversing the visit cannot alter this image.

Consequently any successful strategy supplies a relation $R$ of reachable pairs $(x,y)$ of unrestricted and legal placements satisfying the following conditions.

* The same legal starts are admitted. If $x$ is legal, $y=x$ by the stationary endpoint test.
* Every bill containing $x$ contains $y$.
* For every possible unbilled move $x\to z$ there is some legal move $y\to w$ with the same window and bound and $(z,w)\in R$.

For precision one may take pairs after unbilled moves whose next full preview is a stationary unbilled interval. Its steps cannot change either placement. The next move, its future stationary interval, any bill test or an endpoint can all still be chosen. The strategy need not treat repeated pairs identically. The last condition only asserts existence. This argument uses a fixed finite preview, with no supplied encoding of a later suffix.

**One pair already makes choices on prefixes.** Write placements as lists of jobs in order. Fix $(x,y)\in R$ and let $U$ be the set in a prefix of $x$. If $0\in U$, its image prefix in $y$ is exactly $U$. Rearrange the prefix to put zero first, forcing the entire legal result while keeping the complement fixed. If $0\notin U$, first move zero immediately after the prefix by permuting its complement. The same argument on the enlarged prefix shows that the image prefix is
\[
           (U\cup\{0\})\setminus\{r(U)\},\qquad r(U)\in U
\]
for nonempty $U$. For nested nonempty prefixes before zero, if the job rejected on the larger also belongs to the smaller, that job is rejected on both by nesting. The choice at this stage can depend on the pair.

**Extracting one priority.** Reach a pair with zero last in $x$ by a full window. Call the last job in $y$ job $p_1$. Permute all but the last position in $x$ to put $p_1$ immediately before zero. Its image still ends in $p_1$. Choose $p_2$ as the job just before it in this image. Continue, permuting only the still-free initial positions of $x$. The suffixes already chosen in both lists stay fixed at each step. This gives
\[
    (p_m,\ldots,p_1,0)\quad\text{paired to}\quad(0,p_m,\ldots,p_1).
\]

This one pair forces **all** images under priority $p_1,\ldots,p_m$ to belong to $R$. To see this, hold zero last and induct on the number of free opponents, initially all $m$. Already fixed opponents are a suffix in reverse priority just before zero, and their images are that same suffix at the end. First keep the highest free priority $p$ last among the free opponents. By induction permute all the others into any order with their comparator prefixes, using only those smaller windows (zero or one free opponent is immediate). For the desired order, insert $p$ from this last free position by permuting the suffix of the free segment starting at its desired position. Earlier prefixes retain their comparator images. The full free prefix still rejects $p$ because its image set was preserved. Every intermediate prefix containing $p$ must therefore reject it too. This proves the induction. Finally move zero from last to any desired location by a suffix permutation, retaining the already prescribed prefixes before zero. Those containing zero are forced. Hence the resulting pairs realize the whole comparator map, which must preserve every bill.

In particular, choosing one violated bill per priority caps the size of any minimal failure. The [lexicographic family](campaign61_choicesboxes.md#a-word-forcing-the-entire-obstruction) achieves the cap even with this stronger right to reverse. The forced tests also work for the fully disclosed word model to prevent inverses on **those padded words**, but the extraction needs online choices because it varies the next continuation while keeping the same pair.

## Where the first difference appears

For an independent check let $G$ denote legal placements and start with $R(x)=G$. For each possible window $A$ delete $y$ from $R(x)$ if some legal terminal $z\in A(x)$ is missing from $A(y)$, or some $z\in A(x)$ has $A(y)\cap R(z)=\varnothing$. For each applicable interior bill $B$ require, with $D=A(y)\cap G\cap B$,
\[
           D\cap R(z)\ne\varnothing
           \quad\text{or}\quad
           (D\ne\varnothing\text{ and } y\in R(z)).
\]
The latter option spends the inverse. Iterate synchronously to stability. A deleted pair loses by induction on the round, while a stable pair can choose a surviving reply forever. The priority test is verified against all 64 single bills at three jobs and all 64 subfamilies of the lexicographic six at four, extracting the map again from the surviving relation.

At four jobs number the permutations lexicographically from zero. The [390-state offline certificate](campaign61_choicesboxes.md) for bit mask 77862 survives whole-word tests at every length. With the new timing, surviving pair counts fall from **144 to 54, 30, 18 and zero**, even with free inverses. The empty family succeeds. Bill 4097 alone also succeeds.

A shorter two-bill control isolates exactly the date of the decision. Start at 0123, take unrestricted 2013 in $[0,2]$ at displacement two and charge 77862. The only legal visit is 0213. Keep 2013 stationary next on $[0,1]$, followed by the same large-window return to 0123. Repeating 77862 at the stationary visit forces keeping the first move. Charging 4097 instead forces undoing it. Each path works separately. The [six doubled failures](campaign62_choicesreverse.md#finite-reversal-checks) used a quota of one with the whole word disclosed. This experiment permits a fresh inverse on each bill.

On 539 the eight shortest scripts each visit one of the disputed orders at swap six. Their two prefixes at five are still available. A free inverse may enable a future-only change of route, but undoing a step cannot erase a visit under a retrospective ban. This is the same distinction used in the proof. A stationary window first tests the visit, before any choice about where to continue.

## Reveal the route but withhold the bills

If the entire unrestricted word of placements and windows is announced, with only the bills hidden, the criterion changes to **ordinary whole-word safety without inverses**. Necessity follows by inserting a stationary $[0,1]$ step carrying each bill immediately after its corresponding unrestricted move, which is now performed unbilled. The operator cannot gain from reversing a stationary legal move. For sufficiency, complete the announced unrestricted word by inserting after every interior step one stationary step for **each applicable bill**. Ordinary safety supplies a legal lift of this longer word. All its stationary tests at a given step have the same legal image. Restrict back to the original word and that image satisfies every bill that might be chosen there. Thus revealing route data alone repairs the single 77862 example. A bound on the number of future moves disclosed cannot do it.
