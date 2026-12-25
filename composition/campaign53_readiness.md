# Campaign LIII · Who can maintain the retained bit?

[Plan](campaign53_plan.md) · [LII control](campaign52_interactions.md#local-feasibility-cover-and-representation) · [Measurements and trees](../artifacts/campaign53/eml.json) · [Gate model](fiftythree/_readiness.py) · [Search](fiftythree/eml.py) · [Registers](fiftythree/_prefixcode.py)

## One physical light

The two seven-state blocks have different prices. The first requires three more readiness questions after retaining one physical gate predicate, even though a freely designed bit leaves just two. The second still needs only two. One two-input Boolean function recovers the latter price in both blocks. A register that computes that function must also be maintained.

Here is the actual experiment. Use the two L checkpoint masks in the third edit of program 1874. A state $x$ is the remaining operation mask. The bit $r_i(x)$ is one precisely when operation $i$ is still to be done, both its operands are available and executing it would keep the live set within 17 slots. Compute this from the signed program, users and output list, and separately check it against every edge of the old graph. For incoming histories take all such executions admitting completion. After resumption permit only operations attaining the remaining optimal summed excess at capacities 14 and 15. Questions can observe any physical light, including a feasible operation that is suboptimal.

The two initial masks generate 4,129 states and 17,679 completable edges. At dates one and two there are respectively 13 and 42 different masks reached by 14 and 90 histories. LI had taken the first seven masks in increasing order at each date. Retain all incoming histories of those masks, including duplicates. Call the initial choice $s=0,1$. For compactness write $a=27,b=30,c=35,d=44,e=45,f=49,g=55$.

| Date | From 0 | From 1 |
|---|---|---|
| 1 | $a,b,c,d$ | $b,c,d$ |
| 2 | $cd,cf,dc,dg$ | $ae,cd,cf,dc,dg$ |

At the second date $cd,dc$ give the same mask for a given start. The public date specifies the block. The updater sees executed labels. A recipient resuming the job sees the retained register and the date. Earlier individual labels are unavailable to that recipient.

A physical latch can update from its old value and the executed gate if and only if the next value is constant on every occupied pair of those two inputs. Apply this test on the entire completable graph, including edges outside the two short horizons. Ten lights vary at the checkpoints. In this alphabet a vector of lights is maintainable exactly when it either omits 38 or includes both 23 and 27 along with 38. The [full table](../artifacts/campaign53/eml.json) checks all 1,024 subsets. The two ambiguous inputs to 38 alone are old value zero followed by 23 or 27. The missing information is whether the other operand is still outstanding. Even giving every other light in the ten except one of those two helpers leaves a collision. A refresh on ambiguity costs one address and one reply. It occurs on one of seven histories in the first block and one of nine in the second for the isolated light 38.

In contrast, $r_{20}=x_{20}$ throughout. Clear it upon execution of 20 and keep it otherwise. On the sixteen histories it never changes. It starts as $1-s$. The same drop rule holds for 30 and 35.

## Remaining questions

Search each belief with a depth allowance. A question splits on a nonconstant readiness bit and reduces the allowance by one. A common optimal execution removes one identical operation from all masks and preserves the allowance. This is injective on the belief, so cardinality gives the binary lower bound. Stop at a singleton. Minimize summed lengths at a fixed allowance, then use the first feasible allowance. This lets a short child use slack where it reduces total length. Every published tree carries its mask-by-mask executions and question addresses.

| Maintained physical bits | Best worst and total, first block | Second block | One common choice, worst and combined total | Example common addresses |
|---:|---:|---:|---:|---|
| 0 | 4, 21 | 3, 20 | 4, 41 | empty |
| 1 | 3, 14 | 2, 13 | 3, 27 | 20 |
| 2 | 2, 7 | 1, 6 | 2, 13 | 20,35 |
| 3 | 1, 2 | 0, 0 | 1, 2 | 20,35,44 |
| 4 | 0, 0 | 0, 0 | 0, 0 | 20,27,35,44 |

Totals here count the seven states once per block. The three-bit row demonstrates a limitation of retaining raw gate values. In block one even *unrestricted* triples of physical gate readings leave a collision. A constant checkpoint light cannot split that collision. The minimum four is achieved with completely deterministic updates.

Questions cost seven address bits and one answer. A one-unit cell holding 20 thus costs 25 and 17 in the two worst cases, rising to 33 and 25 if the seed measurement has to be requested at full price. The unassisted bills are 32 and 24. A retained question one would otherwise have asked buys its eight-bit saving only when acquisition is cheap enough.

## A computed bit can cost less to maintain

Test all 63 nontrivial splits up to complementation in each block. For a chosen list of ports, a Boolean combiner exists if each joint reading has a unique prescribed answer, with both orientations of the second split permitted when sharing the function. Two ports are necessary and sufficient for an optimal bit common to both blocks. For instance NAND of 20 and 30 gives masks 58 and 90 in increasing state order. Its initial value is $s$ and executing either gate sets it to one. The same worst and summed lengths, 2 and 13 per block, follow from
\[
                 r_{30}\mathbin{\mathrm{XOR}}r_{35}.
\]
It starts at zero on both seeds. Toggle on 30 or 35. No seed read is needed. There are ten toggles in total across the sixteen incoming histories and at most one on any of them.

A stronger comparison treats storage, maintenance and address costs together. Before the hidden prefix choose $k$ binary cells. Initialization can be constant or can sense the seed once for $\alpha\ge0$ via light 20. The controller updates from executed labels. Count $m\ge0$ per retained cell once and one per changed cell along the incoming path. Upon resumption each new readiness question costs eight. Score the maximum *combined* bill over the two blocks. Public controller instructions, the public date and operation labels already seen by the updater are free. The incoming program can use nonlinear functions, even different functions by date. This is a fixed-width controller without an additional history tape or decisions communicated by timing. Acquisition is included in $\alpha$. Internal access to the register at resumption is included in $m$.

**The optimum over all widths is**
\[
 \min\{32,\quad m+17,\quad 2m+9+\min(\alpha,1),\quad
                    3m+2+\min(\alpha,8)\}.
\]
For unit storage the minimum goes from $5+\alpha$ to 12 at $\alpha=7$. At the full addressed price eight it costs less to keep two bits and ask one question. At free initialization the direct three-bit register wins. The one-bit comparison matters when the device has just one cell or different storage prices.

Here are complete updates. The entries are integer bit masks to XOR into the register whenever the corresponding gate executes. Omitted labels have weight zero. Gate 20 in the last column has no occurrence in the test histories. Including it ensures the register is a function of the current remaining mask throughout the entire graph, even if the two histories coalesce later.

| Width | Initial | 30 | 35 | 44 | 20 | Worst extra questions | Worst flips |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 1 | 1 | 0 | 0 | 2 | 1 |
| 2 | $s$ | 2 | 2 | 0 | 1 | 1 | 1 |
| 2 | 0 | 3 | 1 | 2 | 0 | 1 | 2 |
| 3 | $s$ | 6 | 2 | 4 | 1 | 0 | 2 |
| 3 | 0 | 1 | 2 | 4 | 0 | 1 | 2 |

For example the seeded three-bit code has the two lists of values $(4,5,2,3,6,7,0)$ and $(4,5,2,3,1,6,7)$. Each list has distinct values. The code with no initialization and two cells is also the projection obtained by deleting the bottom bit of that three-cell code. The exact query trees in the evidence include a check of the worst *pathwise* sum for each register.

**Lower bounds.** Width zero uses the LII depth-four obstruction. For one cell, any improvement over 17 plus storage would require at most two queries and no path with both two queries and a flip. In block one this forces a $3+4$ split. All four members of the larger side, and at least two of the smaller side, need both queries. Only one history on the side of three could have flipped. With no change the initial partition is constant or the seed split. Neither works at depth two. With that single change the old sizes would have been $2+5$, also impossible.

For two cells and at most one further question, each code holds at most two states. A block of seven then has three pairs and one singleton. The four first-block histories from seed zero start together. At least two must change and at least one change is on a pair requiring a question. This forces nine plus storage and any paid initialization.

Without initialization, the two seeds executing the same labels always have the same code. For a one-question bound the two first labels $c,d$ must give different codes, as each corresponds to two states already. At least one of them changes the register. That label has two possible next labels producing distinct destination masks at date two. At least one of those branches must change the code again. Both final label words still require a question to tell the two seeds apart. This proves ten plus storage for every unseeded width with one question. Zero questions without initialization is impossible. More questions cost at least sixteen.

Finally, exact direct storage with a seed needs at least two flips. Even fixing just one seed, the two histories $c,d$ must differ by date one. Whichever has already changed has two different possible destinations. One must change again. This works for nonlinear updates and any width. The extra widths are dominated for $m\ge0$.

## A second cost, summed writes

Among all 255 nonzero linear rows on the seed and seven prefix labels, 66 attain the two optimal one-bit splits. There are 3,528 unordered two-row choices achieving one further question per block and 21,504 unordered triples achieving direct identification. For triples it suffices to search the 146 rows with weight three or four on both blocks. Seven distinct three-bit words omit only one vertex of the cube. One implementation uses just four nonzero label or seed coefficients and five toggling connections. Three labels could not separate the seed and the four different first actions by direct linear readout, since at most one of those actions can have zero weight.

The minimum **total** flips for direct identification across all sixteen histories is 14. For one implementation initialize to $7s$ and use weights $4,1,2,4$ at gates $a,b,c,f$ respectively, with correction 7 at gate 20 on the wider graph. This also meets the worst bound of two. For a lower bound count each first action once per incoming history that uses it. At seed zero the four first actions have multiplicities $1,1,3,3$. At most one may leave the code unchanged. This costs at least five flips. Both $c$ and $d$ have two distinct continuations, adding at least two. At seed one the three date-one choices $b,c,d$ have multiplicities $1,3,3$, forcing four flips before the two continuations add at least two. If this cost were only six, the separate $ae$ path would have no change and one of $c,d$ would have no initial change. One continuation of that unchanged branch would have to remain unchanged, colliding with $ae$ at date two. Thus seed one costs at least seven as well. This argument allows different registers for distinct histories reaching the same mask, provided the actual mask can be decoded.

The distinction also matters for the warm-state experiment. The two continuations force a future write even if the current question is answered. Conversely, counting changes only on a common path is appropriate for a height bound. Summing over all branches gives a different optimum and can change which implementation to buy.
