# Can an untouched component still dictate the next answer?

[Study guide](campaign60_calibrations.md) · [Prospective tests](sixty/calibrations.md) · [Earlier lower and upper bounds](campaign59_branchprice.md)

## A reserve spent at the remaining depth

[Reader](sixty/calibrationsreserve.py) · [Reachable faults](../artifacts/campaign60/calibrationsreserve.json) · [Independent checks](../test_composition60_calibrationsreserve.py)

For the two [prefix families](campaign57_calibrations.md#certify-the-last-positive-and-vary-the-chain-length) with a single fault and the original $2h+7$ call budget, the worst number of rounds satisfies
\[
 \frac{\sqrt 8}5\le\liminf\frac{R(h)-2h/5}{\sqrt h}
 \le\limsup\frac{R(h)-2h/5}{\sqrt h}
 \le (6/5)^{3/2}=1.314534\ldots .
\]
The [second construction](#a-cheaper-rollback-brings-the-coefficient-below-one) below brings the last upper bound below one. The lower bound is the [second subtree argument](campaign59_branchprice.md), including the stated allowance of $o(\sqrt h/\log h)$ adaptive affine calls. This improves the earlier upper coefficient $12\sqrt2/5$. The reader itself uses no such extra questions. Three changes contribute. Build credit using two-level searches, charge only the outstanding imbalance between depths two and three, and shrink the reserve with the outstanding length.

After proposing $t$ letters on $q$ calls set $m=h-t$, $s=2t-q$. Let $d$ be the length of the [pending region](campaign58_calibrations.md#certifying-only-the-unresolved-suffix), starting at the last unverified proposed one if present and including its trailing zeros. Otherwise keep just the pending zeros. Set
\[
 b(m)=\sqrt{6m/5},\quad B=\max(6,\lceil b(m)\rceil),\quad K=\max(4,\lceil\sqrt B\rceil),\quad L=\lceil B^{3/4}\rceil .
\]
Recompute them before every batch. Keep the usual four truthful or seven protected suffix calls.

1. If $m<L+K$, verify the pending tests oldest first in chunks of size at most $L$, then take paired readings on the remaining letters. In the main loop, if $d\ge B+L$, verify the oldest $L$ tests and start the next chain at two.
2. While $s<B$ build the reserve. Take singles only until $s\ge2$. Then if $d<s$ take two full levels. If $d=s$ use a zero chain of length two.
3. At $s\ge B$ use full levels when $d\le s-4$, depth two for equality $s=B$ and three otherwise. When $d>s-4$ use the zero chain starting at two. Use three next after two negatives, then double the batch size after each all-negative reply up to the current $K$. Reset to two on leaving this mode or a positive answer.

Full levels test all one-child cylinders and require a complete legal answer pattern. They cost 3 or 7 calls for two or three letters. The length-$k$ chain tests the strings of $j-1$ zeros and then a one for $1\le j\le k$ after the current tentative prefix. A positive in position $j$ advances $j$ letters, changes $s$ by $2j-k$ and leaves $d=1$. An all-negative batch advances $k$ zeros, raising $s,d$ by $k$. A legal positive certifies all preceding letters, since after the first false letter no further truthful positive on the tentative path is possible. Full patterns within the same batch enforce this also for simultaneous proposals. Agreement in verification certifies the repeated positions. Process a disagreement from the start of the pending suffix and any impossible main pattern from the current proposal, now truthfully since the fault is spent.

**Call budget.** At every step $s\ge d$. During bootstrap two full levels preserve this because $d<s$. A chain of length two never lowers $s$. In main mode depth three needs four units of slack above $d$ and preserves the reserve. At a chain positive the preceding negative batches since the last reset have already supplied at least $k-2$. Therefore $s$ remains at least the current $B$, and both thresholds can decrease with the remaining length. A partial check on agreement lowers both $s,d$ by $L$ and leaves $s\ge B$.

Every main batch costs at most $s+1$ calls. If it is rejected, a single truthful step followed by alternating two and three full levels and bounded end singles suffices. For a verification failure on $k$ repeated calls, the deficit above twice the restart position $t-d$ is $2d-s+k\le d+k$. Take that many truthful singles if positive. There are enough remaining letters since the previous advancing batch began with at least $L+K$ left and advanced by at most $K$, and $L$ cannot have increased. A late paired disagreement restarts with truthful singles. These arguments preserve the suffix allowance under both an incorrect symbol and a visibly invalid one. A bounded ending adds only a bounded number of rounds.

### Why the verification charges fit

Measure surplus as rounds minus $2/5$ times the number of proposed letters, allowing a final correction if some proposals were false.

* During bootstrap two full levels add $1/5$ surplus per new reserve unit. A negative two-test chain or a second-position positive adds $1/5$ while buying two units. The first-position positive adds $3/5$ with no gain and resets $d$ to one. Until $d=s$ again, at least $s-1$ full-level batches must follow it if bootstrap continues. There are only $O(\log h)$ such resets. Thus bootstrap surplus is at most $B(h)/5+O(\log h)$. If bootstrap breaks on a fault use the same upper bound for the portion already reached.
* After bootstrap subtract the change in $\phi=\min(s-B,\lfloor B^{2/3}\rfloor)/5$ from the surplus. Charge decreases of its cap separately, at most $O(h^{1/3})$ over the whole run. Two full levels have adjusted surplus at most zero. Three levels have adjusted surplus at most zero too, since their raw surplus is $-1/5$ and $B$ never increases.

We justify two uniform estimates on the main path, including any plausible wrong prefix. Before termination at remaining length $m$,
\[
 s\le b(m)+b(m)^{3/4}+O(\sqrt{b(m)}),\qquad d\le s .
\]
Indeed a chain step starts at $s\le d+3<B+L+3$, raises $s$ by at most $K$ and consumes at most $K$ letters. For induction take the smooth ceiling $b+b^{3/4}+2\sqrt b+C$ which drops by at most one over that many advances for large $m$. A depth-three step lowers $s$ by one. A depth-two step leaves it within one of $B$. A successful partial verification subtracts $L$. Enlarge the constant on the bounded final interval. In particular at the start of **a new chain** $s-B=O(K)$. To see this inspect the preceding $B/2$ advances, allowing $O(K)$ rounding at the left edge. Throughout that interval $B$ varies by $O(1)$. No positive can intervene since the pending length at the end is at least $B-3$. If the last reset was bootstrap or verification within this interval, it left $s\le B+O(K)$ by the preceding estimate. Subsequent full levels keep that bound. Otherwise all intervening steps are full levels, since a zero-chain negative preserves $s-d$ and therefore cannot be followed by full levels without a reset. If there was a depth-two step, it restored the estimate. If there was none, at least $B/6-O(K)$ units of $s$ would have been spent on depth-three steps, more than the starting surplus $L+O(K)$. This proves the claim.

A full chain ending with a positive now costs at most $3/5$ adjusted surplus for large $m$. A positive in the first batch advances at least one, in the third at least six. Any later negative batch advances at least four, which can only help. The raw exception is a positive in the **second** batch after three total advances. This would cost $4/5$. Using a second batch of three instead of four ensures $s$ rises by at least one over those two batches, even in this worst case. The bound $s-B=O(K)$ at chain start leaves more than enough room under the potential cap for a $1/5$ increase. Every other complete chain keeps or raises the reserve. An unfinished negative chain costs at most a bounded surplus.

Every successful partial check pays its own round and potential drop out of the preceding negatives. Just before verification $d\ge B+L$. Inspect the final $\lfloor L/2\rfloor$ advances, starting at a batch boundary at most $O(K)$ earlier. Throughout, $B$ changes by $O(1)$ and the pending length had to be at least $B+L/3$ for large $m$. The interval cannot include a positive, end of bootstrap or previous verification, each leaving less than this many pending letters. Its full steps can only have depth three. If $N$ of the $l$ inspected advances are negative chain letters, $s$ changes by $N-(l-N)/3$. This is at least $-O(K)$ by the uniform upper estimate at the start and the lower estimate at the end. Consequently $N\ge L/8-O(K)$. Consecutive negative batches have sizes two, three, then at least four. Their raw surplus is at most $O(1)-(2/5-1/4)N$. This pays $1+O(B^{2/3})$ for verification. The inspected intervals do not reuse any earlier payment. The bounded final interval contributes $O(1)$.

### Spending the remaining credit

Charge each positive chain to the pending letters just before its positive batch. At least $B-3$ of these are settled, and two charges never use the same positions. Over such an interval $b$ varies by $O(1)$ because its length is at most $B+L+O(K)$. Up to any interruption at $m$ the number of these chains is at most
\[
 \int_m^h\frac{du}{b(u)}+O(\log(h+2)).
\]
Indeed each charged interval integrates to at least one with integrand $1/b+C/b^2$ for a fixed sufficiently large $C$ outside bounded remaining lengths. The added integrand contributes only the logarithm.

A failed verification pays for the repeated calls, rolls back $d$ letters and needs at most $d+L$ truthful singles. Its extra surplus is at most
\[
 1+\tfrac25 d+\tfrac35(d+L)+O(1)
 \le b(m)+O(1+h^{3/8}).
\]
An invalid main reply needs only a bounded surplus. Including the possible ending checks, the total surplus is bounded above by
\[
 \tfrac15 b(h)+\tfrac35\int_m^h\frac{du}{b(u)}+ b(m)+O(1+h^{3/8}+\log(h+2)).
\]
The two $m$ terms cancel since $b'=(3/5)/b$. The bound at $m=0$ proves the stated coefficient also on the no-fault path. The earlier adversary retains its second possible subtree only during a tight run. Our construction uses the same danger on the other side of the estimate, paying for the outstanding alternate past rather than reserving a fixed amount until the end.

## A cheaper rollback brings the coefficient below one

[Reader switch](sixty/calibrationscredit.py) · [All fault positions](../artifacts/campaign60/calibrationscredit.json)

Two further improvements give
\[
 \boxed{
 \limsup_{h\to\infty}\frac{R(h)-2h/5}{\sqrt h}
 \ \le\ \frac{\sqrt{24}}5=0.979795897\ldots
 }.
\]
Use the preceding reader with $b(m)=\sqrt{3m/2}$. Replace as many of the $k$ initial truthful singles as possible in a cleanup of $m'$ letters with truthful depth-two levels, one level pair per single replaced. Exactly $\min(k,m'-k)$ can be replaced, since one additional letter is required per replacement. Fill out the rest in the previous $2,3$ pairs with bounded end singles. Both a single and a depth-two batch save one call relative to twice their length. Their round surpluses are $3/5$ and $1/5$ respectively. All other replies and the suffix rule are unchanged.

### Charge the whole reserve

Use surplus **minus** the change in $s/5$ throughout until a fault is detected. A batch of $k$ calls advancing $l$ letters has adjusted charge
\[
                           (5+k-4l)/5 .
\]
Both full depths charge zero. Bootstrap has at most logarithmic adjusted charge by the preceding reset argument. A chain positive in the first, second or third batch has cumulative adjusted charge at most $3/5,3/5,2/5$, respectively, for sufficiently large remaining depth. Each further all-negative batch followed by postponing the first positive to the next batch reduces the worst charge. For previous size $k\ge3$ the change in its numerator is at most $5+2k-4k<0$. These bounds include the $2,3$ start and any later cap by $K$.

An agreeing partial check now costs $1+L/5$ in adjusted charge. Here we need a stronger fact than a positive proportion of negatives. **The last uninterrupted negative chain supplies at least $L-O(K)$ advances** before this check. Indeed both earlier uniform estimates for $s$ apply unchanged since the new $b$ still changes by $O(1)$ over $B$ advances. A check at large remaining depth cannot follow a full-level batch. To see it, inspect the last $B/2$ advances. A positive in this interval is impossible by the size of $d$. After any last bootstrap or verification reset in the interval the reserve was at most $B+O(K)$. A negative cannot give way to a full level without a reset, and full levels alone from that point could not raise $s$ to $B+L$. With no such reset the interval would consist of full levels. They enter depth two near $B$ or spend at least $B/6-O(K)$ reserve, either way too much to reach $B+L$ from the earlier upper bound.

Thus the check follows an all-negative chain. Its start had $d\le s\le B+O(K)$ by the new-chain estimate. Its length is $O(B)$ by $d\le s$, so $B$ varied by $O(1)$ throughout. The final pending length is at least $B+L$, proving the fact. Negative batches of size at least four save at least $7/20$ adjusted units per advance, by $(3k-5)/(5k)\ge7/20$. Only the initial two and three need be omitted from this count. These savings cover $1+L/5$ completely for large $m$. No paid chain ends in a positive. The final interval and all final checks cost a bounded amount.

### Restart without spending a round per missing call

On a failed check of length $g$ at remaining depth $m$, restart at the beginning of the $d$ pending letters. The number of calls to save is $k=\max(0,2d-s+g)$. At large $m$ the remaining $m+d$ letters permit a depth-two saving for every such unit, since $k=O(\sqrt m)$. At bounded $m$ use the stated fallback. Restore the reserve potential, pay a single round for the check and include the rollback of $d$ letters. The extra charge is at most
\[
                    \frac{s+2d+k}{5}+O(1)
       \ \le\ \frac45 b(m)+O(1+h^{3/8}) .
\]
For $k>0$ the numerator is exactly $4d+g$. For $k=0$ the bound follows from $d\le s$ and the same uniform estimate. A rejected main batch needs no rollback and only a bounded cleanup surplus in addition to the reserve potential.

The preceding disjoint pending intervals still count the positive chains. The total round surplus is at most
\[
        \frac35\int_m^h\frac{du}{b(u)}
           +\frac45 b(m)+O(1+h^{3/8}+\log(h+2)).
\]
Since $b'=3/(4b)$ this is $\frac45 b(h)$ up to the displayed error, including the no-fault path. The smaller finite checks are controls on the model. The replay covers 4,632 symbol flips and as many invalid replies, with each position in a batch changed individually. The largest observed round counts on these words before the bounded suffix are $8,39,61,102$ at $7,44,81,163$ letters. This does not claim optimality on short words or close the gap to the second-subtree lower bound.


## A component that survives substitution

[Receiver-list calculation](sixty/calibrationsoverlap.py) · [Placements](../artifacts/campaign60/calibrationsoverlap.json) · [The old two-component test](campaign59_ninetransfer.md)

On the original alphabetical receiver lists keep two copies of the ten-row overlap in the initial consecutive sixteen-letter window $9,\ldots,24$. Each letter costs at most nine writes. For each receiver list one erased row must be tolerated with at most three reads per requested letter. Reduce the integral readings modulo three. We call a letter confined when its reduced column has entries only in its assigned ten rows. The new fact is that after any one-letter substitution of a full confined component, the [foreign-column obstruction](campaign59_ninetransfer.md#a-whole-untouched-component-excludes-any-foreign-letter) can be passed on without knowing the new checks.

### Two checks and long columns

Consider any eight confined letters occurring together, and restrict their readings to the ten rows. The letter columns have rank eight, and the space of parity checks has dimension two. Every row must be used by at least one check. Otherwise that row belongs to the column image as a coordinate vector, and erasing it destroys injectivity. Thus the four projective check lines partition the ten coordinates according to the unique line vanishing there. Only lines of weight at most six can occur as differences of two readings. Each such line requires at least four of the ten vanishing positions, so there are at most two.

For any requested letter take its family of readings over all erasures. It contains at least two distinct restrictions, since one fixed nonzero reading cannot avoid every erased coordinate. All differences for that letter lie on a single check line. Indeed if three points were noncollinear in their affine two-space the differences would need three directions. Every restriction therefore vanishes outside the support of that line, because the common outside value must survive erasure of every such position. The readings of all letters must be independent modulo the check space. Hence both lines are used, and their union covers the rows by independence of the checks and the absence of an unused coordinate.

If the supports are disjoint, the columns of the original eight are confined to individual supports. Group each reading with its own check. Each support of size $w$ contributes at most $w-1$ independent readings, so equality is required on both. The readings of the other group together with that group's check span its whole coordinate space and annihilate this group's letters. Consequently no letter can have weight above six.

For intersecting supports the only sizes are $(5,6)$ or $(6,6)$. There are exactly two restrictions for each letter. Three distinct ones along a weight-$w$ line would have total weight $2w>9$. Their supports are disjoint and complementary in the check support since a common coordinate would have no erasure alternative. Their entries are therefore proportional to the corresponding check entries on each part. The read sizes are $(2,3)$ or $(3,3)$. In particular every required triple consumes the entire read allowance and annihilates every co-occurring outside letter without help from the other ten positions.

Each check supports at most four letters. This is immediate at weight five. At weight six normalize by its own entry signs. The triple readings and check have dot product zero with the all-ones vector in characteristic three. Their span has dimension at most five, one dimension already occupied by the check. Therefore each support carries exactly four letters. The triples alone on either support have rank $w-1$. Indeed they give four independent cosets, and on six positions their complementary pairs also span the check. Their common kernel on that support consists of multiples of the check's entry signs. This statement remains true at five, where only the triple part is required for each letter. Thus a foreign column restricts to compatible signed constants on the two supports. A nonzero restriction would use all ten positions, impossible at nine writes.

The component also contains **at least two letters of weight at least seven**. At sizes $(5,6)$ the four short letters vanish against the long triples, so their restrictions to the six positions are proportional to the long sign vector. On the short support their projections span the four-dimensional short-check kernel, by independence of the readings.

At least two short letters are nonzero on the shared position. Otherwise evaluation of that position would be proportional to one short reading modulo the short check. A singleton cannot be made from one complementary pair or triple plus a multiple of the entire check. Each such nonzero letter occupies all six long positions and a further private position by the short check.

At sizes $(6,6)$ consider one side. Each of its four letters has either six or zero entries on the opposite support. The letters with zero entries there live in a three-dimensional hyperplane on the four private positions. If no letter had weight at least seven, all others would be supported entirely in the one signed-constant direction on the opposite support. Independence forces precisely three private letters and one public one in this case. A reading of the latter must annihilate that whole private hyperplane. This is impossible for a triple on its own support, since it meets at least one but at most three of the four private positions. Each side therefore gives at least one long letter.

### Transfer to the physical arrays

In the initial eight-letter patch the reduced weights include seven and nine. Given one changed letter of a known intersecting component, the next confined eight retain at least one letter of weight at least seven. This excludes disjoint supports. Hence the new component again forces foreign columns to vanish and contains two such letters. Neither a fixed overlap coordinate nor a fixed short-versus-long split is assumed in this induction.

In a full consecutive sixteen-letter shift the component opposite the outgoing letter is intact. Thus the incoming letter belongs to the same ten-set as the outgoing one. A zero reduced column is inadmissible. This propagates the two assignments through the seven right shifts ending at letter 31. At every step enforce the [one-erasure support bound](campaign57_readbanks.md) on every list, ruling out nine or more letters confined to the same ten-set. Whenever an eight-set of confined letters sharing seven members with a certified connected set occurs in any other list, it becomes certified too. Apply the foreign-column test to every letter sharing its receiver. These implications accumulate until a contradiction or a fixed point. Maximal lists suffice since omission of letters cannot invalidate an available receiver for those remaining.

After the original 198 failures there are **4,438** survivors of this incidence test. Of the 6,237 entering, respectively $0,1,34,84,846,467,147$ fail at shifts one through seven. Another 220 fail on saturation. The [four disjoint banks](campaign59_ninetransfer.md#testing-the-installation) still give $779,1019,599,277,138$ forests at sizes zero through four. They use four reads. Nothing in this test changes their price or the separate original two-overlap construction on the initial window.

## Four letters cannot change projective identity

[Stronger test](sixty/calibrationsforeign.py) · [Projected readings](../artifacts/campaign60/calibrationsforeign.json)

Work over the same field of three elements. On actual coefficients, the four long-group letters of each original ten-row patch **must return as themselves up to sign under a single substitution**. This persists through an arbitrary sequence of substitutions starting with that patch. The four short letters can change, even leaving the preceding column span.

Label positions $0,\ldots,9$. Start with the short parity check $P$ on the first five and the long check $Q$ on $0,5,6,7,8,9$. In normalized signs both use coefficients one. The long columns have support only on the last five and span their sum-zero space. Preserve this condition inductively. Allow a permutation or sign change of the first five to restore the normalized checks. This includes moving the shared position. The short columns have identical entries at all six positions of $Q$. Each eight-letter set has the two check lines and the four short readings project to a basis modulo $P$. The initial [short pairs and long triples](campaign59_ninetransfer.md#a-whole-untouched-component-excludes-any-foreign-letter) satisfy these assertions.

For the very first substitution the numbers of possible incoming nonzero columns in order are
\[
  8,4,4,4,\quad 2,2,2,2 .
\]
These include both signs. The numbers *outside* the old space are $6,2,2,2,0,0,0,0$. To verify this take the eight reading rows $r_i$ and $P,Q$ as a basis of the dual ten-space. In coordinates of the incoming column try the three values against $r_i,P,Q$ for the outgoing index $i$. They cannot all be zero. Every possible normalized read for the replacement is a combination of these same three forms. For each other letter $j$ choose its coordinate against $r_j$, then add the same three-form span to that letter's old read. In each list retain readings of at most three positions with the right evaluation and require their common support to be empty. This means some valid read avoids each erasure. The seven independent choices can now be combined. Invert the dual basis to test the nine-write constraint.

### What if the shared position moves?

At a short substitution the new checks lie in $\langle P,Q,r_i\rangle$, with $r_i$ represented by a signed pair on the first five positions. Any check with a nonzero $Q$ coefficient includes all five private long positions. At weight at most six it includes at most one of the first five. Since the two checks have to cover all ten, one must be entirely short, and connectedness forces it to cover all five short positions. The other thus uses six, with the same five private long entries and one possibly different shared position. Normalize again. The old long columns still have rank four on their five private positions. Every short reading vanishes on all four long columns. Thus the four long letters exhaust the long group. The new short columns are constant on the six-set by the triple test.

At a long substitution disregard all requirements on reading the short columns initially. The **long** requirements in the dual test above use only the last four $r_i$ and $P,Q$, independent of the current short basis. Indeed those four fixed triples still read the four long letters and annihilate every short column by the constant restriction. Even ignoring the write cap, for a replacement at $i$ there are exactly six possible projections. Their readings on $r_i$ are $\pm1$, those on the other long $r_j$ are zero, the value on $P$ is arbitrary and the value on $Q$ is zero.

Thus $Q$ survives. If $P$ does not, the new other low check is supported on all four private short positions and exactly two positions of $Q$. Indeed it has the form $P+\alpha r_i+\beta Q$, $\alpha\ne0$. At most two positions on $Q$ may remain, so the shared position must cancel and the other two are private long positions. With private short signs normalized to $+1$, the two long coefficients are both $-1$ (cancel position zero in $P+\alpha r_i+\beta Q$). The original four short letters must be read by triples on this check, since triples on $Q$ still annihilate them.

On the first five coordinates of an old short column write the shared entry as $z$ and the private entries $a_1,\ldots,a_4$. The two affected long entries also equal $z$. A triple using both long positions evaluates as $a_j+z$ in the field. Its complement gives the negative of that form. A triple using exactly one long position evaluates as $a_j+a_k-z$. This last possibility requires care. Its coefficient sum on the short five, before quotienting by the old check, is one. On the old hyperplane $z+\sum a_i=0$ it represents a two-versus-two contrast between the private positions.

All those evaluations vanish simultaneously at $a_1=\dots=a_4=1,\ z=-1$. This nonzero short vector is a linear combination of the four unchanged short columns by their projection onto the old check kernel. We could not recover them. Thus $P$ survives too. The new letter cannot be read on the five-set since those readings already have to distinguish four short letters. Their triples force the newcomer to be constant on the short positions. It is zero there by $P$, since five is a unit. The six projection data now specify exactly the old long column up to sign. This completes the induction.

### Actual words through the shifted windows

Letters $i$ and $i+16$ occur together on some list for **each** $9\le i\le15$. A projective repeat violates rank. Consequently the seven outgoing letters must all be short. Their color counts must be three and four in some order. This condition is forced even though the shared positions and signs are hidden.

For a prescribed color compress a short column to the five short entries and the common value on the five private long positions. Repeat the latter on expanding. Generate every possible four-tuple by choosing four distinct pairs of positions among the ten pairs on a five-set. The corresponding four indicator rows together with the all-ones row must be invertible. Invert this five-by-five system, restoring signs, then try each shared position and either sign of its relation to the common long value. A nonzero column is normalized by its first nonzero entry. Reject a ten-write column. This constructs 9,600 possibilities before identifying repeats. Index each possible replacement by the three other projective columns. Start with every permutation of the original four short letters. Under replacement of the first three or first four there are respectively 92 and 168 trajectories without a projective return at any displaced position.

For each choice of early letters, try every remaining short slot and every matching of the four long columns. Test restrictions to the letters $9,\ldots,31$ already forced by the right shifts. On the ten coordinates use **all** 580 nonzero words of weight at most three up to scale. For each demand require that the words evaluating nontrivially at one target and vanishing at all other relevant letters together avoid every possible erasure. Restricting to these ten rows is legitimate because all these letters of one color are confined. The check is simultaneous on all physical lists.

Of the 4,438 incidence survivors, 1,060 violate the required early short counts. On 3,224 others neither color can pass the actual list test. A further 154 pass on one side only. **No placement passes on both.** For comparison, simply asking whether all still-unassigned letters can be confined to one ten-set or the other without exceeding eight on any list filters out just 1,082 of the 4,438. The trajectory test does not require this additional confinement for those extra letters.

## Removing the reliance on particular columns

[Small verifier](sixty/calibrationspatch.py) · [Six lists and deletion controls](../artifacts/campaign60/calibrationspatch.json)

**No pair of connected ten-row components works.** This includes arbitrary coefficients at the initial sixteen-letter window. Precisely, assume that modulo three the initial sixteen columns split across two ten-row sets, eight in each, and that each component has intersecting low checks. All later check lines, assignments and signs are free. The earlier substitution proof always passes connectedness, since a heavy letter survives. We give an independent exclusion using just the successive windows and a small set of extra physical demands.

### Why the long group is always rigid

At sizes $(5,6)$ keep the normalization above, with $P$ on five and $Q$ on six. Each long reading may be represented by a triple $r$ containing the shared point and two private long positions. Short substitutions preserve the five private long positions, by the preceding support argument. For an arbitrary long substitution the two new low checks lie in $\langle P,Q,r\rangle$. One must cover all four private short positions. Any check containing them has at most two further positions, so both new checks cannot do that. The other check is supported inside $Q$ and must have weight at least five. Its only possible supports and coefficients are $Q$ and $Q+r$ up to scale, since $r$ and $Q-r$ have weight three.

The check containing the four short positions is either $P$ or the previously described six-set with signs $+1$ on the four and $-1$ on two private long positions. In fact if the shared value is modified by a nonzero multiple of $r$, the three positions complementary to $r$ must first vanish, leaving the unique cancellation at the shared position. At least two unchanged short letters have nonzero constant on $Q$. Under the mixed signs of $Q+r$ they cannot annihilate the triples belonging to this check. They would both have to be assigned to this check, making their restrictions signed constants on the *other* support. On $P$ this is impossible because their short-check evaluations are zero and five is a unit. On the modified six-set their four private short entries would all be equal. At most one such independent short column exists since its shared value and all private long entries are determined. Therefore $Q$ survives. The earlier common-vector argument now forces $P$ to survive too.

Each of the three other long letters keeps its reading modulo $Q$. Indeed, to preserve evaluation on all seven unchanged letters, a change of a triple must be a multiple of the outgoing reading modulo the checks. The $P$ coefficient is zero from its private support. For distinct triples $r,s$ considered modulo complement, $s\pm r$ takes **three** values on the six positions, while any rescaled triple plus a constant takes two. Thus no change by a nonzero multiple works. Since all four short letters also stay on their support, the incoming letter vanishes on the five-set and is annihilated by those three long readings. This specifies precisely its old projective column. These arguments use no specific choice of the four independent triples.


### Both sixes are rigid

At sizes $(6,6)$ normalize the checks to $P$ all positive and $Q$ positive on its private four. At the two shared positions the signs of $Q$ must be opposite. Otherwise all eight columns have identical shared entries by the signed-constant restriction on the opposite support. The resulting equality is independent of both checks, a rank contradiction. Call the shared signs $1,-1$ in that order. The four $P$ letters necessarily span the four-space
\[
  (z,-z;\ a_1,a_2,a_3,a_4;\ z,z,z,z),\qquad \sum a_i=0 ,
\]
where the private $P$ and then private $Q$ coordinates follow the shared two. The four $Q$ letters have constant values on all six $P$ coordinates and private $Q$ sum zero.

Replace a $P$ letter, with outgoing triple $r$. Both new low checks lie in $\langle P,Q,r\rangle$. One covers the four private $Q$ positions and at most two of $P$. The second cannot cover those four and must be $P$ or $P+r$ up to scale. For a change to the former check to fit, write it as $Q+\alpha P+\beta r$. The modification on $P$ takes one value on a triple and another on its complement. At least one value must be zero since all four private $P$ positions cannot be covered. The remaining triple must contain both shared positions or too many entries survive. Consequently the modified check merely drops one shared position and adds one private $P$ position $i$. Its two entries on $P$ have opposite signs. The verifier checks the eight possibilities, including both signs of this modification.

An unchanged $Q$ letter with nonzero constant on $P$ exists by dimension. Its entries at the two new shared positions are equal and nonzero. Thus its restriction to the first new check cannot be a signed constant. It stays in the $Q$ group, forcing the second check to be $P$, since it was constant on $P$. Even the $Q$ letters with zero constant must stay in that group, by their nonzero private entries. All three unchanged $P$ letters must therefore be signed constants on the first new support.

If that support changed, we can represent $r$ by the triple containing both shared positions and $i$. On a $P$ letter this is the coordinate $a_i$. The three unchanged $P$ letters span the kernel of $a_i$ on the displayed four-space. One has nonzero $z$. Its restriction to the first new check has zero at $i$ and nonzero private entries, impossible. Hence both checks remain. As above, changing another triple by the outgoing one gives three values. The three unchanged readings and both checks again force the original projective column. Exchanging the sides gives the same conclusion for $Q$ replacements.

Thus all seven departures must be short substitutions in five-six components. One such component has only four short positions. Both components must be five-six, with one losing three short letters and the other four.


### Five simultaneous short demands force a common four

Throughout all short substitutions in one component the same five private long positions remain fixed, up to a common sign convention. A short column is constant on them. Denote the common coordinate by $z$. The short columns therefore occupy six coordinates after compression. Erasing any of the other five leaves only five coordinates available. In particular no receiver may demand six short letters of one color.

Suppose five such letters occur together. On the six compressed positions they have one parity check, nonzero at all first five positions by erasure protection. Every physical reading gives a compressed reading of weight at most three. It must still be possible to avoid each of the first five positions. The last compressed position need not be avoided because it has five physical copies.

If the parity check uses all six positions, a letter with two possible readings uses complementary triples. Indeed the difference occupies six positions. Apart from such letters only singleton readings on $z$ could suffice, and a singleton could have no alternative within weight three. If there is no singleton then the signed triples and their check give at most four independent readings modulo the check by the characteristic-three argument. If there is a singleton, the other four letters vanish on $z$. This last conclusion already suffices.

If the check uses just the first five positions, the coefficient of $z$ is fixed for each letter. Some reading must use $z$, since five letters on the first five alone cannot withstand an erasure there. That reading can have no alternative, because the two leftover positions per reading cannot cover all five. To survive every first-coordinate erasure it must therefore be supported on $z$ alone. Again the other four columns vanish on $z$.

In the entire substitution sequence **at most four distinct short columns by letter** have $z=0$. Each of the initial and final short quadruples contributes at most two, by the shared-position argument above. Their union contains every short letter observed in these shifts. Thus all five-short demands of a color must contain a **common four**.

### A six-list certificate

There are just $\binom74\cdot9=315$ options to test. Choose which four letters of $9,\ldots,15$ are short on the first component. Their translates by 16 are short there too. The other component gets the remaining three and their translates, plus one unchanged short letter from $16,\ldots,24$. For each color intersect these short sets with every receiver list. In 257 cases one of the sizes is at least six. In all 58 other cases the five-element intersections for some color have fewer than four positions in common.

In fact after imposing the shift and no-projective-return constraints only six extra lists suffice. Use indices $12,15,16,19,27,28$ in the [zero-based maximal list array](../artifacts/campaign60/calibrationsoverlap.json). Dropping each in that order leaves $16,3,4,7,32,20$ of the 315 options under these two tests. No other five lists suffice either. Only fourteen lists can meet a short set in five or more positions, so testing their $\binom{14}5$ five-subsets suffices. The small archive gives a witness for each individual omission. These are witnesses to the limits of the two incidence tests, with no claim that the surviving options have decoders.

This exclusion allows arbitrary coefficients on both initial connected components. It still assumes that initial split over the residue field. A mixed connected and disjoint split, a component with extra rows, or an arbitrary global twenty-row decoder may behave differently. The return test is to give one fifth private copy an independent coordinate and determine whether any of the six indispensable lists can then be removed from a purchase obstruction.
