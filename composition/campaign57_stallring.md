# Paying for a turn cycle with the same signed sum

[First prediction](fiftyseven/stallring.md) · [Payment experiment](fiftyseven/stallring.py) · [All twenty entrances](../artifacts/campaign57/stallring.json) · [Clock prediction](fiftyseven/stalldates.md) · [Search](fiftyseven/stalldates.py) · [Inspection prices](../artifacts/campaign57/stalldates.json) · [Tests](../test_composition57_stallring.py)

The [turn calculation](campaign57_turngirth.md) survives the actual ready-read guard, outstanding obligations and signed operand ledger. **A single stalled date can carry an interaction of order 44.** At every odd instruction even the full intermediate state is the same. The repayment restores the old debt at every even instruction. Only the live operands distinguish those states.

## Two simultaneous loans give a misleading answer

Take the ten competitions of [LVI](campaign56_twinloans.md) on 508, 509, 539 and 565. First try two visits to `ABab`, opening A and B before closing them with their own exact inverses. The signed pair ledger sums to zero. At **all ten** windows the automatic read advances after opening B. The proposed second repayment cannot run at the stipulated date.

At the [paid staging price on 539](campaign56_thirdloan.md), date eight, the added term 770323 permits `DCABabABabcd` with peak 31, six joins and a closed ledger. Fix the two occurrences $B_j,a_j$ into paths from A-only to B-only. At rest and the two singly occupied states designate the two matchings by equal or exchanged subscripts. Exactly the four odd-parity triples form single tours. Requiring $A_i$ to be paid by $a_i$ and $B_i$ by $b_i$ forces the two intermediate bits to zero. **Only one** of those tours is admissible under that requirement. Anonymous matchings would overcount by four.

## One obligation on different live pairs

Choose either join of the old competition separately, write its sum as $u$, its operands as $P_0$ and keep the remaining live stock fixed. At each of the 20 entrances we tried all 45 splits of $u$. Discard any touching protected inputs, failing an actual instruction, moving the clock, changing the restored debt or failing the reverse join. Thirteen entrances admit 43 pairs including $P_0$, seven admit all 45.

For example, at offset 2608 of the chosen word on 508 the clock is at 11 and $u=775993$ in packed notation. The first pairs are

| Name | Left | Right |
|---|---:|---:|
| 0 | 775955 | 2873115 |
| 1 | 775939 | 2873099 |
| 2 | 775941 | 2873101 |
| 3 | 775957 | 2873117 |

Join $P_i$ to $u$ then pay this **same occurrence** by splitting to $P_j$. The intermediate state is independent of $i,j$. The signed pair entry is the difference of the two operand labels. Hence all entries telescope on any closed path, including every extra visit. A payment must settle the particular open sum. Equality of split and joined operands is a separate, stronger constraint and would forbid this experiment. Each local transition was checked in both directions. The original boundary, clock, guard and stock return exactly. The full words with a largest alternating circuit have peak 31 and maximum debt 3 or 4. All four three-centre choices at every entrance also pass full word replay in the tests.

Use $r$ centres and reserve $P_r=M$ for one detour marker. For each centre $i$ there is a direct path to $i+1$ and a path via $M$, with indices around the rim taken modulo $r$. Fix which exit follows each arrival at $M$. Use every path once. Each circuit costs $3r$ joins and $3r$ repayments. Start at 0 and take the direct path first. A first lap chooses bits $b_0=0,b_1,\ldots,b_{r-1}$, with 1 meaning detour. The other lap is complementary. The exchange indicators are
\[
  1\oplus b_{r-1},\quad b_0\oplus b_1,\quad \ldots,\quad b_{r-2}\oplus b_{r-1}.
\]
Thus $2^{r-1}$ different physical histories realize the odd-parity class once each. Every proper marginal is uniform under uniform sampling. Arity 42 or 44 is achievable in the respective records, with no assertion of a maximum over other ledgers. At $r=3$ the first disagreement of two live states is at instruction 4, 6 or 8. The sum being repaid, all debt observations and all odd-date states agree throughout. Reading the actual operation or its operands at an odd step would give a different instrument.

## Release the detour pairing

The distinction between recording the entry to the detour and letting its exit be matched afresh has a closed form. Fix the rim exchanges and leave the bijection at $M$ free. Zero exchanges leave an isolated direct lap. Any nonzero vector breaks it and gives $r$ paths from $M$ back to $M$, using all arrows. Exactly $(r-1)!$ bijections join them into one circuit. Hence the number of normalized tours is
\[
 (2^r-1)(r-1)!.
\]
Under uniform tours the exchange vector is uniform away from zero. Each coordinate has mean $2^{r-1}/(2^r-1)$ and distinct pairs have covariance $-2^{r-2}/(2^r-1)^2$. A missing bit is determined only when all other bits vanish. The parity recovery guarantee has disappeared.

Freeing the transitions at the common sum as well leaves just the multiset of pairs. Each rim letter occurs twice and $M$ occurs $r$ times on the cycle. Fix the first two letters $0,1$. There are $(3r-2)!/(2^{r-2} r!)$ words. Different occurrences of the same symbol are no longer marked in this count. At three centres the three populations have sizes **4, 14 and 420**. The tests replay all 420 locally and recover the intermediate 14 by keeping the specified transition counts.

## Buying readings on the physical clock

Count a live inspection after instruction $2t$ as one read of slot $t$. Slots $0,1,3r$ are public. The full observation at any other slot identifies its pair. The failure of a purchased reading is reported immediately and still costs one. With $r$ known, the fixed inspection prices for all $r\ge3$ are

| Contract | Minimum |
|---|---:|
| All readings arrive | $r-1$ |
| One unavailable slot disclosed before buying | $r-1$ |
| Any one inspection can fail | $\lfloor(3r-2)/2\rfloor$ except $4$ at $r=4$ |

In an alternative contract one may buy named turn bits. Their prices are $r-1,r-1,r$ respectively, by the parity law. Live observations have a larger alphabet. With chronological adaptation they too cost **at most** $r-1,r-1,r$. The exact decision search through $r=9$ and fixed inspection certificates are archived.

For the adaptive protocol, from a known position at $i$ read the next slot. A failure is resolved by reading the following one. It equals $i+1$ precisely when the missing reading was $M$. Use the following reading again if it was the first observation of the next step. For a known unavailable slot skip it and use the same rule with the second observation. The disjoint fixed schedules below also prove this upper bound. An adversary can suppress the first attempted reading, which adds at least one to the optimal lossless adaptive price.

For the fixed upper bounds, consider the first differing bit $i$. The first mismatch is at $a=i+1+\sum_{j<i} b_j$, with $2\le a\le2i$. Both $a,a+1$ differ since one path visits the marker and the other moves on. Working backwards from the last differing bit $j$ gives two disagreements ending at $r+1+2j+\sum_{k>j}b_k$. They are disjoint from the first two. Thus either parity of slots in $[2,2r-1]$ suffices for lossless recovery. If a slot is known unavailable, buy the other parity. Buying all odd slots in $[2,3r-1]$ survives one failure. At $r=4$ the four slots $2,4,8,10$ suffice.

### Why fewer cannot work

Swap adjacent unequal bits $i,i+1$, $1\le i\le r-2$. The full disagreement is exactly
\[
 \{a,a+1,c,c+1\},\qquad i+1\le a\le 2i,\quad
 r+2i+2\le c\le2r+i .
\]
The two ranges vary independently by the weights of the common prefix and suffix. Equivalently, for $2\le a<c\le3r-2$ such a pair is possible when $r+2+(a\bmod2)\le c-a\le2r-1$. Indeed the allowed interval for $i$ has lower endpoint $\max(\lceil a/2\rceil,c-2r)$ and upper endpoint $\min(a-1,\lfloor(c-r-2)/2\rfloor)$. Flipping just bit $i$ after an all-one free prefix and before all zeros forces the single interval $[2i,r+2i+1]$.

With one loss put $h=\lfloor(3r-2)/2\rfloor$. Use the $h$ even starts $2,4,\ldots,2h$. Pair each cyclically with the one $\lfloor h/2\rfloor$ steps away. At $r\ge8$ the two possible absolute differences $2\lfloor h/2\rfloor,2\lceil h/2\rceil$ both lie in $[r+2,2r-1]$. Each pair needs at least two purchases. Each slot appears twice, so at least $h$ are necessary.

Without a loss suppose only $r-2$ slots were bought. Let $U$ be the starts $2\le a\le3r-2$ with both $a,a+1$ unread. There are at least $r+1$ of them. Write $x=\min U,z=\max U,D=z-x$. For $r\ge8$ we rule out all possibilities.

* If $D\ge2r$, every point is in the left interval $[x,z-2r]$, the right one $[x+2r,z]$, or within $r+2$ of both extremes. The left and right intervals are separated by at least $4r-D\ge r+4$, so any cross difference must be at least $2r$. Together the two sides have at most $D-2r+2$ points. The middle adds at most $\max(0,2r+5-D)$. This gives at most $\max(7,r-2)$.
* Otherwise $D\le r+1$ for even $x$, at most $r+2$ for odd $x$. An internal hole in $U$ requires at least two consecutive absent starts, caused by a purchase inside the span. For even $x$ there can be no hole. The forced interval starting at $x$ is unread. For odd $x$ without a hole the same argument applies starting at $x+1$ unless $D=r$. The remaining possibilities, $D=r$ without a hole or $D=r+2$ with two absent starts, have exactly $r+1$ unread starts. Every purchase must then remove two distinct, previously uncovered starts. This cannot tile the odd length segment $[2,x-1]$ by pairs.

The remaining sizes $3$ through $7$ are resolved by the exact search. For every inclusion-minimal disagreement set require one or two hits. Branch on every way to pay one unsatisfied set and remove implied requirements. For the adaptive price memoize the remaining histories, earliest available date and failure budget. At a chosen slot branch on all observed letters, plus the failed-reading branch with unchanged histories and one fewer loss. Each continuation advances the date strictly. Replay the resulting decision tree along every permitted outcome.

At four centres one additional minimal disagreement, $\{2,3,5,6,7,8,10,11\}$, escaped the first proposed list of swaps and intervals. The search uses **all** minimal disagreements. The general lower bounds need only the two proved families.
