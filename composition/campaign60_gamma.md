# LX · Spending a radius twice

[Study record](sixty/gamma.md) · [LIX local clock](campaign59_clock.md) · [Geometry](campaign58_encounters.md) · [Noise and position updates](campaign60_cap.md) · [Finite controls](sixty/gamma.py) · [Evidence](../artifacts/campaign60/gamma.json)

**A repeated physical scale and a repeated report cost different powers.** For the original time-three clock, give each block of $X^{1/16}$ successive children a common radial scale. A local message of about $(\log_2 X)/20$ bits costs search exponent $144082/164605$. Allow one extra directory read from the first child, at the child's own bit rate. The exponent drops to $1107359/1316840$. If all the physical scales are revealed, the exponent is still $128231/156338$, strictly above the fully disclosed independent value $58113/78169$.

The experiments below keep the actual seven-dimensional search. They charge time if the sender chooses a wait, charge acquisition of each message and use the physical gradient tests. The results are distributional arguments for the specific inputs. The finite archive checks exponent balances and slot collisions. It does not construct an asymptotically large instance of the source paper.

## The block law

Use [the deterministic family](campaign58_encounters.md#2-deterministic-audit), $b=11/14$, $h=b+14^{-3}$, $l=1-h$, $\gamma=bl$, $A=6\gamma-1$. Root duration $S=(c_0\delta/\varepsilon)^2$ with $\delta=1/4096$. At duration $X$ each child has duration $D=X^h$, $R=X^b$, $W=20D^b$, and there are $n=\lfloor X/(D+16R)\rfloor$ children when internal. Keep the signs on the **whole** vectors, fresh independent axial uniform $[1,2]$ and transverse uniform five-ball directions, and the same terminal draw in a child and at its exit in the parent. Only the radial multiplier $T$ of the transverse ball is reassigned.

* Read from the last child backwards. Use blocks of $\lceil X^\sigma\rceil$ entrances with $0\le\sigma\le l$, truncating the earliest block. This caps fresh radii at $\lceil n/\lceil X^\sigma\rceil\rceil$ plus the node's separate terminal. A bounded multiplier on the block length gives the same positive-tail result. Different blocks, terminal draws and nodes have independent radii with $\Pr(T\le t)\asymp t^u$ at zero, $0<u\le5$. This includes the [time-three Gamma clock](campaign58_radial.md) with $u=3$ and the once-selected law with $u=5$. The time-five comparison has the same power as the latter, with different transforms.
* Initially supply one local word of $H_X\asymp X^\alpha$ possible values, $\alpha\ge0$, depending on the immediate radius vector only. Fixed public randomness is allowed. Below we specify when the word can be split across readers, including a timing channel. Success probability is at least half under a deterministic cap on total expenditure. Credit no hidden information in an address choice, a pause, or a fresh radius outside the contract.


For $0\le r\le1$ put
$$
 z=((1-h)r-\sigma)_+,\qquad
 a=\min(\gamma,z/u),\qquad
 P(r)=6\gamma-5a+(ua-\alpha)_+ .
$$
There is exactly one $r=\min(1,P(r))$ since $P$ is continuous nonincreasing. The cost is $\Theta(S^r)$ unless $P(1)=1$. At equality it is
$$
 \Theta(S/L^\omega),\qquad
 \omega=\begin{cases}
 5/u-1 & H_X=1,\\
 5/u & H_X\ge2 ,
 \end{cases}
$$
where $L\asymp\log\log S$ counts internal levels. Use the specified alphabet case eventually. A fixed sufficiently large base threshold is chosen before the asymptotic limit. The result holds under the [adversarial error condition](campaign60_cap.md) $e\le c\varepsilon$ for any fixed $c<1$. Exact replies remain available to prove necessity.

For full disclosure take $\alpha=l$ in the formula. Its critical case $l-\sigma=uA/5$ separates sublinear powers from the linear region even with unlimited information. At $u=3$ **without** disclosure, the critical width is instead $l-3A/2$. Exactly there a single flag improves $S/L^{2/3}$ to $S/L^{5/3}$. At $u=5$, for widths with $l-\sigma>A$, the critical message rate is $\alpha=A$. No power of a logarithm of $S$ enters that answer.

## A suffix of whole or partial blocks

When $r<1$, put $k=lr$. Then $z=k-\sigma>0$ and $0<ua\le z$. Mark blocks with radius at most $C X^{-a}$. Take **only the last entrance** of each block as its candidate. Give the distance to the first mark in blocks modulo $H_X$, breaking absence by a fixed symbol. Scan this residue from the end. Use the [signed mesh and physical probes](campaign59_precision.md#a-grid-with-a-reliable-angular-measurement) for each trial, then process the successful suffix, falling back to traversal if needed.

If $J$ is the waiting time in blocks capped at their number, $\mathbb E J=O(C^{-u}X^{ua})$ for fixed sufficiently large $C$ and large $X$. Each grid costs $O(X^{6\gamma-5a})$, since $a\le\gamma$. There are at most $1+J/H_X$ trials, so the grid exponent is $P(r)$. At most $1+J\lceil X^\sigma\rceil$ children require service. Its expectation is below $X^k/2$ eventually by choosing $C$ large. Count the entire suffix dictated by the latent marks even if an earlier test already succeeds. This bound is independent of the child's own data and does not rely on an uncorrelated observed hit. The mean recursive coefficient contracts since $k+hr=r$. Gap costs $O((1+\log X)X^k)$ fit. The usual cap at a fixed multiple of the mean gives the required probability.

For $P(1)>1$ use full traversal. For equality let $\nu=l-\sigma>0$ and $j$ be the remaining height. Then $a=\nu/u<\gamma$. Among blocks in the last half use $T\le C(jX^\nu)^{-1/u}$. The event that any qualifies has probability between constant multiples of $C^u/j$ at large $j$. When at least two messages are available, reserve an absence signal. On occurrence use the other names as residues. A successful announcement costs $O_C(Xj^{-5/u})$ including the axial term by the strict margin $\gamma+\nu<1$. On absence omit the grid. When only one name exists scan all these candidates at the indicated radius without an announcement. Divide mean cost by $X$. For either mode the recurrence has the form
$$
 B_j\le (1-K/j) B_{j-1}+C_K j^{-1-\omega}
$$
with $K>\omega$ by increasing $C$. The saved half on occurrence finances the contraction. Bounded levels and gap terms are harmless, since $X$ grows faster than geometrically in $j$. This proves the claimed logarithmic factors.


## Where the old lower proof needs repair

We spell out the change to the [chronological stride argument](campaign58_stride.md#why-the-simulated-candidate-stays-valid). Keep the original dated inputs, advancing through the later child for a later-stage hit and through the current child for a connection hit. The final proposed output is scanned too. Pick one root stride $d_0$ and round each advance to the next block start of selected leaves. With $N$ such leaves, if expected exceptional advances cover at most $N/4$, half-success costs at least $N/(8d_0)-1$. Use $m=\lfloor4X^k\rfloor$ trailing children at each large node and $d_0=\lceil K4^L\rceil$ for $r<1$, giving $N/d_0\gtrsim S^r$. Otherwise use all children and $d_0=\lceil K L^\omega\rceil$ at equality or a large constant for the strict linear case.

At a potential start simulate the candidate from its dated past as in [LIX](campaign59_clock.md#necessity-with-future-messages-already-public). For a charge at one node freeze all other radii and public randomness, leaving independent directions and axial draws. Replace all answers that may depend on the node's vector by fixed guesses. **Never condition on arrival, a hit or the guessed word being correct.** In particular other radial streams can be fixed even if their directions will only be exposed at a later date. A true hit outside the available history would have crossed the proposed start, justifying the missed-hit simulation.

For known scales a later-stage charge per start is bounded by
$$
 C\min\left(X^{-\gamma}, X^{-6\gamma}(T_i^{-5}+T_{i+1}^{-5})\right)
$$
with the terminal scale used at the end. This is the [two-endpoint calculation](campaign58_encounters.md#3-the-conditional-encounter-estimate) after conditioning on the longitudinal draws for the interpolation fraction. A common radial label leaves fresh ball draws at both ends. The connection bound uses $X^{-6\gamma}+X^{-B}$ times a cutoff to the negative fifth power, $B=b-1/2+5(bh-1/2)>h+5/100$. We can disclose all scales for this part. Exclude only the two scales at the target child's connection below $c X^{-1/100}$. Their exclusion probabilities and charges sum to a small constant as in LIX.

### The dated block

The new difficulty is a candidate hitting **later in a block whose scale is already known**. Consider a fixed target leaf. A skip from the pointer to a later stage in its own block must contain the target in that same block. Both endpoint scales then belong to the target block, the next one or the terminal. Exclude these at $X^{-\eta}$ with fixed $0<5\eta<6\gamma-1$. There are at most a constant times $\lceil X^\sigma\rceil X^h\le C X$ possible starts there. Even on disclosing all radii this costs at most
$$
 C\big(X^{-u\eta}+X^{1-6\gamma+5\eta}\big)
$$
per target and ancestor. The depth sum is uniformly small with a large base threshold. This step is essential. Treating every subsequent member of a block as fresh would invalidate the conditional tail calculation.

All other later-stage charges are to blocks strictly after the pointer's block. A candidate with the local reports fixed has seen no primitive of either such endpoint block. Truncate once per block. The number of relevant scales, including a partial first block and terminal, is $O(X^z+1)$.


### Charge for the remaining opportunities

For $r<1$, when $a=z/u<\gamma$, truncate at $\tau=c(5/4)^{-j}X^{-a}$ where now $j$ counts depth **from the root**. Exclusion probability at the node for a target is $O(c^u(5/4)^{-ju})$. For $u<5$ the per-start bound on the remainder is
$$
 C X^{-6\gamma}\min(\tau^{-5}, H_X\tau^{u-5}).
$$
The first option discloses all radii. The second sums over guesses before averaging the two still-fresh block draws, possibly equal. The power is $-P(r)=-r$. The depth multiplier is summable against the $O(K^{-1}4^{-j} X^r)$ starts when skipping is enabled. If $a=\gamma$ use the smaller of the public axial bound and $O(H_X X^{-(1+u)\gamma})$ by direct concentration. This saturation cannot occur for $u=5$. The full-disclosure branch also works at five with $a=z/u$. For the strict linear case take $\tau=X^{-z/u-\eta'}$ at $r=1$ with a sufficiently small $\eta'>0$. The power margin absorbs the cutoff loss. At five a logarithmic truncated moment fits this strict margin.

At equality truncate at $\tau=c (LX^\nu)^{-1/u}$. Exclusions now cost $O(c^u/L)$ per ancestor.

1. With the public branch active, a later stage can skip at most $X$ leaves. Its expected charge per proposed start at this ancestor is bounded by $C X^{1-6\gamma}\tau^{-5}$ times the eligible time indicator averaged on the good event. This is $O_c(L^{5/u})$ before that indicator. Across all ancestors an actual candidate can be time-eligible at only one, so sum by start. The public disclosure series is common to the chain and the [time-indicator proof](campaign58_stride.md#the-exact-loss-at-the-critical-radius-power) applies.
2. With the guessing branch active and $u<5$, the truncated moment charge per start after multiplying by $X$ is $O_c(L^{5/u-1})$. With exactly one word the common time indicator again avoids an extra factor of $L$. With more than one word simply sum the charge over $L$ levels. This is the loss of that saving under the different disclosure contract.

3. At five in the guessing branch use [the predictable allocation inequality](campaign59_clock.md#the-selected-law-at-transverse-power-five). For each guess allocate the two half-weights of an eligible later stage to its two **blocks**, adding them even when both refer to the same block. Each contribution depends only on blocks strictly earlier than the one receiving it. The total on each path is at most one. For each block $V=T^{-5}$ still has tail $O(1/t)$. Thus equation (2) there bounds the expected skipped fraction at the node by
$$
 C M_X X^{-6\gamma} B_0\,\mathbb E p_{\rm actual}
       +C' H_X/B_0,\qquad M_X=2N_X/d_0 ,
$$
where $N_X$ counts selected leaves in the node and $p$ is the fraction of eligible starts. When $r<1$ take $B_0=\sqrt K(4/3)^j X^\alpha$ since $r=6\gamma-\alpha$. At equality use $B_0=\xi d_0 X^A$, $d_0=\lceil KL\rceil$ and $\alpha=A$. After weighting by $N_X$ the first terms sum to $O(\xi N)$ by the **actual** common time indicators. The second terms sum to $O(N/(\xi K))$. The hypotheses on $B_0$ hold after enlarging the base threshold, since the number of blocks is no larger than the number of addresses. Choose $\xi$ small then $K$ large.

These estimates give the required bound on expected advances. They use independent fresh directions, including at the scale-five boundary. Reusing the same point would invalidate the two-endpoint and dated-block steps.


## Who can lend a slot?

For a given node, fix all other radial vectors. Count the number of possible report sequences when just its vector changes. A sufficient bound for the lower proof is the product of capacities of all **distinct** slots it can influence. A tighter bound works if fewer sequences are possible. Even if the same slot sees a neighbouring vector, the fixed list of guesses no longer depends on the local radii. Eligibility weights in the five-power proof can be formed conditional on the other radii and averaged afterwards. The chronology still uses fresh axial and directional draws.

A controller limited to reading one of two affected slots, **including any reads by other parts of its strategy**, need only be simulated with the larger number of possible replies. Before the first such read its address is determined by the simulation. Substitute the next guessed answer on demand and stop a simulation that would exceed the allowed count. Similarly, a bounded adaptive tree of local reads uses at most the product of the upper bounds on successive reply alphabets, padding halt paths. Repeating a known answer adds no capacity. In the case with only one possible reply this presumes the date is public or determined by the controller. A server-selected date must itself be counted.

### An exact gain from the first child

Give each node one directory slot of size $\asymp X^\alpha$. Each slot sees its own vector. Only the slot of the **first** child may also see the parent vector. Use the same rule recursively. With at most one affected slot read per vector the exponent is the block law with $\alpha$, attainable by using the local slot only. With permission to read both, the sharp replacement is
$$
 \alpha\ \longmapsto\ (1+h)\alpha.
$$
The lower bound follows from the capacity argument. For a fixed finite alphabet the critical distinction is still whether a flag is available.

For the upper bound split the parent's block residue over its slot and the first child's, by mixed radix. Dedicate that child's slot to its parent. If the first child is actually entered, traverse its subtree with no directory reads. For $r<1$, reaching it by the suffix construction requires absence of marks outside its block, of probability at most $\exp(-c X^{l-\sigma-ua})$ since $ua\le lr-\sigma$. The resulting $O(D)$ charge is negligible. At criticality even an unconditional $O(D)$ fits into the recurrence because $D/X=X^{-l}$. Near the bottom traverse entirely. This gives a matching implementation. The entries may overlap, but the construction can assign ownership in advance. If a parent and its first child both had to issue full separate reports before any traversal, two independent words of sizes $H_X H_D$ and $H_D$ could not both be determined by the two slots. This is a timing constraint on when the first child needs a reader.

### An exact gain on the critical boundary for neighbouring siblings

Give each consecutive pair of siblings a shared slot of size $\asymp X^\alpha$ using the common child duration $X$. Each sibling reads at most its two adjacent slots. First take a circular row of at least three. If $P(1)=1$ at **rate $2\alpha$**, $\alpha>0$, the product bound is attained for the original and selected clocks. In particular with $u=5$, $l-\sigma>A$, setting $\alpha=A/2$ gives $\Theta(S/L)$ even though one slot alone gives a linear bill.

Use the critical announcement rule. A node is provisionally active when the mark exists among its last-half blocks. Keep it only when **neither neighbour** is active. The retained probability is $p(1-p)^2$ for $p\asymp C^u/j$. Thus for large $j$ the saved-fraction coefficient can still be made as large as required. Split the residue over the two incident slots and include a side flag or an unused code. Adjacent owners never write the same slot. A discarded node receives no false activation. One-bit tags cost a constant factor in alphabet size. For an open row, traverse the two ends without advice to avoid needing outside slots. The extra fraction in the parent is $O(X_{\rm parent}^{-l})$. At the single root traverse all children, losing just one level.

The nominal suffixes for an entire level are determined before exposing **any** of its children's own radii. Even if tested paths terminate early, charging the full nominal suffix bounds the expense. Thus linearity of expectation on that level suffices despite dependence among sibling activation decisions. The [finite check](sixty/gamma.py) verifies the slot rule for all streams on rings of three through six nodes with up to four residues. At fixed multiplicity $k$ of provisional activations there are $n\binom{n-3}{k-1}4^k$ surviving writes counted by their owners. Away from the sparse critical boundary a constant fraction of collisions can matter. No matching product bound is asserted there for a row of siblings.


## Time, misses and reacquisition

Let a local answer have $H_X$ words and an independently assignable delay from $0,\ldots,\lfloor X^\beta\rfloor-1$. The controller can observe the time and pays the actual delay in addition to a unit per lookup and the fixed-length bits used. The lower proof counts the word and time together. The upper rule splits a single block index across them. Thus **the rates add** until the full-disclosure power is reached. The controller need never use more than $O(X^{ua})$ time bins, plus a possible absence tag, and $ua\le lr<r$. At criticality this cost also fits on absence, since $X^l=o(X/j^m)$ for each fixed $m$. Count the actual wait even if its bits could be encoded more cheaply. If the waiting time were fixed by the controller there would be no such gain. These are costs of reading a prepared directory on demand. A physical prepublication bill for every entry is still linear as in [LIX](campaign59_clock.md#what-counts-as-one-bit).

A portion of that same word may first be released **after a miss**. Test a genuine mesh point of the last child at its entrance. On acceptance process that child and the final gap. On rejection use the newly released residue and the ordinary scan, retaining the option to try the rest of that same grid. No inference that the whole child is absent follows from a point miss. If the contract needs a certified failed *grid*, use the last-child grid with transverse threshold $X^{-\gamma}$. At $O(X^\gamma)$ it fits the power budget, even in the linear critical estimates. Each true qualifying entrance must be accepted. If the grid succeeded, there is no need to read the withheld part. The lower bound had already disclosed the whole word, so the order is unchanged. Forcing a complete unit-radius grid before disclosure would instead cost $\Theta(X^{6\gamma})$ on its own. The cost of the gate must be specified.

This uses at most two contributing directory slots in the parent and sibling models, or one local answer with a delayed part and one wait in the timed model. The [position proof](campaign60_cap.md) needs only one fresh position correction on the traversed segment in each crossed gap, plus the old acquisition probes at a purchased entrance. No second update **at arrival** is needed. The guessing bounds continue to allow the controller every query including failed ones. A budget permitting only finitely many position corrections on the entire tree is a different constraint.


## Checks at the ends of the law

* For a fresh atom at zero with positive probability, bounded block lengths still cost $\Theta(S^\gamma)$ even without messages. The number of tested blocks before zero has bounded mean, so use the $X^\gamma$ grid and a bounded expected suffix. This also handles growing widths $\sigma<l\gamma$ because the expected suffix charge is $O(X^{\sigma+h\gamma})$. If the scale is identically zero the last child always suffices for every width. The axial-only chronological lower proof is unchanged. A genuine mixture with longer correlated blocks is outside the positive-power formula. A last long block containing no atom can obstruct the bounded-suffix argument.
* A common positive radius for the whole tree costs $\Theta(S)$ even when disclosed. Exclude a fixed lower tail with arbitrarily small probability, then use the strict concentration margins in [LVIII](campaign58_stride.md). The same holds for one positive draw per node reused across all its entrances, by the $\sigma=l$ calculation. For a common zero-or-positive draw a prior mass strictly greater than half at zero already allows the axial-only cost for half-success, by choosing a sufficiently large cap on the zero branch.
* Retaining the four uniform coordinates with the independent dimension-0.99 Cantor draw preserves the earlier linear bound under advice independent of those coordinates. The two strict powers $5.99\gamma>1$ and $b-1/2+4.99(bh-1/2)>h$ give the same summable charges. Revealing digits of that draw or reusing its direction would alter the geometric hypotheses.

Rerun `python -B -m composition.sixty.gamma --out /tmp/gamma.json`. To test the unresolved sibling regime, keep two genuine neighbours with independent private suffixes and condition on their simultaneous demand. Determine how much of one address can be reconstructed from the other's dated hits. Charging a shared slot twice is a valid necessity bound and can overstate how much information can be delivered.
