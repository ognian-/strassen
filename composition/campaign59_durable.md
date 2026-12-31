# LIX · What can retire before the next receipt?

## Which counters disappear on a directed graph?

The [hub criterion](campaign58_horizons.md#a-finite-criterion-for-toll-stability) can be replaced by two effective tests. These cover disconnected components, one-way passages, and a quota announced partway through service.

Take a finite directed graph with specified initial vertex and integer vector charges on its edges. Edge identities are visible. Finite additional control may be included in the vertices. A history ends at $v$ with cumulative charges $x$. For each of finitely many masks $i$ let eligibility be any fixed Presburger predicate in $v,x,N$, with a positive integer scale $N$. The score at an eligible mask is $A_i(x)+B_i(x)/N$ for rational affine forms, allowed to depend on the vertex. Report all maximizers, or the first under a fixed priority. Give the empty set a separate answer. The machine is deterministic, knows $N$ and answers on every prefix. The question is whether its size can stay bounded independently of all sufficiently large $N$.

**Theorem.** Eliminate quantifiers in eligibility. Take a common period $L$ for all resulting congruences involving $N$. In each residue class keep the pointwise eventual eligibility and maximize the lexicographic score $(A_i,B_i)$. Call this output $W$. Two conditions are necessary and sufficient in every residue.

1. The continuation equivalence of $W$ has finite index on reachable histories.
2. There is a last discrepancy with $W$, or no discrepancy. The bound here is uniform over histories, including histories longer than $N$.

Both tests are decidable. The result also applies to a finite alphabet of actions on a deterministic partial graph, by retaining an extra illegal state.

**Why the conditions are exact.** At fixed $v,x$, all inequalities in eligibility stabilize while congruences have fixed truth along the residue. The score comparison also stabilizes. A uniform state bound gives only finitely many possible output languages on the fixed alphabet. Any occurring infinitely often agrees on each history with $W$. All the finitely many others eventually disappear. Conversely take one finite residual machine per residue. Beyond the last discrepancies these very machines suffice. This pointwise-to-uniform step distinguishes a bounded observer from a decision which is eventually easy on each individual record.

**First test.** Retaining $v$ costs at most a fixed factor. For two histories at $v$, quantify over every endpoint $w$ and all charge increments $y$ of paths from $v$ to $w$. Require equal outputs at $(w,x+y)$ and $(w,x'+y)$. The path increments form an effective semilinear set. For instance take a regular expression for the paths, send concatenation to sum and union to union. In the star of a finite union of linear sets choose which types occur. Each occurring type contributes its base once and permits arbitrary further copies of its base and of its generators. Include the empty choice. This also constructs the reachable histories in charge coordinates. Now continuation equivalence is Presburger. Ask if a common $H$ exists such that every reachable $(v,x)$ has an equivalent reachable representative $(v,x')$ with $\|x'\|_\infty\le H$. This is precisely finite index.

**Second test.** A discrepancy at fixed $W$ is a finite disjunction of Presburger conditions, each requiring at most one extra comparison
\[
                        N A(x)+B(x)\ge0 .
\]
An expected winner may be ineligible, or the empty answer may fail. Otherwise some eligible rival beats the prescribed winner, beats or ties it with higher priority, or spoils one of the ties of the prescribed set. Test equality failure in both directions. Clear denominators before subtracting one for strict inequality. Thus the comparison is integral. Take the linear sets for the remaining conditions including reachability and residue. On one such set, write
\[
 (N,A,B)=(N_0,A_0,B_0)+\sum_i t_i(n_i,a_i,b_i),\qquad t_i\in\mathbb N.
\]
Here $n_i\ge0$. This is a one-sided unboundedness test, which avoids solving simultaneous quadratic conditions.

* With no positive $n_i$, discard this set.
* If some $a_i>0$, combine it with a direction increasing $N$ to give positive growth of both $A$ and $N$. If some $n_i=a_i=0,\ b_i>0$, increase $B$ freely after choosing $N$. In either case discrepancies are unbounded.
* Otherwise all $a_i\le0$. For large $N$, zero-$n_i$ directions can be removed without hurting the comparison. If every positive-$n_i$ direction has $a_i<0$, the quadratic negative term dominates.
* In the remaining case let $\lambda=\max_{n_i>0,\ a_i=0} b_i/n_i$. For sufficiently large $N$, every direction has $Na_i+b_i\le n_i\lambda$. Hence
\[
                   N A+B\le N(A_0+\lambda)+B_0-N_0\lambda .
\]
Equality holds along an attaining ray. Discrepancies are unbounded exactly for positive slope, or zero slope with nonnegative intercept.

These are finite computations with rational data. No claim of small complexity is needed for either test. A nontrivial residue dependence may be necessary even with zero scores, for example when a blank ticket admits one mask for even $N$ and another for odd $N$.

**Minimum size and earliest threshold are computable too.** In the bounded cases take a cutoff explicitly. For each linear set take $N$ large enough for the zero-$n_i$ terms to be nonpositive and for all the displayed slope bounds to apply. If all positive-$n_i$ directions have strictly negative $a_i$, put $\rho=\max a_i/n_i<0$ and $\mu=\max b_i/n_i$ over them. The upper bound
\[
                  NA_0+B_0+(N-N_0)(N\rho+\mu)
\]
is eventually strictly negative with an effective cutoff. The affine case uses the preceding linear bound. Take the largest cutoff over all sets and residues.

To find the minimum observer size for an eventual answer, enumerate deterministic machines of increasing size. For each, reachability in the product with the given graph is semilinear in the charges, so a wrong answer on any legal history is a Presburger test. Stop at the first successful size. This also handles a convention imposing no output requirement at all on illegal words. Existence was already decided, so enumeration terminates. The maximum of these minima over residues is the exact eventual uniform size $K$. At the finitely many smaller positive scales through the cutoff, $N$ is fixed, hence the same product check applies to the actual answer. Test machines only through size $K$. The earliest starting scale with that uniform guarantee is one past the last failure, or one if there are none. Each machine here may use the known scale at installation.

### Disconnected and one-way controls

Use the [actual six receipt increments](fiftyseven/horizons_purchases.py), represented by their available passage through neutral site 6. The graph restrictions below are announced constraints on those passages. Keep the two pure letters A and B at zero fees with quota one. On two lanes without a crossover the first positive letter decides forever. Each lane needs only the zero versus positive distinction. Now permit a single passage from A to B. The two components have exactly the same internal cycles as before. After $a$ and $b$ positive letters the scores scaled by $N$ are $Na$ and $(N-1)b$. At any fixed $N\ge2$ all prefixes $a=j(N-1)$ are distinguishable. Use $b=jN$ for the ties output, or just beyond the tie for priority A. With priority B the tie already suffices. **Even a fixed-scale machine fails.** Opening quota two after crossing restores finite observation. If both counts are positive, AB wins uniquely.

For a separate obstruction release the A ticket only after the $N$th positive receipt. The pointwise limit always withholds it. A finite observer at each $N$ needs a diverging counter by the last-discrepancy test. With the old fees $(2,1,1)$ and the unrestricted mixed alphabet the pure substitution letter X gives the other version of the same obstruction. B overtakes the empty purchase and A eventually catches B at $N$, whereas the lexicographic comparison keeps B ahead of A. At the smallest scales the empty purchase can share that tie. Keeping the series alphabet without X restores clipping at nine for all $N\ge2$, since adding a missing required bundle wins at least $9(1-1/N)>4$ against all fees combined. The [checks](fiftynine/_durable_lanes.py) retain six scales, exact ties, the delayed eligibility edge and the slope-zero controls.

The reverse test for [turnover](#four-withdrawals) is now specific. If paths must keep a live outside name until a future failure, erasing just the location of that name can identify two histories with different legal responses. To use the theorem, record a bounded roster in the vertex before trying to clip the accumulated issue bill.


## Four withdrawals

Use both [ordered marking conventions](campaign56_retained.md) and their entire 1,188-letter alphabets. A name counts at threshold $k$ when some clause meeting that name has at most $k$ current hits. Start with four withdrawals allowed. At each of the next three announcements retire one adversarially chosen name, replace it after seeing which name it was, and lower the threshold by one. The adversary can normally select a newcomer. Retain the issue tariff of adjacent priority swaps from the public nine slots repeated cyclically. The unrestricted game allows any new priority at each response. Separate its installation price from a later cap on swaps.

### A chain inside the old two-group bound

Every minimal cover of the active names by witnessing clauses has a private representative for each of those clauses. The [six-representative bound](campaign56_retained.md#why-twelve-forces-six-pairs) therefore forces at most $6k$ active names. With 24 active at issue the witnesses are six disjoint groups of four with no spare hits. Assume just this equality, allowing arbitrary letters inside each group. Each group has a common clause hit by nobody else. Consequently **every transversal** has six private parts.

Call an occupied clause partial if it contains no whole group. By the [two-group argument](campaign58_horizons.md#two-moves-against-a-tripled-installation) partials meet at most two groups. That proof works unchanged for fours. Each affected group has a possible splitting mate among indices $558,\ldots,562,576,\ldots,579$. At most two groups can choose such representatives on a common transversal.

**All sets of incumbents hitting partial clauses form a single inclusion chain.** Equivalently, the sets of partial clauses hit by individual names form a chain. First, two names in different groups must have comparable partial incidence. If each hit some partial missed by the other, a transversal using both would have two split private parts. The earlier bound allows only one. Now suppose two names in one group each had a distinguishing partial, say $C$ and $D$. Any name in the other affected group hits both or neither, by cross-group comparability. Since neither partial contains that whole group, take a member avoiding both. Together with one representative from every other group except the original one, and those two original names, this makes seven private representatives. The two special witnesses are $C,D$. Each other name has its group clause. The same proof applies with just one affected group.

This restricts the [actual incidence search](fiftynine/durable.py) substantially. Choose a strongest member $a$ hitting every partial and a weakest member $b$ in its group A avoiding every partial. Each affected group has a member avoiding all partials since even the largest partial misses one. Use $a$ and such avoiding members elsewhere as transversal $F$. Its union $U$ is the **whole** occupied incidence, since every clause containing a whole group is already hit. Let $P_i$ be its six private parts. Then
\[
                        R=P_A\setminus b
\]
is exactly the set of partial clauses. Indeed every partial in this transversal meets only $a$, and each private clause missed by $b$ fails to contain a whole group.

For the comparison use the [complete profile list](fiftysix/_privatepanels.txt), which indexes $U$ and the six private parts, without prescribing the representatives realizing them. Candidate mates at $i$ must be contained in $U$, hit $P_i$ and miss at least one clause of each other $P_j$. Among the 50 seed-first and 152 middle-first profiles there are, **in each order**, 41, 22, 9 and 2 choices of a profile, part and weakest candidate with $|R|=1,2,3,4$ respectively. The old rule ignoring interactions of mates would allow hits in all five other groups whenever $|R|\ge2$. This is precisely where a second compatibility condition is needed.


**Second compatibility test.** A newcomer $x$ hitting $R$ but missing a clause of $P_A\cap b$ can exist in **zero** of those 74 cases in seed-first order and **60** in middle-first order. In all 60 it necessarily covers all of $R$. This is an unrestricted test over all 1,188 letters, including those outside the old union.

In fact **only A can meet a partial**. If a distinct group B had a member $x$ meeting $R$, its weakest member avoiding all partials could have been chosen as the B representative. This member is one of the nine split letters. To see it, temporarily choose $x$ and avoiding representatives everywhere else. A partial now private for $x$ is missed by that weakest B member. Thus in the original profile some split letter contained in $U$ meets the union of private parts in exactly $P_B$. Simultaneously $x\subseteq U$, and every group must retain a common witness, requiring
\[
  (P_A\cap b)\setminus x\ne\varnothing,\quad
  (P_B\cap x)\setminus b\ne\varnothing,\quad
  P_i\setminus (x\cup b)\ne\varnothing\quad(i\ne A,B).
\]
The [test of all profiles](../test_composition59_durable.py) leaves no such candidate in either order. The nine-letter shortcut is safe because it restricts the *representative*. The newcomer search still uses every letter. Counts of all 74 possible splits are checked against the unrestricted scan. This strengthens the two-group bound without any assumption of an identical issue within a group.

### Which thresholds can coexist?

First allow retirement of any arrival. With 24 at issue the sharp simultaneous guarantees are

| Order | At issue | One replacement | Two | Three | Minimum issue for all four targets |
|---|---:|---:|---:|---:|---:|
| Seed first | 24 | 3 | 2 | 1 | 96 |
| Middle first | 24 | 4 | 2 | 1 | 96 |
| Middle first, cheapest issue attaining the first four | 24 | 4 | 1 | 1 | 60 |

**Useful implication.** For partials $D,C$ whose original sets of hits satisfy $\mathrm{hits}(D)\subsetneq\mathrm{hits}(C)$, every letter hitting $D$ hits $C$. Here $D$ may also be an empty clause on the issue. Choose as A representative a member of $C$ outside $D$, and use $b$ as its splitting mate. All other groups avoid both clauses. A letter hitting $D$ adds a clause outside that transversal and $b$, so must hit $C$ by the [split implication](campaign56_retained.md#why-twelve-forces-six-pairs). No assertion about equal sets of hits is needed.

**First upper bound.** With partials retire $b$. Only the three A survivors and the arrival can be active, since an originally whole group other than A still contributes four and every partial lives in A. In seed-first order a fourth would require an active newcomer $x$. To be active it must hit a previously empty clause or a partial with at most two old hits. Thus it hits $R$, using the implication if necessary. By the 74-case test $x$ covers $P_A\cap b$, which includes every old whole-A witness that could reveal the three survivors. A partial containing all three is also hit by $x$ by the same implication. A nested union of accessible partials cannot reveal all three without one containing all three. This proves the upper bound three. With no partials use the [seed-first bad index](campaign57_horizons.md#a-necessary-test-at-all-twelve-choices). A fourth would require an outsider missing part of the private part there. None exists. In middle-first order without partials, the four bound is immediate.

**Later upper bounds.** Retire the latest arrival each time. Whole-group witnesses have at least three surviving originals, so at thresholds two and one only the partials and previously empty clauses matter. If there are no partials, at most the current arrival is active. Otherwise at threshold $k=2,1$ active originals lie in the largest accessible partial by the chain property. To reach $k+1$ they must fill a partial of size $k$ missed by the arrival, and the arrival must itself count through a strictly smaller original set of hits. The useful implication excludes this. Here retiring $b$ left every original partial hit unchanged. This proves both bounds for arbitrary responses.

**Achieving the second middle-first target.** Take four copies each of $450,486,576,702,774$ and one each of $559,560,561,562$ in the middle-first incidence list. The latter four form A, with nested partials hitting the top one, two and three respectively. On first retirement in the groups ordered $450,486,\mathrm A,576,702,774$ use the respective outsiders
\[
                       162,\quad324,\quad18,\quad18,\quad455,\quad108 .
\]
They preserve a private whole-group witness at the retirement. At turn two insert a copy of 450. If the outsider was retired then a nested partial still has exactly two original hits, whether the first retirement was in A or elsewhere. If the outsider survives and both retirements were in A then the broken group itself has two survivors. Otherwise some partial has a single original hit, and the outsider remains active too. At the final turn keep or restore the outsider if necessary. The [direct test](../test_composition59_durable.py) checks every first and second index. There is no swap cap on this construction.

To attain the second target of two when the adversary may retire a newcomer, some partial is mandatory. The strongest-representative profile above has maximum union and admits a split. Thus only the 50-profile agenda family can be used, forcing the higher issue price. The extra memory at issue is literally a chain of successive partial witnesses.

### Prices and policies on the nine-slot agenda

Each of the six agenda sets in the [old profile table](campaign57_horizons.md#a-necessary-test-at-all-twelve-choices) now has capacity **four**. The restriction still follows by taking a maximum-union transversal. Every mate must pass the same private-part tests separately. Use the first 24 slots in three repetitions of the nine-slot public order and price an issued priority by adjacent swaps from the corresponding slot. For each profile type and slot charge the cheapest priority in the corresponding agenda set. Assign four slots to each of six sets by a minimum-weight perfect matching. The [ledger](../artifacts/campaign59/durable.json) retains every selected slot, raw priority and bill.

| Issue or restriction | Installation | Worst replacement |
|---|---:|---:|
| Seed first, nested policy | 96 | 0 |
| Middle first, cheapest repeated policy, first four | 60 | 2 |
| Middle first, repeated policy with one-swap cap | 65 | 1 |

**Seed first.** The 50-profile restriction to $17,18,\{19,24\},20,20,26$ gives 96. Use four copies each of indices $450,486,576,702,774$ with their indicated markings. For the other agenda 20 issue one of each consecutive index $559,560,561,562$. These indices refer to the order in [the incidence constructor](fiftysix/retained.py), starting at zero. Three nested partials expose successively the strongest one, two and three of the four names. The [direct recount](../test_composition59_durable.py) gives $24,3,2,1$ without changing any issued letter or priority. Simply authorize the retiring name's exact marking on its replacement. All assigned seeds and middles occur on physical paths. The guarantees survive a ban on retiring newcomers.

**Middle first.** The 68-profile, 34-profile and remaining 50-profile families cost at least $73,60,96$ respectively. In the 34-profile family no part can split, including after any single representative substitution, by the [agenda-list argument](campaign58_horizons.md#achieving-both-extrema). Thus after every retirement the first arrival must add a clause outside the union while missing one private clause of the broken group to keep four active. The [necessary price test](campaign57_horizons.md#the-two-sharp-installation-prices) then applies to *each* retiring name. A one-swap cap leaves just $27,29,34,44,44,45$ for the six slots of the profile. Matching with these prices gives 65. In particular every policy at price 60 that attains the first four sometimes needs at least two swaps. That is a lower bound allowing arbitrary subsequent changes.

Use four copies each of the old six letters in agenda, middle, seed order
\[
  (7,2,1), (11,2,1), (19,2,1), (24,4,1), (24,2,9), (26,2,1).
\]
The two schedules above use just the assigned raw priorities of these agendas, which leaves this same incidence. On each retirement at turn one take a cheapest legal outsider missing some broken private clause. The [test](../test_composition59_durable.py) checks this on every issued priority, attaining the indicated cap. These are now three survivors of the broken group and a fresh name with an outside clause. On turns two and three merely reissue the retired letter unchanged. Even if the retired letter is itself the outsider, this costs zero and preserves a singleton.

**Banning retirement of arrivals.** On this repeated middle-first roster the sharp guarantees under the ban are $24,4,2,3$. For each of six first retirements the [ledger](../artifacts/campaign59/durable.json) gives three outsiders with private parts outside the entire issue, the first preserving a broken private clause. Use these in order, independently of later losses of original names. For the upper bound retire in three different original groups, so each retains at least three. At thresholds two and one only the arrivals can then count. Allowing the first newcomer to retire is therefore a real change of quantifiers. This comparison fixes the repeated issuance and does not price the three outside priorities against a further cap.


### What survives when every arrival is protected?

In fact the upper bounds **two at the second and three at the third replacement** with this ban hold on every 24-active issue in either order. If no partials exist, retire three members in three different groups. Otherwise retire $b$ first, and let $x$ be the first arrival. Unless specified, the second and third losses use different groups other than A. Then no original group is small enough to reveal a whole-group clause.

* Suppose $x$ hits neither an originally empty clause nor a partial with just one original hit. Then $x$ is inactive at thresholds two and one. The second arrival plus the originals give at most two by the chain argument. At the end there is at most one original through a singleton partial, besides the two later arrivals.
* If $x$ covers every partial, it takes both slots at threshold two to reveal an incumbent with $x$. To make the second arrival active as well, it must miss that partial and hit some other clause. A previously empty clause would force that partial. Every partial would already have an incumbent and $x$. At the end no original can count, since every partial containing one also contains $x$.
* Otherwise $x$ hits a singleton partial on the strongest member $a$ and misses some partial. The useful implication forces it to hit every strictly larger original partial. By the 74-case test it must cover $P_A\cap b$. For the second loss now retire $a$. The only original whole group that could be revealed would be A, but all such witnesses also meet $x$. A partial revealing a remaining incumbent would have at least two original hits before the losses and therefore also meet $x$. To count the second arrival at the same time it would have to hit a formerly empty clause or a vanished singleton. Either forces that larger partial, a contradiction. At threshold one, after a third loss in another group, no original can count through a partial. Whole-group witnesses still have at least two original hits.

These cases allow the second adversarial choice to depend on the first arrival. A precommitted exclusion of retiring newcomers is weaker than precommitting the actual loss sequence. In particular the middle-first $24,4,2,3$ on the repeated issue is sharp even among redesigns obeying the same announcement rule.


In seed-first order the ban likewise gives exactly **$24,3,2,3$ at issue price 96** with unrestricted incoming priorities. Keep the four-level nested installation. Project the entire permitted alphabet outside the original union and take three masks with nonempty pairwise-private parts, meaning each has a clause outside the union of the other two. The [witness selector](../test_composition59_durable.py) takes the first such ordered triple in incidence order and checks the physical labels. On every first loss a partial with exactly two original hits survives. Adding the first outsider leaves that pair active and contributes a new name. The second and third outsiders guarantee the two and three by their private clauses. None of those witnesses requires guessing the future loss sequence.

### Five withdrawals exhaust the nested installation

The same unrestricted-arrival game has sharp guarantees **$30,4,3,2,1$ seed first** and **$30,5,3,2,1$ middle first**. These assertions optimize the counts without pricing the installation. More generally, with $6k$ active names at issue and $k\ge3$, the first response has upper bound $k-1$ seed first and $k$ middle first. The first upper bound proof above uses only the one-group property, the 74-case test, and the impossibility of revealing all $k-1$ survivors without one witness containing them all. For every later threshold $t\le k-2$ the upper bound is $t$ in either order. Retire a weakest member first and thereafter the newest arrival. No whole group can count. A putative $t+1$ requires an accessible partial with $t$ old names, missed by the arrival, and a separate witness for the arrival. Such a witness had strictly fewer original hits because the first lost member belonged to no partial. By the useful implication it forces the arrival into that very partial. This proof includes the case of an originally empty witness. With no partials only the arrival can count.

At five, issue five copies of indices $450,486,563,576,702,774$ except that the third group uses each of $559,\ldots,563$ once. The [literal checks](../test_composition59_durable.py) give all four lower thresholds with the roster unchanged. Thus in seed-first order simply reissue every lost name. The partial sets of original hits must contain a chain of all sizes one through four, by the upper proof and the four attained counts.

In middle-first order, for each first loss take an outsider missing a common clause of the broken group. The test checks existence among the available letters for all six groups. That clause counts four survivors, and the outside clause counts the newcomer. Keep this one outsider, reissuing it unchanged if lost. For any other later loss insert a clone of group one, which hits no partial. At threshold $t\le3$ at most $5-t$ original names have been lost. The nested sets of hits, with the empty set adjoined, still realize sizes zero through at least $t-1$ among surviving originals, since adjacent sizes change by at most one after any deletions. The outsider hits every original partial and has its own outside witness. This supplies $t$ active names even when the remaining losses all came from the third group.

For $k\ge6$ a static reissue policy cannot attain the whole seed-first string. To obtain counts $k-1,\ldots,1$ with identical rosters needs $k-1$ distinct nonempty partials. At most four are possible by the transversal test. Changing the roster permits a strictly longer guarantee.

### Adaptive replacement doubles the last horizon

With unrestricted legal priorities, the simultaneous upper string
\[
  6k,\quad k-1\text{ (seed first) or }k\text{ (middle first)},\quad
  k-2,k-3,\ldots,1
\]
is attainable for **every $5\le k\le10$** and fails for every $k\ge11$. This gives two different interpretations of the same four partial clauses. A static response can realize four prescribed positive sizes. An adaptive response can use a missing size one unit away, with a choice that depends on the retirement.

For the obstruction, retire $b$ first, then always the freshest arrival. At threshold $t=2,\ldots,k-2$ at most one arrival is still present. At least $t-1$ originals must count, through partials alone. The largest accessible partial therefore had $t-1$ or $t$ original hits. There are only four partials. The $k-3$ different requirements can cover at most eight sizes, giving $k\le11$. Equality would require hit counts $2,4,6,8$. Instead retire $a$ first and then retire the arrival. At threshold nine the remaining ten whole-group hits are too many, and the union of all partials has only seven surviving originals. A single arrival raises that to at most eight. Both adversarial histories are essential.

For attainment take the five-group background of the preceding construction with $k$ names per group. Give A one or two of each of the five nested types $559,\ldots,563$, totalling $k$. On first retirement in seed-first order restore the broken group's visibility with a background letter from a different group. In middle-first order use an outsider missing one common witness of that group. The [physical test](../test_composition59_durable.py) checks, for each first loss, a triple of legal outsider types, each having a private clause outside the issue and the other two. In middle-first order the first outsider belongs to this triple. All three cover every partial. Thereafter use just the three outsider types and a neutral background letter. Choose a background letter missing a fixed common A witness.

At threshold $t\ge2$ after the announced retirement, write $u$ for the surviving outsiders. Use at most two of each type, so each counts through its own private clause. If $u\ge t$, insert a neutral letter. Otherwise the sizes
\[
                         u,\quad u+g_1,\quad u+g_1+g_2,\ \ldots,\
                         u+g_1+\cdots+g_5
\]
have gaps at most two. Here $g_i$ count surviving A originals from strongest to weakest. The last size is at least $t$, since there have been only $k-t$ retirements in total. The four intermediate sizes are precisely the partial loads. To attain an intermediate size $t$ insert a neutral letter. At equality with the final size a common A witness exposes every A survivor, and any outsider missing that witness still counts through its private clause. For a gap choose one more outsider, raising the preceding size from $t-1$ to $t$. This works also when the preceding size was $u$.

There is always capacity. An outsider is inserted only when its new total does not exceed $\min(t,k-t)\le5$. At the last threshold either a singleton outsider is already present or at least one of the three types is absent. Preserve the singleton or introduce the absent type. Thus the response is valid even against adaptively chosen retirements, including repeated removal of the latest replacement. The sharp horizon depends on simultaneous attainment. It does not specify the whole tradeoff when an earlier target can be sacrificed.

### The sharp shortfall for every longer withdrawal schedule

The same calculation answers a quantified question beyond the last exact horizon. Keep $6k$ active at issue, $k\ge5$, require the optimal first response in the adaptive game, and require **at least one active name throughout**. For the later thresholds ask for at least $\max(1,t-\delta)$, minimizing the common nonnegative integer $\delta$. For static seed-first reissue test the same allowance starting already on the first replacement. Then
\[
\boxed{\displaystyle
 \delta_{\rm adaptive}(k)=\max\!\left(0,\left\lceil{k-10\over5}\right\rceil\right),
 \qquad
 \delta_{\rm static,seed}(k)=\left\lceil{k-5\over4}\right\rceil .}
\]
The adaptive value applies to both orders. Its lower bound still holds with the first response unconstrained.

On the weak-first, freshest-next path, at each $t=\delta+2,\ldots,k-2$ at least one original must count. Thus an original partial size $q$ must cover $t$ in the interval $[q,q+\delta+1]$. Four such intervals force $k-\delta-3\le4(\delta+2)$. Equality at $k=5\delta+11$ forces exactly the four sizes $j(\delta+2)$ for $1\le j\le4$, since the intervals must tile with no waste. Retiring the strongest member and then the arrival instead permits at most $4\delta+8$ active names at $t=k-2$, one short. This proves the claimed adaptive lower bound.

For the matching policy take five positive multiplicities summing to $k$, each at most $\delta+2$, in the same nested installation. Keep the same first response, and allocate the three outside types capacities $\delta+2,\delta+2,1$. At $t\ge\delta+2$ every outsider counts. If $u\ge t-\delta$ add a neutral letter. Otherwise the list of six sizes above brackets $t$. If it contains a size in $[t-\delta,t]$ keep it by a neutral replacement, using the common witness at the final size. If there is no such size the preceding size must be $t-\delta-1$, so adding one outsider suffices. The resulting total of outsiders upon such an insertion is at most
\[
                \min(t-\delta,k-t)\le\lfloor(k-\delta)/2\rfloor\le2\delta+5,
\]
exactly within the total reserved capacity. For $t\le\delta+1$ keep or reintroduce the one reserved singleton. This proves feasibility without further restrictions on the retirement policy.

For static reissue, count one at the end forces the first positive partial size to equal one. Consecutive positive partial sizes, with $k$ appended, have gaps at most $\delta+1$ by considering the threshold just before the larger size. There are at most four gaps. Conversely choose the top nested type once, dividing $k-1$ into four positive multiplicities of size at most $\delta+1$. The partials realize precisely the necessary bounds. This comparison keeps the minimum of one explicit. Dropping that minimum would permit losing the final witness entirely.

## Transfers and research limits

The split-candidate test is a return from [whole-history compatibility](campaign59_retirement.md#4-a-price-of-waiting-that-survives-the-whole-game) to the incidence geometry. Considering each mate against just one representative individually allows five spurious partner groups in 33 cases per order. Requiring simultaneous common clauses eliminates every second group. Conversely the chronological distinction here predicts a failure of a prefix-only state statistic. Two identical issue prices can conceal a chain of different lengths, and an observer for the directed fees must keep the roster and availability of retirement before testing equivalence on an accumulated price.

The finite checks concern the ordered physical alphabet and the cyclic nine-slot agenda. The least worst **turnover** tariff for the 96-price middle-first policy with all four targets, and the tariffs for the protected-arrival strategies, remain open. The proof of the general directed criterion gives an algorithm with no small running-time claim. It applies to visible additive transitions and Presburger quotas. Hidden-state nondeterminism, charges depending on an unbounded incumbent set, and concurrent strategies are outside it.
