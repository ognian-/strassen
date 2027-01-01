# Repeated words and one corrupted contact

[Movement](campaign63_movement.md) · [Plan](campaign63_plan.md) · [Forecast](campaign63_movement_predictions.md) · [Checks](../test_composition63_movement.py)

## An exact scale when a contact may be false

[Decision chains](sixtythree/movement_contact.py) · [Capacities and full branches](../artifacts/campaign63/movement_contact.json) · [Pascal enclosures and derivative signs](campaign62_movement_contact.md#all-finite-information-budgets-on-a-pascal-section)

Keep the certified rectangle, the independent shifts $|x|,|y|≤d≤1/16$, $N=37.8+d$ and $M=M(N)$. Keep the price $H(h)$ and center $c(h)$ defined by $S(c-h,N)=B(c+h,N)=H(h)$. A comparison tells the limiting contact at a chosen horizontal position. Use a fixed rule for equality, repeatable on a true response. One response anywhere may be wrong. The shifts persist through installation.

Let $q_t$ be the maximum number of consecutive sorted items searchable by at most $t$ adaptive threshold comparisons with one lie. The exact optimal width is
$$
                        H(d/q_t).
$$

For necessity, fix $y=d$. Mark $q_t+1$ equally spaced $x$ values including both endpoints. A greater width would make the good interval for any center shorter than the spacing, since at the displayed width its length is exactly $2d/q_t$. No transcript could be compatible with two marked values and every query on this restriction is a threshold. This would give a forbidden search. For $d=0$ the consequence follows from the ridge itself.

For sufficiency compare $e=x+M-M(37.8+y)$ to the boundaries of $q_t$ equal bins of $[-d,d]$ by probing at $M$ minus the boundary. Since $e≤x$, assign only lower overflow to the first bin. Search for the exact bin with one lie. At its midpoint $z$ install $c(d/q_t)-z$. The [ridge transport inequality](campaign62_movement_contact.md#all-finite-information-budgets-on-a-pascal-section) remains unchanged. The two branches decrease along a fixed offset from the moving ridge, and lower overflow is controlled by the increasing branch at $x=-d$. A true tie places the contact at a shared feasible endpoint. An adversarial shift *between* answers would invalidate this proof.

### Why the sphere count misses the answer

Every live ordered pool has $l$ left items with a lie spent, $c$ middle items still clean and $r$ right items with a lie spent. Clean items are an intersection of threshold half-lines. Relabel after discarding dead items. With no remaining clean items ordinary binary search applies. For a threshold taking the first $q$ live items let $a,b,f$ be how many of the three types it takes in order. The two successor states are
$$
                  (a,b,c-b+f),\qquad (l-a+b,c-b,r-f).
$$
A wrong answer turns a clean item outside the chosen side into a spent one, without changing its order. Enumerate thresholds including constant ones, require both children and stop as soon as the answer is unique. This is exact by induction.

Writing $n=l+c+r$, at depth $t$ at least $n+tc$ leaves are necessary by padding complete transcripts and allowing a lie on every remaining date for each clean item. For the left child this volume is $q+c+(t-2)b$ and the two volumes add to the original. This permits skipping intervals of thresholds and bisection. The program also replays the chosen thresholds for every item and every date of the lie.

| Questions | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Volume bound | 1 | 1 | 1 | 2 | 3 | 5 | 9 | 16 | 28 | 51 | 93 | 170 | 315 |
| Adaptive $q_t$ | 1 | 1 | 1 | 2 | 2 | 4 | 7 | 12 | 22 | 40 | 76 | 142 | 268 |
| Fixed thresholds | 1 | 1 | 1 | 2 | 2 | 2 | 3 | 3 | 3 | 4 | 4 | 4 | 5 |

At four questions for three clean items, either useful first threshold leaves at least two clean and one spent on one branch, volume nine with three answers left. In fixed order, adjacent items must differ in at least three responses, so every gap needs three tests. Repeating each boundary three times suffices. The same marked-value and midpoint arguments give the sharp fixed width as well.

On the hidden union of the two diagonal laws $x=±y$, the two extreme states at $y=d$ force $H(d)$ with up to two questions. With three, repeat the [old single comparison](campaign62_movement_contact.md#all-finite-information-budgets-on-a-pascal-section) three times and use majority to recover $U(N)$.

### The same installed centers after a reversal

Instead allow one possible horizontal reversal after the final answer. For **any** of the installed lists $C$ above the exact independent-shift result is now
$$
             \max_{z\in C}\min\big(S(z-d,N),B(z+d,N)\big).
$$
The single past state $(d,d)$ can be sent to either corner after the last answer. Conversely use the maximizing center without any observations, by monotonicity on the rectangle. Equality with $H(d)$ requires $c(d)∈C$ by strict monotonicity. At $d=1/16$ the first useful adaptive list has two centers $40.13548465617\ldots±0.03125$. Neither equals $40.14778544457\ldots$, the best one-center choice. The [archived intervals](../artifacts/campaign62/movement_contact.json) separate them. Allowing the installer to add the old center would mask the strict loss. The case separates repairing one piece of evidence from repairing the subsequent geometric move.

## The price of an entire word

[Exact word cover](sixtythree/movement_words.py) · [Required sets and positive lifts](../artifacts/campaign63/movement_words.json) · [Earlier invariant and controls](campaign62_movement_contact.md#fifteen-is-sharp-with-one-public-zero)

Keep the 22 closed height components of LXII. Require a strict finite chart cover, a public initial zero on every block, a six-drop and a horizon of fifteen. The designated word must stop uniquely for the same offset against all permitted competing words, including every tie. At a later visit the chart and offset may depend on the current state. **The minimum number of different reference words for this invariant is 34**, down from 35. This is the size of the reusable reference menu, distinct from the number of open charts or the storage price of an offset.

For a word $u$ of length $n$ and weight $s$ write $T_u(h)=(3^s h-g_u)/2^n$ for its limiting exit. Retain the old open height tests and the threshold $t_u$. A stop at an exact six-drop uses $s-t_u=6$ in this library. For a lower bound against all companion placements, first exclude only a prefix which is already forced even if the companion's $t_u$ ones come last. Indeed the prefix cylinder of $u$ sees the prefix of this same companion, hence at least $\max(0,t_u-(n-i))$ ones at length $i$. Reaching the prefix threshold there would give an earlier stop. In a strict neighborhood the endpoints of such forbidden open intervals cannot serve as interior points of a chart.

Intersect each remaining open piece with the preimage of **each open destination**. For every endpoint of this arrangement in a closed source component, including both ends of that component, record the set of allowable words at that point. A word covering an endpoint strictly also covers the interval up to the next endpoint. Thus in this relaxation it suffices to hit all endpoint sets. Remove duplicate sets and supersets. The 45 minimal tests include 25 singleton requirements. The [archive](../artifacts/campaign63/movement_words.json) retains a specific source and rational height for each test. In the first unhit set try every word, remove every set it hits and minimize one plus the remaining cost. The exact minimum is 34 before imposing any arithmetic constraints. This is also a lower bound for public states whose label itself specifies a single committed reference word at each visit. It gives no such bound on hidden automaton states with free access to the full height.

To meet it, require the two entrance words first. On the remaining obligations solve the same hitting problem. Choose, at a leftmost uncovered point, a permitted interval reaching furthest right. Take an overlap strictly before the endpoint of that interval, step to the next and repeat. If needed, subdivide a chart before changing any word. Enlarge each closed subinterval slightly within the chosen open interval. Now enumerate all other permitted $v$ intersecting the chart, with $m=|v|≤n$. Exactly as in the [arithmetic check](campaign61_movement_zero.md), choose a weight-$t_u$ companion residue $z$ with
$$
     W_m((z+V(x_v-x_u))\bmod 2^m)<t_v
$$
**simultaneously** on all the rivals, using a single power $V≡1\bmod 8$ throughout a block. This uses the even level after every six-drop. A finite list for each chart covers every required power class, and $z-Vx_u$ is the one offset used there. The lower bound waived those constraints. The checked upper bound keeps them.

At the two positive entrances retain the original first moves after 16 and 17, with low offsets 10,918 and 290. For each requested finite number of transitions apply the [odd numerator lift](campaign61_movement_zero.md#actual-integers), using the strict margins to absorb the residual height adjustment. The program tests the actual paired reference and companion residues for 32 further drops, including every earlier and tied offer. The horizon-fourteen obstruction is unchanged. At the first entry both possible shorter exits are trapped next, and at the second entry there is no such exit. With no public commitment the old full first-stop lists of one and 86 have maximum drops zero and four even granting the favorable tie order.

### Moving or dropping components

**Six components are necessary and sufficient when dropping whole components is allowed.** Both prescribed first moves reach component 10, numbering from zero. Delete an initial component. Whenever one endpoint test on another component has lost every possible destination, delete that component too, continuing until stable. Even allowing every reference word, starting from the deletion of any one of $1,3,6,10,11,19$ leaves the empty family. Every nonempty invariant subfamily therefore contains all six.

Conversely inspect the actual 63 arithmetic charts, with 570 stored residues. From the six compulsory components their destinations, in the same order, are
$$
    \{10\},\quad\{10\},\quad\{10\},\quad\{3,6,10,11,19\},\quad
    \{1,3,6,10\},\quad\{10\}.
$$
Thus these six alone already work with **47 charts, 467 residues and 33 words**, including the two first moves. The absent word is $0$ followed by fourteen ones. The positive integer examples have lengths 502 and 498. The [independent test](../test_composition63_movement.py) checks this restriction directly from the destination lists. Forty of the 45 lower witnesses have sources among the six. Even keeping all 22 possible destinations there, those forty witnesses need at least 29 distinct words. This gives bounds 29–33 under deletion and explains why proving a word price by covering the original union can overstate the actual installation. It prices whole components as public height regions, without hiding the comparisons within a region.

On **any** positive-length finite union $J⊂(1,1.8)$ with such a strict invariant cover the inverse-branch contribution of a single distinct word cannot exceed $(2^n/3^s)|J|$. Splitting into multiple charts, changing the companion or offering several destinations cannot increase this, since all the source pieces still lie in the same inverse image $T_u^{-1}J$. The complete screened library gives maximum $32768/531441$, between $1/17$ and $1/16$. Thus **at least 17** distinct words are necessary even if all components can move. The general size remains between 17 and 33 under these hypotheses. There is no infinite-orbit assertion for any fixed integer.

The cross-test with the Pascal search is precise. A universal volume argument controls both. There the first unachievable sphere count occurs at four contacts, detected by preserving order under both answer branches. Here simply summing all preimage lengths gives a much weaker bound than preserving which words can cover each endpoint. In the opposite direction the interval overlap construction asks whether an announced comparison can repair a failure at a neighboring state. On Pascal the same two centers after a late reversal already disprove this.
