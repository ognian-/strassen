# LIX · How many bits of an address buy a faster search?

[Forecast](fiftynine/clock.md) · [Calculations](fiftynine/clock.py) · [Record](../artifacts/campaign59/clock.json) · [Checks](../test_composition59_clock.py) · [Stability](campaign59_precision.md) · [Earlier hidden and public experiments](campaign58_stride.md)

A location can be worth much more than a precise description of what is there. In the original time-three experiment a sender can reveal **just the remainder of a position**, with no radius attached. Each additional power of two in the number of possible remainders reduces the required searching. There is a sharp point beyond which even announcing every exact radius before the first query cannot improve the order.

These are results for a specified random input to the recursive family in [Zhou, Liu and Suzuki, v1, §4 and Appendix D](https://arxiv.org/pdf/2612.39689v1). Their worst-case theorem concerns a different quantifier. We use the [support checks, dates and normalization](campaign58_encounters.md) and [shorter chronological rule](campaign58_stride.md#a-shorter-progress-rule). The partial disclosure and noise arguments here are deductions for this project.

## Contract and result

Keep $d=7$, smoothness parameter one, $S=(c_0\delta/\varepsilon)^2$, $\delta=1/4096$, fixed sufficiently large base threshold and
\[
 b=11/14,\quad h=b+14^{-3},\quad \gamma=b(1-h),\quad A=6\gamma-1=163/19208 .
\]
In each node of duration $X$, $D=X^h$, $R=X^b$, $W=20D^b$, $n=\lfloor X/(D+16R)\rfloor$ children when internal. A primitive location has the prescribed sign, scale, a uniform axial draw on $[1,2]$ and a transverse uniform five-ball draw multiplied by $T$. Primitive draws are independent, with the shared child exit counted once. Suppose $\Pr(T\le t)\asymp t^u$ at zero, $0\le u\le5$. This includes the [Gamma clock](campaign58_radial.md) at time three before and after one selection, with $u=3,5$ respectively.

For each internal node give the controller one message with $H_X\asymp X^\alpha$ possible values, $\alpha\ge0$. It can depend arbitrarily on that node's immediate entrance radii, even its own terminal radius, with public independent randomness. The separate child terminal radius belongs to the child. No overlapping messages, hidden side information in timing, ball directions or interval coordinates enter the encoder. Giving all messages at the root and giving a node its message only on reaching its entrance have the same optimal **query order**. A run must have a fixed cap and reach true gradient norm below $\varepsilon$ with probability at least half over the draws and independent seed. The proof allows values alongside gradients for necessity. Gradients alone suffice for attainment.

**Original clock.** For $u=3$ the query order is $\Theta(S^r)$ with
\[
 r=\max\left\{\frac{58113}{78169},\frac{3(6\gamma-\alpha)}{5(1-h)+3h}\right\}.
\]
It starts at $58113/65842$ and reaches its floor at $\alpha_0=(1-h)58113/78169$. Thus $\alpha_0\log_2 X+O(1)$ bits suffice at each entered node. Any strictly smaller coefficient in the uniform local budget costs a power. A fixed number of bits for the whole node leaves the original power unchanged.

**Once selected.** For $u=5$ the answer changes at a much smaller rate. With $L$ the number of internal levels, $L\asymp\log\log S$,
\[
 \begin{array}{c|c}
 \alpha<A & \Theta(S)\\
 \alpha=A & \Theta(S/L)\\
 \alpha>A & \Theta(S^{\max(19371/23317,\ 6\gamma-\alpha)}).
 \end{array}
\]
The borderline in the transverse dimension requires the separate argument below. Direct integration of $T^{-5}$ would lose a logarithm.

**Other powers.** For $u>0$ define
\[
 a(r)=\min(\gamma,(1-h)r/u),\qquad
 P(r)=6\gamma-5a(r)+(u a(r)-\alpha)_+ .
\]
Take the unique solution of $r=\min(1,P(r))$. The right side is continuous, nonincreasing and at least $\gamma$. For $u=0$ take $r=\gamma$. The cost is $\Theta(S^r)$ except when $P(1)=1$. There it is
\[
 \Theta(S/L^\omega),\qquad
 \omega=\begin{cases}
 5/u-1 & H_X=1,\\
 5/u & H_X\ge2.
 \end{cases}
\]
Use either condition eventually at every large node. In particular at $u=20545/4272$ **a single flag per node saves a whole factor $L$**, despite changing no power of $S$. The first case reproduces the [hidden threshold](campaign58_stride.md#the-exact-loss-at-the-critical-radius-power). A schedule alternating between one and two names at that threshold is outside the dichotomy.

## Attainment by a residue

For $r<1$ put $k=(1-h)r$, $a=a(r)$, with $a=\gamma$ for an atom. Mark each entrance with $T\le C X^{-a}$. Starting from the end, give the distance to the first mark modulo $H_X$, or zero on failure. Try that residue class in reverse order. A trial uses a grid of transverse radius $C X^{-a}$ in normalized coordinates and normalized mesh proportional to $W/R$. Its bill is
\[
 O(X^\gamma+X^{6\gamma-5a}).
\]
Stop on the first detected entrance, which can be more recent than the one the sender knew. Process the suffix from there, including gaps. If all trials miss, take the initial gap and process all children. The [robust readings](campaign59_precision.md) suffice whenever a mark is tested.

Write $J$ for the number of children through the first mark, capped at $n$. Geometric tails give $\mathbb E J\le C' C^{-u} X^{ua}$ for $u>0$, and $O(1)$ for an atom. Even without a failure symbol the number of trials is at most $1+J/H_X$. The expected local bill is $O(X^{P(r)})$, including $O(1+\log X)$ per gap since $ua\le k<r$. The mean number of children processed is at most $X^k/2$ eventually, choosing $C$ large in the equality case. Each such child costs at most a constant times $X^{hr}$ in mean by induction. Even a correlated spurious detection can only remove children from the enclosing suffix defined by marks. **Use that envelope**, independent of the children's own primitive data, in the recurrence. Bounded levels take full traversal. Capping the mean estimate at four times its bound gives success at least three quarters.

For $P(1)>1$ use ordinary descent or full traversal. For equality with an available flag use **only the last half** and mark at
\[
 t=C(j n)^{-1/u}
\]
where $j$ is the remaining number of levels. Reserve one message for absence and use the others as residues. For all large $j$ the probability of at least one mark is between constant multiples of $C^u/j$. A successful announcement costs at most $O_C(X j^{-5/u})$ in grids, since $\alpha\le A<1-h$, $P(1)=1$ and the axial term fits. On absence buy no grid. On a mark serve at most half the children. The mean grid cost is therefore $O_C(X j^{-1-5/u})$, and gap and bit bills fit this as well. Choose $C$ so the expected fraction traversed is at most $1-K/j$ with $K>5/u$. The recursion on mean cost divided by $X$ is at most
\[
 B_j\le (1-K/j)B_{j-1}+C_K j^{-1-5/u}.
\]
Multiplying out, or using induction with a large constant, gives $O(j^{-5/u})$. With exactly one name the [previous critical construction](campaign58_encounters.md) applies. It has to pay for testing even when no mark exists.

An alternative at the original floor takes the index of the smallest radius among the last $\lfloor X^{(1-h)r}/4\rfloor$ children. No scale need accompany that index. Double the grid radius from one mesh up to the unit radius until a hit. Beyond the initial mesh the costs increase geometrically. The fifth moment of the minimum of $m$ radii is $O(m^{-5/3})$ by integration of $\exp(-c m t^3)$. This gives the same order. Announcing the dyadic size as well makes no further change.

## Necessity with future messages already public

Here are details because a cap on the number of possible names is much weaker than a pointwise cap on conditional concentration. A rare name may certify a very rare event.

Use the [selected chronological leaves and block starts](campaign58_stride.md#why-the-simulated-candidate-stays-valid). Retain a suffix at each node, take stride $d$ once at the root and count skipped leaves by the shortened stage and connection rules. A hit at a later stage advances through that child. A current connection advances through the current child. A successful output is scanned last. The ordinary advance is less than $2d$ per scan. If the expected skipped count is at most $N/4$ out of $N$ selected leaves, the cap is at least $N/(8d)-1$.

At any potential block start simulate the candidate from its dated past and the entire disclosure. Prior hits needing unknown draws would already have crossed that start. Simulate misses in those cases. The candidate agrees whenever actually reached. At the ancestor being charged, **replace just its message by each possible name in turn**. Other messages use disjoint radii. For each fixed name the resulting candidate depends on no later local radius. This remains true under separate truncations of those radii. We never condition on reaching a start or on the guessed name being right. At most one later stage at this node is time-eligible per guess.

For a stage at child $i$ and fixed radii the [one-candidate bound](campaign58_encounters.md#one-candidate) is at most
\[
 C X^{-6\gamma}(T_i^{-5}+T_{i+1}^{-5}).
\]
Use the terminal draw for $i+1=n+1$. The waiting and travel estimates can hold the child's own terminal displacement fixed, using the translated entrance for the first endpoint. In travel the interpolation coefficient is fixed by the longitudinal draws. This explains why a second message alphabet is unnecessary. The axial-only bound is $C X^{-\gamma}$. At a connection the two involved radii may both be announced. For positive $u$ exclude either below $cX^{-1/100}$ just for the child of the target leaf. The remaining charge per candidate is at most
\[
 Cc^{-5}X^{5/100}(X^{-6\gamma}+X^{-B}),\qquad
 B=b-1/2+5(bh-1/2)>h+5/100 .
\]
The exclusions sum as $O(c^u\sum_j X_j^{-u/100})$. Candidate counts there use the child's leaf count, at most $X^h$, so all these charges can be made small. At $u=0$ keep only the longitudinal bounds as in [the atom proof](campaign58_stride.md#connection-hits).

### Below transverse power five

For $r<1$ use the [same stride estimate](campaign58_stride.md#a-constant-factor-lower-bound-below-the-threshold) with $m=\lfloor4 X^k\rfloor$, $k=(1-h)r$, $d=\lceil K4^L\rceil$. At depth $j$, the number of candidate starts for a target is at most $2K^{-1}4^{-j}X^r$ whenever a stage skip is enabled. Also $N/d\gtrsim S^r$.

If $a=k/u\le\gamma$, exclude radii below $\tau=c(5/4)^{-j} X^{-a}$ on the $m$ entrances and terminal, once per target and ancestor. The excluded probability is at most $C c^u(5/4)^{-ju}$. On the remainder either condition on all radii, or try all messages and average the still hidden draws above the cutoff. The better stage charge per start is
\[
 C X^{-6\gamma}\min(\tau^{-5}, H_X\tau^{u-5}).
\]
Indeed integrating the tail bound gives the second moment factor $\mathbb E[T^{-5}\mid T>\tau]=O(\tau^{u-5})$ for $u<5$. The power in the charge is exactly $-P(r)=-r$. The remaining depth factor is summable since $(5/4)^5<4$. If $a=\gamma$ use the better of the public axial bound and $H_X$ times the hidden small-ball bound $C X^{-(1+u)\gamma}$ without any cutoff, again giving $-r$. This includes the atom.

At $r=1$ keep all children. If $P(1)>1$, choose $\tau=c X^{-(1-h)/u-\eta}$ with a sufficiently small fixed $\eta>0$. Both exclusion and stage sums have a strict power margin. A constant stride suffices. If $P(1)=1$ choose $\tau=c(L X^{1-h})^{-1/u}$ and $d=\lceil K L^{5/u}\rceil$. Exclusion costs $O(c^u/L)$ per ancestor. The guessed-name charge after summing starts costs $O_c(L^{(5-u)/u}/d)$ per ancestor. Summing over $L$ gives the result. For exactly one name use the [sharper common time-indicator argument](campaign58_stride.md#the-exact-loss-at-the-critical-radius-power).

### The selected law at transverse power five

The problem with summing guessed-name probabilities is a borderline infinite expectation. A query cannot put its entire effort at **every** later position. We account for the fraction of available starts actually addressed to each position.

**Estimate for predictable allocations.** Let $V_i\ge0$ have conditional tails $\Pr(V_i>t\mid\mathcal F_{i-1})\le C/t$, with $V_i$ revealed at step $i$ and $a_i\ge0$ chosen before step $i$. Suppose $p=\sum_{i=1}^m a_i\le1$ on every path. For $Y=\sum a_i V_i$ and $B_0\ge 2+\log m$,
\[
 \mathbb E\min(1,(Y/B_0-C_1p)_+)\le C_2/B_0.                 \tag{1}
\]
The two constants depend only on $C$. Here $p$ may itself be random.

To prove this, divide $p>0$ into ranges $q/2<p\le q$ with $q=2^{-l}$, $l\ge0$. Before any contribution that would make total weight exceed $q$, stop that trial. This predictable change leaves all paths in the range intact. For $0<z<1$ truncate each resulting summand at $M=B_0(q+z)$. The probability any was larger is at most $Cq/M$. Conditional means of truncated summands sum pathwise to at most
\[
 C' \sum a_i(1+\log_+(M/a_i))
 \le C'' q(1+\log(m M/q)).
\]
Zero weights cost zero. Use concavity and $M\ge q$. Conditional second moments sum to at most $C' q M$ by integrating $2t$ times the tail. As $M/q=B_0(1+z/q)$ and $\log(1+z/q)\le z/q$, the mean bound is at most $C''' B_0 q+C'' z$. For $B_0$ above a fixed constant take $C_1$ sufficiently large. On the specified range the event $Y/B_0>C_1p+z$ then needs either a truncation or a centered sum exceeding a constant times $M$. The centered differences are orthogonal by conditional expectation. Chebyshev gives probability at most $C'''' q/M$ in total. Integrate over $0<z<1$ and sum $\sum_{l\ge0}2^{-l}\log(1+2^l)<\infty$. The bounded $B_0$ cases follow by increasing $C_2$. This proves (1).

At a fixed node write $N_X$ for its selected leaf count. Only nodes with $N_X\ge d$ matter. Put $M_X=2N_X/d$. This bounds the number of possible starts there. For each guessed name average the indicators of a time-eligible later stage over all randomness except this node's radii. Allocate $1/(2M_X)$ per such candidate to each of the two involved positions. The resulting weights $a_i$ depend only on earlier local radii. Indeed a candidate assigned to position $i$ has a pointer strictly earlier than $i$, and the node's message has been replaced by a constant. Other encoders never see the local sequence. Thus (1) applies to $V_i=T_i^{-5}$. Total weight $p$ is the expected eligible fraction conditional on the radii, for that guess.

Use the actual message after forming all these arrays. If an encoder uses public randomness, condition on that randomness throughout. The expected fraction skipped at the node, given its radii, is at most
\[
       \min(1,C M_X X^{-6\gamma} Y_{\rm actual}).
\]
Here the cap of one applies before averaging over the local radii, since actual skips at a single node are disjoint. For any $B_0$ as above with $M_X X^{-6\gamma} B_0$ bounded by a constant, (1) and the union over guesses give the unconditional bound
\[
 C' M_X X^{-6\gamma} B_0\,\mathbb E p_{\rm actual}
                  + C'' H_X/B_0 .                              \tag{2}
\]
The first term pays for the **actual** eligible starts. Only the excess pays for all possible names.

* For $r<1$, when the public bound is active, the same $\tau^{-5}$ proof as above applies. Otherwise $r=6\gamma-\alpha$ with $\alpha>0$. Use $B_0=\sqrt K (4/3)^j X^\alpha$ and the earlier sparse stride. Both terms in (2) sum to $O(K^{-1/2})$ over levels.
* For $\alpha<A$ use all leaves and a constant sufficiently large $d$. Take $B_0=X^{(A+\alpha)/2}$. Both terms have negative powers of $X$ and sum as required.
* For $\alpha=A$ take all leaves, $d=\lceil K L\rceil$, $B_0=\eta d X^A$ with $\eta>0$ small. The second term sums over levels to $O(1/(\eta K))$. The first is at most $C'\eta\mathbb E p_{\rm actual}$. Multiply each fraction by $N_X$. Since $N_X/M_X=d/2$, the total of $N_X\mathbb E p_{\rm actual}$ over **all** nodes is at most $(d/2)\lceil N/d\rceil$. For the actual messages each candidate has at most one time-eligible later stage on its chain of ancestors. At such a time it is outside the current child. Thus summing the first term costs $O(\eta N)$, with no factor $L$.

Increase the fixed bottom threshold so $B_0\ge2+\log(n+1)$ everywhere. Taking small $\eta$, large $K$, and including connections completes the proof at five.

## Placing the same supply differently

Use the original clock with public labels. At each node give $q=\lfloor X^\nu\rfloor$ children independent private radii for fixed
\[
 3A/5<\nu< (1-h)58113/78169.
\]
Use one common radius for all other addresses, including every terminal draw. Keep the same counts, one-time marginals and multiset of label multiplicities. Only the positions change.

1. Place the $q$ private children **last**. The [public-label theorem](campaign58_stride.md#public-groups-of-radii) gives $\Theta(S^{6\gamma-5\nu/3})$.
2. Place them **first**. Retain the last $n-q$ children at each level. The product of retained fractions stays bounded below since $\sum X^{\nu-(1-h)}$ is uniformly small. Condition the common radius away from zero at a small probability loss. A constant stride now suffices by the strict margins $6\gamma>1$ and $B>h$. This costs $\Theta(S)$.
3. Put the block immediately before the last $\lfloor\rho n\rfloor$ children with fixed $0<\rho<1$. The answer is **$\Theta(S\rho^L)$**. Retaining those last children gives the lower bound by the same calculation with $N\asymp S\rho^L$. Floor losses are summable. For the upper bound enter at the minimum of the block. The mean grid cost is $O(X^{6\gamma-5\nu/3})$. At most $\rho n+q$ children are processed. Divide by $X$ and iterate. Products of the coefficients $\rho+O(X^{\nu-(1-h)})$ are at most a constant times the corresponding powers of $\rho$. The additive powers $X^{-(5\nu/3-A)}$ and $X^{-h}(1+\log X)$ decay faster than geometrically in the remaining level count. Their sum after division by $\rho^L$ is bounded.

In fact for a contiguous block followed by a fraction $\rho_j\in[\rho_{\min},1]$ at each level, the same proof replaces $\rho^L$ by $\prod_j\rho_j$ with any fixed $\rho_{\min}>0$. If all the private children are instead within the last $O(X^k)$ addresses with $k=(1-h)(6\gamma-5\nu/3)$ and a sufficiently small leading constant, the original contracting recursion gives the first price. These regimes need no change of the one-time clock.

## What counts as one bit?

* A fixed finite partition of **each** radius, with cutpoints independent of scale, preserves the hidden order for the independent laws. Conditional on the entire stream of class names the radii are still independent and their upper tail bounds at zero change by at most the reciprocal of the smallest positive class mass. The hidden lower proof uses only those uniform bounds. One can ignore the information for the upper bound.
* A single moving dyadic cut per **child**, within a factor two above the threshold in the residue algorithm with a full address budget, suffices for the public power. Even charging one bit per child examined in reverse order fits the trial bound. The thresholds are ideal predicates on the latent variables. Supplying a new angular or sign measurement requires its own access to the scale. Fresh unpaired Bernoulli hits do not implement these predicates.
* A local name costs $\lceil\log_2 H_X\rceil$ bits in the fixed-length contract. Across actually entered nodes this fits the same expected order, including at the critical recursion. The cutoff on total calls can also cover these bits. Publishing a **physical fixed-width directory** for every internal node first costs $\Theta(S)$ bits when each entry has positive width. The last internal level alone has order $S$ nodes, and the geometric duration sum bounds the total above. Random access to such a prepared directory counts its use separately. Continuous public radii serve as a stronger lower-bound control and are not finite messages.

## Scope

The exact orders are for the local encoder just specified. They do not classify correlated overlapping encoders, variable-length expected advice, information hidden in server delays, arbitrary interleavings of labels or arbitrary dimensions. A shared radius remains linear even when disclosed. Four uniform coordinates times the independent dimension-0.99 Cantor draw have the [previous uniform bound](campaign58_encounters.md) under a message independent of those coordinates. Revealing digits of that draw changes the contract. The source paper supplies the family and its worst-case benchmark. The calculations in [the archive](../artifacts/campaign59/clock.json) check the balances and small residue schedules. They do not instantiate an asymptotically large tree.
