# LVI · When should an update leave the lamp register unchanged?

[Seeded model](campaign55_seedlookup.md) · [Unseeded model](campaign55_fourthlight.md) · [Plan](campaign56_plan.md)

## Choice before changing the reports

Keep the same 3,740 reporting histories. For the seeded problem, reweight dated reports without changing the decoding obligation or the peak of four flips. Try a sweep in the relative frequency of the last report, plus each of the four dates alone as controls. I expect at least one dated workload where the initial $e$ of the known width-minimizing maps has lower traffic than omitting $h,m,n$. Conversely, try forcing the best chain at widths 8–9 with a persistent seed and 9–11 with a common mask code, then price the least costly deviations. Keep physical extension after date four. For the unseeded problem allow three-way changes of code before the last matching, then a simultaneous change of all early labels. The 14,165 count at peak 19 may fail to be a local minimum with three-way changes. The matching proof in LV only fixed the cost for its chosen prefix.

The published LV witness table already refutes the narrowest version of that prediction. The specific $e$-first width witnesses lose to $h,m,n$ at every date after the first. The substantive question concerns the best possible controller starting with each letter. Include a second workload with a selected prefix reported more often, an operation outside uniform weighting by date.

## Clock-free constraints and an interior obstruction

At the first seed the four-level graph is the graph of ideals up to size four of the following order. The roots are $a,b,d,e,f,h,k$. Subsequent letters have the displayed direct predecessors.
$$
\begin{array}{c|ccccccc}
&g&i&j&l&m&n&o\\ \hline
&d,f&e&b,f&a,e&h&m&k
\end{array}
$$
Include the initially missing letter $c$ to compare the physical masks. At the second seed exchange $a,c$ and $i,l$. The update takes the previous code and the next letter as its only inputs. The date is known to the decoder. Demand distinct codes of all distinct masks on a date.

**Idle first moves force isometries on part of the graph.** Suppose a first letter $z$ leaves the code unchanged. At any ideal $S$ avoiding $z$ of size at most three, inserting $z$ still leaves the code unchanged. Run $z$ first, then the same word for $S$. Consequently every other extension of $S$ changes at least one bit. Under peak four, a date $d$ history spends at most $d$ changes, since an adversary can spend one per remaining step. Thus every edge of the ideals avoiding $z$ changes **exactly one** bit. This applies also to transitions between nonordinary masks.

### The two-step omission costs at least ten cells on one branch

Consider the three candidate chains $ei,hm,ko$. If both letters in one such chain leave the register unchanged at the start, then six ordinary roots other than $z$ need six distinct axes. Each of the two remaining one-parent extensions, say $xp$ and $yq$, must add a fresh axis. Indeed the code of $xp$ differs from that of $x$ in exactly one place. Returning to zero hits the omitted pair on the same date, and using another ordinary axis hits an ordinary pair.

Every ordinary subset avoiding $z$ is the XOR of its units. At size two this follows as above. At sizes three and four the proposed XOR is the unique common neighbour of its immediate predecessors, by translating it to zero. The same XOR rule extends $xp$ by one or two independent ordinary roots. For example $xpt$ is adjacent to both $xp$ and $xt$. The other common neighbour $x$ already occurs on this date by inserting the two omitted letters. For $xptu$ use $xpt$ and $xtu$, since $xt$ too can be padded to this date. Thus the new axes for $p,q$ are different, by comparing $xyp$ and $xyq$.

Now use $dfg$ and $bfj$. Each requires another fresh axis. A single ordinary bit or three ordinary bits cannot serve, by the same padding rule. Their extensions by one more ordinary gate also use the XOR, comparing with the ordinary triple. A shared axis for $g,j$ would identify $bdfg,bdfj$. A shared axis for $g,p$ would identify $xdfg,xdfp$. Here $x$ is one of $e,h,k$, disjoint from $b,d,f$. The same comparisons apply to all four cross pairs. This proves the bound $6+2+2=10$. **Even unlimited total work** cannot restore these two idle moves at width eight or nine under peak four. The proof does not prescribe the later code of $n$.

### A stronger obstruction with one code per mask

On both seeds one cannot leave $ei$ and its relabelled copy $el$ idle respectively. The two masks $acei$ and $acel$ would have the code of $ac$ by doing the ignored pair first on the applicable branch. Suppose instead that $hm$ is idle on both, or $ko$ on both. The initial codes are distinct and have common neighbour $ac$. They therefore have distance two, each first step towards $ac$ being nonzero. Normalize their codes to 0 and 3, with $ac$ at 1. The five other nonidle ordinary letters have common increments on the two branches by comparison on $acx$. The opposite special bit is unavailable as it would identify two distinct first responses. This consumes seven axes across the two seeds.

The four fresh axes needed in the one-branch proof cannot use the opposite special bit either. If $xp$ did so at the first seed, $axp$ on that branch would have the second seed's code for $x$, which can be padded there by the common omitted pair. If $dfg$ did so, compare $adfg$ with $df$ padded in the same way, and likewise for $j$. The second seed gives the symmetric exclusion.

In each case $e$ is active. Its child $i$ in the first branch corresponds to $l$ in the second. The three other fresh increments coincide between branches by comparing the codes after adding the special letter, giving common physical masks. But the fresh increments for $i,l$ must be distinct by comparing $acei$ and $acel$. Thus at least $7+3+2=12$ cells are necessary for the two-sided omission, including when traffic has no price. Together with [LV's constructions](campaign55_seedlookup.md#minimum-work-at-peak-four) this pins the width for the $hm$ omission exactly. These are restrictions on particular merges, so they do not alone give the traffic optimum when the omitted pair is forbidden.

## Date weights never change the best chain

On each seed the number of paths is $7,45,271,1547$ in date order. Count every changed cell on each reporting route, including the earlier steps. The following **one** controller attains simultaneous minima at all dates even if one of them carries the entire bill. Use the [LV controller](campaign55_seedlookup.md#minimum-work-at-peak-four) ignoring $h,m,n$. Per seed, the exact vector is
$$ (6,76,678,5108). $$
It stays optimal under every nonnegative linear combination. Here are lower bounds per seed from the first idle move.

| First idle | Date 1 | Date 2 | Date 3 | Date 4 |
|---|---:|---:|---:|---:|
| $a$ | 6 | 78 | 710 | 5,416 |
| $b$ or $d$ | 6 | 78 | 710 | 5,426 |
| $f$ | 6 | 78 | 706 | 5,358 |
| $e$ with $i$ changing immediately | 6 | 77 | 684 | 5,143 |
| $h$ with $m$ changing immediately | 6 | 77 | 685 | 5,150 |
| $k$ with $o$ changing immediately | 6 | 77 | 686 | 5,184 |
| Omit $ei$ | 6 | 76 | 679 | 5,134 |
| Omit $hm$ | 6 | 76 | 678 | 5,108 |
| Omit $ko$ | 6 | 76 | 681 | 5,176 |

For an individual date, weight each edge by the number of reporting paths using it. Start with one change per edge traversal. At a tail permit the saving of at most the heaviest eligible idle edge. If there is no idle first move, exclude only the initial edges. Otherwise the insertion of $z$ is forced idle whenever available, and every transition admitting a parallel copy before $z$ must change. This gives the first six rows and the no-idle control in the [panel](fiftysix/idleclocks.py).

For the last three rows the two-step omission forces the second letter to be idle whenever available. This follows by propagating the equality of the one- and two-letter codes along all common continuations. Every other move possible before the omitted child must change. After its insertion this remains true for any move with such a parallel copy. This covers $ei$, even when $l$ arrives, and $ko$. For $hm$ the exception $n$ can be free. If it changes immediately after $hm$ it already pays one, enough even for the fourth-date word with one more ordinary step. If it is idle, each ordinary continuation after $hmn$ changes. Thus just charging for letters outside $h,m,n$ suffices for this lower bound. Counting the words gives the last three rows.

## A switch under conditional reports

Add weight $\lambda\ge0$ to the report after executing $e,i$ in that order on the first seed, and its relabelled copy $e,l$ on the second. Keep all other charges. At peak four the exact weighted costs with sufficient width are
$$
\begin{array}{c|c|c}
 &\text{total cost}&\text{switch point}\\\hline
 \text{persistent seed, width 10}&\min(11736+4\lambda,\ 11790)&27/2\\
 \text{one code per mask, width 12}&\min(11736+4\lambda,\ 11959+\lambda)&223/3 .
\end{array}
$$
The formulas continue to hold at larger widths. This switch concerns frequencies of actual **histories**, with all the original reporting and continuation obligations unchanged.

With a persistent seed each branch has minimum $\min(5868+2\lambda,5895)$. Omitting $ei$ costs at least 5,895 by the table. Starting idle at $e$ without that second omission costs at least 5,910 before the surcharge. An idle first letter other than $e$ forces two changes on $e,i$ by the isometry. With no first idle move the [previous one-seed bound](campaign55_seedlookup.md#minimum-work-at-peak-four) is 6,165. The direct $ei$ controller assigns individual bits to $a,b,d,f,h,k,m,o,g,j$ and also uses the bit of $g$ for $l,n$. Use the relabelled and complemented word on the other branch. The panel verifies all dated identifications and extends the common update rule to every completable edge.

For the common-mask model consider dropping $e,i$ **as physical letters** from both seeds, with individual bits for $a,b,c,d,f,g,h,j,k,l,m,o$ and $n$ sharing the bit of $g$. This charges $5895+6064=11959$, plus one change on the two conditional routes together. Again all physical masks and later updates are checked. The alternative with no conditional change at all was excluded by the $acei,acel$ comparison.

### Lower bound when one two-letter route is free

Suppose the first seed omits $ei$. A second seed with no initial omission costs at least 6,165 and at least one conditional change, already more than needed. Assume it has an initial omission. Both seeds must omit $e$ as their first response to that letter. Indeed the common $ace$ must have the code of $ac$, so on the other branch the ordinary pair adding $c,e$ has the code for $c$. If $c$ is initially idle there, adding $e$ would give its own distinct first response. If both first letters are nonidle the ordinary-pair rule gives neither first response. Thus only ignoring $e$ works.

On the second seed $i$ requires $c,e$ and is idle whenever available because the corresponding mask is shared. Every other edge through date three changes, except $e$. On shared masks this follows from the first seed's omission. On masks without $c$ propagate any putative unchanged transition by the common next $c$. This fits within four dates and would give the forbidden unchanged transition on shared masks.


At date four a path without $l$ pays at least the number of letters outside $e,i$. Without $i$ this follows by suppressing $e$. With $i$ the step introducing $c$ already happened before $i$, and the subsequent transitions are on shared masks. Paths containing both $l,i$ are also covered, since $c$ precedes $i$ and cannot be the last step. The cases still to check end at $e,l,x,y$, with $x,y$ either two further ordinary roots (including the possibility $x=c$) or a root and a child depending just on that root.

All paths to this final mask have equal flip parity. They each spent at least two by date three since $e$ and the other letters are all present except the last. If the parity is odd the desired bill of three follows. At even parity every path with a changing last edge pays at least four. At most one parent can have the final code by date-three distinctness. It carries at most half of the paths. For independent roots the three counts by last letter are $6,3,3$, and for a root with child they are $3,3$. Thus the average still pays three. This proves the claimed lower bound by charging all letters except $e,i$, namely 6,064 on the second branch. Its $e,l$ route spends at least one, proving the bound $11959+\lambda$ in this case.

### Lower bound when neither two-letter route is free

If a branch has no initial omission, the total is at least $6165+5868+2\lambda$, enough for the asserted minimum. Assume an initial omission on each branch. If neither branch begins idle at $e$ then both conditional routes pay two. The common-mask comparison with $ac$ shows that omitting $e$ as a first letter on just one side is impossible.

It remains to consider both branches starting idle at $e$. Each then costs at least 5,910 before the surcharge by the table. If either conditional route costs two, the resulting $11820+3\lambda$ dominates the claimed minimum, checking the switch point and slopes on its two sides. If each costs one, the following one-seed estimate improves the bound. Use the first branch's lettering for either branch and write $q$ for its unit response at $ei$.

Start from the 6,111 charges that would result from paying once for every letter except $e$. Only paths containing $i$ or $l$ may save anything. Let $S$ comprise the ordinary roots $x\ne e$ for which $exi$ has the code of $x$. Put $v=6-|S|$.

* On the three paths to $exi$, total work is at least five when $x\in S$, since $q$ differs from $x$ on two bits by distinctness at date two. Otherwise the total is at least six. Indeed the two paths starting with $ex,xe$ must also change at $i$. If the third ends with no change, the final code is $q$ and the first two each spend at least three. Total saving here is at most six.
* For $exyi$ with two distinct ordinary roots $x,y\ne e$, six paths end by adding $i$ after paying two. The other six come through $exi,eyi$, three each. If the final code is the ordinary code of $xy$, the latter six must change. From $exi$ they cost at least eight in total if $x\in S$. Otherwise they cost at least ten, since the total is at least nine and all three charges have even parity. Similarly for $y$. If the final code differs from $xy$, neither $x$ nor $y$ belongs to $S$, because an idle $i$ propagates. The first six then cost at least 18. The two other groups of three have already spent at least twelve together and at least one group changes again. Thus on each unordered pair the saving is at most $8-2|\{x,y\}\setminus S|$, for at most $120-10v$ in total.
* For $exyi$ with a child $y$ of $x$, the possibilities are $hm,ko$. Three paths end by adding $i$ to $exy$, and three by adding $y$ to $exi$. The former have paid at least six together, the latter at least five, and at least one group pays three more. The two masks save at most eight in total.
* The remaining masks are $eal$, $eaxl$ for one of five further ordinary roots, and $eail$. If $a\in S$, an idle $i$ at $ea$ propagates, so the first two types have no saving. Otherwise $eal$ saves at most two. At $eaxl$, the two paths with $l$ before $x$ save at most four together. The six paths ending in $l$ can save only if $x\notin S$, again by propagation of $i$. Thus the five masks save at most $20+6(v-1)$ when $a\notin S$. Finally the five paths to $eail$ save at most seven. The two through $eal$ cost at least one each and the three through $eai$ at least five together, with at least one group changing on its last edge.

Total savings are at most 153. Both branches therefore cost at least 5,958, and $11916+2\lambda$ again dominates the claimed minimum at every nonnegative $\lambda$. This finishes the proof of the switch.

[Reproducible checks](fiftysix/idleclocks.py) enumerate the physical ideals and edge loads and run the two new conditional controllers to completion. The [evidence](../artifacts/campaign56/idleclocks.json) keeps the price vectors and extension sizes. [Independent tests](../test_composition56_idleclocks.py) rebuild the order ideals and verify the relevant parity and axis constraints. The [interior study](campaign56_interior.md) treats the missing widths where the best pair cannot be omitted on both branches. The unseeded [three-prefix experiment](campaign56_relay.md) changes the best known bill on the original histories.
