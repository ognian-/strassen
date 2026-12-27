# LV · An immediate square predictor loses exactly two bits per byte in the limit

Fix the [single-byte grammar](campaign54_lagproof.md#contract), square chart and delay zero. The encoder sees the current byte and the total length, has arbitrary deterministic memory, and commits one action. Excess compares its body bits with the minimum on the very same source. If $R(n)$ is the least possible worst excess then

$$2n-3\ \le R(n)\ \le 2n.$$

Byte rounding changes the difference by less than one byte. Repeated hidden endings alone gave a much smaller lower rate. A strategy tracking **a certificate about every rival** gives the sharp upper rate, without seeing the rival. The initial state still has value at most six bits on every suffix. That statement concerns one commitment followed by offline optimization.

## A finite proof against all sources

Write $N(a,j)$ for the next state and $c(a,x,j)$ for the price of action $j$ at state $a$ on source byte $x$. Label 0 is a nine-bit literal preserving state. Otherwise pay $6-3[j=q]+2\,\mathrm{bitlength}(|x-v_j|)$ with prediction $q$ and the inherited nine values. The [archive](../artifacts/campaign55/motiondelay.json) orders states by discovery from state 0, the pair $(1,2)$.

Maintain the current state $a$ and one vector $\phi$ of nonnegative credits indexed by the **unknown** rival state $b$. Start with entry zero of bank zero, with $\phi(0)=0$. On $x$ choose $j$ and an entry $\psi$ of bank $N(a,j)$ satisfying, simultaneously for every $b,k$,

$$c(a,x,j)-c(b,x,k)+\psi(N(b,k))\le 2+\phi(b).$$

Sum along any rival, in particular an optimal one. The final credit has the right sign even when the horizon ends unexpectedly.

The [bank file](fiftyfive/_delaycaps.txt) has one line per online state, line model first (16 lines), square next (24). Each string of decimal digits is a vector. [The verifier](fiftyfive/motiondelay.py) constructs actual choices on all 55 bytes 0 through 54. On larger bytes keep the entry and emit a literal. Rival labels cost at least 15 and the spread of each vector is at most seven. These choices even allow the rival to return to state zero at price three before any record. The verifier checks the corresponding inequality with $\phi(b)$ replaced on the right by $\min\phi+3$ and the rival starting at zero. For large bytes also use $\phi(0)-\min\phi\le3$.

To find such banks, start with the zero vector for every state. At a fixed byte take the union over actions and successor vectors of the upward orthants with lower corners

$$\max(0,\max_k(c(a,x,j)-c(b,x,k)+\psi(N(b,k))-2))_{b}.$$

Intersect across bytes by taking componentwise maxima. Drop dominated corners after each operation. Iterate, then retain only entries reachable under selected choices. Search pruning is immaterial to the proof, which rechecks the final 383 square and 77 line entries directly.

## A source against every policy

Disclose even the rival state. Compute a matrix $H$, initially zero, by iterating the entrywise minimum of itself and

$$
 \max_{0\le x<55}\min_{i,j}
 \left([i\text{ is a reset}]+c(i,x,j)+
 \max_k\{H(N(i,j),N(b,k))-c(b,x,k)\}\right)-2 .
$$

Here the online encoder may use its state $a$ or pay one bit to start at zero. The matrix stabilizes in $[-4,0]$ with $H(0,0)=-3$. The maximizing byte works before seeing the action. Afterwards take a maximizing rival step. Telescoping gives the lower bound. Against any deterministic encoder of known length these choices define a fixed source and one feasible rival parse. We need no probabilistic or hidden access to the encoder.

Against the verified square policy the source actually repeats, with prefix $18,1$ and period $7,18,1$. Online labels are $7,1$ then $4,7,1$ periodically. Rival labels are $8,1$ then $4,8,1$. Both joint states and the bank index return after each period. At $m$ repeats the bills are $16+22m$ and $13+16m$.

**The rival is optimal for every $m\ge0$.** Put $T_x f(a)=\min_j(c(a,x,j)+f(N(a,j)))$, $P=T_{18}T_1$ and $C=T_7T_{18}T_1$. With $q$ the prediction in the incoming state, direct computation at all 24 states gives
$$v=C0=19-3[q=4],\qquad Cv=v+16,\qquad (P0)(0)=13,\qquad(Pv)(0)=29.$$
The operators commute with adding constants. Thus $(PC^m0)(0)=13+16m$ and the excess is exactly $2(2+3m)-1$. The panel checks the identities backwards and the tests send actual actions forwards. This source attains the limiting rate for that policy. The adversarial matrix proves the minimax claim.

### Line control

The same disclosed construction certifies $5n/3-3$ even with free online resets. Keeping **two** possible rival histories raises the ordinary lower bound to $15n/8-3$. The upper bound remains $2n$.

Each of the 315 [rows](fiftyfive/_delayrivals.txt) $(a,b,c,g,h)$ promises two actual rival parses ending at $b,c$ for at most $M,M+g$ bits. Initially both are the empty path with $M=g=0$ and $h=-24$. For a byte $x$, let $f_v$ be the cheapest one-step extension to $v$ from either endpoint including its allowance $0,g$. After online action $j$ use a row $(N(a,j),v,w,d,q)$ and increase $M$ by $p=\max(f_v,f_w-d)$. Copying a common ancestor is allowed. The verifier finds for each old row one byte admitting, for **every** $j$, such a new row with

$$8(c(a,x,j)-p)+q\ge 15+h.$$

Thus a feasible path ending at the final first rival endpoint proves the bound, since $q\le0$. These integer inequalities can be sought by the preceding downward iteration with ordered pairs of endpoints and $0\le g\le3$, pruning unreachable rows. Only the displayed inequalities are required.


## Three different prices

The full six-bit saving occurs even when the offline encoder optimizes both sides of the boundary together. On the square, $11,23\mid3,2$ costs 24 bits uninterrupted and $12+6=18$ with the indicated restart. On the line $3,7\mid4,5$ costs 23 versus $9+8=17$. These are exact body minima before restart fees. The incoming state is chosen through the first two actions, so no externally prescribed state is needed.

* **Optional return to state zero.** A specified boundary can save exactly six bits before fees. Witnesses in the archive give saving, two-byte suffix and incoming state index. The [six-bit suffix bound](campaign54_lagproof.md) handles all lengths. With unlimited optional resets priced at least three, the square minimax rate against a rival with the same option is unchanged. For fee $r=1,2$ and at most $q$ returns, the bounds become $2n-3$ and $2n+(3-r)q$. For free returns subtract at most another $q$ in the lower bound. These are action tariffs, assuming the decoder learns the return events. An actual supplementary channel can encode $j\le q\le n$ positions jointly in $\lceil\log_2\sum_{j=0}^q\binom nj\rceil$ bits.
* **Compulsory restart every $B$ bytes for both parses.** Sum the bounds on each piece including a short last one. Fresh adversarial histories work even if internal memory persists. For the square at $B=1,2,3$ the exact excesses per full piece are $0,3,6$. At two, directly minimize over the first action after maximizing over the second byte with optimal last action. At three, the disclosed lower game already costs six. The archive gives its finite-horizon lower values on 0 through 54. From length 26 the whole square matrix repeats up to adding six every three steps, which persists since the recursion commutes with addition. Resetting at $q$ boundaries can change the offline optimum by at most $6q$ in either direction by changing one suffix at a time. If each piece is separately padded, allow less than eight bits of rounding difference per piece. The LIV restart directory adds four bytes per boundary to each stream when its offsets fit.
* **Changed bytes already flushed.** No truncation. First suppose every decision is binding unless a paid change occurs. A change may replace the pending bits and the parse of a consumed prefix, keeping it valid. For $W$ changed emitted bytes, square excess is at least $2n-3-14W$. Indeed between decisions a paid revision can shorten the prefix by at most seven bits. Even if made after seeing the next source byte, the new state saves at most three on the same action and the changed successor potential costs at most four. The adversary compares with that action from the old state. A revision after finishing needs only the seven-bit allowance.

The [LIV seekable-output convention](campaign54_lagproof.md#retrospective-writes) can also allow free revision of pending bits at every step. The preceding sharp slope is then unproved. There is still a linear obstruction at delay zero. Concatenate $m$ square hidden-ending blocks with four copies of 255 each. Offline pays $72-b$ on each 13-byte block. At first disclosure the five-byte head has been followed by at least twelve record bits. Hence even a freely replaceable seven-bit suffix leaves its middle mark fixed. Choose the ending missing that mark, as in the LIV middle-mark table.

Mark a block bad if it contains a paid revision. In any maximal run of good blocks, the valid parse at its end still contains all the fixed heads, hence spends at least one extra bit on each whole block by that same table, which allowed arbitrary incoming states. Its prefix through the earlier consumed bytes must contain at least the bits already flushed at the start of the run. Prefix decoding of those bits determines every completed earlier record and any partial record. Thus flushed growth pays for the run up to seven bits. A bad block has nonnegative flushed growth and offline price at most 72. At most $W$ bad blocks and $W+1$ runs give excess at least $m-80W-7$. Assign any write on disclosure to the block containing that ending. This bound concerns writes to the stream with a valid consumed prefix, excluding later truncation or a separately transmitted patch.

The two old delayed endings behave very differently. The pilot run of 3,003 repeated 23s still repairs in one changed byte. For the interrupted literal run the necessary and sufficient leading cost for an exact minimum-bit file is $9h/16+O(1)$ changed bytes with $h=k-d$. At $d=3,h=3000$ the lower price 1,687 compares with achieved 1,691 square and 1,693 line.

## Transfer and limits

Tracking a collection of possible future costs is useful on both sides. A single disclosed rival loses line lower-bound strength, while two compatible rivals regain at least $5/24$ bits per byte in certified rate. Conversely a vector satisfying all rivals at once achieves the square optimum. Test analogous bounds on ordered sensor readings by keeping two possible unseen walks with the same response prefix. Reject a proposed scalar state if the successor inequalities demand conflicting actions. The line gap, exact rates with free pending revisions, nonzero delays and the mixed-width game remain open.

[Protocol](fiftyfive/motion_plan.md) · [independent tests](../test_composition55_motiondelay.py)

