# The same loss can bring back a different installation

[Study](campaign61_rightsets.md) · [Forecasts](sixtyone/rightsets.md) · [Independent checks](../test_composition61_rightsets_service.py)

## One source change gives every permutation of the 26 roots

Keep the [247-host realization](campaign60_rightsets_service.md#when-two-roots-disappear), with 221 fixed hosts and 26 slots for the intact roots after two drops among 28. Each slot carries a pair of initial names. One phase letter, 2 or 256, loops at that slot and determines its type. The other goes to a fixed completed host identifying the root. Both first letters can repeat, and every positive continuation has to work with all 25 contexts. The other seven columns of the 26 rows are fixed loops. The [check](sixtyone/rightsets_hosts.py) verifies all 728 slot and root combinations against the closed core, including the two orders of the phase and the two positive routes. We study moving sources **on this bank**. The unrestricted lower bound of 28 writable entries for the original simultaneous services still applies.

Let one lost name come back while another is dropped. First allow one physical source row to change. Its two destinations can be rewritten at the same time. The changed source is forced. The restored name must replace the newly dropped name in its old slot. This is feasible and obeys the actual phase and destination requirements. Initializer and answer selection remain service dependent.

Start at lost pair $\{x,y\}$ with two intact roots $a,b$. Traverse

$$
\{x,y\}\to\{x,a\}\to\{x,b\}\to\{x,y\}.
$$

The forced replacements are $a\mapsto y$, $b\mapsto a$, $y\mapsto b$. On return the slots of $a,b$ have exchanged. The triangle through $\{x,a\}$ and $\{y,a\}$ instead changes one slot three times and returns exactly. Both walks have length three, visit three services and end with the same loss. Retracing one move always restores the table. These triangles therefore give a first distinction, and every transposition is realizable. They generate **all $26!$ layouts at each loss pair**. A fixed layout per service is impossible even with knowledge of the whole path if each edge permits only one changed row and the triangle must return to the prescribed layout.

This gives three different communication prices.

* With the incoming table known there are $26\cdot2=52$ possible next tables. Six bits suffice and are necessary if the destination must be selected by the message alone.
* With a fresh start and the old sorted prescription, nine bits suffice for the 378 services. The [immutable-source proof](campaign59_servicecost.md#charging-a-pair-of-hosts-locally) excludes a common table for different tight services.
* To name the exact transported table from scratch costs 89 bits even given the final loss, or 97 without it. Each slot reveals the restored name by its outgoing destination. No two permutations can be identified. The loss-only problem becomes cheaper again if one may reset to a canonical table.

### The number of writable entries

With sockets permanently installed, **52 phase entries are necessary for arbitrary one-row moves** in the stated bank. Start at a mixed loss. Every resident can be replaced next by the lost root of the opposite type. For that possibility the slot needs both entries writable because a loop changes to a departure and a departure changes to a loop. A mobile device allowed to address a new source once per exchange can instead carry just the two contacts. It must still be told which source and which returning label.

With 28 fixed entries two changed sources suffice. Give twelve slots to each type and two dual slots. The surviving count of each type ranges from twelve through fourteen. To change type at a dedicated slot, move one root of its type from a dual slot into it, then use that dual slot for the new arrival. Such a donor exists because at least twelve of that type remain. In all other cases replace the root in place. The argument works after every prior exchange.

The [ledger](../artifacts/campaign61/rightsets_hosts.json) counts all 19,656 oriented exchanges out of the sorted installations. In the 28-entry implementation 9,072 use two rows and three writes. With all 52 entries, 9,464 use one write and 10,192 use two writes at one source. Re-sorting every time can cost 26 rows, 27 writes.

### Unequal losses

Allow both pairs and triples as losses on the same host budget. The tight pair subfamily still forces 247 hosts, 28 fixed entries for unrestricted service selection and 378 different tables. All three bounds are attained simultaneously. On a triple, serve it by the table for any two of its members, omitting the extra root's initializers. The full set of later positive continuations remains available. The analogous argument works for all losses of size at least $k$ when all $k$-losses remain possible, using the [equal-size formula](campaign60_rightsets_service.md#when-two-roots-disappear).

With an incoming table labelled by loss pair $D$, the best move to a triple $K$ within the one-row transport model costs exactly $|D\setminus K|$ row changes. Every newly mandatory root needs a slot. Keep as many already missing names as possible and perform one replacement per remaining restoration. The counts for costs 0, 1, 2 are 9,828, 245,700 and 982,800 across all ordered choices. Thus a larger loss can be free or can exceed a one-move allowance.

## A third blind date forces the last word

[Receiver](sixtyone/rightsets_cuts.py) · [Integer search](sixtyone/rightsets_cuts.cpp) · [All original words, edits and receipt counts](../artifacts/campaign61/rightsets_cuts.json)

Retain [thirteen dates](campaign60_rightsets_service.md#where-can-an-unreliable-cut-be-left-in-service), five advice bits, a possible one-bit advice error and an **independent** persistent inversion at either unprotected installed cut $i,j$. Move a protected installation from $h$ to 17 or 18. The four blind dates are the two omitted cuts and $i,j$. Neither omitting a date nor repeating an unprotected test can guarantee a distinction there if the receipt admits a later rival. With the new advice choose the earlier candidates in order, stopping when only one remains. At each receipt every candidate except the last must be protected. The maximum list size $B$ gives exactly $B-1$ consultations.

Sort the blind dates as $s<t<u<v$. The four centres must have disjoint radius-one balls. Appending parity gives four words at distance at least four on six bits. Equality in the column bound forces every pair to differ in exactly four positions there. Each balanced split of the four words occurs twice. Puncturing gives the distance-three and distance-four cases for the first two centres. There are 1,920 and 960 ordered choices, including translations.

After three such centres the fourth is **unique**. Normalize the first two to $0,7$ or $0,15$. In the first case a later word has high bits 11 and a low triple of weight one or two. In the second it has high bit 1 and a low four-bit word of weight two. In either case distance at least three from the third centre forces the complementary low part. No subsequent word can avoid all four balls. Therefore restoring 18 makes service impossible even after arbitrary re-encoding. When restoring 17 we have $v=18$, and every date after $u$ uses the fourth word.

The exact minimum is

$$
B=\begin{cases}
3 & s\ge9,\ t\ge13,\ u=16,\\
\max(4,\lceil(18-t)/2\rceil,18-u)&\text{otherwise.}
\end{cases}
$$

The first two inequalities in the first case and $18-t\le2B$ are the [coupled receipt bounds](campaign60_rightsets_service.md#where-can-an-unreliable-cut-be-left-in-service), including the saturation exclusion at 12. For the third inequality translate the fourth word to zero. The twelve receipts of weights 0, 1, 4 and 5 have capacity 36 when $B=3$. Each word contributes at least two incidences and each zero contributes six. Three copies of zero require at least $18+20=38$. Hence $u\ge16$. Two copies really work. At $9,13,16,18$ use

    20 10 0 0 14 7 23 7 26 29 30 25 25

Move either of the first two blind dates later past protected ones while preserving their order, carrying their words with them. Each such move only relaxes restrictions. For $B\ge4$ use the four blind words alone, once at each blind date and up to $B$ times each in all. Fill protected dates backwards, using any later blind word with room. The nested capacities are $18-u\le B$, $18-t\le 2B$, $18-s\le3B$ and $13\le4B$. These are sufficient by the backwards rule.

### Minimum rewriting

Use both old placements for each of the 55 choices and test both exchanges at every one of nine protected cuts. The original codes fail all 1,980 interventions. Of the 990 restoring 17, exactly 90 attain two consultations. The minimum number of **whole words changed** is distributed as follows.

| Changed words | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Instances returning to two consultations | 0 | 44 | 2 | 34 | 6 | 4 |

For the other 900, the numbers needing 3 through 9 consultations are 456, 210, 114, 60, 36, 18 and 6. The last six exceed the old cap of eight. Each attained minimum has its rewrite price recorded, including those six as a relaxation.

For each ordered quadruple the search fixes the four centres, allowing every other word at a protected date if it avoids all earlier blind balls. At a full receipt forbid all its neighbouring centres including itself. The number of remaining positions whose old word is now forbidden is a lower bound on further edits. Branch on every allowed value at a smallest forced domain first. This exhausts the price test, independent of the order used to find the first feasible replacement. On the final assignment replay every receipt, target and fault including no inversion.

### One shared transient fault

Now allow one defect **total**, either in advice or in a single reply at any available cut, with repeats permitted. Retain the same two missing dates but remove hardening as in the [original experiment](campaign56_causalcode.md#recover-a-decision-in-time). Either relocation can be served in three consultations at $h\ge8$ and in four at $h=6,7$.

Indeed with multiplicities $x_w$, the reply bound is $2x_w+\sum_{u\sim w}x_u\le B$. At $B=3$ the nonnegative slack has mass $96-91=5$. Its inner product with each first sign character is a multiple of five with odd quotient, so magnitude five. All slack would have to sit on one receipt, impossible with single capacity three. At $B=4$ translate the missing date's word to zero. Every later word has weight at least three and contributes at least two to the five receipts of weight four, counting its own clean occurrence twice. Thus $18-h\le10$. The [placements](../artifacts/campaign61/rightsets_cuts.json) attain both bounds under both omissions and preserve the original three-bit duplicate bills at dates 11 and 18. The ledger keeps those control bills separate from the new price.

## The reactive advance has already missed its chance

[Repayment calculation](sixtyone/rightsets_escrow.py) · [All common maturities and decisions](../artifacts/campaign61/rightsets_escrow.json)

Under the [first-callback contract](campaign60_rightsets_service.md#repay-after-two-validations) with changing fees, **no third or later validation** permits full repayment regardless of payment order on the reactive stream. Even a release date chosen from visible account information needs **six units of permanent credit**. For the shortest attaining contract settle on validation three. The required face value is nine at the posted ceiling and eight under the tape promise. Repaying before the purchase instead needs only one permanent unit then. By validation four, even early repayment needs nine.

The first two validations leave net balances five and two, excluding the outstanding advance. The next copy costs two. At the third validation the quote is four and the saving is five. The histories diverge here. A quiet resume leaves one while an edited one leaves minus one, because the two update attempts are charged even with one lost update. In both cases the one-unit purchase and its four-attempt lock are affordable with the advance present. Releasing after the purchase needs four or six permanent units. On all later validations the largest net before purchase is minus seven on the quiet histories and minus nine on the edited histories. The full [tail records](../artifacts/campaign61/rightsets_escrow.json) certify these extrema on the original four tapes weighted by their 144 schedules. This even rules out waiting for a more favorable future with advance knowledge of the tape.

For every stream and tariff compute the compulsory validation sequence, buying the next physically available certificate before maturity. A paid failed validation counts. A full intervening scan does not. Write $b_j$ for net immediately before validation $j$, $e_j$ immediately after, $Q_j$ for the posted bound or actual quote, and $p_j$ for the next copy price if a certificate exists. The least gross advance through $d$ is
$$
x=\max_{j\le d,\ \mathrm{tapes}}(4+Q_j-b_j)_+.
$$
The least permanent grant is the worst shortfall at $e_d$, after additionally subtracting $p_d+4$ for the late convention if a copy is available and $x+e_d\ge p_d+4$. Increasing the face cannot prevent a purchase. After repayment the usual automatic rule preserves solvency at every stop. Before repayment the contract requires the stipulated number of validations. The original counter tolerates a single lost update, including on an edit followed by its inverse. Neither an external clock nor a hidden debit is supplied.

For a flexible maturity at least three, try every face value at which another date becomes reachable on some tape. Between these values later purchases can only increase the shortfall. On each tape minimize the shortfall over reachable dates, then take the worst tape. This lower bound is attained by repaying at the first qualifying observed settlement. It uses only the count of validations, released balance, attained certificate and current posted price. The [verifier](sixtyone/rightsets_escrow.py) replays both orders at every flexible optimum for stride one and the reactive service.

Stride one with changing fees has the opposite result. It admits both orders at dates three through five, loses late repayment at six and early repayment at eight. Unit prices allow full repayment on both streams through their last common 101st validation. On the other five streams neither price rule permits full repayment at any common maturity from the third onwards. All seven retain their two-validation controls.

A return to the execution problem is to allow a protected cut to move only when a reliable receipt certifies the current list can afford the change. The comparison above predicts that the date of the decision on the **next** available action can defeat a criterion based on the terminal total. In the other direction the repeated same-centre bound suggests testing whether three identical observed balances can still permit three different safe continuations under a newly concealed quote.

## Returning the spare-color test to the bank

The [EML pressure proof](campaign61_rightsets_eml.md) asks what happens when already commissioned destinations can no longer be changed. Repeat that question here. Start at a fixed two-loss service. Turn off rewriting after the installation and allow standby slots of the same form as the other 26. The service controller can still choose initializers. How many standby slots are needed to allow **every** adjacent exchange?

The answer is **two**. At a given slot the ordered pair of phase destinations is different for all 28 assignments. This is the same comparison made on all 728 pairs of slot and name in the ledger. It remains true at any extra slot since the self-loop remains distinct from every completed host. Consequently none of the 26 slots can take either returning root under an unchanged table. The first standby cannot serve both roots either. Parking both of them with their own rows works, even for later exchanges. Thus immutable preparedness takes 249 hosts here. This conclusion is for the prescribed physical rows with the same core.

With one standby, a single bit before installation identifying which lost root might return suffices to cover all 26 possible new losses. Such a bit delivered only after the installation cannot help. In contrast, with no standby and one mobile change, the incoming row itself can be reused. This separates the charge for selecting a destination from the charge for installing one. The case is small enough that the repeated reserve lower bound from EML is tight, unlike the unsettled unrestricted EML placement.
