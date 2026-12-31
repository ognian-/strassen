# Walsh · The price of a refreshed answer at every deadline

[Forecast, including the two failed lower tests](sixty/choices.md) · [Policies and raw game](sixty/choiceswalsh.py) · [Every list](../artifacts/campaign60/choiceswalsh.json) · [Two dates](campaign58_choices.md#unequal-service-menus-on-the-same-walsh-list) · [First three dates](campaign59_renewals.md#certify-the-hidden-address-only-on-the-long-paths)

**Exposed certification by the end of each service has exactly the verified tariff at twice the list lengths.** Before any raw questions the corresponding multiplier is three. This holds at every nonnegative fee for any number of dates and any number of hidden replacements under the block law below. The service-only price can be strictly lower. Paying for the time of a single change does not help here.

Keep fresh physical words at each date, the same ordered list of $n$ refreshes and a single reply error shared across **all** raw reads and exposed refreshes. Verified writes are reliable. There are four posted ORs in two halves. Wrong and correct postings are both allowed at a stale address. The public $j$ can be stale throughout. On dates two and later an additional $k\ne j$ may be stale simultaneously. It persists, may be replaced at most once, or may renew freely. A replacement can keep the same name. The known-time controls split the three late services as $2+1$ or $1+2$. Both blocks have unknown names. Even at an announced transition no actual name is supplied.

At $N$ dates take the minimum of $r+Nnp$ over the following supporting points $(n,r)$, where $r$ counts worst-case raw reads. Each table holds separately for every public $j$.

| Exact service | Verified | Exposed, service only |
|---|---|---|
| Three dates, persistent | (0,29), (1,23), (4,13) | (0,29), (1,25), (3,21), (8,13) |
| Three dates, free renewal | (0,29), (4,13) | (0,29), (2,23), (3,21), (8,13) |
| Four dates, persistent | (0,39), (1,31), (4,17) | (0,39), (1,33), (4,26), (8,17) |
| Four dates, one replacement, either announced boundary or hidden | (0,39), (1,33), (4,17) | (0,39), (2,31), (4,26), (8,17) |
| Four dates, free renewal | (0,39), (4,17) | (0,39), (2,31), (4,26), (8,17) |

Unit loss retains the verified points $(0,11),(2,7)$ at three and $(0,15),(2,9)$ at four. Exposed service and end certification both double the supported list lengths. With prior certification triple the verified lengths as before. The earlier announced-name experiment is a different control.

For example, at $p=1/2$ three persistent services cost **25** whether or not final certification is required. Prior certification costs $23+9/2=55/2$. At $p=1$ the same comparison is $28$ with one exposure for service only, against $29$ with two exposures or no list for end certification. At four dates the two boundaries supporting just a verified public refresh under a single replacement are $4/3$ and $3/2$. Free renewal removes that interval. Thus an additional *possible* change matters even without learning the actual change times.

## Constructing the upper policies

The physical decision is [the placement equality times the indicator that at least one selected OR is zero](campaign53_interfaces.md#computing-the-walsh-choice). Two endpoints select the half when equal, and each OR occupies two cells. Keep the [previous raw policies](campaign59_renewals.md#certify-the-hidden-address-only-on-the-long-paths), including honest and robust counts. Once a cost exceeds its honest cap, or an inconsistency proves a lie, later raw reads and exposures are truthful. A path within the cap need not prove anything.

* Without refresh use $8,9$ initially and $10,11$ later. Refreshing everything verifiably gives $4,5$ throughout. A doubled list certifies every refreshed OR on agreement. A discrepancy spends the lie. Restore that OR with two honest reads and use two placement reads when all other needed ORs are known. With unit loss the unrefreshed depths are $2,3$ then $4,5$. Refresh an entire half verifiably or twice under exposure to retain $2,3$ throughout. In the exposed unit control a discrepancy can require two honest OR reads, with no remaining doubt at the other address.
* One exposed slot at $j$ and one opposite give $6,7$ initially and $8,9$ later, ignoring postings at the later dates. Doubling $j$ improves the initial depths to $4,5$. These attain the three-date extra vertices and the two-slot vertex at four.
* For four single exposures use only the selected half. Ask the two endpoints. If they differ, repeat both until an inconsistency and take one deciding read there. An inconsistency spends the error, making both exposures trustworthy. With agreement and a reported zero, read that OR's two cells. If consistent, check placement equality with repeats. If contradicted the error is spent. Read the indicated group again if its mate is reported positive. When both report positive read both cells of each until an inconsistency, then recheck the affected pair honestly. If both agree the product is one, so even unequal true placement gives the same answer. The [check](sixty/choiceswalsh.py) exhausts all 64 endpoint and cell patterns and every lie position including the two exposed bits. This costs $6,8$. After exceeding six, later placements alone cost two. Thus at most $4\cdot6+2=26$ is needed.

### When a truthful service exceeds eight

With just $j$ refreshed, pay $4,5$ initially if verified and $6,7$ if exposed. Use the [LIX identification policy](fiftynine/turnthree.py) for earlier late services. With $j$ in the selected half, treat even a verified refresh as exposed. Ignore both postings. Otherwise at most one posting can be false in the half. If a posted zero exists, try to confirm it first. If both are positive, seek a positive cell in each before confirming either. Confirming a zero refutes the posting, so **only a genuinely false posting certifies the outsider**. The first failed positive search costs at most eight on honest paths, the second up to ten. The latter requires a confirmed absence at the second address. The code checks this implication with each order, retaining the actual lie controls. Robust cost never exceeds twelve.

When an outsider has been certified, try that name first if in the opposite half. Now another honest path above eight certifies a **different** name. Any path above eight without this justification identifies a spent lie. Thus over the two early late services, persistence permits at most one long honest path, and one replacement permits at most two. If the permitted changes have been exhausted **after a certification**, use $8,9$ at the final service with the certified name. Otherwise allow $10,11$ ignoring the posting. With no replacement the last three bills total at most
\[
             \max(8+8+11,\ 10+8+9)=27.
\]
With one replacement they total at most $\max(8+10+11,\ 10+10+9)=29$. If an early late service exceeds its honest allowance with the lie provably spent, six honest reads suffice on each later date. Costs up to twelve then still fit both bounds, even after a previous honest ten. With the lie provably spent at the initial date use the six-read fallback immediately. These bounds give the one-slot vertices, including both announced schedules using the same unaided policy.

For certification by service end, double a verified installation. On a disparity in the public double restore the true bit with two honest reads. At date one, placement then adds at most two. Later, six honest reads are enough even if charged on top of the restoration. Every remaining service can use that same honest fallback without another disparity. A triple in place of each verified bit supplies the exact answer before any raw reads. Necessity for that earlier deadline uses the [two physical words](campaign58_choices.md#certifying-the-refreshed-ors-changes-the-entire-exposed-tariff) differing in just one OR with weights two and three. Every address may be the only wrong posting after the first date. Both words can give an identical transcript on at most two exposed copies. Force all refreshes honest for the verified lower bound.

## Lower bounds holding the list fixed

Let $T(S)$ be the minimum worst truthful depth among policies valid under one lie at one date, and $L(S)$ the minimum robust depth. Use the [one-stale subgames](campaign57_choices.md#why-these-are-exact) on the suspect set $S$, keeping the actual list, and strengthen them below for certification. The lower tests do not require a tree attaining both minima simultaneously. A single verified or three exposed copies of any address suffice. A triple can simulate extra copies, outputting the true value for extras and retaining a spent error if observed. Every additional list position has nonnegative fee. All orders of a given multiplicity yield the same game since the writes precede raw queries.

Reserve the lie for the final block. First charge $T(\{j\})$. For a block of $m$ services sharing one outsider let $D_1=d(\mathrm{all})$, where $d=L$ if this is the last block and $d=T$ otherwise. Use
\[
 D_m=\max\left\{U+D_{m-1},\
 \max_{\substack{j\in S\\ |S|\ge 2}}\left[T(S)+
       \min_{k\in S\setminus\{j\}}\big((m-2)T(\{j,k\})+d(\{j,k\})\big)\right]\right\}.
\]
The second term chooses a hard honest first service. At least one outsider in $S$ remains possible. Give its name away for the rest of the block. The first term forces an honest service of depth at least $U$ on which **every outsider remains possible**. At the honest client all posted ORs and refreshes equal the true vector $g$, of weight two or three. Include as spent alternatives every legal $g\oplus e_i$ with no refresh at $i$ or only one exposed copy there. Use the largest truthful depth over these roots. Consecutive blocks have independent potential names so their bounds add. The larger of the two known-time lower bounds holds also with hidden timing.

### The two lists that determine the final certificate

Give doubles the favorable interpretation of verified values. For each fixed outsider include the roots where either or both potential stale entries may have changed, retaining all putative true vectors of allowed weight with at most one mismatch on the single exposures. Keep the whole raw decision **and** all selected single ORs as terminal answers. On the [eight older roots](campaign58_choices.md#certifying-the-refreshed-ors-changes-the-entire-exposed-tariff) a public double and an opposite single still require eleven raw reads in the worst case.

After these tests just two list shapes still dipped below the proposed tariff. Both have a double at $j$. The first has a single opposite, the second a single at every outsider. At the all-correct posting $g$ of weight three with its zero at $j$, include as alternatives the three weight-two vectors obtained by turning off each outsider in turn. That gives 120 raw words. The 48 truthful words having OR vector $g$ keep every outsider possible. A changed unexposed address can **still have an unused lie**.

Track the full set $X$, clients still entitled to a lie $Y$, and those still on an honest $g$ path $V$. Given the side $M$ answering as observed, update by
\[
       ((X\cap M)\cup Y,\ Y\cap M,\ V\cap M).
\]
Stop for free when $V$ is empty or the answers required on all of $X$ agree. A constant question need never be asked since its honest side would leave all three sets unchanged. Require both sides of any other attempted question to pass the remaining deadline. With one opposite single the root sizes are $120,96,48$. With three singles they are $120,48,48$. Across all public addresses the deadlines **six and seven fail** respectively. Hence $U$ rises to at least seven and eight on these lists. This also raises $T(\mathrm{all})$ and $L(\mathrm{all})$ where necessary. The [full archive](../artifacts/campaign60/choiceswalsh.json) now gives the matching piecewise linear prices.

The distinction transfers to [the installed calendar comparisons](campaign60_choicescomparisons.md). An honest path can remain compatible with many future changes while its alternative clients still have a lie to spend. In a follow-up ask for a different late answer after one cheap path and preserve the label of those clients separately. Conversely, split an exposed list at its last question and allow that one probe to depend on a preceding raw answer. The eight hard roots are controls for testing whether the fixed-list price still applies.


## Any number of dates and unannounced replacement times

The four-date comparison extends exactly. For **every** $N\ge3$ let $R$ be the allowed number of outsider replacements in the $N-2$ boundaries between the $N-1$ late services. Each boundary can renew the name, including retaining the previous one. Knowing the exact calendar of $R$ such opportunities in advance still gives the same price as allowing any $R$ hidden changes.

Take the minimum of $r+Nnp$ over the following attainable **candidate** points. Some never appear on the lower envelope.

| Refresh count $n$ | Exact verified service, $r$ | Exact exposed service, $r$ |
|---:|---:|---:|
|0|$10N-1$|$10N-1$|
|1|$8N-1+2R$|$8N+1+2R$|
|2||$8N-1$|
|3||$8N-3$|
|4|$4N+1$|$6N+2$|
|8||$4N+1$|

Unit loss has verified points $(0,4N-1),(2,2N+1)$. Once again end certification on exposed renewals simply doubles the verified list lengths and prior certification triples them. Unit-loss service alone already has the double-length price.

For the upper bounds repeat the policies above. For the one-slot policy, every honest service above eight except possibly the last certifies a new name different from the last name learned. These charges can therefore occur at most $R+1$ times. Begin the late services with allowance eight per date, a bank of $R+1$ increments of two and an extra one for the shared lie. If all the increments have been used the final outsider is known. Otherwise the eleven-read fallback still fits. Before the final service switch to the known-outsider policy once every increment has been consumed. For an earlier service with an increment available the robust twelve can exceed the truthful ten by two. This reveals the spent error, and the next date saves at least two by the honest fallback. A path costing nine or ten with no valid certification of a changed name may use the same fallback, since such a path also proves the lie spent. This argument makes no advance use of the boundaries.

### Lower prices per repeated and replaced date

The induction depends on the distinction between preserving **one** outsider and preserving **all**. For a fixed list and any integer $h$ below the search ceiling, certify a lower bound $I+h(m-1)$ per block for $m\ge1$. With the notation of the block recursion, an intercept $I\le d(\mathrm{all})$ is valid if either $U\ge h$ or there is some $S$ containing $j$ and an outsider such that
\[
  \min_k T(\{j,k\})\ge h,\qquad
  T(S)+\min_k d(\{j,k\})\ge I+h
  \qquad(k\in S\setminus\{j\}).
\]
Indeed use the first term of the recursion repeatedly or its second term once. Use one intercept for a block reserving the lie and a possibly different one for the final block. Search the integers $0,\ldots,10$ for $h$ in the exact problem. Any successful choice gives a valid bound.

Two more tests were needed for this extension. They use the full populations in the archive and retain the alternative clients' reply rights.

* With a double or triple public refresh and a single opposite, retake all eight 120-client roots of LVIII. The truthful subpopulation has size 72. Deadlines nine on those truthful paths and ten for the full root both fail. This raises the *truthful* charge to at least ten, even if an outsider may be disclosed by the long branch.
* With just a single at the public suspect's mate, leave $j$ unrefreshed. Post ones at $j\mathbin{\mathrm{xor}}1,j\mathbin{\mathrm{xor}}2$ and zeros elsewhere. Report one at the mate. Include every OR vector changing at most one outsider and possibly $j$. For $V$ require only agreement on the outsiders. There are 168 clients, 144 with a lie remaining and 72 retaining every possible outsider on an honest path. Deadline eight fails for each $j$. Thus $U\ge9$ on this list. Freely varying even one coordinate while requiring persistence of **all** outsider names eliminates an apparent break in the doubling law.

Write a row $(n,a,h,b)$ when $n$ refreshes cost at least
\[
                    a+h(N-2-R)+bR
\]
raw reads, by adding the first service and the final intercept to get $a$, and using the reserve intercept $b$ for each of the $R$ other blocks. Ignore any row increasing all four quantities weakly relative to another. The [archive](../artifacts/campaign60/choiceswalsh.json) gives the following remaining ordinary rows separately for each $j$.

| Goal | Undominated lower rows |
|---|---|
| Verified | $(0,19,10,10),(1,15,8,10),(2,13,8,8),(4,9,4,4)$ |
| Exposed service | $(0,19,10,10),(1,17,8,10),(2,15,8,8),(3,13,8,8),(4,14,6,6),(5,12,6,6),(6,11,6,6),(8,9,4,4)$ |
| Exposed final certificate | $(0,19,10,10),(1,17,10,10),(1,19,9,10),(2,15,8,10),(3,15,8,8),(4,13,8,8),(5,12,8,8),(6,11,6,6),(8,9,4,4)$ |
| Unit, verified | $(0,7,4,4),(1,7,3,4),(2,5,2,2)$ |
| Unit, exposed | $(0,7,4,4),(1,6,4,4),(2,6,3,4),(4,5,2,2)$ |

Each row costs at least the candidate envelope. For verification interpolate between candidate lengths zero and four at the extra length two, using $8N-3\ge7N$. For service alone use lengths four and eight at the extra lengths five and six, except at five and $N=3$ where lengths three and eight suffice. For end certification interpolate at one using zero and two, and at lengths three through six using zero and eight. For unit loss interpolate between the two displayed candidates. These inequalities use $0\le R\le N-2$.

### The two exceptional certification rows

A double or triple public refresh with a single opposite is recorded separately as $(-1,8,7)$ after the length. It admits the two block bounds $8m,7m+3$ and both increase by one on the last block. The archive checks both intercept tests. Let $B=R+1$ count the blocks and $F=N-1-B$ the ordinary repeated dates. The first date costs at least four. Thus total raw cost is at least
\[
           8N-3+\max(0,2B-F).
\]
Even at length three the interpolation between the claimed final-certificate candidates of lengths two and eight exceeds $8N-3$ by only $(3B-2F)/3$, no more than the displayed correction. At length four the extra refresh cannot improve this comparison. This completes the all-length proof. A change that must always select a different name even in the announced-calendar lower test, an unreliable boundary signal or a fresh lie per block would require separate arguments.


### An odd-length transition and two different critical fractions

The formulas have a further consequence about the value of knowing *how many* renewals are allowed. Keep $N\ge4$. Call a length supported if it wins strictly on an open interval of fees. The one-refresh policy is supported under verification precisely for $4R<N+1$. The corresponding inequalities for end and prior certification are identical at lengths two and three respectively, with the rescaled fees. Indeed this compares the middle price with the segment from zero to four, of height $(34N-2)/4$ at length one.

For exposed service alone the three-refresh point is now dominated by lengths two and four. Lengths zero, four and eight are always supported. Put $D=N-2-2R$, the excess of ordinary repeated boundaries over replacement opportunities. The rest of the support is exactly

| $D$ | Additional supported lengths |
|---|---|
| At least two | One |
| One | One and two |
| At most zero | Two |

For this calculation, at one compare with the chord from zero to two, at two with the chord from one to four. The respective strict tests are $2R<N-2$ and $4R>2N-7$. Also the length-two point is strictly below the zero-to-four chord. At the right endpoint of these tests, the slope to eight from four is $(2N+1)/4$ in units of raw reads saved per refresh, strictly less than the incoming slopes from each of zero, one and two. Thus no other point can intervene. Only **odd** lengths can have the middle behavior. At $D=1$ the two-refresh choice occupies $N-3/2<Np<N-1$, followed by one refresh for $N-1<Np<N+1$.

As $N$ grows, a replacement fraction strictly above one quarter eventually leaves the verified and certified bills unchanged by any further increase. A fraction between one quarter and one half still leaves the exposed service-only price sensitive to replacement at some fees. The difference is operational even though telling the calendar in advance buys nothing. A stronger control is to reveal only the outsider name just before the last fresh boundary, with no change to the installed list or shared error budget.
