# Coupling the signs before buying a disclosure

[Forecast](fiftynine/cohort.md) · [Calculations](fiftynine/cohort.py) · [Tables](../artifacts/campaign59/cohort.json) · [Checks](../test_composition59_cohort.py)

## An exact interval between common and opposed errors

Retain the entire [LVIII joint box](campaign58_calibrations.md#one-sign-can-make-thousands-of-quotes-silent), all 134 jobs, the three denominator caps and the closed physical error ranges. Write $a$ for the allowance on reading 8 and $\epsilon=10^{-11}$ elsewhere except the two late contacts. For a named pair let $e_i,e_j\in[-1,1]$ be signed errors in units of their own allowances. Now impose $|e_i-e_j|\le d$, $0\le d\le2$. At zero the errors share a normalized displacement. At two they are independent.

Write $Q(\alpha,\beta,\gamma)$ for the last capped rational strictly before the early tie at errors $-\alpha,+\beta,-\gamma$ on readings 8, 9 and 10. Set
\[
 z=Q(a,0,0),\quad v=(d-1)_+,\qquad
 x_d=\min\{Q(a,v\epsilon,0),Q(a,0,\epsilon)\}.
\]
**Full service remains $W_a(z)$, blind service is exactly $W_a(x_d)$.** The charge is one possible quote when $x_d=z$, two otherwise. In particular *every allowance through one leaves the old shared-displacement bill intact*. The answer beyond one is monotone, with endpoint ties resolved by the strict comparison.

The old shield covers this entire subset of the independent box. Reading 8 can still meet 10 or either late row with both adverse signs together. This gives the second early bound and both late contacts. Any pair omitting 8 cannot tighten the early cap at $z$ by the old box estimates. For 8 against 9 the failed comparison is $F(q;\alpha,\beta)\ge0$, with $F$ the [cleared fifth-to-first tie](fiftysix/twoscales.py) and $\gamma=0$. On the whole slab
\[
 a_{\min}\,\partial_\alpha F>\epsilon\,\partial_\beta F>0.
\]
To certify this use $\beta/\epsilon\in[-1,1]$. The polynomial has degrees at most $(2,1,2)$ in $q,\alpha,\beta$. For the second derivative term test the two $\alpha$ ends and two scaled-error ends, with the three quadratic Bernstein coefficients in $q$. For $a_{\min}\partial_\alpha F$ use its three Bernstein coefficients in scaled error. Test every such coefficient against every endpoint coefficient of the smaller derivative term. All differences have strictly positive Bernstein coefficients on the enlarged $q$ interval. This proves positivity on the continuous prism.

Decreasing the normalized error on 8 and, when forced, decreasing 9 at the same speed therefore worsens the comparison. The critical pair is $(-1,d-1)$. Through $d=1$ the second early bound already dominates. After that the displayed pair is attainable and has the first quoted bound. A disclosed early pair may receive $x_d$ and a late pair $z$. The strict monotonicity of the old late guarantee separates these messages whenever the quotes differ.

### Counting exact silent intervals

For each plateau of $z=q$, its left end in $a$ is included and its right tie excluded. Intersect with the closed parameter range. Clip the plateau by both strict inequalities $F(q;a,v\epsilon)<0$ and the analogous row-10 comparison. Each cut is affine in $a$. Count a plateau iff its included left end survives. The last clipped endpoint is included only when the physical interval ends strictly before a tie. Successive quotes have determinant one and denominator sum above the cap.

The verifier encloses each onset as a ratio of two evaluated quadratics. Scale all six coefficients by the same positive factor to put the largest magnitude at $2^{176}$, then round each down. On $q=m/n$, after multiplying by $n^2$, the two individual enclosure widths are at most $n^2+mn+m^2$. If positivity or strict order cannot be proved this way, compare the original integer expressions directly. This preserves endpoint decisions. The following counts at the five indicated allowances interpolate the old endpoints.

| Cap | $d=1$ | $5/4$ | $3/2$ | $7/4$ | $2$ |
|---:|---:|---:|---:|---:|---:|
|473,859|2,807|2,807|1,769|651|314|
|532,468|2,742|2,742|1,414|451|242|
|532,469|2,742|2,742|1,414|451|242|

Equal counts through $5/4$ at these samples count **nonempty intervals**. They need not preserve interval lengths. The forecast of a change at exactly one allowance unit fails.

The first plateau newly silent under common error is particularly useful. In all three controls its old common quote is $192187/398376$ and its successor $119235/247157$. Retain the exact old left end of that plateau. Solve the strictly increasing comparison in $v$ by rational bisection. The receipts retain two adjacent points of mesh $2^{-40}$ bracketing the first loss of silence, and test the original magnitudes at **both** quote-successor pairs. At the comparison equality the larger quote already fails. The old independent allowance eventually reaches $72952/151219$.

The same bracket works at all three caps. At $d=1552193757987/2^{40}$ the original quote passes and its successor fails. Increase the numerator by just one. Then $72952/151219$ passes and $192187/398376$ fails, already forcing two distinct messages. The critical allowance lies in this bracket near **1.411711999015**.

## Dispatch under a shared bank

Keep the [936 two-bank installations](campaign58_calibrations.md) and their previous prefix code pairs. One bank is shared over all jobs. The release time is the number $j$ of first requests already dispatched, before any replies. We change one rule. Even among jobs with the **same** release status, different first-action policies may now be used. The prefix code pair is installed before release and must remain common.

For a fixed code pair calculate a list of undominated triples $(x,y,c)$ of peak under bank zero, peak under bank one and total bill over both banks in the old units. Early jobs allow different first actions by bank. Delayed jobs must agree on their first action. Rebuild the old recursion on actual masks with each child's maximum and visit sum. Keep the two banks separate **until** the end of addition. If $E,D$ are the respective lists, the exact new frontier is obtained from
\[
           (h-j)E+jD
\]
where multiples are repeated Minkowski sums with repetitions allowed. Prune coordinatewise after each sum. Only then take $(\max(x,y),c)$ and minimize over common installations. Independent receipts within the chosen bank can attain every charged peak simultaneously. Any schedule decomposes into jobs of these two types with this one pair of books, proving the converse. If a separate bank could be chosen per job the maximum would move inside the sum. The previous failure at index 79 with two jobs, one dispatched, gave peak 41 at sum 2,361 against peak 42 by the mistaken calculation.

Preserve all old frontiers for comparison. Refit both three and four jobs on each of the 37 contrary installations. For every point of the early frontier compute the latest number $j_*$ already dispatched that retains the point. Earlier dates can mimic later ones by ignoring information, so this is a genuine threshold. A sign attempt is either delivered or visibly erased. Permit at most one such erasure and one attempt per dispatch gap. Keep a reliable public announcement immediately before replies as the ordinary baseline. If $j_*=h$ there is no need to observe **in advance**, recorded by a null first-attempt date. Otherwise **attempt by $j_*-1$**, reserving the next gap for a retry. A negative date requires a prelaunch slot. The erasure of the first attempt proves necessity. Charge each reached attempt, including the failed one. If even the final announcement uses this channel and can be lost, apply the same one-date advance at $j_*=h$. The delayed script needs the bank by reply time.

**The two populations of 37 are disjoint.** In the original fixed-script model at four jobs, the 1,765 early frontier points across 936 installations have 109 deadlines at zero and the remaining 1,656 at four. On the 37 contrary installations where separately maximizing cohort peaks had failed, refitting changes **102** of the 148 three-job frontiers and **all 185** four-job frontiers. Every installation changes somewhere. Yet within each of those 37, at either tested length the entire refitted frontier is **independent of the dispatch date**. All 359 three-job and 455 four-job early points there survive through final release. At index 79 with three jobs the peak-60 aggregate improves from 3,552 to 3,545 even at immediate disclosure. The forecast of strict refit gains holds, but its suggestion of a strict intermediate optimum on those installations fails. A useful policy diversity effect can be mispriced as a timing effect.

### Aggregate deadlines at arbitrary population size

There is a complementary exact law on **all** 936 installations for the total charge alone. For any one of the stored [LVIII sextuples](../artifacts/campaign58/calibrations_banks.json) write $c,k$ for the delayed and early totals. The best total is
\[
                 \min_{\rm rows}\{h k+j(c-k)\}.
\]
At a fixed installed code pair, total cost is additive. Repeating the best individual delayed and early scripts for that pair attains the best total, even if different scripts were allowed. The old coordinate pruning preserves the minimum. Thus the sextuples are sufficient for this target at every $h$, despite their failure to preserve all joint peaks under refitting.

There are exactly **37 other installations** where $\min c>\min k$. Each requires immediate disclosure to preserve the minimum total, at every positive population. For a prescribed larger budget scan the displayed lines for the latest permitted release. First check whether final disclosure suffices without an advance charge. Otherwise subtract two sign fees and seek the largest $j$ within the remaining budget, then attempt by $j-1$. This gives the sharp date under one visible erasure. Optimize a peak as well by applying the same rule to the corresponding price-constrained refitted frontier when available.

At index 66 the exact total is
\[
       \min(1101h,1070h+46j).
\]
At four jobs this gives 4,280, 4,326, 4,372, 4,404, 4,404 in order of release. At a total budget of 4,374 and one unit per reached sign attempt the latest successful disclosure is after two dispatches. The latest first attempt is after **one**.

### A disclosed pair as the bank observation

Associate one shared hidden bit with two physical installations. On one install the adverse early pair 8 and 9. On the other install the binding late pair with reading 8. Couple this bit to the common bank. This association is an explicit additional contract. It does not require the clock comparison itself to identify an unrelated bank. On the silent side of the bracket no extra clock disclosure is required. On the other side the early and late full-price quote sets are disjoint. A released bit needed by either buyer can now serve both. A clock closing after $k$ first requests cuts the common deadline to $\min(k,j_*)$, and one erased attempt advances the first charge a further gap. This returns a price from a receiver frontier to the original physical tie. If the two bits are independent, their four combinations instead require both disclosures whenever both service choices are forced. Apply this at index 66 and $k=1$. At the lower dyadic contact the bank alone permits the first attempt after one dispatch. At the next dyadic contact a clock sale after the first dispatch forces an attempt **before any dispatch**. Conversely allowing the charge at the first phase date sets a sharp last silent clock contact for that physical purchase. Keep the [seven earlier erased-sign examples](campaign58_calibrations.md#one-sign-can-make-thousands-of-quotes-silent) as controls. In particular a visible erasure does not remove a fixed calibration ambiguity near zero.

## When the installer privately chooses a spare

Keep the [eight redesigned starts](campaign58_calibrations.md#redesign-after-the-second-loss), 36,995 initial price, 3,377 cap, five-name kits, their actual 37 second leaves and both simultaneous bases. Keep the old 59-leaf and depth-nine 45-leaf address controls on their original service. Each public second leaf has already delivered its prescribed old basis. Here an installer may choose **any** admissible member of its five-name kit. The old pair itself is forgotten after that leaf. The sender knows the installed spare, then the third lost name, including possible loss of the spare. The public receiver receives at most $r$ messages about the spare before the loss and a final message afterward. It must output a single eight-row answer for each transcript. The final bill charges each newly installed row at the instant of changing the delivery. Compare one and two such changes. A public prescribed purchase needs no spare index.

For a leaf admitting several old pairs, their union is the omitted triple $T$. A third loss outside $T$ leaves seven old rows common to all these histories. Every such loss therefore forces the unique basis consisting of those seven and the purchased spare. There are eight distinct such deliveries per spare and they are disjoint across spares. A spare loss needs an all-old basis and can share the original one with the interior losses. Conversely, testing those eight extensions in **both** systems decides which kit members can serve. One change suffices. For $s$ admissible members the sharp worst final alphabet after $r$ earlier messages is
\[
                 1+8\lceil s/r\rceil .
\]
This follows by balancing the early partition. The original prescribed-purchase control costs nine terminal names. With no final message a common answer fails.

At a singleton leaf the old pair is determined. Let $V$ be the nine still available old names and $z$ the one omitted from the installed delivery. An all-old answer omits one $j\in V$. It covers loss $j$ and loss of any spare. A spare answer uses seven from $V$, so its omitted pair $\{u,v\}$ gives an edge serving either of these losses for that particular spare. It costs one change when $z$ is an endpoint, two otherwise. All-old alternatives cost at most one change. Determine feasible edges by the simultaneous integer null-vector tests. For each block of private spares and each nonempty set of all-old answers, subtract covered old losses. The remaining minimum number of edge answers is additive over spares. Compute each by covering the first uncovered loss and recurring on the remaining mask. This is necessary since a spare-specific delivery is unusable on another spare. It is sufficient by using the indicated terminal answer. Minimize the maximum block bill over all partitions into $r$ parts. A forbidden two-change repair is never priced as a purchase at an earlier date.


### Joint optimum on the eight starts

At **every** start and under either change cap the sharp common terminal alphabet is as follows.

| Early kit messages | 1 | 2 | 3 | 4 | 5 |
|---:|---:|---:|---:|---:|---:|
| Worst terminal messages | 25 | 17 | 9 | 9 | 9 |
| Terminal bits | 5 | 5 | 4 | 4 | 4 |

For the converse, leaf 10 (indices from zero) has exactly three admissible kit members. They are $6,17,25$ at two starts and $6,17,24$ at six. Every final outside delivery there really must replace a row. The listed bounds are attained with just **one** replacement at the final wire. With fixed fields, earlier bit fee $u$, final bit fee $v$ and a fee $w$ per new delivered row, the exact worst extra price is
\[
                        w+\min(5v,2u+4v).
\]
The two-message early option helps if the terminal alphabet is priced by size, but does not reduce a whole binary bit. This pricing excludes the fixed earlier purchase charges, and requires one public convention across leaves.

The change allowance does matter on a particular receiver. At leaf 36 the admissible kit contains only 31. Allowing two replacements reduces its terminal alphabet from **eight to five** on each of the eight starts. This is the only singleton-leaf price change across all 176 singleton leaves. Both alphabet sizes require three fixed-width bits. A pricing scheme that records only the global peak or the fixed-width charge would miss the local improvement. The reverse transfer to the [five-write calendar](campaign59_ballotfive.md) is to ask for the whole family of prices under locked purchase orders. There the same optimized prices hide four independent distinctions in the ordered bills.

## Research omissions and constraints

### Policy restrictions

None affected the coupled-error, disclosure or spare exercises.

### Interrupted investigations

The first grouped clock and bank calculation was stopped before archival during expensive Pareto pruning. The replacement uses monotone prefix minima, memoized cohort sums and certified short enclosures with an exact fallback for onset comparisons. The full requested 37-bank control population was retained.

### Mathematical obstacles

Aggregate deadlines hold at every population size. The complete refitted peak-versus-total frontier is tabulated at three and four jobs on the 37 contrary installations. Whether its release-date independence extends to every larger population remains open.

### Technical limitations

The coupling tests count nonempty silent portions and certify a first witness. They do not measure total silent duration. The spare calculations retain the original installed leaf assignments. A simultaneous redesign of the installation and the new two-message stages is open.

### Scope deviations

The new sign experiment uses a shared bit by explicit construction. A reliable final revelation is distinguished from a lossy early purchase. The earlier 59-leaf and address controls retain their original charges and service rules. The private installer has no extra access to the forgotten old pair after the public leaf.
