# LXV · A three-halves bound through the whole quota-three journey

[Forecast](campaign65_horizons_predictions.md) · [Earlier endpoint](campaign64_horizons.md#a-colour-charge-and-a-complete-solution-at-the-concentrated-endpoint) · [Launch and lower family](campaign59_renewals.md#a-linear-upper-bound-and-an-exact-test-for-a-finite-price) · [Small checks](sixtyfive/horizons_quota.py) · [Tables](../artifacts/campaign65/horizons_quota.json)

**The excess above nearest unrestricted transposition distance $D$ is at most $3D/2$ on every finite instance.** This includes mixed compulsory launch, one extra unit away from the earlier endpoint, and longer cycles. Keep one early pair at each layer, final demand three per layer, a symmetric layer name determined by the two endpoint colours, and a block exactly when the colours agree. The early protectors and all final pairs are nonblocks. A block contributes to no layer. The late left and right populations are fixed, their initial pairing free. After each paid swap keep every layer represented and at most $B\ge1$ blocks. Only the provisional launch may start over capacity. The result uses the freedom to reassign **future** targets to equal-colour tokens. Permanent commitments are a different problem. The [fixed-cap example](campaign59_renewals.md#temporal-repair-and-a-reservation-date) still forces asymptotic excess coefficient at least one half.

The key is to pay for a forced reversal on three free positions. A long relative permutation may split into shorter ones. Preserve the charge for such a reversal under **all** splits instead of counting layers one at a time.

## Free initial work and its accounting

Label tokens temporarily. From a nearest pair of endpoints draw a permutation sending each left position to the current holder of its desired right token. A cycle of length $l$ costs $l-1$ unrestricted swaps. A nontrivial cycle contains at most one late position, since two would allow a free initial exchange shortening the permutation. In particular every late block belongs to a different moving cycle.

Let $H$ be the [minimum number of late blocks](campaign59_renewals.md#a-linear-upper-bound-and-an-exact-test-for-a-finite-price), at most $B+1$. Make a maximum matching of unlike late blocks, say $p$ matches, and exchange each such pair. The leftover blocks are monochromatic, say of colour $r$. If there is exactly one and $H=0$ we may keep it, putting $h=1$. Otherwise put $h=H$. Reduce the leftovers to $h$ by $q$ single cleanings. If $q>0$ the residue before these cleanings was at least two, so $r$ was a strict majority. Indeed the largest two colour populations can be paired repeatedly down to parity whenever no colour exceeds half rounded up. Every unlike match then used an $r$ block, so both new pairs touch $r$. Consequently all $q$ required late pairs avoiding $r$ are in **other original cycles** or are stationary. Each is used once. In particular $b=2p+q+h$ for the original block count $b$.

The $p+q$ free swaps join distinct cycles, increasing the residual permutation distance to $D+p+q$. From the desired total price $5D/2$, set aside this distance. Split the remaining budget $3D/2-p-q$ between the resulting components as follows.

| Component after free pairing | Length $l$ | Budget beyond distance |
|---|---:|---:|
| Unchanged moving cycle, including one with a remaining block |$l\ge2$|$3(l-1)/2$|
| Joined by an unlike match |$l\ge4$|$3l/2-4$|
| Joined by a single cleaning |$l\ge3$|$3l/2-4$|

An unchanged cycle had distance $l-1$. Two original cycles joined into length $l$ had total distance $l-2$, and the new extra unit has already been charged. The **only** entry unable to afford
\[
                      F(l)=2\lfloor l/3\rfloor
\]
is a single cleaning of length three. Call such a component a native rotation. It consists of a physical early $E=(x,y)$ with $x,y\ne r$, and two free pairs $(a,r),(r,b')$, with targets $(x,r),(r,y),(a,b')$. The last target came from a stationary late position. For every other cycle keep $F(l)$ as a reserve. In particular an unchanged cycle with a block has at least **one more** unit than $F(l)$. These elementary inequalities follow also by increasing $l$ by three at a time.

## Sorting from a legal start

First suppose the current number of blocks is legal. The following procedure applies as well after the launch below. All current blocks initially have colour $r$ if native rotations are present. On moving positions retain one protector per unsettled layer. Initially they are original early pairs. Whenever a target is physically fixed make it permanent, settling its layer and freeing any earlier protector. This need only be done once per layer. Protections otherwise stay in place. Thus a native rotation can have only its $E$ protected.

If $m$ layers are unsettled, their $3m$ target edges lie on moving positions. At most $2m$ touch a protected pair on either side. At least $m$ desired edges therefore run **from free position to free position** in the permutation. They need no movement of a protector. This is the only use of the factor three.

### Native rotations

A free $E$ can finish its rotation in two moves when there is room, by restoring $(a,b')$ then clearing the new block. At capacity, if $y\ne a$, exchange $E$ with $(a,r)$ and finish the other pair. If $x\ne b'$ use $(r,b')$ instead. Neither procedure at capacity makes a block. In the remaining reverse case $E=(x,y)$ and the two other pairs are $(y,r),(r,x)$. At capacity with a block of colour $r$, exchange $E$ with that block and restore $(y,x)$ from the two remaining positions. This replaces the helper block in another location. Exchange the future assignments of its identical left and right colours so its old cycle continues with the new block. These two moves cost exactly the decrease in distance.

To ensure availability, **at the first instant below capacity complete all native reversals before any other operation**. Even with $E$ protected the first move restoring $(y,x)$ releases $E$ by symmetry, so the resulting block clears immediately. Until this first instant every legal move at capacity either leaves all current blocks in place, changes a block, or drops below capacity. To keep the colour condition we need the following refinement. If a move at capacity would change the last available $r$ block into a different colour, consider that move first, as detailed below.

### Free pairs in other cycles

In every other moving cycle, swap any two free positions of that cycle when legal. This splits a cycle, paying exactly the decrease in distance, even if neither new pair is yet a target. The sum of the reserves never increases. In particular **any free block and any other free position of the same cycle** can be used, since a block can only be moved or removed. If one endpoint of the other pair has the block colour, such a move can at most shift a block of exactly that colour. If neither endpoint does, the block disappears. Two blocks of different colours both disappear. Thus these operations cannot change one block colour into another while maintaining capacity. A step at capacity between nonblocks is used only if it creates no block. Native moves at capacity also preserve the existing colours. This proves the refinement just required, treating each two- or four-step detour below as a single operation for the priority rule.

When no free pair within one cycle can be swapped, any two free positions there create a block on exchange. At most three can coexist, and three form a directed triangle. Indeed around one edge $(a,b)$ every other edge must start at $b$ or finish at $a$. Two edges in either class could be exchanged. With three in total their remaining ends coincide.

If all three are free in a three-cycle, or three free positions occur in a four-cycle, those three are consecutive in cyclic order. Their desired internal adjacencies cannot be blocked edges. They therefore occur as $(x,y),(y,s),(s,x)$ in that order. Reverse the triangle to fix those internal adjacencies. On the four-cycle this leaves at most a transposition. It costs two moves with room, or with a helper block whose colour belongs to the triangle by rotating names and using the matched rule above. At capacity with a helper $(u,u)$ outside the triangle, exchange positions in the order
\[
             (1,4),\ (2,3),\ (1,3),\ (4,3).
\]
After the first two swaps the list is $(x,u),(y,x),(s,s),(u,y)$. The last two give $(x,s),(y,x),(s,y),(u,u)$. The helper is restored. The four moves reduce distance by two, using exactly the two reserved units. No more than one helper block exists on these four positions at any intermediate step. In the matched case the helper's new location is accounted for by the same equal-colour reassignment. All moves touch free positions only. A released protector can use a newly fixed target once the operation ends.

### There is always progress

Suppose no such move applies and every remaining native $E$ is protected. If there is room any free adjacent target suffices, including a native restoration, leaving an ordinary transposition. If there are no protectors the same conclusion follows from any moving cycle.

At capacity, in a non-native cycle with $t$ protected nodes and $f$ free nodes the number of free-to-free edges is at most $t$. Indeed $f\le3$. If $f=3$ we have already handled lengths three and four, so the free nodes contribute at most two such edges and $t\ge2$. If $f=2$ then $t\ge1$ since a free transposition sorts, and there is at most one such edge. Smaller $f$ contributes none. Each protected native rotation contributes just one against one protector. Moreover a block is free, cannot be on a native rotation and must be alone among the free nodes of its cycle. This forces **strict** inequality on that cycle, contradicting the lower bound $m$. Every step thus decreases distance. The total extra sorting cost fits the reserves.

## The mixed compulsory launch

Now $h=H=B+1\ge2$. Every late pair touches the same $r$. We first show that the launch may use an **unprotected moving early pair avoiding $r$** without having to touch a stationary pair.

If every such early pair is protected, let $A$ count moving pairs avoiding $r$. Then $A\le m$. Counting occurrences of $r$ on the moving population shows that exactly $A-h$ target pairs avoid $r$, since the target has no block. Among the at least $m$ free-to-free edges some target therefore touches $r$. It is already present in colours. For example for target $(r,y)$, the free pair holding $y\ne r$ must be $(r,y)$. Interchange the assignments of the two left $r$ positions, fixing this edge. For $(x,r)$ use the right tokens instead. This identification takes place **within a single cycle** and splits it without a physical swap. It settles the target's layer when that layer is unsettled. Use the $m$ free edges of unsettled layers for this argument. No native rotation can be affected, since its protected $E$ leaves only the target $(a,b')$ avoiding $r$ available. After finitely many such steps a free moving early pair avoiding $r$ necessarily exists. Initial cycles may now be split, with the original budget paying the sum of their reserves.

Let the chosen free pair be $E$. Use a physical block against it as first paid swap, dropping to $B$ and preserving every protector. All remaining blocks still have colour $r$. Which block to use and what to charge are the delicate parts.

* If the cycle of $E$ contains a block, use it and split the cycle at no excess. If the cycle descends from a blocked component whose block is now in a different piece, the estimate below also applies.
* If $E$ belongs to a native rotation it is its early pair. Clearing a block with it fixes both targets containing its endpoints. Assign the other two positions of the rotation in place of that old block in its cycle, joined by the desired edge $(a,b')$. A cycle of length $k$ becomes length $k+1$ while the rotation disappears. Distance drops by one. The budgets $3(k-1)/2+1/2$ cover $F(k+1)$ even if $k=2$. All other pieces of the original component retain their reserves. Indeed if the original length was $K\ge k$, the new total lengths are at most $K+1$.
* Otherwise swapping against a block in another cycle joins these cycles. This costs two excess including the distance increase. Suppose their **original component lengths after free pairing** were $l$ and $k$, the second containing the block. The budgets are at least
\[
             U(l)=\begin{cases}3(l-1)/2& l=2,3,\\3l/2-4&l\ge4,\end{cases}
           \qquad 3(k-1)/2
\]
since length-three native rotations have already been handled. Reserve $F(l+k)$ for all pieces after joining, by subadditivity of the required sum under splitting. Another unchanged block component can lend at least one unit. Thus the required inequality is
\[
             U(l)+3(k-1)/2+1\ \ge\ 2+F(l+k).
\]
It holds except at $(l,k)=(4,2)$. Check $2\le l\le6, 2\le k\le4$, then increase either by threes. If the first component also originally contained a block, choose that block, including when now split off. In the split-off case the one original budget $3(l-1)/2$ and the spare unit suffice for $2+F(l)$, since two nontrivial pieces require $l\ge4$. If the two original components are distinct the first may therefore be taken without a block, justifying the spare unit from a third component.

### Paying the exceptional join

Only a **joined** length four against an original untouched length-two block remains. If the four is shortened by the preliminary identifications, a fixed position has been removed. The combined remaining length is at most five, already covered by $2+3/2+1\ge2+F(5)$. If split into two transpositions, only a two-plus-two join needs reserve and the other transposition costs none. Write $E_0$ for the early partner of the launch block. There are exactly three original shapes for an unsplit four.

1. An unlike match of two transpositions. The two early pairs originally had blocks of colours $r,s$ with $s\ne r$, now split into $(r,s),(s,r)$. If $E$ was the partner of $r$, clearing the true block fixes both of its targets. Assign $E_0$ its place on the four-cycle, unchanged in shape. If $E=(x,y)$ was the partner of $s$, the launch gives $(x,r),(r,y)$. The four free pairs now read
\[
                (x,r),(r,s),\qquad (s,r),(r,y).
\]
These are two native rotations with the two surviving early partners of $r$. Their restoration targets are $(x,s),(s,y)$. Both groups of ports are free, even if those early partners remain protected.
2. A length-three cycle with an $r$ block, cleaned against a stationary $(a,b')$. The original early pairs can be ordered $(x,y),(u,v)$ with targets $(x,v),(u,r),(r,y)$. When $E=(x,y)$ the launch fixes $(r,y)$, leaving a transposition on $(x,r),(u,v)$. When $E=(u,v)$ it fixes $(u,r)$, leaving a transposition on $(x,y),(r,v)$. In either case give the original cleaning ports $(a,r),(r,b')$ to $E_0$ as a native rotation.
3. An $r$ transposition cleaned against a moving late pair $(a,b')$ with early partner $(x,y)$ and targets $(a,y),(x,b')$. A launch using the old early partner of $r$ works by substituting $E_0$ as in case one. A launch using $(x,y)$ leaves two native rotations with port pairs $(a,r),(r,y)$ and $(x,r),(r,b')$.

The original distance on these two components was four. In each substitution the new distance is at most four. The four-cycle when retained requires reserve two, but then distance dropped by one. In the other cases only native rotations and transpositions remain. Thus the combined budget $2+3/2$ covers the paid launch and remaining reserves without further borrowing. The new native ports are unprotected and all actual blocks still have colour $r$. This establishes the sorting hypotheses and finishes the proof for arbitrary $D$.

## Controls and reverse prediction

The small verifier enumerates protected cyclic positions through length seventeen under the local no-progress conditions, and separately checks the two- and four-move reversals on all oriented triples of four colours with each helper colour. It also checks the launch arithmetic and a two-pair regrouping variant, in which both free early pairs of a length-three path may be converted into ports. Longer cycles are covered by the counting proof. The first attempted finite count failed on a free transposition until its always-legal direct move was included among the progress rules.

The transfer to [two previously named commitments](campaign62_horizons.md#two-precommitted-pairs-and-two-advances) fails at a precise point. Reserving a colour was enough to let $E_0$ inherit a different partner **after** launch. Naming two past physical pairs disallows that step. Replaying the two-advance witnesses gives only $2,3$ on the five-chain and the ten choices avoiding 5 on the six-chain. The one-advance failures remain in force. In reverse, counting by the promised labels before using the colour relaxation suggested keeping the actual holder of the launch block until after determining which length-four case applies. A bookkeeping bound based solely on the number of blocks misses that exception. The [five-purchase calculation](campaign65_horizons_bank.md#five-extra-catalan-purchases-are-insufficient-on-all-three-original-stocks) likewise fails if an address may be replaced after the unknown damage has selected its private obligation.
