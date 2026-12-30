# When an editable suffix can keep paying for itself

[Forecast](fiftyseven/pending.md) · [Body and lookahead contract](campaign54_lagproof.md#contract) · [Earlier pair game](campaign56_ticking.md#the-first-paid-observation-and-the-first-pending-revision) · [Proof ledger](../artifacts/campaign57/pending.json) · [Producer](fiftyseven/pending.py) · [Independent checks](../test_composition57_pending.py)

**A pending change can save a fixed number of bits on every block of a continuous stream. On the continuous two-byte checkpoint game even unlimited changes save at most one bit in total.** The difference is whether the next opportunity can be created again. Resetting the predictor leaves that question unanswered.

Use either the line or the square predictor of LIV, starting at $(i,q)=(1,2)$. The nine values are $2,3,5,7,11,13,17,19,23$. A literal preserves the state. A label $j$ followed by its signed correction advances it by the [physical rule](liv_pilot/frames.py). Both a repeated label and a literal may be used. The single-byte grammar has no tags. The mixed grammar uses tags `0`, `10` and `11` for one, two and four bytes, interpreted big-endian. The offline comparator knows the entire word and may use the full grammar on the prescribed chart. Count **body bits** before padding. A fee $p\ge0$ per change is added separately.

A pending change replaces a suffix of the parse of the bytes **already consumed**, preserving all the bits already emitted. Flush each complete byte as soon as it forms, including after a replacement. A change does not move the source cursor. An encoder using zero preview must consume the current byte before learning the next. It may edit upon learning a new byte before committing the next record. In the uninterrupted games it may also edit after commitment. Several changes after the same information can be consolidated since the flushed prefix can only grow. The checkpoint game below specifies an earlier lock. Write $q_*$ for a budget of changes.

## 1. Four uninterrupted positive-density experiments

Construct $m$ blocks with the public grammar and any independent choice of the listed $y$ in each block. There are no transmitted separators, resets or extra phase bits. In the table $u$ is a run of exact predictions. Each block contains $u,x,y,z_1,z_2$. The indicated provisional choice $j$ is a **label** for $x$. The encoder knows the family and $m$.

| Grammar and chart | $u$ | $x$ | $y$ | Tail | $j$ | Offline bits $b$ | Toll $g$ |
|---|---|---:|---|---|---:|---:|---:|
| Single line | 3,5,7 | 17 | 10 or 18 | 13,2 | 7 | 32 | 3 |
| Single square | (3,2,13,2) twice | 6 | 0 or 9 | 11,2 | 2 | 48 | 2 |
| Mixed line | 3,5,7,11,13,17,19,23,19,17,13,11 | 3 | 1 or 6 | 3,2 | 2 | 72 | 3 |
| Mixed square | 3,2,13,2 | 5 | 2 or 6 | 11,2 | 3 | 40 | 2 |

The exact worst excess above offline at zero preview is
\[
           \boxed{mg-\min(q_*,m)(g-p)_+.} \tag{1}
\]
Thus on each family the improvement can be linear in length even with a strictly positive fee. These restricted-source values do not determine minimax prices on all byte strings.

**Construction.** In a protected block write $u$ by prediction and commit $j$ on $x$. Every bit of the last record is still pending. After learning $y$ one replacement of the last record suffices to take the optimal suffix. In the line single example the prediction string is `101101101`. Including $x$ it becomes `101101101111011`. For $y=10$ substitute a literal, then use $5,6,1$. For $y=18$ retain the label and use $8,6,1$. Every optimal path in this construction returns to START with $b$ bits, so the next block again starts byte aligned. The archive gives each actual prefix and both suffixes on all four families.

Protect the first $\min(q_*,m)$ blocks if $p<g$. In later blocks keep $j$ without replacement. Each such completion returns to START with at most $b+g$ bits regardless of incoming bit phase. This gives the upper bound. Knowing $y$ from the beginning gives offline cost at most $mb$.

**Certificate across the block cuts.** Charge every record in full in the block where it starts. Suppose $r$ leading bytes of a block were already covered and $d$ bytes of the next are covered at its end. Each lies between zero and the maximum width minus one. For each $y$ minimize over every incoming predictor state, every permitted record sequence and every final predictor state. With $F_{r,d}$ the minimum, the checks give
\[
       F_{r,d}\ \ge\ b+6(d-r).
\]
To reproduce a row, initialize all state costs at offset $r$ to zero. At each position strictly inside the block, relax all widths and ten actions by adding the exact record prices and taking minima at the resulting state and position. The first three bytes of the next $u$ suffice for overruns. No transition starts beyond the boundary. The last block uses $d=0$. These inequalities telescope and certify the offline optimum for the entire stream, including mixed records across cuts.

When the fork is a singleton with fixed action $k$, exclude larger records covering it and at that position allow only $k$. For **each** $k$ one of the two endings makes the constrained bound at least $b+g+6(d-r)$ for **all** $r,d$ simultaneously. For instance on the single line take 18 for $k=0,\ldots,5$ and 10 otherwise. The arrays `reply` and `samples[].rows` give the witnesses. The independent test reverses the recurrence using terminal charge $-6d$.

The adversary answers at the time $y$ is due. If there has already been a change during the block it may choose arbitrarily. Otherwise $x$ is a committed singleton and the adversary uses the indicated answer. If this block spends no change, the three following singleton records force every bit through $x$ to be emitted before the next block is visible. A later change cannot alter it. Thus each block with no change pays $g$ in addition to the basic certificate. Assign a change to the block of the latest disclosure, including changes made before the first record of that block. In particular a change at the next block cannot rescue a preceding unpaid fork. At most one block is excused per change. With $h$ changes the lower bound is $(m-h)_+g+hp$. Minimizing over $h\le q_*$ gives (1).

## 2. Carrying the physical phase through checkpoints

Now use $m\ge1$ independent pairs of arbitrary bytes. Reset the predictor for both parties at each boundary, forbid records straddling a boundary and lock all choices on committing the second byte. A change of the first record may be made after learning the second and **before** its commitment. The successor phase is the old phase plus the actual body bits of the pair modulo eight. There is no padding or charged restart directory in this comparison. Give the first pair phase $r$, the number of bits already pending, in $\{0,\ldots,7\}$. Define $\delta(r)$ to be one for square single at phases six and seven, zero otherwise.

| Grammar | Exact worst excess, including fees |
|---|---|
| Single | $3m-\delta(r)[q_*>0]\min(1,(3-p)_+)$ |
| Mixed | $9m$ |

In the mixed case the comparator alone may use a width-two record on the pair. In particular at the second-byte lock a retrospective reparse of both bytes is outside this game. The no-budget values and the one-pair upper bounds were [checked on every pair in LVI](../artifacts/campaign56/ticking.json). For the upper bound use the first opportunity optimally and then never revise. For zero budget or $p\ge3$, the independent one-pair controls give the matching lower bound at zero budget, and the argument below gives it at fee three or higher.

**Why later opportunities cannot accumulate.** Give the encoder unlimited changes. Write $D(r)=\delta(r)\min(1,3-p)$ for $0\le p\le3$ and $B=3$ or $9$. Given phase $r$, the archive `continuous` specifies the first byte $x$ and, for each provisional $j$, the reply $y$. For a first codeword $v_j$ the number of its fixed bits is
\[
  h=\max(0,8\lfloor(r+|v_j|)/8\rfloor-r).
\]
Retain every $k$ whose codeword starts with that $h$-bit prefix. For each such choice and **all ten** last actions let $z$ be the resulting pair length, $l$ the offline minimum, $r'=(r+z)\bmod8$. Each row satisfies
\[
             z-l+p[k\ne j]\ \ge\ B+D(r')-D(r).
\]
Both sides are affine on each of $[0,2],[2,3]$ and the same replies serve both endpoints of each interval. Summing proves the lower bound even when a dearer final action attempts to manufacture a future discount. Monotonicity in the fee covers all larger fees.

For comparison, if phases are supplied externally with $g_0$ good pairs, the [earlier scheduled formula](campaign56_ticking.md#the-first-paid-observation-and-the-first-pending-revision) on the single grammar gives $3m-\min(g_0,q_*(3-p)_+)$. With five prescribed good pairs and one free change this costs 12. On a continuous stream starting at a good phase even five free changes leave cost 14. This is a distinction between the alphabet of possible states and which future states can be purchased.

## 3. What one change can be worth conditionally

For either grammar one can remove a pending change and continue at an additional body cost of at most **ten bits on the line and eleven on the square**. Both prices are sharp for a specified provisional prefix. They bound the cost of simulation, without asserting a minimax gap of ten or eleven on arbitrary inputs. In particular an allowance of $q_*$ changes at fee $p$ saves at most $q_*(K-p)_+$ against the no-change optimum at a fixed lookahead, $K=10$ or $11$. A sublinear allowance does not affect a limiting body rate.

**How far the parse can move.** At the first changed record let $h$ of its old bits be fixed. The remaining old suffix has at most seven bits. The old and new records on a given piece have the same code whenever they choose the same label. The first divergence may instead be in a width tag.

* In the mixed grammar the partition can only be refined by a change. At the first unequal width, at most one bit of the old tag can be fixed. A singleton and a longer record disagree at the very first bit. Two old singletons cost at least eight, so their first bit has already been fixed. A longer record followed by any other costs at least nine, so even the second bit is fixed. These bounds apply also if a previous record changed its label, since a later record in that case must lie wholly in the old pending suffix. Hence a change of width can only split the last record. The old record then costs at most eight, the new pieces at least eight. In particular a pending editor cannot acquire the missing width-four action from a one-byte preview. The [full-information width restrictions](campaign57_zerofour.md) remain lower bounds even with free changes.
* For equal widths put $t$ equal to the tag length, zero in the single grammar. Divergence at or before the second bit following the tag gives $h\le t+1$. The old suffix costs at most $t+8$, the replacement at least $t+3$. Otherwise both labels are nonpredicted, with distinct three-bit label codes. Then $h\le t+4$. The suffix costs at most $t+11$, and the new first record at least $t+6$. If it is the only one, the old length minus the tag is even, giving at most $t+10$. If there are more bytes to cover, the new suffix costs at least $t+9$. Thus the only possible five-bit shrink is from cost $t+8$ to $t+3$ in the first case, exactly one old record, a nonpredicted unit correction changed to an exact prediction. The adjacent values are 2 and 3.

**Future state.** In general replay identical labels and widths from the unrevised state. The first nonliteral and the next distinct label can differ by at most three bits each. Then the states coincide, the [six-bit argument](campaign54_lagproof.md#comparing-histories-at-and-across-a-cut). For a five-bit shrink on the line we can do better. For prediction 2 the old action 1 ends at $(1,2)$ while the revised action 2 ends at $(2,1)$ or $(2,3)$. The same-label replay costs at most three. For prediction 1 the old action 2 ends at $(2,1)$ and the revised action 1 ends at $(1,2)$. If the next nonliteral chosen by the revised continuation is 2, use label 1 on the old path instead. Both predictions hit and the two centres differ by one, so the correction length increases by at most two. The states are then $(1,2)$ and $(2,3)$, costing at most three more. Any other next nonliteral coalesces the states with no positive loss. Literals simply wait. These comparisons work at every width.

To simulate a strategy permitting at most $q_*$ changes by one permitting $q_*-1$, copy the strategy until its last permitted change is actually requested. Keep the old prefix instead and simulate the rest of the virtual policy, using the continuation rule above. There are no later virtual changes with that budget. This keeps the same revelation times, clock of source bytes and legal record widths. Iterating proves the bound. Calibration of an independently paid delay, or a terminal fee sensitive to the phase, requires a different comparison.

The ledger `approach` builds an actual path to prediction 1 on each chart and to incoming phase seven in the single grammar or six in the mixed grammar. At byte 2 replace label 2 by 1. Exactly five bits disappear without changing any fixed bit. With tail $(3,5)$ on the line and $(19,2)$ on the square the **best** suffix still costs five and six bits more respectively without the change. The independent check compares complete parses of these tails using the actual codewords.


## 4. The last useful date on both LIV endings

[The old pilot](campaign54_frames.md#no-bounded-time-to-commit-the-first-record) and [the interrupted literal family](campaign54_lagproof.md#the-sharp-leading-cost-for-an-interrupted-literal-run) furnish controls on **which** hidden choices remain reversible. Use their two disclosed endings, with first byte different in each pair. The pilot has head $(2)$ followed by $k$ repetitions of 23. The interrupted family has its original five-byte head followed by $k$ repetitions of 255. Each row specifies one independent body with initial predictor START and incoming phase $r$. Both alternatives have the same supplied length. We fix the square for the pilot and allow both prescribed charts on the interrupted family.

For the pilot take $k\ge3$. For the other rows take $k\ge4$, in multiples of four for mixed, and require preview $d\ge3$ for mixed so width four is available. The trigger is the last byte of the head. If $d>k$ the choice is visible in time and the minimum worst excess is zero. **At $d=k$ the phase matters.** With at least one change available the exact minimum worst excess including fees is $\min(1,p)$ at the listed phases and one elsewhere. For $d<k$ it is one at every phase, even with unlimited free changes. Without a change it stays one at $d=k$.

| Pair and grammar | Minimum head | Common bits in optimal heads | Minimum through at least one repeated byte | Useful phases at $d=k$ |
|---|---:|---:|---:|---|
| Pilot square single | 5 | 1 | 11 | 0,1,2,7 |
| Interrupted line single | 18 | 16 | 27 | 0,1,2,3,4,5 |
| Interrupted square single | 17 | 13 | 26 | 3,4,5,6 |
| Interrupted line mixed | 23 | 21 | 33 | 0,3,4,5,6,7 |
| Interrupted square mixed | 22 | 18 | 32 | 0,1,6,7 |

Here the phase is measured before the **whole head**. To see the lower bound, minimize the length reaching or crossing the end of the head at the first possible cut, including overruns. All later cuts cost at least this much. Do the same at the next source byte. With minimum $l$ and common length $b$ the compulsory fixed length is at least $8\lfloor(r+l)/8\rfloor-r$. If this exceeds $b$, one ending has lost all its minimum paths. When $d<k$, at least one repeated byte must also be covered before disclosure and the second minimum makes the loss universal. At $d=k$ any history without a change must choose between different optimal heads. Allowing a change can save at most one net bit before its fee.

For attainment commit the shorter head using singletons. Its fixed part fits both optimal heads precisely at the listed phases. At $d=k$ the next decision sees the first byte of the ending, so one pending replacement can select the right head. Otherwise retain the shorter head. For both $d\le k$ cases send label 9 on every 23 or maximum-width literals on 255 and use the best available suffix for the disclosed branch. The first ending byte already identifies the entire branch. The two excesses after retaining the shorter head are zero and one in some order.

**Check for all lengths.** For each ending $E$ calculate the complete vector of optimal suffix costs on $x^jE$ by incoming state. For $x=255$ with widths 1, 2 and 4, every vector for $j=4,\ldots,7$ equals the vector four earlier plus 35. With singletons the increment is nine on 255 and six on 23, verified from $j=4$ and $j=3$ respectively. Beyond these checks a homogeneous backward update uses at most the four preceding vectors. Thus the same relation holds indefinitely. The ledger `delayed` and `pilot` also check **all** minimizing head parses at the base length 4 or 3. Each ending has a unique head, even allowing records over the cut. In the mixed case the same recurrence applies to all four possible residual lengths at the cut, so no additional head minimizer appears at larger $k$. The repeated labels and literals on the shorter provisional branch have the same price increments. This establishes the table without extrapolating from a final file length.

A physical write to a **previously emitted** byte gives a different result. At $k=4t+3$ in the pilot one such write and an append suffice at zero preview. In the interrupted family with single records, $d\ge3$ and $k-d\ge4$, the [old sharp leading bill](campaign54_lagproof.md#the-sharp-leading-cost-for-an-interrupted-literal-run) for forcing a minimum-bit output is $9(k-d)/16+O(1)$ changed bytes. The one-bit excess above measures the price of leaving the committed prefix in place. The two charges concern different decisions.

## 5. Reset controls and scope

Replaying any fixed suffix across a reset costs at most six body bits if all the replayed labels and widths are legal. Thus an optional predictor restart of fee $u$ can save at most $(6-u)_+$ on a fixed offline optimum at one site, and at most $q_*(6-u)_+$ across that many opportunities. This holds even with arbitrary mixed widths by taking the reset parse as the one to replay. It does not bound the extra cost of **forcing** a cut through another optimal record. The free-boundary and reset optima below are full-information prices.

| Chart and bytes separated at the reset | Single, whole / separate | Mixed, whole / separate |
|---|---:|---:|
| Line $3,7\mid4,5$ | 23 / 17 | 27 / 21 |
| Square $11,23\mid3,2$ | 24 / 18 | 27 / 22 |
| Square $2,2,5\mid3,2$ | — | 31 / 25 |

The old square example loses a bit of reset value under the mixed grammar. The third row restores sharpness. The continuous pair result concerns an unpadded public cut. A directory, a newly aligned segment or an edit after the second-byte lock changes that game.

The experiment connects the [earlier delayed-purchase problem](campaign56_menugame.md) to the [first-return measurements](campaign57_nivenclock.md). A promised date, a date selectable after learning another observation and a date reachable on one physical trace have different prices. Here the exact phase potential prevents repeatedly claiming a discount. Conversely a menu-controller proof trying to transport this simulation has to certify the same suffix actions are available from the two states, including after any withdrawals. This paper does not assume that property for installations. The four families settle positive-density intervention on those languages. They leave the unrestricted value at a prescribed positive density open.
