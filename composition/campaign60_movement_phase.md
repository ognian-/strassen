# Buying a zero on the four marked braids

[Movement](campaign60_movement.md) · [Prediction log](sixty/movement.md) · [Code](sixty/movement_phase.py) · [Evidence](../artifacts/campaign60/movement_phase.json) · [Checks](../test_composition60_movement_phase.py) · [LIX calibration, signs and apertures](campaign59_jacobi.md#the-marked-braid-under-a-changing-character)

**Two additional crossings give back information that infinitely many unchanged readings cannot recover.** In [the four 202-crossing knots](campaign59_closures.md#four-short-simultaneous-witnesses), index the written braids $0,1,2,3$ in the published order. At 13 keep the marked normalized Weyl reading and write $q$ for the direction $(q,1)$, with 13 meaning $(1,0)$. Its exponent is

\[
 gQ_i(v),\qquad Q_i(v)=\omega(v,(I-M_i)^{-1}v)/2,\qquad
 g\in\mathbb F_{13}^{\times}.
\]

The ordinary 13-coloring counts agree. Every nonzero direction on each original matrix has $Q_i(v)\ne0$. All these claims use the fixed presentation and frame of LIX. A zero here means exponent zero, hence phase one.

## The return from 17

For a fresh gain on each exposure, an adversary can give **every** nonzero direction the same exponent one. Now take the idea of the two eigenlines at 17 back to 13. Append the common pure suffix $aa$ to the original words, with $a,b$ the positive crossings and capitals their inverses. The new matrices still have common trace. Their regular $Q$ have exactly one zero direction each, in order $3,1,12,10$. Indeed $Q(v)=0$ holds precisely on the invariant lines. A query on any one of these four directions now asks whether that particular braid is present. Three queries suffice. Every one-crossing extension spoils knot closure by parity, and a two-crossing common suffix preserving all four knot closures and regularity can only ask a singleton, its complement or a constant. This last assertion checks all 16 words, retaining inverses. Among the pure squares $BB$ has a singular case.

Allow $AAAA$ instead. The zero sets become
\[
             \{5,7\},\quad\{3,5\},\quad\{1,3\},\quad\{1,12\}.
\]
Directions 3 and 5 give zero indicators $01,11,10,00$. Two fresh exposures now suffice. This is optimal even with feedback since only a binary observation can be forced. Four is the least crossing length of a **single common continuation** permitting depth two. In particular two scalar observations suffice again in a contract with no shared gain whatsoever.

### Exact payment with an independently installed suffix each time

Charge the written crossings of the suffix afresh on each exposure. Every candidate must close to a knot and permit the regular gain formula. The suffix and direction are public actions, independent of which candidate is the actual one. The seven proper binary questions up to complement are all available. Singletons cost two, balanced questions cost four. The three partitions required for the latter are obtained by $(AAbb,1),(AbbA,11),(bbAA,3)$, singling out the pairs $\{2,3\},\{0,2\},\{1,2\}$. An exposure of the original word can be discarded. The lower tests above prove these prices even if much longer words are allowed.

Let $e$ be the number of arbitrary wrong replies allowed and $r$ the number of announced erasures. Write $d=2e+r+1$. The two objectives below each minimize a different total.

| Price | Fixed | Feedback |
|---|---:|---:|
| Readings | $\lceil3d/2\rceil$ | $3e+2+r$ |
| Crossings | $4d+2[d\ \mathrm{odd}]$ | $8e+6+2r$ |

Fixing the schedule requires binary distance $d$ between every pair. Nonzeros can all be set to one before applying the errors, so this is necessary on the actual phase channel. Each question contributes at most four to the sum of the six pair distances. Use the three balanced partitions $\lfloor d/2\rfloor$ times each and two distinct extras when $d$ is odd. For the crossing bound a singleton contributes three for two crossings and a balanced question four for four. Equality at $4d$ requires only singletons, and all their pairwise counts must sum to $d$. Thus $d$ is even at equality. Give each singleton $\lceil d/2\rceil$ copies with one reduced by one when $d$ is odd.

For feedback erase the first $r$ useful requests in the lower test. Repetition attains the same surcharge. On a three-candidate restriction answer by the majority of viable candidates until two survive, then split the remaining lies between those two. The sum of their remaining lie allowances **plus one per live candidate** decreases by at most one per question throughout the majority stage. With two left the total minus one is a lower bound. This gives $3e+2$ readings. On all four candidates use the same majority rule. With three or four viable at least two remain. The sum decreases by at most one per singleton and at most two per balanced question, giving $2(4(e+1)-1)$ crossings. Fixed schedules for $r=0$ attain both separate minima. The checker solves the decision game through six lies independently. The unweighted forecast of a feedback benefit on one wrong reading fails. Two erasures already save four crossings.

## Keeping the original four braids

Now keep the words unchanged. Gains can change at most $s$ times, secretly. A reading includes the trace denominator at its own gain. With
\[
                 D=2s+2e+r+2,
\]
**the least adaptive depth is $D$ exactly when $0\le e\le3$**. At four lies and $s≤3$ and at five lies and $s=0$ the exact price is $D+1$, using [the last decision](campaign60_movement_clashes.md). The [LIX fixed optimum](campaign59_jacobi.md#a-deletion-criterion-and-exact-prices-beyond-the-five-settings) is $D+1$ for $4\le 2e+r\le7$. In particular two lies with no erasures cost six adaptive versus seven fixed at constant gain, and eight versus nine with one hidden gain change.

For the lower bound erase $r$ initially. Any pair can agree on $2s+1$ arbitrary probes, setting the two gains on the first and adjusting one side at a time thereafter. Give each side $e$ further truthful replies while charging lies to the other. The construction respects the same sequence of adaptive actions. It works for every controller. At most one lie was already settled in LIX.

### A finite controller for all change budgets

For two or three lies use just the five directions $0,1,2,4,11$. For any two of these the four ratios of their $Q$ values are distinct. Repeat an erased question. A zero answer is certainly a lie on every surviving hypothesis. Replace it by one for the following algorithm, an operation that can only reduce the number of errors of each candidate.

Treat each reported answer $y$ at $p$ as a possible last **jointly truthful** pivot for each pair of rivals $i,j$. From that point the two predicted answers to $q$ with unchanged gains are $yQ_i(q)/Q_i(p)$ and $yQ_j(q)/Q_j(p)$. Keep the pivot for this pair only while every subsequent answer agrees with exactly one prediction, with at most $e$ misses per side. Choose the first direction in the displayed order where the predictions differ for every retained pair at every pivot. Within the five this just means avoiding every live pivot direction.

Why is a choice always possible? Divide all stored $y$ by the latest answer, update on **all twelve** possible relative next answers, append the new pivot and discard empty groups. This quotient commutes with the transition since every prediction scales by the same unit. From empty, breadth-first closure gives the following exact finite invariants.

| Lies | States | Transitions | Largest number of live pivots |
|---:|---:|---:|---:|
| 2 | 1,987 | 23,844 | 4 |
| 3 | 9,280 | 111,360 | 4 |

For the proof of correctness suppose a transcript explains two rivals. Let $h$ positions be lies on **both** sides. Among $D-r$ replies at least $2s+2+h$ are jointly truthful. Of the intervals between consecutive such replies at most $h$ contain a double lie. Each remaining interval must spend a gain change on at least one side. Otherwise its first pivot remains active until its final query, at which both predictions cannot agree. That requires more than $2s$ changes. Decoding can therefore select the unique candidate admitting the declared allowances. The finite table chooses questions only, without a claim about minimum decoding memory. An earlier attempt to generate all possible controls was stopped to avoid unnecessary storage.

### Why the fourth lie is different

First set $s=r=0$. On a putative optimal depth $2e+2$ take $e+2$ replies from one braid $i$ at constant gain. If any rival $j$ has a repeated ratio $Q_i/Q_j$ in this prefix, choose its gain to match both positions. It has used at most $e$ lies. Let that rival answer the remaining $e$ questions truthfully. Thus every such prefix has to be pairwise ratio-distinct against **each** rival of $i$. Enumerating the fourteen projective directions gives no seven-set for any $i$. This proves failure at every $e\ge5$.

For $e=4$ the numbers of qualifying six-sets in order are $6,3,3,6$. Force answer one on the first question. This is possible for each $i$, and the second direction is still common to all. The only pair contained in at least one qualifying six-set for **every** $i$ is $4,11$. For each of its two orders a small exact game rejects depth ten. The state $Z_k$ contains the 48 possible braid and gain pairs still fitting within $k$ lies. For answer mask $A$ update $Z_k$ to $(Z_k\cap A)\cup Z_{k-1}$, with $Z_{-1}=\emptyset$. Accept once $Z_4$ names at most one braid. Reject if two different braids retain enough lies in sum to cover the time remaining. Otherwise try every direction and require every nonzero reply to win. Each order rejects after 803 distinct states. This lower test needs only answer one on the first query. Restricting every later answer to nonzero only aids the controller. Even a proposed asymmetric pivot rule fails under the original priority, since after five truths from 0 or 2 no sixth setting can protect the oldest against the other while protecting the four younger pivots.

Append $2s$ replies by alternating gain changes on the surviving pair, and prefix $r$ erasures. This transfers every failure to the full budget. Conversely each ratio occurs at most twice among all fourteen directions since equality to a fixed value is one nonzero quadratic equation on the projective line. Thus eleven and thirteen different probes suffice respectively at four and five lies without switches. Repeat erasures. For $s>3$ the exact additional price beyond $D$ at four lies remains between one and two by the LIX cycling bound. The [fixed schedule and last decision](campaign60_movement_clashes.md) settle the first three changes, the full fixed price at $8≤2e+r≤11$ and all fixed prices with a constant gain.

### Costing the physical continuation

For $T_v w=w+\omega(v,w)v$, the determinant identity on the [physical edge](campaign59_jacobi.md#a-genuine-physical-edge-for-the-phase) gives
\[
               \det(I-MT_v^2)=\det(I-M)(1-4Q(v)).
\]
Thus the same geometric comparison can be purchased with actual pure squares and their conjugates. The signed determinant has fixed scale. The phase experiment adds a gain on $Q$ only. Counting every signed Artin word through six crossings, retaining simultaneous knot closures, the first distinguishing **absolute integer** determinant panel of one continuation costs two, with suffix $bb$. For a single signed determinant modulo 13 it costs six, with $abbAbb$ giving $7,12,0,10$. The words giving knot closures are tested by trace parity, equivalently a three-cycle on the endpoints.

If each original phase setting is charged the crossings to realize its positive pure transvection square, the exact cost with $s$ changes and no damage is **$6(s+1)$**. Alternate $bb$ and $abbA$, costing two and four. Their $Q$ rows $(11,5,3,5)$ and $(1,10,10,1)$ separate by ratios. The only two-crossing settings have axes $(1,0),(0,1)$, on both of which braids 1 and 3 coincide. A common transcript for this pair survives until the ratio has changed at least $2s+1$ times. This takes at least $2s+2$ queries, and at least $s+1$ must cost four or more since a costly query touches at most two changes. This argument permits adaptive settings. It prices implementation of the **original** marked query. The earlier zero experiment instead probes the new word after the operation.

## Eight physical links at 17

Keep both markers at the [actual eight cuts](campaign59_jacobi.md#the-held-out-eight-link-return), a hidden common start and both travel senses. Column $2j+a$ means relative offset $j$ and input $a+1$. Compare recovering the forward/reverse label with locating the unique offset at which input one gives zero. Start with one common hidden gain and vary the indicated resource alone.

| Damage | Label fixed / adaptive | Zero offset fixed / adaptive | Fixed label witness | Fixed zero witness |
|---|---:|---:|---|---|
| None | 3 / 3 | 3 / 3 | 0,1,5 | 0,2,6 |
| One change | 5 / 4 | 5 / 4 | 0,1,2,11,7 | 0,1,2,12,6 |
| One erasure | 4 / 4 | 5 / 4 | 0,1,5,9 | 0,1,2,3,6 |
| One lie | 5 / 5 | 6 / 5 | 0,1,5,9,13 | 0,1,2,3,6,12 |

With one change, begin on column 0. For the label, repeat 0 after a zero and go to 2 otherwise. The zero-offset task can stop after a zero. The full continuation is computed by the recursion. Under fresh gains the label still costs eight. Locating the zero costs seven, by querying seven input-one sites. On an all-nonzero transcript with forward word fixed a query can exclude at most one possible location, proving necessity. A witnessed zero and an inferred zero have different deadlines. The initial saturation search was stopped for resource use. The following reduction closes the remaining clean cases.

For feedback keep the 32 histories with 16 gain slots each. At a switch permit any gain for a history still fitting with one fewer switch before intersecting with the response mask. For a lie use the preceding $Z$ recursion. Require every one of the seventeen replies. Only at the root use rotations to set the first offset to zero and gain symmetry to merge nonzero responses. A flag permits repeating the request and a first erasure proves sharpness. For fixed lists test all conflicting histories. Keep their sixteen possible ratios, permitting every ratio on two zeros and none on a single zero. A lie permits two deletions, an erasure one. A switch on each side permits two changes of ratio, realized by alternating which gain moves. With no switches the test is order independent. With switches enumerate ordered words including repetitions. The simultaneous reference control buys one known nonzero pilot and one phase at the same time. It costs two readings for the label under **arbitrary** renewals, since the second physical input at known gain already separates. One cannot work with hidden cut. The analogous panel at 13 uses $(1,0),(1,2)$ on the original words. It costs two readings, or eight crossings with that specific pair.

These exact channels require sufficient resolution. For unit roots with an additive disk error per reading, strict radius below $\sin(\pi/p)$ suffices by nearest-root decoding. This is sharp for the stated common pair at 13 and the known-gain input at 17. Distinct target records can be within one circular residue step in each coordinate, so at equality midpoint reports coincide. It is also sharp for an isolated zero-status test under free gains. For bounded additional angular drift per unit time $\eta$, the sufficient condition after time $t$ is $|t|\eta+\arcsin(\varepsilon)<\pi/p$ for disk radius $\varepsilon<1$ measured from the drifted root. A continuously changing phase error and a new finite-field character are separate models. Without a positive lower bound on sharing, an arbitrary number of attempts on the original 13 panel cannot guarantee learning a stable interval. Under independent uniform fresh units the replies have the same distribution on all four braids. Even an unknown positive chance $\rho$ of a lock per trial leaves the probability $(1-\rho)^n$ of no lock on $n$ trials arbitrarily close to one. Revealing the coin allows a geometric wait of mean $1/\rho$ for a usable pair. The continuation experiment avoids that dependence through the zero locus.

### Exactly when switching is as bad as free rescaling

[Last nonzero reading](sixty/movement_gauge.cpp) · [Policies](sixty/movement_gauge.py) · [All replies](../test_composition60_movement_gauge.py) · [First three changes](../artifacts/campaign60/movement_gauge0.json) · [Three-change locator](../artifacts/campaign60/movement_gauge1.json) · [Saturation tests](../artifacts/campaign60/movement_gauge2.json)

At **four** hidden changes neither decision benefits from the gain anymore, even with feedback. On the way there the two tasks separate.

| Hidden changes, clean | Label fixed / adaptive | Zero offset fixed / adaptive |
|---:|---:|---:|
| 0 | 3 / 3 | 3 / 3 |
| 1 | 5 / 4 | 5 / 4 |
| 2 | 7 / 6 | 6 / 5 |
| 3 | 8 / 7 | 7 / 6 |
| 4 or more | 8 / 8 | 7 / 7 |

Hold the last nonzero column $x$ and its reported value. Write $c_{ij}$ for the physical entry in row $i$, column $j$. Divide the next nonzero answer by the previous one, obtaining $y$. For a survivor with $c_{ij}≠0$ the additional switch cost is exactly
$[c_{ij}≠y c_{ix}]$. A first nonzero is free. A zero answer simply restricts to the rows with zero entry in that column and keeps the previous anchor. Any switching through zero readings can be deferred to the next informative reading, because neither character is constrained there. Thus for each of the 32 histories only its remaining number of changes matters. No table of past unknown gains is needed.

With $d$ readings left store the nested sets $S_u$ of histories with at least $u$ changes left, for $0≤u≤d$. In a nonzero branch write $M$ for the rows agreeing with the ratio, and $Z$ for the zero set. The exact update is

$$
 S'_u=(S_{u+1}∪(S_u∩ M))\setminus Z,\qquad 0≤u<d.
$$

On a zero replace each $S_u$ by $S_u∩Z$. Test every query and require every feasible branch, stopping on a common target or at depth zero. For testing feasibility a ratio that agrees with no current row gives a subset of any nonempty ratio's survivors and can be dropped. The exported policy restores even these branches. Rotate both starts to make the last informative column's offset zero, preserving the sense and translating all zero offsets by the same amount. The two directions of travel require opposite signed updates to the starts. A first column reduces to 0 or 1.

Two further reductions are useful. Rows of $S_d$ already support any nonzero replies in the remaining time. Solve the binary zero game on these rows by minimizing over the sixteen tests and maximizing over the two statuses. Failure here forces failure of the larger continuation, while success suffices when $S_d=S_0$. Only in this binary subproblem merge the two senses of the first label at equal zero offset. Their second input is always nonzero. Finally at one step, a surviving nonzero row with a spare change can imitate any other nonzero row. Otherwise the ordinary gain ratios decide all remaining comparisons. The terminal zero branch still needs its own common target.

The three-switch upper policies have 4,495 and 10,653 reachable nonterminal states, respectively, including every answer. A separate replay computes the signed rotation by indexing the original cuts, and visits every state. At four changes, depth seven fails for the label after 321,680 stored nonterminal positions plus the binary subproblems. Depth six fails for the offset after 6,558 positions. Asking all eight second inputs always determines the label by presence of a zero. Seven first inputs locate the first-input zero, which can be inferred if missed. Monotonicity closes every larger switch count.

For the fixed comparison delete simultaneous zeros on each conflicting pair and accept an exclusive zero immediately. Otherwise the two histories agree exactly when the remaining ratio word changes at most $2s$ times, by alternating the changing side. At two switches the short lists of lengths six and five fail after 1,518,750 and 101,250 trials. One may discard consecutive duplicates and rotate the first request to offset zero. Any shorter winner could be so reduced and then extended to the tested length. The winning lists are $0,1,0,3,15,11,7$ and $0,4,10,2,14,8$. At three or more changes, on seven fixed queries for the label choose a nonzero history of each label, keeping one travel sense. Each query rules out at most one start of each label at this sense. At six queries for the offset at least two starts survive even on the first label alone. The ratios then change at most six times, proving both lower bounds.

## Gated commutators and the sign that survives

Map the [two oriented square loops](context/irreducibility_proofs.md) after tree contraction to $X=aa$, $Y=bb$. This is a declared representation of the loop words. Their commutator has vanishing additive periods and matrix $(13,8;8,5)$. The closures of $XY,YX$ are conjugate. On the common continuations empty, $X,Y,X^{-1},Y^{-1}$ the absolute determinants are respectively $4,8,8,0,0$ on both. Appending $XY$ separates them as $0,16$, the first possible depth in this alphabet. These are links. On the four actual **knots**, appending $[X,Y]$ keeps their endpoint permutations and produces the four signed deficits $2,10,9,12$ modulo 13. Also the first original phase pair now gives $(12,12),(7,9),(10,1),(7,11)$, separating even at common hidden scale. Each new knot determinant measures a closed braid after the operation. Neither the continuation rule nor the displaced phase is intrinsic to the initial unmarked closure.

On the [48 actual meridian assignments](campaign59_jacobi.md#how-long-may-a-signed-comparison-wait) use the positive squares on the first and second active pairs. The braid relation here is on the **elementary** generators. The finite action compares $(1,2,1)$ with $(2,1,2)$ on every frame, and the integral action compares $aba$ with $bab$. For the pure squares the test is instead composition. On frames the substitution for $XY$ applies $Y$ then $X$. On matrices it gives the written product $M(X)M(Y)$. Indeed $M(XYX)=(-3,-4;-2,-3)$ and $M(YXY)=(-3,2;4,-3)$ are different. The commutator changes the directed signature at all 48 assignments, even after forgetting order, for powers one and two. The product $YX$ changes all 48 directed signatures yet changes **none** of the unordered ones. On the initial assignment it swaps $((3,-1),(-1,-1))$ to $((-1,-1),(3,-1))$. All fourth powers collapse. These checks use the measured histories as rows and $BC,CB$ as columns. For the equality request the LIX signed and unordered prices remain $s+4e+2r+2$ fixed and $s+3e+r+2$ with feedback. One erased reply costs two versus one extra and a wrong reply four versus three. A live order bit matters for the stronger orientation request. Finite substitution coherence here supplies no general chiral descent.

The return to the search problem is concrete. Losing the reference changes a nonzero phase into a binary zero question. Buying an operation **before** the reading can supply exactly the missing predicate. Next constrain the same physical suffix to be retained until a paid swap, then ask whether the two balanced probes still beat three singleton probes. Reverse by taking the learned two-way split to the moving receiver before the first gain change.
