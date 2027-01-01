# Which first response is irreplaceable?

[Predictions](campaign62_horizons_predictions.md) · [Other interventions](campaign62_horizons.md) · [First two experiments](sixtytwo/horizons_clock.py) · [Price and schedule records](../artifacts/campaign62/horizons_clock.json)

## Only one initial seed can protect every retirement

Use the [LXI protected service](campaign61_horizons_roster.md) at eleven. Fix the seed for the **first replacement** before the first removal. Allow all legal seeds subsequently. Seed 1 still achieves installation 254 and turnover three simultaneously. Seed 9 defeats feasibility at that minimum installation even without a turnover cap.

To check necessity, equality in the [gap proof](campaign60_horizons.md#what-protecting-every-new-name-changes) forces partial sizes 2,4,6,8 in one group A. Index the six groups from zero. The [two possible transversals](campaign61_horizons_roster.md#why-these-prices-are-unavoidable) are $(450,486,563,576,702,774)$ and $(451,487,563,577,703,775)$ with weakest A member 559 and 558 respectively. As before denote the partial clauses by $R$, the whole occupied union by $U$ and the private parts by $P_i$. A is group 2.

Retire a member of group 3 first. At threshold ten the answer must include eleven names. Partials can contribute at most eight originals and there is only one arrival. A surviving clause carrying a whole group is therefore necessary. Only the broken group has one below eleven, so the first arrival must miss something in $P_3$. Next retire a strongest A member. At threshold nine no whole group is visible. At most seven surviving originals lie in partials, so both arrivals must count. In particular the first must have met $R$ or an originally empty clause. This proof allows every mixed installation with that transversal. Its union equals the occupied union, and a shared witness at the first retirement must be private on the transversal.

For each seed test **every** letter among 1,188 for those two necessary incidence conditions and availability as an arrival. For an initial removal in any other group outside A repeat the test there. For A require a miss on $P_A\setminus R$ and take a strongest removal first. Both profiles give

| First seed | Group 0 | 1 | A | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
|1|384|256|9|90|79|382|
|9|384|256|9|0|79|382|

In particular looking just at A gives the wrong prediction. At either seed its nine options require at least three swaps from raw 35 or four from 59. In the first profile at seed 1 use outsider indices $234,180,348,348,126,126,492,288$ on the eight group and raw-priority pairs of the 254 installation in ledger order. Each costs at most three. For every choice the exterior incidence $X$ is reusable at cap three from every installed raw source. The check finds common $Y,Z$ with $X\setminus Y$, $Y\setminus X$ and $Z\setminus(X\cup Y)$ nonempty and a neutral option from each source. Thus the [earlier issue rule](campaign61_horizons_roster.md#how-to-reuse-two-types-and-keep-a-third-in-reserve) applies verbatim after the initial choice. Its installation dual and the forced A cost still apply. Retiring a strongest A then **its replacement** defeats even seed 1, with at most seven relevant originals and one newcomer at threshold nine.

## A decision is due before the second denial

Keep [both priority registers](campaign61_horizons.md#two-priorities-one-physical-clock), 128 windows at each of 73,728 and 90,112, both services and all four ceilings. Each sender has one ordinary bit and one common predicate of a prefix increment $P_j-P_i$ available only once reached. On short-service loss 31, for **every** client whose original acceptable interval was exactly 31 through 35 remove date $32+\Delta\bmod 3$, where the remainder is taken before addition. Here $\Delta$ is the measured increment on $(4,8]$ in the first register or $(1,2]$ in the second. Leave every other decision unchanged. This embeds both earlier three-client failures. A supplemental message can now arrive only after an actual denial at the affected date.

| Extra message | After first denial | After second |
|---|---|---|
|One common Boolean predicate of $\Delta$|Impossible|Impossible|
|One arbitrary advice bit for that client|Sufficient|Impossible|
|Full client identity|Sufficient|Impossible|

All four reached intervals $(1,11],(2,12],(1,13],(0,14]$ give **the same table**. Without a supplement all fail. On each original isolated triple the single common predicate $\Delta=0\pmod3$ still suffices after the first denial. The loss of this property comes from having to cover all windows.

Even perfect disclosure after a denial cannot enlarge an original rectangular first-action interval. There still must be two later acceptable actions unless the null is available. This retains the complete four-interval reduction. For each surviving interval keep a Boolean variable per ordinary answer and one shared across both registers per distinct dry increment. All earlier conflict edges force different ordinary answers. All other edges force distinct ordered pairs of bits. Install either one bit per $\Delta$ or one per client for the supplement. In each resulting group intersect the actual sets at date 31. Take the earliest common dates until disclosure, then the earliest common dates within each live answer. Treat a null as terminating. Greedy choice loses no continuation because an earlier offer leaves a superset of strictly later options. A failing group stays failing upon enlargement with the same bits. Remove dispensable members one by one, forbid the offending assignment on this smaller set, and repeat to satisfaction or exhaustion. The witnesses give the initial ordinary partition, the shared predicate, the live bit and every actual conditional schedule. The [independent replay](../test_composition62_horizons.py) checks all 256 windows at both horizons.

For the last entry in the table suppose any advice could work after the second denial. In a group still containing a damaged client, let $s$ be the second date. Each client with a later alternative can accept $s+1$ or $s+2$, since at most one date is missing. In a group without damage no extra advice is needed. A single arbitrary bit can therefore simulate that disclosure, already ruled out by the test. This is the reverse of the [protected-name obstruction](#only-one-initial-seed-can-protect-every-retirement). Given the whole protocol one can accept a late choice exactly when the early action lies in every allowed continuation set. Marking just the missing coordinate can still be weaker than one bit about that set.

## What one more binary reading buys

[Price calculation](sixtytwo/horizons_flags.py) · [Literal policies](../artifacts/campaign62/horizons_flags.json) · [Full three-flag optimum](campaign61_horizons_meta.md#when-are-three-binary-flags-worth-purchasing)

Retain the four tight opening histories on the 3,012 weighted tuples. Use every distinct first question installed on an earlier three-flag hull vertex at that opening. After paying $\alpha$ allow **three** further binary questions on individual passed ranks at fee $\beta$. A site may be repeated. Let $M=187489$. With these fixed choices of opening, strict improvement on the no-flag optimum is exactly $M\alpha<\max(a-b\beta)$ over the following rows.

| $a$ | $b$ | First mask | From $\beta$ |
|---:|---:|---:|---:|
|23449|542193|12703|0|
|22497|397665|12703|119/18066|
|22105|375745|12703|49/2740|
|17849|213729|12703|133/5063|
|13417|47281|12703|277/10403|
|10289|0|4383|3128/47281|

All use passes $1,2,3,4,5$ and first pair $(2,3)$. The last is tied by $(2,4)$. Comparing these lines to the [old unrestricted three-flag envelope](campaign61_horizons_meta.md#when-are-three-binary-flags-worth-purchasing) gives a strict gain for **every** $0\le\beta<3128/47281$. This establishes an enlarged region even without restrictions on the opening. It leaves open still better first masks or new openings with four purchases.

For example on the penultimate segment, a no from mask 12703 calls for an ordinary test. On yes ask whether site three has rank 0 or 2. Accept immediately if so. Otherwise ask whether site five has rank 0 or 1. On yes test whether site four has rank below 3. On no test whether site two has rank 0 or 2. Accept on either successful last check and pay one ordinary test otherwise. This reuses a component of the **original** question to route the rest.

For exact pricing retain the earlier twin checks on the actual rows. A pure cell stops. Five passes in a mixed cell allow one last ordinary test, and four passes allow a choice among all three next ordinary sites, paying for the chosen test and continuing only after a pass. At a binary question admit all seven bipartitions of any one passed site. With just one binary question left keep only the cut accepting every rank absent from the rejected rows. Earlier twin and equal-support tests ensure all remaining cells require their ordinary cost. Keep the lower hull of the pair of masses for extra binary calls and ordinary work at each node, adding child pairs at the same common price. This gives 7,6,8,8 vertices on the four openings. For opening exposure $n$ and baseline remaining ordinary work $e$, the pair $(x,y)$ yields $(a,b)=(M(e-y)/n,Mx/n)$. Every active segment has its literal tree in the record.

## The larger completion probe removes 87 more ledgers

[Two centers at edge three](campaign61_horizons_meta.md#two-centers-on-edge-three) · [Literal subtraction](sixtytwo/horizons_slots.py) · [Ranks and survivors](../artifacts/campaign62/horizons_slots.json)

At this boundary there are 18 products and 12 positions on either long leg. Of the 141 ledgers passing the earlier projected-span test, **at most 54 remain**. In particular type 12, where two ledgers had passed, is excluded. No affirmative decomposition follows.

| Centers | Prior survivors | Excluded now | Still possible | Trial pair passing |
|---|---:|---:|---:|---:|
|00|13|12|1|1|
|01|22|16|6|4|
|02|22|16|6|3|
|03|18|10|8|3|
|11|0|0|0|0|
|12|2|2|0|0|
|13|27|13|14|5|
|22|0|0|0|0|
|23|27|13|14|4|
|33|10|5|5|5|

For a block observation with left and right maps $P,Q$, charge
\[
 c(M)=\operatorname{rk}(PM)+\operatorname{rk}(MQ)-\operatorname{rk}(PMQ).
\]
This is the minimum completed rank. First take independent pivots of the common corner. On its complement the two border ranks add, since the common corner there vanishes, and one can zero the remaining unknown rectangle. Thus $c$ is subadditive by adding completions. A product $(s,u,v)$ has price at most that of its short matrix $L_s$ by transporting a completion through its two long vectors on the quotient. With equality of target price and total budget every subtraction of one or more specified products must subtract **exactly** their charged prices. This conclusion requires tightness. For ordinary scalar and alternating budgets with slack use the earlier one-sided test instead.

Choose the first two distinct demanded short labels active on scalar 9. Where label 1 occurs, enumerate its **entire** pool passing the earlier small partial, scalar and alternating tests. Keep all representatives before any projection of the supports. This reuses the [old reduction](campaign61_horizons_meta.md), which permits a common change among the three exterior blocks on one long leg and the inverse transpose on the other. The same applies within each type of center. These changes preserve all the new completion prices too, since all equal types use identical quotient maps and the changes commute with the local observations. No simultaneous reduction of two products is assumed.

Lift each representative back to twelve coordinates. Impose the eight orientations of the larger partial observation 0 and the eight old observations 4 and 5 from the [installed list](../artifacts/campaign58/horizons.json). Every ledger here is tight at all these probes. Check the original partial ranks after subtraction by Gaussian elimination on the whole board. For example in the 00 ledger at zero-based index 72 the allowance for label 1 at the first orientation is six from 128. The admissible earlier slot with masks $(55,28)$ leaves 124, above 122. The 87 excluded ledgers fail on all **12,508** retained label-one trials across them. The program can stop an affirmative individual search after two witnesses. An empty label-one pool after full checking is the only exclusion used.

**Two literal subtractions.** On each remaining ledger take up to two passing representatives for each of the prescribed labels, limiting the earlier pool itself to two for other labels. Change the second representative through all exterior permutations and, where available, the swap of equal centers. Subtract the actual products together, including all cross entries, testing all scalar and alternating allowances and the sixteen tight partial charges. Probes on which just one has a positive charge have already passed on that representative. Of 486 pairs tried, the first failure was a scalar on 393, an alternating image on 34, a larger partial image on four and an earlier partial image on 30. Stop at the first success per ledger. The last column gives 25 such ledgers. **The 29 other trial failures give no further exclusions.** The short list of pair choices can be asymmetric under transpose.

On 00 ledger 40 the first two trials are particularly informative. Use $(3,48,16)$ and $(5,16,48)$, writing the short label first. Individually the first orientation leaves 122 and 120, just enough. Jointly the cost is 120 instead of 114. Moving the second product alone by a permutation to $(5,64,192)$ gives **114** and passes every trial. This is the reverse test for [shared resources on the launch board](campaign62_horizons.md#two-precommitted-pairs-and-two-advances). Both individual products cost exactly the same before and after the move. The legal joint purchase depends on their relative placement. The next complete test should quotient the second placement by the stabilizer of the first, retaining arbitrary changes of basis on the unused exterior subspace.
