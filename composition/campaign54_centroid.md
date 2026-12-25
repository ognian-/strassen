# Campaign LIV assessment · Which cut should a computation use?

[Scope](campaign54_plan.md) · [LIII Jones atlas](campaign53_atlas.md) · [LIII incoming histories](campaign53_collatz.md) · [Pilot protocol](liv_pilot/README.md) · [Mean offset experiment](campaign54_bridge.md)

**Include the counted decomposition study across the existing lines and add `primegame` explicitly.** The 24 December handoff `jones-primegame-collatz-centroid.md` has a usable counting theorem. Balancing terminal mass can minimize message width under explicit hypotheses. It can also fail by an arbitrarily large additive amount. A four-step example reverses the order between compressed messages and raw checkpoints.

## The counting contract

Freeze named histories, boundary state, future operations, prices, horizon and identity convention. In each region identify two internal histories only if they have the same legal exterior contexts and answers in every such context. Include costs and obligations visible later. This must hold in **each** argument of a join, with the other arguments fixed. A third child can reject a merge that seemed harmless on the first two. For a common action require a simultaneous intersection over the entire block. That compatibility need not be an equivalence.

Suppose each parent name has a unique production and tuple of child names. Conversely suppose every tuple in an admitted product gives a legal, distinct parent. A fixed production may condition on labels shared across children. Its interior charge is additive with each shared object charged once. Work over an acyclic decomposition or a finite time unfolding. For a production $e$ with child optima $c_i$ and attaining counts $n_i$ put
\[
           c_e=w_e+\sum c_i,\qquad n_e=\prod n_i .
\]
Take the least feasible $c_e$, sum counts over **all** ties, and retain every attaining production. The empty family has infinite price and count zero. The proof is induction. Replacing a child by a cheaper compatible child would improve a parent. Substitutivity permits every optimal replacement. Unique assembly makes the products injective and alternative productions disjoint, and the decomposition of every optimal name gives surjectivity. In a fixed order, consecutive intervals of these counts and mixed radices inside a product give rank and unrank. If two derivations name the same object, impose an owner or deduplicate before using the sum. A unique physical start of a deterministic map supplies one history per length.

For a **single** deterministic message naming $P>0$ distinguishable realizable profiles, fixed-length cost without side information is $\lceil\log_2 P\rceil$ by injection and indexing. Compare the maximum across **proper** regions of a declared chart and minimize over its allowable decompositions. Score the final output separately. Counting an unsplit full transcript as a compulsory message can make all widths equal. Specify atomic pieces, arity, legal separators and what is public before optimizing. Record simultaneous live storage, signed precision, addresses, public tables, scratch, stop, reruns and verification separately. For nonuniform inputs also report expected length. A peak needs a compatible occupancy schedule at the boundary. An isolated minimum peak is generally insufficient.

## A positive theorem and a smallest strict failure

Consider the shortcut Collatz map, $x/2$ for even $x$ and $(3x+1)/2$ for odd $x$. Charge the ordinary odd intermediate separately. A length-$h$ parity word $w$ with $a$ ones gives
\[
  2^h y=3^a x+b_w,\qquad b_{uv}=3^{a_v}b_u+2^{|u|}b_v.
\]
Substitution proves the second formula. Specifying a parity word determines one start residue modulo $2^h$. At each lift by $2^h$ the endpoint changes by the odd integer $3^a$, preserving the old word and reversing the next parity. Starting at length zero proves the claim. It also proves that the affine congruence, with $3^a$ odd, is sufficient. Positivity, bounds, first arrival and deadlines are additional restrictions.

Fix one representative per starting residue and demand the full ordered parity transcript. With no side information, a cut at $k$ has two independently decodable messages of lengths $k$ and $h-k$. All products occur once. Every midpoint minimizes the maximum. More generally, fix arbitrary parity letters and allow all choices on the other positions. The exact widths on each side count **free** positions. For $h=4s$, fixing the first $2s$ makes the equal split cost $2s$ while the split at $3s$ costs $s$. Both cuts have one temporal interface.

Take $s=1$, starts $2,6,10,14$ and the fixed prefix `01`. The four words are `0101`, `0110`, `0100` and `0111`. Here is the full [comparison](../artifacts/campaign54_pilot/centers.json).

| Cut after shortcut | Left/right classes | Largest message | Largest literal checkpoint | Unsigned checkpoint bits | Both messages plus checkpoint |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | 1, 4 | 2 | 7 | 3 | 5 |
| 2 | 1, 4 | 2 | 11 | 4 | 6 |
| 3 | 2, 2 | 1 | 17 | 5 | 7 |

Four is the smallest horizon at which the **best** cut among size medians can lose in this two-nonempty-block model. At two and three all admissible splits are medians. The last column prices a specific checkpoint policy with separate fixed-width messages and a resident raw state. A dictionary for its four attainable values changes the bill. Replaying a prefix from a paid source can change it again. The word product reconstructs a unique name. Splicing arbitrary **physical** trajectory halves requires equality of their states at the cut.

### Which word data suffice?

For fixed $h,a$, $b_w$ determines the entire word. Its nonzero terms are $2^{i_j}3^{a-j}$ in increasing positions $i_1<\cdots<i_a$ indexed from zero. The lowest set bit gives $i_1$, then subtract that term and repeat. This requires $\lceil\log_2\binom ha\rceil$ bits in the worst case when $h,a$ are public and every word is possible. Weight alone already loses `01` against `10`. Offset alone first loses at length five, where `10001` from 5 and `11100` from 23 both give 19. [Enumeration](liv_pilot/centers.py) checks the formula, decoding and every split on complete cylinders through length twelve. On starts 1 through 7 the three obligations for `000` hold in every pair, with deletion witnesses 5, 2 and 4, yet fail together. Adding start 8 restores their joint intersection.

**For LIV.** Compare cuts by shortcut time, ordinary time, cumulative bit work and actual profile counts. On predecessor trees name a visit by state and depth. Test both $2y$ and a positive odd $(2y-1)/3$ and enforce the chosen residue, first-arrival and cycle rules at every join. Count visits and integers separately. Preserve the ordinary intermediate $3x+1$. The preceding exact parity panels are calibration. The proposed incoming panel has roots 1–32 through depth twelve, with controls on starts through 256 at eight steps and through 4,096 at twelve. Keep harder fixtures and both rival and erasure experiments separate.

Compare the same named histories in the real, complex and 2-adic models. Test whether a small diameter can hide many continuations. Preserve interval proofs, undecided boxes and interpolation dependence. Replace the old upper interval in the handoff by **70, 94, 70**, the three sharp unattained thresholds in [LIII](campaign53_collatz.md#sharp-guards-and-an-independent-finite-certificate) for a prescribed pair, finding some smaller synchronized start, and selecting the smallest. Keep the [minimum certificate](campaign53_guard.md), the 227/192 rejection and the ordinary-step question. A finite tree says nothing decisive about global convergence.

## Jones cuts beyond the two-edit chart

Keep $k=0$ and [LIII's 32 fixed variations](campaign53_atlas.md#what-must-be-retained-for-later-edits). The initial values include $o=u=0$, $c=j$ from 0 to 31, and $a=x=1,n=2,d=0,y=5$. The current readings are public. After the message, an arbitrary legal word of at most $h$ signed unit edits may be requested on the 25 nonparameter coordinates. Return the indicated response or the first illegal step. No later disclosure of the active faces is assumed.

| Horizon | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Distinguishable failure-mask classes | 1 | 2 | 3 | 5 | 9 | 13 | 18 | 23 | 28 | **32** |
| Sign-vector classes | 1 | 2 | 4 | 12 | 24 | 28 | 30 | **32** | 32 | 32 |

The horizon-three mask classes are $\{0\},\{1\},\{2\},\{6\}$ and the rest. Two $u$ increments and one $n$ decrement make $Q_{11}=169-(1+2j)^2$. Thus the extra singleton is visible with no change to $c$. The old pair $2,3$ also separates by $c-1,c-1,u+1$. A two-edit summary can be updated for a **shrinking** horizon, but no deterministic update can maintain that same two-edit service indefinitely from its original three classes.

**Why the enumeration is exhaustive.** Other coordinates can affect other answers but cannot split these starts except via legality of $c$ and the single varying reading
\[
 Q_{11}=V-(x+u(j+\Delta))^2,\qquad
 V=1+\big((a+u^2(u^2-a))^2-1\big)(n+4dy)^2 .
\]
Here $\Delta$ is the net change of $c$. The least cost of a projected endpoint $(a,d,n,u,x,y)$ is its $\ell^1$ distance $B$ to the start, by monotone moves. For $u=0$ the value ignores $j$. For $u>0$ it decreases strictly on legal final values of $c$.

* A zero at final $c=t\ge0$ singles out start $j$ at cost $B+|t-j|$. An illegal decrement also separates $j$ from all larger starts at cost $j+1$, and the shorter prefixes separate all smaller ones. Hence the mask partition consists of the isolated singletons and one residual class if nonempty.
* Each sign cut between final values $t-1,t$ for $t\ge1$ induces a cut before $j\ge1$ at cost $B+|t-j|$. Include both boundaries at an integer zero. Legality alone costs $j$ at that cut. Sign classes are the resulting intervals.

A detour that goes negative earlier is already covered by the legality costs. Any other detour reaches an endpoint no more cheaply. The [enumeration](liv_pilot/edits.py) checks 17,851 projected endpoints within radius ten, with $u>0$, sufficient to bound every displayed cost exactly. It replays the [distinguishing endpoints](../artifacts/campaign54_pilot/edits.json) through the original 14 equations. All kept endpoints retain $o=0$ and a failed fifth reading. This only tests bounded variation of supplied inputs. It involves no witness discovery or factors.

**For LIV.** Keep both zeros and both near-solutions, the seven historical lifts and all [subsequent improvements](campaign53_atlas.md). Retain the 14 independent real readings, ten versus eleven isolated unit labels, nine versus eleven simultaneous edits and the $7,11$ square. Vary the $6,7,11$ correction. Compare original-label mass, actual gate mass and repeated ports on each cut. Keep auxiliary storage and duplicate computation charged. Price signs, masks, derivatives, exact signed outputs and direct rereads at the measured horizons. Compare printed, balanced and small exact elimination orders using full legal exteriors. Report membership, successful recovery and pointwise evaluation separately. Preserve the degree and nonnegativity questions and the cost of the $u^2+\rho c$ family in both metrics.

## PRIMEGAME, calibrated without a new input search

Use the ordered list in [Conway's FRACTRAN, Theorem 1](https://gwern.net/doc/cs/computable/1987-conway.pdf#page=1), starting at 2. Compare the Jones label $k+2$ with the exponent of an observed output. The first common label is 2. This labels a single event and supplies no identification of solution fibres or running times.

**Sharp universal common cap.** On the ten specified nonnegative registers, every requirement and every one-step decrease is at most one. For a known remaining horizon $h\ge1$, the clipped profile $\min(r_j,h)$ determines the next $h$ rule names. The profile $\min(r_j,h+1)$ determines those names and all arrival times at positive powers of two. Below the cap we know the coordinate exactly. At or above it every current requirement on it passes and the next value is still at least the next cap. This preserves priorities and permits a deterministic update with one less step remaining. For the event service the last cap is one, sufficient to read zero versus positive. This sharpens the proposed $h+2$ bound.

These caps are least among **one common threshold for all registers over all register starts**. For rules, $2^{h-1}$ and $2^h$ agree at cap $h-1$. The first $h-1$ multiplications use rule 12, then only the second can keep using it. For events take $4\cdot17^h$ and $4\cdot17^{h+1}$. They agree at cap $h$ and take rule 9 throughout, but only the first arrives at 4 at step $h$. No finite cap suffices for arbitrary exact exponents, already on $2^N\cdot17$ at one step. Retaining the 2-register exactly suffices alongside the event profile.

### Trace and observed quotient

[Two interpreters](liv_pilot/chronology.py) use literal integer transitions and separately written requirement/update lists. They agree on the entire enabled set, first legal rule, state and arrival at every step. The initial states are 2, 15, 825, 725, 1925, 2275 and 425. Rules 5, 11 and 14 are enabled at 825, forcing 5. Excluding the initial 2, the 4,096 steps have arrivals $(19,2),(69,3),(281,5),(710,7),(2375,11),(3893,13)$ as (time, exponent). The largest integer needs 73 bits. A first-enabled scan has 19,976 priority tests. Verifying every enabled set costs more.

A window starting at $i$ owns transitions $i,\ldots,i+h-1$ and arrivals $i+1,\ldots,i+h$. Only complete windows count. The following [class counts](../artifacts/campaign54_pilot/chronology.json) use exact words, including event positions. Joint means rule names and event positions. The last two columns instead fix the same 3,969 start times $0,\ldots,3968$ at every horizon.

| $h$ | Complete | Cap $h+1$ profiles | Rules | Events | Exponents | Joint | Fixed joint | Least common cap for fixed joint |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 4096 | 250 | 14 | 2 | 7 | 15 | 15 | 1 |
| 2 | 4095 | 625 | 23 | 3 | 13 | 25 | 25 | 2 |
| 4 | 4093 | 1860 | 49 | 5 | 25 | 53 | 53 | 4 |
| 8 | 4089 | 3592 | 151 | 9 | 49 | 156 | 156 | 8 |
| 16 | 4081 | 4081 | 565 | 17 | 97 | 567 | 567 | 12 |
| 32 | 4065 | 4065 | 2316 | 33 | 180 | 2316 | 2296 | 13 |
| 64 | 4033 | 4033 | 3964 | 79 | 326 | 3964 | 3900 | 13 |
| 128 | 3969 | 3969 | 3969 | 148 | 582 | 3969 | 3969 | 13 |

On all available windows the joint cap falls from 14 at 64 steps to 13 at 128. On the fixed cohort both are 13. Refinement cannot lower this minimum for nested observations on a fixed set. The 68 support patterns and 35 enabled sets also fail as general summaries. Starts at times 11 and 17 have the same enabled set, then separate on the second rule and event. Times 2,283 and 3,789 share 91 rules. By 92 every start in the fixed cohort has a distinct rule word.

**An obstruction with a common population.** On those same 3,969 starts require rule 1 at offsets 0 and 2, and rule 12 at offset 4. Every pair occurs. The three deletion families have sizes 12, 11 and 454 and include times 15, 67 and 27 respectively. Their triple intersection is empty. With unit prices the best relaxation costs one, with 477 names. This is the earliest endpoint among such triples at distinct offsets on this population. The result uses one fixed prefix. It makes no claim that the triple can never occur later.

## Returning the result to the tree chart

[U32](../../ogi-phylo/publication/U32.md) supplies canonical ownership by including the charged exterior as a leaf, choosing a centroid toward the ancestor on a bisection and ordering branches deterministically. Keep the 19 versus six of 24 fresh closures distinct from 22 after exploratory price grouping. [U33](../../ogi-phylo/publication/U33.md) gives 57, 71, 73 and 73 complete families out of 84 for direction, CENTER, BLOCKS and SELECT at $216Q$. Direction beats CENTER at $6Q$ by 42 to 40. These are historical comparisons within each panel.

The [independent four-tip enumeration](liv_pilot/centers.py) reproduces [S32](../../ogi-phylo/publication/S32-intersections.md) by minimizing over four possible internal states with a charged edge to the fixed ancestor. There are 15 physical trees, ten informative binary columns and fifteen ternary. Of 2,300 triples, 200 have all pairs feasible but miss the joint floor. Sixty involve a binary column and 140 use only ternary columns. All 200 miss by exactly one. On the displayed S32 triple each pair has one witness, the total floor is five, and the optimum six has three distinct names. The [archive](../artifacts/campaign54_pilot/centers.json) gives the trees. The PRIMEGAME triple furnishes a different way to veto a chart that accepts pair decisions as joint decisions.

**Extend the control through U35.** [U34](../../ogi-phylo/publication/U34.md) takes a maximum over lower bounds from exact restricted exteriors. Summing overlapping excess certificates can double-charge a single violation. [U35](../../ogi-phylo/publication/U35.md) reports 83 complete counts in 84 with eight rows at $216Q$, against 77 plain, and 81 under strict exclusion followed by equality despite 83 price proofs. The later partial-profile filter recovered the 38 missing names after paid search in a post-selection experiment. The ninth-row policy spent fewer joins than eight but more recorded CPU. [S35](../../ogi-phylo/publication/S35-positive.md) uses repeated child responses while retaining exceptional children and attachment order. None of these larger timings has been rerun here.

### A second control from the sibling review

The [25 December A36 proposal](../../ogi-phylo/publication/strassen-A36.md#centroid-order-under-a-work-limit) responds to LII, LIII and the four-tip control in this draft. It keeps centroid ownership fixed and changes which pair of arms is joined first. On the first ten-tip U35 synthetic case even the best tie break among the smallest intermediate tables used extra joins on 10,017 of 18,711 partitions. One partition makes the issue clear. With arm tables of sizes 1, 40 and 69, combining 1 with 40 gives 22 profiles and costs $40+22\cdot69=1558$. Combining 1 with 69 gives 24 and costs $69+24\cdot40=1029$. Both have price 26 and 18 named winners. This is a separate historical result from the sibling project.

**Test a return beyond ordering.** A first-pair profile contributes an entire vector of prices against the legal third arm. Retain the vector up to additive translation. Reuse an exact computation only when the third arm, physical rights and relevant tie names survive unchanged. Compare literal grouping, grouping by exterior response, reuse between partitions and the paid selector. Use the same named winners and visit every tie. Include the price of reading each key and the final installation. The same test applies to the distinction between buying a measurement and retaining its value on the digit and stock panels.

### Proposed comparison for LIV

1. **Freeze the inputs and prices.** Preserve this 4,096-step prefix for calibration. Hold back transitions 4,096 through 8,191, use only windows fully inside the later segment and disclose dependence on one orbit. Use a fresh cohort of tree boundaries disjoint from prior training and test cohorts by boundary, donor and seed. Register time, join and live-bit limits, cap status, eligible fallbacks and prices before accessing outcomes.
2. **Compare like with like.** For the same named family compare printed order or direct replay, size balance, exact-price grouping and a paid selector using observed response counts, bit lengths and ties. Include equal-time, event-delimited and cumulative-work cuts. Separate addressable prefix regeneration from retained state and test both orders of three adjacent segments. Keep the canonical tree owner even if the multiplication order changes. Require a separate uniqueness proof for a new owner.
3. **Prune only on a proved bound.** Taking unions of admissible values within a price class relaxes correlations. Prove containment, prune only above the incumbent for optimum counts, then restore exact joint tests at each survivor. Compare direct named enumeration, signed inclusion–exclusion and a positive disjoint chart with rank and unrank. Distinguish rejected merges, price proved, complete families, incumbents and refusals. Price an accepted correction using the full set of violations, including those outside the first failed floor.
4. **Return a falsifiable rule.** From paid partial data predict when the exterior or the third operand warrants a more detailed profile. Compare to direction, CENTER, BLOCKS, SELECT, eight rows and the frozen filter on the same eligible data. Charge cold builds and selector work separately from warm reuse. Include blind trials paying for the same projection and refunded trials spending its cost on extra whole attempts. Require paired wins, losses, ties, clocks and the first break-even horizon or the whole tested range without one. Bring a mistaken arithmetic merge back as a separating context in the tree chart. Use a tree-chart miss to challenge the same cost predictor on the Jones or Collatz fixture. Prepare a local replay note for the sibling project.
