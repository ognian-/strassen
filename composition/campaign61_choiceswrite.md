# Sending the actual writes at a known price

[Forecast](sixtyone/choices.md#the-whole-six-write-answer) · [Local prices and complete responses](sixtyone/choiceswrite.py) · [Evidence](../artifacts/campaign61/choiceswrite.json) · [Previous two constructions](campaign60_choicescomparisons.md#a-larger-bill-for-actual-write-dates)

Keep the two long fourfold names at public positions, the eligibility flags, each triple's marked first and the bit saying whether its middle immediately follows. As in LX an ordinary slot is an eligible short date other than a mark. Write $z$ for their number and $m$ for the number of triples. The hidden assignment matches $m$ distinct ordinary slots to the marks. All remaining ordinary slots open pairs. The receiver already knows the **whole optimized price table** on eligible neighbors. Send one message allowing it to name a doubling order and the three extra single dates attaining each quoted price. The price list can have many attaining tables. We minimize the number of messages.

## Maximum over all layouts when there are at least as many pairs as triples

For $z\ge2m$ the sharp worst case is
\[
  \boxed{\max\left\{2^m m!,\quad
     \prod_{i=1}^{m}\big(z-m+\lfloor i/2\rfloor\big)\right\}.}
\]
At $z=12,m=6$ this means **169,344** instructions. LX gave 46,656 on an alternating layout and 46,080 in separated contests. A single block of twelve ordinary slots with all premiums gives only 5,040.

### Which adjacencies can ask for a hidden address?

Use the [same physical prices](../artifacts/campaign56/firstfour.json) including the [1,389 long triple](../artifacts/campaign59/ballotfive.json). For an eligible adjacent pair, the following suffice.

* A touched long name admits a response with all three supplements on the long names, using the public date types. The same holds for a mark with its own middle and for two ordinary pair openings.
* For a mark and an ordinary slot of another name, the **only** winner doubles the mark and supplements its middle and both long firsts. It pays $804+190+432+2\cdot614=2654$. With two marks the winner can double either and must name the chosen middle, for 2,866.
* Two ordinary slots at premium price 2,399 require doubling one of their middles and naming its corresponding mark along with the long firsts. At 2,200 both are pair openings.

These statements include **all** winners when an address is required. The marginal 432 for a doubled mark or 601 for a doubled middle strictly exceeds 402. No other single can replace it. The [local check](sixtyone/choiceswrite.py) exhausts compulsory types and supplements up to size three. Five triples and two pairs suffice in this check. Beyond the touched names at most three untouched short names receive singles. An untouched pair can be replaced by an untouched triple middle at the same marginal 190, so three spare triples cover all possibilities. Every listed winning construction uses just the touched names and the two long names and remains available without those spares. The classifications depend only on whether a middle is paired to the neighboring mark, a public bit.

### Lower bound by placing each ordinary slot between two marks

Denote a mark by $M$ and an ordinary slot by $O$. Place consecutive groups $MOM$, with a final $MO$ if $m$ is odd. Avoid all own adjacencies. For mark $i$ (numbering from one) choose its middle in any ordinary slot of ordinal **strictly greater** than $\lceil i/2\rceil$. Assigning in reverse leaves $z-m+\lfloor i/2\rfloor$ choices. To isolate each remaining ordinary slot, first close the earliest ordinary name still open, then append the new slot. Finish all closes and then the two long names. These are actual calendars, including when a closed name is a triple. There is no ordinary-ordinary edge. All public information and prices agree. Each mark has a neighbor forcing its own address into the message. Distinct assignments therefore cannot share a response.

The separated contests supply $2^m m!$ by [LX](campaign60_choicescomparisons.md#a-larger-bill-for-actual-write-dates), appending any excess pairs separately. As a control put all marks first, then a long opening, then a single block of $2m$ ordinary slots, then the closes and remaining long positions. With all premiums the zeros among ordinary slots form an independent set of size $m$ on the path. There are $m+1$ choices by inserting one extra gap among the minimally separated zeros. The $m$ disjoint edges $(1,2),(3,4),\ldots$ force every middle and its label. Thus exactly $(m+1)m!$ responses suffice on this last cell.

### Upper bound by sending only a partial matching

Let $r$ marks have an ordinary neighbor and let $u=m-r$. Write
\[
 P(r)=\prod_{i=1}^r(z-r+\lfloor i/2\rfloor).
\]
There are at most $P(r)$ ways to send the $r$ middle addresses. Indeed by the $i$th such mark at least $\lceil i/2\rceil$ ordinary slots have appeared or are immediately next, since each slot touches at most two marks. If the mark does not have its own middle immediately next, all those slots are forbidden. All later such marks take later slots. Process the $r$ in reverse to get the bound. An own immediate address is fixed, costing one possibility.

Among the $u$ others leave an independent set of $h=\lceil u/2\rceil$ unsent on the path of dates. Explicitly send the other $u-h$ addresses. Each two-mark edge now has a named endpoint. Every remaining requirement is a premium ordinary edge without an already named middle. Take the earliest such edge. Send one of its two positions and the corresponding unassigned mark. Delete all now covered edges and repeat. There are at most $2h$ choices at the first new step and $2(h-1)$ at the second, and similarly thereafter. Early termination is known from the receiver's current coverage. This gives
\[
 F(u)=P(r)\,(z-r)_{\underline{u-h}}\,2^h h!
\]
messages at most, with the falling factorial. Every message yields a complete response by the local rules. In particular this counts a cover by partial matchings rather than all full assignments compatible with the observed prices.

For clarity, set $a=z-m\ge m$. For even $u=2j$ put $b=a+2j$, $r=m-2j$. Cancelling the factors gives, when the indicated indices exist,
\[
 \frac{F(2j+1)}{F(2j)}
 =\frac{2(j+1)(b+\lceil r/2\rceil)}{b(a+j+1)},
\qquad
 \frac{F(2j+2)}{F(2j)}
 =\frac{2(j+1)(b+1+\lfloor r/2\rfloor)(b+\lceil r/2\rceil)}
 {b(b+1)(a+j+1)}.
\]
Both are at most one for $a\ge4$. For the first bound substitute $r\le a-2j$, leaving a difference at least $a^2-2a-j-1$. In the second the product of the two consecutive or equal factors is at most $(3a/2+j+1/2)^2$. Subtracting the resulting numerator from the denominator leaves
\[
 a^3-\tfrac52 a^2-2a-\tfrac12
 +(\tfrac12 a^2-2a)j+2aj^2+2j^3+2j^2-\tfrac12 j>0.
\]
Thus $P(m)$ dominates. For $1\le m\le a\le3$ direct substitution suffices except $m=a=3,u=2$. There the one pinned mark costs at most five choices. If a premium edge remains, send a position and one of the two unpinned labels there, then at most two choices on any uncovered premium edge. This already resolves the possible two-mark tie between the unpinned labels. If no such premium remains, send just one unpinned address if needed, at most five choices. Hence at most $5\cdot8=40<48$. The case $m=0$ is immediate.

## Limits and a return test

The [checks](../artifacts/campaign61/choiceswrite.json) include every legal query on every new attaining layout through four triples with $z=2m$, and bound comparisons through fifty triples. With more triples than pairs the same $P(m)$ construction and $F(u)$ upper envelopes still work for $z>m$, and can agree (for instance at $m=6,z=11$). At $m=4,z=6$ the bounds are 72 to 240. The exact general maximum in that regime remains open.

The price table discloses where an instruction may be required. The unused labels form an independent set only on **one** path, so the second path still needs its own search. This suggests returning the cover construction to [successive board openings](campaign61_choicesquotes.md), asking for the earliest completion witness only on quotes not covered by the common batch. In reverse, require the middle **before** the pertinent ordinary edge is disclosed. The partial matching algorithm then loses its late choice. The separated contests, where each choice is compulsory anyway, give a control.
