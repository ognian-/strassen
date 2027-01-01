# Many price intervals, few dates to remember

[Study](campaign61_observations.md) · [Forecast and revision](sixtyone/observations.md) · [Service checker](sixtyone/observations_starts.py) · [Intervals](../artifacts/campaign61/observations_starts.json) · [Deadline checker](sixtyone/observations_deadlines.py) · [Schedules](../artifacts/campaign61/observations_deadlines.json)

## First has arbitrarily many strict intervals

The old cap proof bounds every effective slope, but it does not bound how often the best policy changes. Even with **just two contracts**, a second slope of two and no activation on either side give an unbounded number of components on demand 233. Each gap below has positive width. This overturns the initial prediction of two.

Keep the [First experiment](campaign60_observations_fees.md#first-and-the-two-step-limit). Each of the $k$ rounds can end at its initial service, at the completion of the outsider, or after the single interruption followed by a legal return. The same lock and caps $(2,1)$ apply. Charge $p$ per start on 4, once initially if present. Unit price per changed job. Both layouts and outside quotes are chosen with the prices public.

For any $m\ge2$ set
$$
 N=4m^2,\qquad k=8N,\qquad f=2N^2+1,\qquad
 D=2f+k-4N+13/4 .
$$
Use the original outside base $5+f$ and add $\min((k+1)p,2p+D)$. The service wins at all $m$ prices
$$
 p_j=2N^2/j-2,\qquad N\le j<N+m,
$$
and loses strictly at each $p_j+1$. The prices decrease with $j$ in steps greater than one. At all these prices $p>N$ and $(k-1)p>D$, so the second quote is active. Subtract $6+3f+k+2p$ from every comparison. The outside price becomes $9/4-4N$.

### A legal construction at each dip

The six returned states form a cycle in order $233,433,422,322,344,244$. Each return either changes the singleton to the missing letter or both repeated slots to that letter. Every edge is legal both ways. The [archive](../artifacts/campaign61/observations_starts.json) lists all completions and the interrupted slot, including choices that are more expensive. A returned double start leads to two slots on 4. In the next return neither kind of change starts on 4, though a completion can still start one. An initial 4 likewise blocks a first returned start. This is the original two-step cap giving the cumulative $k+1$ bound even with immediate completions.

Start on 344. Alternate with 244 for $r=k-2j$ returns. On a move to 244 choose completion 224 and on a move to 344 choose 334. Each completion has two mismatches and adds one move beyond the returning branch. One initial start covers this whole stretch. The worst stop so far is 344 at time $r$, priced $6+3f+p+r$.

Make two returns $344\to244\to233$, using completions 224 and 223. Alternate from 233 to 433 and back for $j-1$ pairs, using completions 434 and 223. Each pair adds two moves and one start on the returned history. Its outward **completion** charges two new starts, two moves and two mismatches. The last of these has total price $6+2f+(j+1)p+k+1$. The two entry completions and stops and every return completion and stop cost at most this much. In particular the return completions have one mismatch, so their possible extra move is covered. At $p_j$ both displayed maxima coincide. Their reduced value is
$$
 -2j-p_j=2-4N-2(j-N)^2/j .
$$
This beats the outside quote by at least $1/4$.

### Every policy at an intervening price

Call 344, 422 and 322 bad stops. Each has three mismatches. After any one return all arms have been bought and at least one start charged. If there is a last bad stop at time $r\ge1$, put $i=\lceil(k-r)/2\rceil$. Its own bill is at least $6+3f+p+k-2i$. If $i\le j-1$, at $p_j+1$ its reduced cost is at least $-2j-p_j+1>9/4-4N$, using $2(j-N)^2/j<1/2$.

Otherwise the last bad stop has at least $2j-1$ good successors. The first two lead from 344 through 244, or from 422 through 433, to 233. These take at least three moves. Remaining good visits alternate 233 with one of its two neighbours. At least $i-1$ exits from 233 occur. Each earlier exit costs at least one new start. The last has a branch with two more starts, two moves and two mismatches. For 433 it is the outsider completion. For 244 it is the returned stop. By then at least $k+1$ moves have been charged since $r+3+2(i-2)+2\ge k+1$. This gives at least $6+2f+(j+1)p+k+1$, whose reduced value has risen by $j-1$ from the dip. With no bad stop after time zero the good alternation starts from 233 by time two. There are at least $j+1$ exits, the last still giving the same lower bound by its two-move branch. Even counting only $k$ moves when exiting at the penultimate step, the spare start pays more than the missing unit. This proves strict separation for all policies.

**Third contract and reverse checks.** At the smallest tested dip $p_*=p_{N+m-1}$ add the slope-three quote with increment $3p+D-p_*-1/10$. It becomes strictly active there, removing just $1/10$ of the margin, and changes no other comparison in the proof. Thus the same unbounded conclusion holds with a genuine third choice. The direct recursion compares all branches including early service, for $m=2,4,8$ through 2,048 returns. It rechecks the old positive gaps on **both** 232 and 233. In contrast, with the original second slope one every winning interval still contains the common kink. The construction settles the absence of a uniform bound even for a fixed demand, 233. A separate sharp classification on 232 at the altered slope remains open.

## Polynomial decision with an arbitrary number of tight payments

For the [noisy singleton experiment](campaign60_observations_dates.md#2-a-deadline-exchange-rule-independent-of-dominance-width), the $4^k$ factor can be removed completely. The key is to test every cut when it first becomes final. **Only the most recent mark of each of the three acts is needed.** The proof does not assume dominance width or generic deadlines.

Let $d_{ib}$ be labelled deadlines, $o_i=\max(d_{i0},d_{i1})$ and $l_i=\max_b d_{ib}$. Act 2 needs every survivor spent. Check the immediate ordinary decision first. Otherwise guess the last negative test date $T\le\min(h,2n-1)$, its marker $z$, and the negative final act $a$. Set $D=\{i:d_{ia}<T\}$. All those markers need first and second tests. Others need no second. A final first test can occur only for $a=2$, with $z$ the last clean marker and $o_z\ge T$. A final second requires $z\in D$, $l_z\ge T$. Its yes branch leaves $z$ and all untested markers spent. Guess the last truthful date $E\in[T,\min(h,T+n-1)]$ and act $j$ on that branch. For a pinned first put $E=T$. Keep the [LX justification of both affirmative branches](campaign60_observations_dates.md#slack-before-the-last-question). First tests before expiry can repeat on yes, while nonlast second tests with slack can single out the marker truthfully. At equality the prescribed common act must serve the whole surviving roster.

### Two ordered lists of slots

The negative slots $1,\ldots,T-1$ precede the pinned test. Truthful slots $T+1,\ldots,E$ belong **only** to its affirmative continuation. Mark earlier negative dates with an act or leave blank. A mark of $b$ at $s$ forces a first test strictly earlier on every $i$ with $d_{ib}<s$. A pinned first cannot have such a violation. Under a fixed marking every job sees a prefix in each of the two lists.

* A first job of a double, or a required first because $a=2$, sees negative dates before $o_i$ and also $o_i$ if it has an ordinary mark, always strictly before any violating mark.
* Every nonpinned second sees negative dates before $l_i$, including $l_i$ only with a mark accepted by that marker.
* If $a$ is ordinary, an outside marker $i\notin D$ has $o_i\ge T$. A violating mark requires a negative first strictly before its earliest violation. Otherwise it may be skipped if $d_{ij}\ge E$. Failing that, it sees the whole negative list or truthful slots through $l_i$. Finally the pinned second's marker needs a separate truthful job through $l_z$ if $d_{zj}<E$.

For every pair of prefix lengths $(v,u)$ count the jobs whose entire permitted set is contained in the union of those prefixes. Require at most $v+u$. This is equivalent to matching by Hall's criterion, since unions of sets of this form are again of this form. After matching, sort each double and delete unused slots as in LX. In a reversed double the earlier date is strictly before $o_i$ and the later first slot is either slack for the second or has a mark the marker accepts. Compression of unused slots can only improve deadlines.

### When does each cut become final?

At $s=1,\ldots,T-1$ choose a mark, with a compulsory blank at $s=T$. Record the vector $r_b$ of latest dates with each act, using $-1$ for absence. Test **every** $u$ at $v=s-1$ immediately. For $s<T$ the first job's negative prefix ends by $v$ exactly when
$$
 o_i<s,\quad\text{or}\quad o_i=s\text{ without an ordinary mark},\quad\text{or}\quad d_{ib}<r_b\text{ for some }b .
$$
The second job uses the analogous $l_i$ test without the last disjunct and with an accepted mark for equality. The outside marker in the third case above contributes only if already in violation. A later violation still leaves it every slot through $s$. If it is eventually skipped it never enters the count. At $s=T$ all negative slots fit and the last-use vector decides precisely which outside markers need a negative first, a truthful alternative or nothing. The truthful-only job of $z$ can be counted directly at every cut.

Hence coalesce all successful partial markings with the same vector at each date. Earlier cuts are irrevocably settled and later ones use this vector through its deterministic updates. There are $O(n^3)$ vectors per layer. With $O(n^3)$ outer choices, $O(n)$ layers, four actions and $O(n)$ counting time per action using bins for truthful prefix lengths, the bound is $O(n^8)$ elementary operations plus input costs, for fixed act counts. A marking traced back at success needs just one matching. This proves polynomial decidability, with no claim that the displayed exponent is optimal.

**Checks and transfer.** The checker compares 720 new small deadline families against the clean/spent recursion. It retains all four marginal swaps, both sides of the $2m+1$ urgent threshold through $m=24$, and the antichain of width 80. On the [compulsory-mark family](campaign60_observations_dates.md#two-stress-tests) with $m=64$, the known final choice reduces to the vector test even though 63 earlier second tests must be marked. The checker fixes that final choice on this large control and verifies the returned word on both answers. It does not enumerate its outer alternatives.

The transfer to service suggests retaining just the date of the last three-mismatch stop and testing the remaining outward starts together. That is exactly the cut giving the intervening-price proof. Reversing the service test warns against retaining only the total number of marks. On the two LX marginal swaps at $k=2,3$ the same list of last affordable dates gives different feasibility. For a future comparison use an explicitly disappearing act with a later reinstatement. The last-use rule assumes every affordable set is a prefix and could then fail.
