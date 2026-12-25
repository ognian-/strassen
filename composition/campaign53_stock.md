# Campaign LIII · Returning the stock and returning the pairs

[LII signs and controls](campaign52_interactions.md#correcting-the-signs-in-the-stock-search) · [Stock searches](../artifacts/campaign53/stock.json) · [Path experiment](../artifacts/campaign53/stockcycles.json) · [Certificates](fiftythree/_loans.json)

## Three different restoration requests

A legal final stock, the original final stock and the original multiset of borrowed pairs give three different tests. For the strict greedy policy the first two have the following classification at **arbitrary depth**. Counts are of original words admitting some repair. The third column of results gives bounds.

| Peak live terms | Legal terminal | Original terminal | Permuted pairs |
|---:|---:|---:|---:|
| below 31 | 0 | 0 | 0 |
| 31 | 117 | 93 | 72 to 93 |
| at least 32 | 135 | 111 | 90 to 111 |

The lower bounds for the last column use one exact return at index five. In the 21 index-one words reaching their original terminal, the exhibited repairs have nonzero pair residual. Whether a different repair can make that residual vanish is a further question.

All thresholds concern the specific population of 594 normalized words. Label positions from zero. The first auxiliary join must remove an offending column, avoid the current inputs and avoid protected terms. Execute each fixed instruction as soon as possible. A later join is allowed only at a missing input. The inputs to that join must also avoid all indebted terms. At any stall one may pay a debt on a live midpoint by any permitted split of that term. Final payments are allowed. Every intermediate column is unique, including during repayment. We count a history by its auxiliary dates and moves, treating units of a debt on the same signed term as indistinguishable. A fixed operation and the same operation used as an auxiliary still occupy different roles.

The [enumerator](fiftythree/stock.py) regenerates the words from the physical search. The [signed language](fiftythree/_inventory.py) checks every join and split with the old operations. The two first factors are represented by their smaller signed representatives. The final factor carries the overall sign. A support column forgets all signs. The C++ [move implementation](fiftythree/loans.hpp) packs three of the 81 unsigned factor indices and the sign. Its 162 signed factor vectors are all supplied by the old program. For every vector the Python driver checks the actual neighbor relation against subtraction.

## First failures of pair conservation

A join takes an unordered pair to its sum. A return replaces an indebted term by another unordered pair with that sum. Define the pair residual as taken minus returned, with multiplicity. Flattening each pair to its two individual terms gives the difference between the nominal and actual terminal stocks when all debts are paid. Each loan's midpoint cancels with its payment, even when fixed instructions consumed the original instance.

The 90 words colliding at five admit one initial join each. Group them by the first missing date $j=7,\ldots,15$. Within each group the live stock, loan and remaining fixed instructions are identical. The initial portions are kept when replaying. Here is the full [strict search through four joins](fiftythree/pairs.cpp).

| Joins | Zero pair residual | Nonzero, same terminal | Nonzero, changed terminal |
|---:|---:|---:|---:|
| 1 | 90 | 0 | 0 |
| 2 | 3,788 | 0 | 0 |
| 3 | 192,164 | 0 | 0 |
| 4 | 14,698,062 | 0 | 4,224 |

These are labeled histories. LII found 192,148 distinct physical orders at three, with 16 extra labeled histories. At four all 4,224 nonzero cases are distinct physical orders. Of these 3,432 peak at 31 and 792 peak at 32. The common final change lies at first factors $(-e_2-e_5,-e_1+e_6)$ and replaces the last two coordinates in this list of two terms
\[
  \{e_7-e_1,e_4-e_6\}\ \longrightarrow\ \{e_4-e_1,e_7-e_6\}.
\]
It preserves their sum. The orders divide by first missing date into 2,112, 616, 704 and 792 at dates 12 through 15. The verifier replays live terms and columns for every nonzero order, checks 175 local records and 33 different operation multisets, and rehydrates representatives in the original Plan 29 selector. The zero-residual column counts legal strict moves before the final plan-specific checks. That relaxation is safe in excluding shorter examples.

**Pruning certificate.** At a stalled state let $D(t)$ count the outstanding fixed inputs minus outputs, $M(t)$ the debts and $H(t)$ the live indicator. For each label with $D(t)>0$, at least
\[
                 \max(0,D(t)+M(t)-H(t))
\]
copies must come from splits. Future loans incur as much debt on their midpoint as they produce. Their two operands can only increase demand. The test allows each pending debt to pay one term $x$ when its complementary term is legal and also the complementary term when requested. Taking both helps since an unused excess can always be ignored. Each future loan may pay any singleton or two terms admitting a join. Recursing on one still requested copy tests this relaxation. The empty test passes and no rejected node can complete. The unfiltered run over all nine suffixes reproduced the four columns of totals. The driver accepts `STOCK_UNFILTERED=1` to bypass this filter. The internal visit counts change.

At five joins there is a nonzero pair residual with the exact original terminal. The [explicit example](fiftythree/stock.py) uses the first join in word 48, four more joins with their immediate payments inside the stall at eight and the original payment. This proves sharpness once the earlier stalls have been excluded through four. A general description follows.

## A circulation lattice inside a real stall

Fix that same word 48. Hold the original loan open. Freeze the first two factors above and write the remaining three movable terms just by their third factors. They start at
\[
              e_4-e_3,\quad e_3+e_1,\quad e_7-e_1.
\]
The fourth term with these first two factors is the indebted $-e_4-e_7$, which stays in place. The missing fixed input is outside this plane. Inside it, allow a join of two movable terms and an immediate payment by two terms with the same first two factors. The sums stay equal to $e_4+e_7$.

**Path coordinates.** Draw $e_i$ or $-e_i$ as the edge $0i$, and a vector supported on $i,j$ as the edge $ij$. All columns are distinct. The graph of the three terms has odd vertices exactly 4 and 7. A disconnected even component would need at least three edges by itself. A triangle has all degrees even, and a three-edge star has four odd vertices. Thus we get a simple path from 4 to 7, with distinct interior vertices outside $\{4,7\}$. The two incident signs cancel at every nonzero interior vertex. Put $e_{-i}=-e_i$ and $e_0=0$. The triple is uniquely
\[
           (e_4-e_x,\ e_x-e_y,\ e_y+e_7),
\qquad |x|,|y|\ne4,7,\quad |x|\ne |y|.
\]
Nonadjacent terms cannot be joined, since they have disjoint support and at least three nonzero coordinates between them. The adjacent join deletes one interior vertex. Repaying the sum inserts any admissible replacement there. Its intermediate edge cannot collide with $47$ or the remaining edge.

Equivalently form the bipartite graph $B$ of two copies of the 15 interior labels, with $xy$ present exactly when $|x|\ne|y|$. The physical graph, apart from payments returning the very same pair, is its line graph. An independent [exhaustion](fiftythree/stockcycles.py) first solves the signed three-term sum over the actual 162 vectors and compares the sets. It then generates every permitted join and immediate in-plane return. There are 196 states, 392 unchanged moves and 4,732 directed changes. The nonconstant degrees are 24 for 168 states and 25 for 28. No other physical column with the same first two supports interferes.

**Which quantities are lost?** At a state $u=(x,y)$ let $P_0(u)$ be the two terms consumed to change $x$ and $P_1(u)$ those consumed to change $y$. The 392 pairs are distinct. Their sum recovers the omitted term from the fixed total, hence the whole triple, and the omitted term determines the changing side. In any closed walk define $z_u$ as the excess of departures over arrivals through $P_0(u)$. The excess through $P_1(u)$ is $-z_u$. A move of the first kind transports one unit between two entries of a common column. A move of the second kind does so in a common row. It follows that
\[
             \sum_x z_{xy}=0,\qquad \sum_y z_{xy}=0 .
\]
This is the integral circulation lattice of $B$ with signs chosen from left to right. The full pair residual is its injection $z\mapsto(z,-z)$ on the two sets of pairs. In particular the terminal comparison annihilates this entire lattice.

### Sharp growth by number of internal joins

Root all walks at $(a,b)=(3,-1)$. Write $X=N(b)$ for the possible first labels at $b$ and $Y=N(a)$ for the possible second labels at $a$. The *span* below is the additive group generated by closed walks of length at most the stated bound. An arbitrary multiple can need a longer walk.

| Internal joins | Rank | New unit pivots | Description |
|---:|---:|---:|---|
| 0 through 3 | 0 | 0 | One type of change telescopes |
| 4 | 123 | 123 | Rectangles through the root |
| 5 | 163 | 40 | A row or column outside the first rectangle family |
| 6 and above | 167 | 4 | Four edges at distance three |

Three or fewer moves either change a coordinate only once, which cannot close, or telescope in one coordinate. With four changes a nonzero walk alternates sides and gives a rectangle through the root. Take all opposite cells $(x,y)$ with $x\in X-\{a\}$, $y\in Y-\{b\}$, $|x|\ne|y|$. There are $12^2-21=123$. Each has its own unit coordinate. With five changes no walk can visit any of the four cells $|x|=|b|,|y|=|a|$ at distance three. The following walks, listing the root at both ends, attain the remaining possible new coordinates up through five.

* For each $|x|=|b|$ and nonzero $y\in Y$ avoiding $|b|$, take $(a,b),(a,0),(x,0),(x,y),(a,y),(a,b)$. This gives 20 pivots. Transpose the construction for another 20.
* For each of the four far cells take $(a,b),(a,0),(x,0),(x,y),(0,y),(0,b),(a,b)$. The two occurrences of 0 are on opposite sides, at different times.

The chosen pivot in every walk is a unit unseen in the earlier walks. The complementary 29 cells are a spanning tree, verified by removing one leaf at a time. A circulation on a tree vanishes integrally. Eliminate the pivots in reverse order to obtain a $\mathbb Z$-basis. The same argument truncated at five applies to the graph missing the four far cells. No divisibility is lost at any prime, even though taking the terminal stock alone loses all 167 directions. The proof and [archive](../artifacts/campaign53/stockcycles.json) include both orientations and the concatenation of the basis. Every internal move preserves the stall, the selectors and the live bound. It uses zero-relation nodes without extra resource identifiers. A closed insertion has no net demand, so these checks persist under repetition.

Consequently any integral circulation is realizable by a single closed insertion if arbitrary length is allowed. At exactly $1+4q$ auxiliary joins, choose $q$ of the 123 rectangles in sequence, always changing the first coordinate first. This gives at least $123^q$ different histories with the original terminal and at least $\binom{q+122}{122}$ distinct residuals, by their independent pivot counts. For $q>0$ none returns a permutation. There is no immediate undo at the junctions. This is a fixed-plane lower bound on the full search, with a matching classification inside the plane.

The counting proof extends to two distinct nonzero internal coordinates in a signed path with $K\ge2$ ordinary interior coordinate names and the additional 0. With no other occupied columns except the fixed endpoint edge, there are $4K^2$ states, $4K^2-4K-1$ independent directions, $4K^2-12K+11$ through four and four fewer than the full rank through five. The proof uses the same root rectangles, $4(2K-4)$ side pivots and four distance-three cells. Only $K=7$ is asserted here for the original program.


## Resolving every first collision

Among the 324, 90, 90 and 90 words colliding at positions 0,1,2,5, only 0,45,0 and 90 respectively admit a first auxiliary join. The last 90 work with one exact reversal, so the remaining work is the 45 at position one. The [witness reader](fiftythree/_blocked.py) checks their entire prefixes, outcomes and peaks. Each expanded word goes through the original supply, selector and guard machinery.

The 45 words share the opening and the first six fixed calls. Two sign-sensitive reads are interleaved, in their own order, with a chain of eight other calls. Write $a<b$ for their positions in $6,\ldots,15$. Every choice occurs once. Their terminal multiset calculated formally from the 16 calls is the same. The [witness file](fiftythree/_loans.json) stores signed vectors and auxiliary instructions in the order (date, arity, three term indices). The first 21 auxiliary operations coincide in all 45 witnesses.

**Positive answers.** All 45 run at peak 31, the terminal size. The witnesses with $b\le12$ reach the nominal endpoint. For $b\ge13$ the evidence gives valid alternate stocks. Eight terminal stocks occur among the exhibited repairs. This is a count of the exhibited possibilities. The synthesis used restricted vocabularies, frontiers from both ends, and then additional terms and pending loans for the difficult suffixes. Those choices can affect solution length. They play no role in the final replay or the unrestricted obstructions.

**Why 24 of the 45 words cannot finish at the nominal endpoint.** Start at that endpoint with no debt. The [reverse closure](fiftythree/checkpoints.cpp) undoes a fixed instruction whenever the reverse move gives a valid physical predecessor. It undoes an auxiliary payment by joining its outputs, reinstating a debt and checking that the predecessor was stalled. It undoes a later auxiliary opening by splitting a live indebted midpoint, removing one debt, checking the restrictions on both original operands and checking that an input was missing. An initial opening at position one cannot occur in the suffix being searched. Reversal uses the same legal signed vocabulary. The search permits all debts, including repeats, and has no depth cutoff. At every fixed position, live count plus debt count is predetermined by the initial stock and the net arities of the fixed instructions, so these closures are finite.

At second sign positions 13,14,15 the complete backward sets have 132,131,1 states and 259,258,0 incoming arcs respectively. Their earliest reached positions are 14,15,16. None crosses the second sign read. The reverse search uses only the suffix, so this rules out $7+8+9=24$ words at any peak, even ignoring additional selector tests. For positions 7 through 12 the search stops as soon as it crosses the read. The corresponding 21 direct witnesses prove sufficiency. At positions zero and two no first move exists. At five the 18 words with first missing date 15 have 31 live terms at the stall and no possible second join. The only possible operation pays the one pending loan, increasing storage to 32. The 72 other repairs stay at 31. These give the first two columns of the classification.

### The shortest repair needs 24 auxiliary joins

[Frontier data](../artifacts/campaign53/stockdepth.json) · [Search](fiftythree/stockdepth.py) · [State transitions](fiftythree/depth.cpp)

The [forward closure](fiftythree/checkpoints.cpp) starts after the obligatory first join and advances through all greedy stalls before position five. There are exactly 18,597 states at position two, 119,492 at three and 103 stopped at five, with 427,347 transitions in the search starting just after that first join. The shortest distances to these 103 states are between 21 and 35 auxiliary instructions, charging each join or payment one. A word with four auxiliary joins could spend only eight. This proves the index-one lower bound used in the sharp four- and five-join statements.

Continue with all 103 roots at their minimum distances. After position five, store the numbers completed of each chain and the choice of which fixed instruction is next. Once made, this choice survives a stall. Choose again only after actually executing the instruction. Positive suffix demands depend only on the remaining counts. Search breadth first by auxiliary distance, skipping no-cost fixed advances. The live set, multiset of debt, progress and current choice determine all future moves. A shorter prefix to these data dominates any longer one, since this lower-bound search ignores peak and additional plan guards. The search accepts any final inventory with all debts paid.

The compressed key stores 32 specified signed values as an exact membership mask. It also stores every other live value and the whole sorted debt list. Hash buckets always compare the full variable-length key. At a fixed depth all reachable debt counts have the same parity as the depth. The code immediately processes intermediate zero-debt stalls, which can run one step ahead. A repeated key at another distance must differ by at least two. The shorter occurrence is already enqueued, including the roots of the current level before expansion of that level. This justifies retaining the first distance for each stored key.

Two other accelerations have elementary checks. First, the program verifies that no two selected original single-coordinate triples can join. A partner to any such triple must agree in two factors and have support size at most two in the third, verified across the dictionary. Second, every positive suffix demand here is one. When no debt remains, the split relaxation is exactly matching on the missing labels plus one singleton for each unmatched label. A new opening cancels its own midpoint in that test. If the matching minimum equals the whole remaining allowance for openings, the new midpoint must cover at least one demanded label. Overlapping debts fall back to the full recursive test.

For control the minimum-distance frontier agreed with a separate full-list implementation at every depth for limits 40,42,44. At 42 and 44 the compact search retained respectively 585,437 and 8,063,350 positive-debt states. With limit 46, it retains 102,363,195, including 84,231,938 at distance 39. There are 15,405,973,389 candidate opening visits and 4,486,358,241 repayment visits. The final nonempty stored layer has 42,308 states at distance 43. No completed branch exists through 46, including intermediate states with zero debt.

Every successful repair makes as many payments as openings. This rules out 23 or fewer joins for all 45 words even with final stock and peak relaxed. Word 538 has $a=8,b=9$, reaches the original endpoint and uses 24 auxiliary joins. Its peak is 31. Thus **24 is the exact minimum over the 45**, also when the nominal terminal and peak 31 are required. This does not assign individual minimum lengths to the other words.

## The price of additional return dates

Return now to the 90 index-five words. In this experiment a single inverse may also be scheduled before the first stall, as in XLV. Here $[a,b]$ is the admissible interval of dates and $b$ the first stall, unrelated to the two sign positions above. [All original inventories](fiftythree/stock.py) give every nonempty interval in $7,\ldots,15$ twice. Thus the number of schedules including the date choice is $2\binom{11}3=330$. This corrects the former square-sum expression in LII and agrees with its archived counts. For each such choice there are also 41 ways to replace the loan by an initial split and a final join. All 41 have the same peak at a given interval and date.

Writing $[P]$ for an indicator and $d$ for the return date, these exact formulas are verified against every legal history.
\[
 \begin{aligned}
 J&=31+[b=15],\\
 S&=31+\max\{[b=15],[a\ge9],[d\ge14],2[a\ge14\text{ or }d=15],3[a=15]\}.
 \end{aligned}
\]
The join peaks count 240 and 90 at 31 and 32. The split peaks count 5,084, 7,544, 820 and 82 at 31 through 34. With the forced date $b$ already free, another date is worthless for the join policy. For splits it saves four more original words at cap 31 with any date from 8 through 13. At cap 32 it saves 14 with 13 or 14. These are break-even prices in units of one served word. Multiply by 41 if valuing each interchangeable split separately.

For a public menu bought from scratch, count a word only once if any bought date serves it. The [date search](fiftythree/_dates.py) exhausts all 512 subsets. Each qualifying interval remains an interval after the capacity test. The incremental value of a date is twice the number of such intervals containing it wholly between its two nearest previously purchased neighbors, taking 6 and 16 for absent boundaries. This proves diminishing returns. For joins let $n=8,9$ at cap 31,32 and $k$ be the number of used dates, at most $n$. Deleting the purchased dates leaves $k+1$ gaps of lengths $g_i$ with sum $n-k$. Lost service is $\sum_i g_i(g_i+1)$, minimized by balanced gaps by exchanging one unit between any two differing by more than one. This proves every entry of the first two rows.

| Policy and cap | 0 dates | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Join 31 |0|40|54|60|64|66|68|70|72|72|
| Join 32 |0|50|66|74|80|82|84|86|88|90|
| Split 31 |0|28|30|30|30|30|30|30|30|30|
| Split 32 |0|50|66|74|78|80|82|84|84|84|
| Split 33 |0|50|66|74|80|82|84|86|88|88|
| Split 34 |0|50|66|74|80|82|84|86|88|90|

### Transfer back to the matrix vertices

At a single vertex of the [two-copy product study](campaign53_proofs.md), reserve two slots after the first incident mixed call and release them at the third. Solve the local support scheduling problem again with those slots charged at every affected cut. The [test](fiftythree/_dates.py) covers all six orders on each side under each of three policies. An order is optimized by the set of outputs opened and number of mixed calls done, draining all other local calls on the opened outputs. Every winning order then replays as a physical list of supports.

In policy zero, orders $(0,1,2)$ and $(0,2,1)$ induce the same paid interval and the same mixed-only cut profile $(0,3)$. Without rent the optimized peaks tie at five on the left and six on the right. With rent they become six and seven on the left, six and eight on the right. Even the separate local minima at the two interior progress cuts, $(2,4)$ versus $(2,3)$, would suggest the reverse comparison. The common path through the local calls matters. Payment timing gives exact value for the stock menus. The matrix case supplies the obstruction to using that compression whenever there is also a choice of internal execution order.
