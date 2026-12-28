# The immediate line game has period 26

Keep the [byte grammar](campaign54_lagproof.md#contract), line predictor and single-byte widths. A deterministic encoder knows the source length $n$, sees the current byte and commits a record. Its excess in body bits is relative to an optimal offline parse on that same source.

**The least possible worst excess at every length is**
\[
            R(n)=\left\lfloor\frac{49n}{26}\right\rfloor
                     -[n=1]+[n=9].
\]
In particular the rate is $49/26$, strictly between the [LV bounds](campaign55_motiondelay.md#line-control) of $15/8$ and 2. The [prediction](fiftysix/return_predictions.md) of improving the lower bound succeeds. The gain is only $1/104$ bit per byte. The square's exact limiting rate remains 2. Rounding the body at the end changes the excess by less than eight bits. Treat the two charts as separately prescribed.

## A finite recurrence with no rival disclosure

For each online state $a$ retain the following antichain $B_n(a)$. Each fixed strategy defines a vector indexed by every possible rival state $b$. Component $b$ is its largest excess over any word of length $n$ and any rival parse starting at $b$. Discard a vector if another is at most it in every coordinate. Equivalently keep the lower corners of the upward closed set of achievable allowances. A strategy may remember the entire history. It cannot look up $b$.

Start with $\{0\}$ at every $a$. Write $c(a,x,j)$ for the price of label $j$ on byte $x$, and $N(a,j)$ for the next state. For a fixed $x$, consider all $j$ and all $z\in B_n(N(a,j))$. Each pair provides the corner
\[
             y_b=c(a,x,j)+\max_k\{z_{N(b,k)}-c(b,x,k)\}.
\]
Take their upward union. Then **intersect** the results for all $x$. Intersection of two upward orthants takes the coordinatewise maximum of their corners. Delete dominated rows after any of these operations.

For necessity, condition the strategy on observing $x$. Its first action and successor strategy are common to all rivals. For a given rival start, maximizing over the opponent's first move and the remaining source gives the formula. Each $x$ has to be covered. Conversely a point in the intersection lets the encoder select one action and a realizable successor vector for the observed $x$, with no further information. This proves equality by induction. With both initial states zero the scalar result is the minimum zeroth coordinate in bank zero. A strategy can be recovered by finding the covering pair at each step. This single computation supplies both sides of the bound.

### Why there must be a period

For either chart, replaying any sequence of labels from another state changes the price by at most six. Only the first nonliteral and the next distinct label can differ, by at most three each. This applies to strategies as well, by carrying the virtual state. Each vector therefore has spread at most six over rival states.

More generally suppose such same-action replay costs at most $D$, the alphabets and state sets are finite, all actions are legal from all states, and prices are integers. Subtract the global minimum coordinate $m$ across all banks. Copying a strategy realizing $m$ into an arbitrary online state gives a vector bounded by $m+2D$ **everywhere**. A minimal vector must therefore have some coordinate at most $m+2D$, and all its coordinates are bounded by $m+3D$. The normalized banks lie in a fixed finite set. The update commutes with uniform addition. Once the whole normalized collection repeats, the scalar growth repeats up to the same shift.

This also gives existence of a period for each fixed lookahead $d$ in the single-byte game. For remaining lengths at least $d$ index the bank additionally by the known prefix of $d$ upcoming bytes. Extend by one revealed byte before making a decision, then shift the prefix. At length $d$ all remaining bytes are public. To compare two different prescribed prefixes, use the same strategy with a simulated prefix. Label transitions are independent of byte values. Replacing the first $d$ bytes therefore changes either bill by at most $d$ times the largest price range. Add twice that bound to the uniform spread argument across prefix banks. The resulting finite bound is for fixed $d$ and need not be small. Variable-width commitments change the state and legality question.

## A checked repeat

The [integer solver](fiftysix/_linegame.cpp) caps individual record prices at 15. A label costing more can be replaced by a nine-bit literal and the same subsequent actions from a different state. The possible six extra bits cover the entire difference. Even in the capped game, a capped choice ties or loses to that literal, and can be eliminated from either parse. The same replay bound holds after capping. Thus the original and capped games agree. Group all 256 bytes with identical full price tables. The solver compares normalized antichains by equality of the complete sorted vectors. Its packed unsigned-byte arithmetic starts from entries in $[0,12]$, verified after each step. An internal offset 16 keeps every corner calculation positive and at most 40. There is no rounding, sampling, or pruning by an assumed number of useful rivals.

| Remaining length | Common offset | Value at both initial states | Total minimal vectors |
|---:|---:|---:|---:|
| 1 | 0 | 0 | 16 |
| 2 | 3 | 3 | 437 |
| 9 | 16 | 17 | 6,040 |
| 39 | 72 | 73 | 3,232 |
| 65 | 121 | 122 | 3,232 |

The complete banks at 39 and 65 agree after subtraction. Hence $R(n+26)=R(n)+49$ for every $n\ge39$. The [finite table](../artifacts/campaign56/ticking.json) verifies the formula through 65. The period is sharp for an eventual scalar repeat up to integer addition, since 49 and 26 are coprime. Neither the size of a bank nor the denominator of its rate is a minimum memory claim.

## What a sparse permission can buy

* A compulsory reset of the predictor for both parties at specified checkpoints gives exactly the sum of $R$ over the resulting lengths. For the lower bound the adversary chooses the next word against the strategy induced by the preceding history. Online memory retained across checkpoints cannot defeat that choice. Include an actual restart directory or separately rounded segments on both sides when comparing files.
* If each party may restart at most $q$ times at price $u$, the unrestricted result changes by at most $q(6-u)_+$ in either direction. Replay the reset actions in a virtual state while emitting them on the continuous stream. This saves the restart toll and loses at most six per segment. Apply the same comparison to the offline optimum. Six remains sharp for one specified boundary. The [replay](fiftysix/ticking.py) checks $3,7\mid4,5$ on the line and $11,23\mid3,2$ on the square.
* For an optional one-byte lookahead purchase at most $q$ times, suppose the request to look is chosen before observing the extra byte. With no pending revisions, removing all such permissions costs at most $Kq$. Here $K=\max_{a,x}\min_j\max_k(c(a,x,j)-c(a,x,k)+D_{N(a,j),N(a,k)})$, with $D$ the maximum same-label replay difference on arbitrary suffixes. Simulate the purchasing policy and emit the minimizing $j$ at each request. Upon seeing the next byte we know its intended action $k$. To bound the discrepancy on the actual word, substitute the blind actions from right to left, so the state before each substitution agrees with the simulated policy. The [panel](fiftysix/ticking.py) computes $D$ by taking the maximum over the next common label and a stop option until unchanged. It gives $K=5$ on the line and $K=6$ on the square. A fee at least $K$ per disclosure makes purchases unnecessary.
* A pending revision may replace the suffix of at most seven bits after the flushed bytes, keeping a valid parse of the consumed source. Count one paid event for each such replacement. With no lookahead, $q$ revisions can save at most $13q$ relative to the irrevocable minimax value. Simulate them privately, omitting revisions on the actual stream but emitting the same action indices. Undo the virtual revisions in reverse chronological order for the comparison. Each undo increases prefix length by at most seven, and the remaining actions from a different state cost at most six more. In particular any sublinear revision budget leaves the rate unchanged. This bound also applies to the square and to paid edits of flushed bytes if the flushed length never decreases and every revision event is charged. Free pending changes between paid events are a different model.

The two [LIV endings](campaign54_lagproof.md#retrospective-writes) are replayed unchanged. The run of 3,003 repeated 23s repairs with one byte overwrite. For the interrupted literal run at delay 3 after 3,000 disclosed positions, the leading obstruction is still $\frac9{16}h+O(1)$ changed **flushed bytes**. It is an exact-file construction, separate from minimax body excess with a limited number of pending revisions.

## The first paid observation and the first pending revision

Here is an exact tariff, including a calendar effect, already on length-two checkpoints. Keep the two-byte pieces independent, resetting both predictors and closing the last piece before starting another. Specify an incoming bit phase $r=0,\ldots,7$ for each piece. Its first $r$ buffer bits are fixed. They and any containment padding or checkpoint overhead are outside the body comparison. The phases are scheduled in advance, as on separate output frames. A continuous packing choice where earlier answers determine future phases would be a different game.

A one-step lookahead can be purchased on the first byte before committing, giving the offline pair optimum. Without that option, consider a single pending correction just after seeing the second byte. It may change the first record while preserving every flushed bit, and may flush extra bits under the replacement. Measure the final body size plus fees. The ordinary immediate excess is three on both charts. For revision fee $p\ge0$, the one-piece worst excess is
\[
  \begin{cases}
  \max(2,\min(3,p)),&\text{square and }r=6,7,\\
  3,&\text{otherwise.}
  \end{cases}
\]
Thus every phase on the line withstands even free pending changes at this first horizon. At the two good square phases, a correction priced at two bits still removes a full bit from the worst-case price. This differs from a one-step lookahead, priced before seeing the second byte, whose one-piece value including its fee is $\min(3,p)$ at every phase.

To check the first formula, write $E(x,y,j)$ for the excess with first action $j$ and an optimal last action. If $w_j$ is its first record, precisely
\[
           h=\max(0,|w_j|-((|w_j|+r)\bmod 8))
\]
of its bits have become fixed. Let $T$ consist of every alternative with the same $h$-bit prefix. The exact test is
\[
 \max_x\min_j\max_y
  \min\{E(x,y,j),p+\min_{k\in T}E(x,y,k)\}.
\]
Integer intercepts and slopes zero or one imply that testing $p=0,1,2,3$ suffices. For larger fees decline the change. The maximum over all first bytes is essential. On the square only 12 and 18 are immediately as bad as three. With free changes, 18 improves already at phase 5 and 12 first improves at 6. The line also has first byte 9 at three, and that obstruction survives at every phase. The [ledger](../artifacts/campaign56/ticking.json) retains every nonzero first-byte case.

**One free revision can cover three difficult pieces.** With $m$ pieces, $g$ of them at the good square phases, and up to $q$ pending corrections charged $p$ apiece, the exact minimax cost above offline is
\[
                     3m-\min\{g,q(3-p)_+\}.
\]
The calendar may be arbitrary. To see the saving, let $S_q$ be the optimal guarantee of savings on the remaining pieces with $q$ revisions left. It costs an additional $S_q-S_{q-1}$ in future savings to spend a revision now. At a good piece substitute this into the one-piece price as an extra fee. For $p\le3$ the new saving is
\[
                    \min(S_q+1,\ S_{q-1}+3-p).
\]
Indeed induction gives $0\le S_q-S_{q-1}\le3-p$. With no token or a bad phase there is no increment. This proves the formula by induction and accounts for adaptive purchases. Merely choosing the $q$ pieces in advance could save at most $q$. Under a separate budget of up to $q$ paid **delays** in place of revisions, the exact excess is $3m-\min(q,m)(3-p)_+$, by the same recursion with a delay saving of three.

### Width control

A public mixture prefixes widths 1, 2 and 4 by 0, 10 and 11. At delay zero every chosen record must have width one, while the offline comparator can use a two-byte record on the pair. The first worst excess becomes **nine** on each chart. The check compares all 65,536 pairs to the minimum of the two single records and a tagged big-endian width-two record. A purchased one-step delay again covers the whole pair and earns up to nine bits. This is a separate timing effect from changing a committed first action with data already consumed.

On longer mixed streams, feed blocks $(0,0,0,v_q)$ where $q$ follows the exact-label orbit under successive predictions on the chosen chart. Offline costs exactly five per block. Every permissible record costs at least $5/4$ per source byte and a predicted width-four record attains equality. Immediate service spends at least $3\cdot8+4=28$ per block, even with arbitrary predictor states. Even if every decision sees one extra byte, each record still has width at most two. A record of zeros costs at least $9/2$ per zero. Each isolated nonzero costs at least five when paired with a zero, or four alone. Hence the total per block is at least 14, allowing records across all boundaries. The mixed zero- and one-delay rates are therefore bounded below by $23/4,9/4$ bits per byte respectively on this calibrating family. The single-byte minimax slope should not be used to predict those rates.

## Even mixed widths and free pending changes have rational rates

For either predictor, either grammar and any fixed lookahead, the minimum worst body excess as a function of the known length eventually repeats up to addition of a constant. This still holds if the encoder can reparse the pending bits for free before each decision, or on payment of a fixed rational fee, including a fixed token limit. It also holds with the optional paid extra byte of preview described above. This result gives existence. Neither the period nor the exact new rates are inferred from the 26-step calculation.

**Eliminate the offline comparator without disclosing any parse.** After reading $t$ bytes, let $m_t$ be the optimal offline price of exactly that prefix. Maintain one row of prices by final predictor state at each of the four latest boundaries. To make the next row, append each feasible last record to the corresponding earlier row and minimize by state. Keep only entries within six bits of the new minimum. Subtract that minimum from its row. The three most recent source bytes and the three successive differences of row minima suffice for the next update. Mark nonexistent rows separately.

The scalar minima stay exact. If an optimal parse ever uses a discarded prefix, the cheapest retained prefix at that boundary with the same subsequent labels and widths would strictly improve it by the six-bit replay bound. Formally take the earliest discarded boundary on such a parse. Replacing a prefix by a no dearer one with the same state is always harmless. Thus the truncated update computes every $m_t$. Only the cheapest bill matters against a given online strategy. Paths to a prescribed terminal state can disappear.

The machine is finite. A literal gives $m_{t+1}-m_t\le10$. Conversely remove the last record from an optimal parse of length $t+1$ and replace all except the last of its bytes by at most three literals. Thus $m_{t+1}-m_t\ge-30$. The machine emits this signed difference, which telescopes to the true offline price. In particular crossing a cut requires neither recording a complete list of unknown rival futures nor assuming a synchronized pair of parses.

**Represent the online rules on the same byte clock.** Pay for each record at its start and skip its remaining source bytes using a counter. Carry the visible preview, requesting new bytes in order only when the rules allow. With paid preview, the purchase precedes the extra revelation. Keep an unspent token count when required. For revisions keep the predictor at the last complete record boundary at or before the flush, the flushed fragment of a crossing record, the pending bits and the consumed bytes beginning at that boundary. Prefix decoding fixes all completed records up to that point. Each record costs at most 72 bits. At most one partial record and two more full records can remain, since a pending suffix has at most seven bits and a full record at least three. They account for at most twelve source bytes. Hence one can enumerate all legal replacement parses, charging the change of length and any fee, and update the flush. The original suffix is always a choice. Changes at a given instant can be consolidated as any flushed bits must persist. This construction allows no edits to previously flushed bits.

The combined state is finite. In a skip step the online bill stays fixed while the offline comparator still processes one source byte. Previews never change the order of those updates. Beyond a fixed terminal window covering the maximum preview and a whole record, the rules are independent of remaining length. Inside the window solve the finite game directly, with no overrun allowed and the applicable final pending option. Every reachable interior state can finish, since after any compulsory skip a single-byte literal is legal. The continuation values therefore iterate an operator $T$. Each coordinate is a finite expression of minima and maxima of $c+x_j$, with $c$ the online price increment less the comparator increment and any fees added to the online price. The order of minima and maxima is the order of decisions and revelations. The comparator's state is a function of already consumed bytes, so this is a perfect-information game.

**Why iteration has an eventual period.** Scale the rational prices to integers. Here is a proof allowing even different growth rates in different states. For $0<\beta<1$, replace every leaf by $c+\beta x_j$. This operator is a contraction in the sup norm with a unique fixed point $x(\beta)$. Choose an attaining leaf at every min or max node along a sequence $\beta\uparrow1$. Pass to a subsequence with the same finite choices. The resulting linear system $x=c+\beta P x$, with one unit entry in each row of $P$, has a rational function solution. The sup norm is $O((1-\beta)^{-1})$. Write
\[
                  x(\beta)=g/(1-\beta)+h+O(1-\beta)
\]
with rational vectors $g,h$. Along this subsequence the min and max comparisons first compare $g_j$, then $c+h_j-g_j$. Within a tied slope the latter order agrees with comparing $c+h_j$. Thus for all sufficiently large $t$,
\[
                     T(tg+h)=(t+1)g+h .
\]
Ties through both coefficients give the same displayed value.

The undiscounted operator is nonexpansive in the sup norm. Comparing with this exact ray shows that the iterates $x_n$ from the terminal table satisfy $x_n-ng=O(1)$. For large $n$ all node comparisons between unequal slopes are settled. Among equal slopes the next residual $x_{n+1}-(n+1)g$ is a fixed function of $x_n-ng$. These residuals lie in a bounded rational grid with a common denominator and therefore repeat. This proves eventual additive periodicity, including for the initial state. The proof uses fixed finite rules. A growing token allowance given as a function of the total length needs a separate argument.

## Transfer and limits

The reverse test for [installation decisions](campaign56_rarebit.md) is to condition an optional expense on the report that would force it. Here the ability to reserve a revision until the second byte lets a scarce intervention protect more pieces than its count. The line's phase-insensitive price and the three-cycle transport reversal both reject extrapolating a saving from one compatible branch. Outside these calendars the exact rates for a positive density of delays or freely revisable pending bits, the unrestricted mixed optimum, and strategic control of output phases remain open.
