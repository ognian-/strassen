# Campaign LIV · Shortest directed words and the cost of a read between moves

[Products and undirected distance](campaign54_hodge.md#A-distance-and-a-directional-obstruction) · [Directed checker](fiftyfour/slides.py) · [Counts and witnesses](../artifacts/campaign54/slides.json) · [Signed inventory](campaign54_stock.md) · [Exchange replay](../artifacts/campaign54/interchange.json)

Use the pilot convention. Matchings have $2p$ positions starting at zero. The top and bottom have $p$ positions each. There is no wrap gate, and $e_{p-1}$ at the middle seam is absent. On primitive products $e_i=1-\tau_i$ reconnects positions $i,i+1$, pairing their old partners. At an existing pair it multiplies the product by two. Such a step can never occur in an exact transfer to another basis product. At $p=6$ the coefficient check gives 420 doublings and 900 unit actions. In every unit case exchanging the even partners of the two chords gives the same signed polynomial. That exchange depends on the state.

## Any two products

Let $H_X(k)$ count the unmatched openings of the Dyck word after its first $k$ letters. Propagation $H_X(p)$ counts the through chords. An exact directed transfer $X\to Y$ exists **if and only if** propagation does not increase.

The following rule gives the distance between all pairs, including nonrotations. A gate at a valley `)(` raises a single height by two. A gate on `((` peels two units off an interval. For letters at $i,i+1$ it lowers the heights from $i+2$ through the old mate of $i+1$ inclusive. Reflect for `))`. An increase is forbidden at the seam. Let $a(X,Z)$ be the shortest cost using just peels, with infinity allowed. Then
\[
  d(X,Y)=\min_{\substack{H_Z\le H_Y\\H_Z(p)=H_Y(p)}}
  \left(a(X,Z)+\tfrac12\sum_k(H_Y(k)-H_Z(k))\right).
\]
The first term uses an acyclic graph. For a fixed $Y$, process $X$ in order of increasing total height. Charge the second term with $Z=X$ when legal and try one plus the value of every peel child. This uses one scalar minimum per descending edge after setting the initial costs.

**Proof.** From below with equal propagation one can sort each half by adjacent valley raises to the prescribed profile. Move each opening left to its prescribed position in order. All intermediate paths remain nonnegative. Now take a shortest word. A raise immediately followed by a peel cannot use the same gate. A peel at the adjacent left gate would restore the peak there and undo the whole raise. The right case is its reflection. More distant gates commute as operators. Moving the peel before the raise still gives a peel since its two letters are unchanged. The second step is legal, since any scalar doubling would persist to the end. The sum of areas of intermediate profiles decreases strictly. Repetition terminates with all peels first. This proves the formula.

At fixed propagation $t$, each half as read from the outside has a minimum word of $(p-t)/2$ peaks and $t$ unmatched openings. Unless it is this word, a matched opening is immediately preceded by another opening somewhere in that half. Peel there without dropping propagation. After both minima are reached, two consecutive through strands on a half allow a drop of two if needed. Repeat, then raise to the target. This proves sufficiency and the gate description proves necessity.

Superpose with the target. Each unit move splits one loop if its adjacent labels belong to the same loop and joins two otherwise, by the alternating cyclic order of the two parities. Thus every word costs $p-\ell+2j$ where $\ell$ is the initial number of loops and $j$ the number of joins. Exactly the all-split words attain the swap bound. A split test alone can end at a dead end. At four chords, tree 2 to tree 12, `()(())()` to `((()()))`, the swap price is two. Propagation stays two. The directed price is four, attained at $1,2,5,4$. Even counting the forced gaps below gives no extra join there.

## A rotation, in both directions

Write the forward rotation $((a,b),c)\to(a,(b,c))$ locally as
\[
             (\,V B\,)\ \longrightarrow\ V(\,B\,),
       \qquad V=(\,A\,),\quad r=1+|a|,\quad m=|b|,
\]
where $A,B$ are the words for $a,b$ and sizes count chords. The surrounding word is unchanged. Let the displayed source run from $L$ through $E$ and let $T=L+2r$ be the final closing of $V$. The undirected price is $r$ by the cyclic shift argument in the pilot.

| Source position $p$ | Forward | Reverse |
|---|---:|---:|
| Outside $V$ | $r$ | $r$ |
| A closing in $V$ | $r$ | impossible |
| An opening in $V$ | **$r+2m$** | $r$ |

The two formal sweeps in the pilot use $e_{j-1}$ respectively at openings and closings $j$ of $V$. The seam obstructs at most one. A closing at $p$ means the reverse would increase propagation. An opening there leaves it fixed.

**Lower bound for the detour.** At every gap $i=T,\ldots,E-1$ the number of bottom-to-bottom chords straddling that gap must rise by one. At fixed propagation only $e_i$ can increase it. At another gate the two active positions are on the same side of this gap. Reconnecting two internal pairs cannot increase the count. With a through strand it consumes the old internal arc and replaces it by the adjacent one. Two through strands would lower propagation. Gates on the opposite half leave the bottom unchanged at fixed propagation.

Initially there are $m$ doubled $B$ chords and one changing loop containing $T,E$. Keep a graph on the initial loops, linking the labels at every gate already used. No current loop can cross components of this history graph. A new component link therefore requires a true loop join. The forced gaps connect all $m$ doubled chords to the changing loop. This forces at least $m$ joins. Equality forbids involving any outside chord.

**A route attaining the bound.** Take the chord starting at $p$ as pivot. Sweep the two cyclic intervals strictly between its ends in cyclic order, firing $e_{j-1}$ at each first occurrence $j$ of an interior chord. Each interval is a complete matched word with the preceding pivot end as its movable attachment. The [single-interval induction](campaign54_hodge.md#A-distance-and-a-directional-obstruction) slides each one place left. There is no gate across the wrap of the local word because $L$ follows $E$, its own partner. The pivot avoids the seam. The resulting local matching is $V B()$. The reflected sweep at the closings of the original $B$ in decreasing order, using $e_{j-1}$, turns $B()$ into $(B)$. This costs $r+m+m$. Simply traversing nested closings in increasing order can fail.

In particular prepend $m+1$ peaks to `(()` followed by $B$ and a final closing. Here $p=2m+3$, $L=p-1$, $r=1$, and both propagations are one. **A unit rotation has directed price $1+2m$ even at fixed propagation one.**

## All shortest spellings

There is a stronger classification. Two words are in one class here if they differ by exchanges of consecutive gates with indices at distance at least two.

* Delete the unchanged $B$ and keep the original label names. The remaining $r+1$ chords shift cyclically one step left. For the reverse direction read the shortened target from the other end.
* Choose any one source chord as pivot. Perform the two sweeps just described, on the shortened circle. A requested adjacent gate has to exist on the original labels. Reject the missing seam, local wrap and any deleted gap. This enumerates the words at price $r$, up to exchanges.
* In the forward detour allow one exception. Replace the compressed gate between $T$ and $E$ by the following list. Use $e_{j-1}$ for openings $j$ in $B$ going right, then $e_{E-1}$, then $e_{j-1}$ for its closings going left. Keep the classes at the minimum price.
* Every selected gate occurs once. Fix only the order of consecutive **indices** as in the constructed word. Every linear extension works, and every shortest spelling occurs for exactly one pivot.

Here is a proof of completeness.

**A pure cyclic shift.** For $s$ chords shifted one position left, the initial and final matchings superpose in one loop. In $s-1$ steps all moves split loops. On the original chords, add an edge for each gate linking the chords at its positions. This graph has to connect the whole loop, so it is a tree. Orient the edge for $e_{j-1}$ toward the chord at $j$, using circular indices temporarily.

No chord $(j,k)$ receives two edges. The target pairs $j-1$ with $k-1$. Until the first proposed gate at either predecessor, $j,k$ would have to remain together with that target pair, since separated loops never rejoin. Their original chord therefore persists. The first proposed gate separates $j,k$ and keeps its chosen end with the target pair, ruling out the second. Thus the tree is directed out of a unique pivot. For any other chord the incoming edge must approach from the side containing the pivot. Removing the chord separates the two open intervals, with no adjacency between their remaining chords. Hence the selected end is exactly its first occurrence after the pivot. This determines all indices.

**Order within a pivot.** The two sweeps use disjoint intervals, each consisting of one pivot end followed by a complete word $W$. Their only connection is the original pivot. Give opposite signs to endpoints of each chord. A gate requires opposite input signs and creates a pair of opposite output signs. One may propagate signs along the diagram of stacked gates, keeping a sign along a vertical strand and reversing it at each horizontal pairing. This is also the support test on the signed monomials of $1-\tau$. Each of the two intervals has exactly one input connected to its last output, after the internal input chords are included. Give this incoming pivot end sign $-1$ for the interval being tested. Give the shifted output $W$ the opening-positive orientation. These choices are compatible because its chords are separate from that strand.

At the gap immediately before an original opening of $W$, the final prefix sum exceeds the largest initial prefix sum by two. Only its own gate can supply this change, and it occurs once. It must exchange $-,+$ into $+,-$. At two consecutive openings the left gate must precede the right one. Indeed the first of these sites of $W$ has to finish positive and has only these two incidents. These are all neighboring indices in the sweep. All other orders follow by commuting distant gates.

**The longer case.** Equality in the join bound confines the word to the displayed interval. The graph on original chords must connect all $r+m+1$ of them. The forced gates from $T$ through $E-1$ already use $2m+1$ steps and connect $m+2$ original chords. Every remaining step must contribute one further component link, proving that there are no repeated gates. Group the forced gates consecutively around $e_T$ by commuting the others past outside actions. Only $e_T$ has a possible outside neighbor, $e_{T-1}$.

Close the $B$ positions of the grouped block with $B$ on both sides. The resulting planar diagram on two ports acts by the identity or by reconnecting $T,E$, up to scalar loops. The identity would give the compressed cyclic shift in $r-1$ steps. Thus it reconnects, and compression is an all-split shortest path of length $r$. In particular the new pair $T,E$ stays fixed from then on. No later outside gate touches this block. Before the block the two input ports were attached separately to the exterior. It follows that the block itself joins the inputs and produces exactly $(B)$ at the output.

Choose signs $-,+$ on its incoming ports and orient the entire output $(B)$ opening-positive. Again the choices are on separate arcs. Every prefix inside the block now requires a rise of at least two. Every gate occurs once, so each rises by two, and the original $B$ must already be opening-positive. At a letter of $B$ the left incident gate must occur first for an opening and last for a closing. This is precisely the order in the replacement list. This finishes the proof. Moving one legal first letter of an extension to the front of another crosses only incomparable gates, so the order description and exchange description agree.

## Independent finite evidence

The [replay](../artifacts/campaign54/slides.json) compares the descending recurrence to unrestricted directed breadth-first search on **every ordered pair** through eight chords. It compares all shortest rotation counts to the numbers of linear extensions, then checks the endpoints of every constructed class through ten chords.

| Pairs | Reachable with identity | Largest finite price | Directed rotations at swap price | Detours | Impossible | Shortest rotation words |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 1,323 | 6 | 144 | 2 | 22 | 365 |
| 6 | 12,618 | 10 | 572 | 10 | 78 | 2,867 |
| 7 | 131,085 | 14 | 2,259 | 47 | 268 | 32,208 |
| 8 | 1,430,187 | 18 | 8,843 | 196 | 971 | 564,706 |
| 9 | — | — | 34,626 | 800 | 3,470 | — |
| 10 | — | — | 135,200 | 3,186 | 12,778 | — |

At seven pairs the first two-class detour, $11\to6$, has representatives $7,10,12,11$ and $9,10,12,11$. The respective classes have eight and three words. At six pairs all ten detours together have 166 shortest spellings. Of 284 undirected adjacent exchanges, 195 preserve both pairs of operand chords. **89 change the operands** while preserving the operator. Every exchange is visible to an intermediate pair read. In $12\to10$ the only words are $7,9,8$ and $9,7,8$. The first two gates reach the same state 9 through different states 13 and 11. Requiring the pair at 7 after the first gate selects just the former.

## What survives in the signed inventory

At a fixed date let $h_x$ be the indicator of a live signed term minus its unpaid multiplicity. An auxiliary move preserves $h$ at its midpoint. At a borrowed operand $h$ can only fall from one to zero. At a payment output $h$ increases by one. Thus $\min(h_x,0)$ and the values $h_x$ at required fixed inputs are nondecreasing. Between two states still missing a fixed input at the same stall an edge is reversible **exactly** when these quantities are unchanged. In the payment direction strictness means an output is indebted or protected by the outstanding instruction, forbidding the inverse opening. Otherwise debt, columns, protected operands and peak all allow reversal. The initial occupied-output obstruction has a separate rule.

[Actual replay](fiftyfour/interchange.py) on the 21 complete pair returns finds 54,181 reversible and 23 one-way steps with both ends missing an input at that date. Over all 54,372 steps, 21 are initial, 141 pay to fixed inputs only, 13 to indebted terms only and five to both. The strict profile agrees with the shorter base paths. A closed insertion at a missing-input stall cannot use a strict move.

Across consecutive payments at one date 1,026 exchanges pass, 11 enable an intervening automatic instruction, 129 hit a column and 16 lack an operand. For two successful orders the paid operands are necessarily disjoint. Both midpoints must exist initially, and any shared output would collide in the final stock. A prescribed signed term read therefore separates the orders even when operands agree. At word 504, slot 4,004, date five, returning midpoint 2868755 first exposes 772627. Returning 853561 first hides it. Both intermediate sizes are 27 and both orders give the same entire endpoint and pair ledger. This is an actual paid example of the intermediate read obstruction. The two operations need no extra storage to exchange. At slot 4,012 of the same word the reversed first payment would instead start the greedy instruction. Global claims about exchanges must test that deadline.
