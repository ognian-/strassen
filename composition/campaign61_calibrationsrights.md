# Tariffs on the rights to choose a spare

[Predictions](sixtyone/calibrations.md) · [Earlier cap and leaf proof](campaign60_calibrationsphase.md#exactly-two-purchase-rights-separate-two-37-leaf-designs) · [Calculation](sixtyone/calibrationsrights.py) · [Kits, unreachable rights and receipts](../artifacts/campaign61/calibrationsrights.json) · [Checks](../test_composition61_calibrationsmoves.py)

## Two incomparable redesigns suffice at every nonnegative tariff

On each of the eight 36,995 starts keep the 3,377 cap, an outside kit of five, 37 delivery leaves, a private choice of any legally available spare at that leaf and every subsequent loss, including loss of the spare. The public delivery must be an actual eight-row basis in both systems. The [original options](../artifacts/campaign59/cohort.json) give 90 labelled rights $(p,i)$, one for each old pair of losses $p$ and purchasable spare $i$ there. Charge any nonnegative tariff per old right forgone. Keep every option on the **chosen** leaf available, even newly gained ones.

The old choices at $p_*=(4,7)$ are $6,17,c$, where $c=25$ on the first two starts and 24 on the other six. There are exactly two inclusion-minimal losses attaining the faster terminal prices.

| Design | Lost rights | Count | Reliable early alphabet 1 | Alphabet 2 |
|---|---|---:|---:|---:|
|Original|None|0|25|17|
|A|$(p_*,17),(p_*,c)$|2|22|15|
|B|Every right naming 6, 11 or 17|47|22|15|

The last columns are worst terminal alphabet sizes. For three or more reliable early messages the original attains the floor nine. In all cases one new delivery row suffices and is necessary in the worst case. The lower bounds permit two. The original, A and B therefore give the full frontier for nonnegative fees on retired rights, reliable early alphabet, terminal alphabet and worst added rows. Compare the original with the cheaper of A and B at each alphabet. With terminal binary fees, 25 and 22 cost the same five bits, while 17 and 15 cost five and four. At eight or fewer row labels a basis still needs the replacement row after losing a delivered label.

The switch at fixed faster price is sharp. The right $(p_*,17)$ is always retired. Compare the tariff on $(p_*,c)$ with the sum of those on the **other 46** rights retired in B. For unit other tariffs and tariff 47 on this one, B is cheaper. Any menu retaining the original kit misses that side of the frontier. The third option on the special pair can be valuable enough that a buyer should change 47 rights instead of two. Common duplicate tariffs or zero tariffs can give further ties.

## Why this finite list is enough

The [earlier deliveries](../artifacts/campaign60/calibrationsrights.json) attain A. For B the archived witnesses give the new kit, all 37 omitted triples, old-pair assignments and complete spare lists. Both retain all 55 old-pair obligations. Check the physical lists using the earlier simultaneous-extension masks. The 36 ordinary pairs and the marked pair $H=(5,7)$ each need one distinct leaf. The 18 remaining pairs must attach to these, with endpoints among the three omissions. For early alphabet $r$ and $s$ private options at a leaf, a grouped leaf costs $1+8\lceil s/r\rceil$ and an ordinary singleton costs $1+7\lceil s/r\rceil$. These counts follow from the forced outside repairs and separate spare-loss answer in the earlier proof. The lone $H$ case never needs more than nine. There is a compulsory grouped leaf. Consequently there are no intermediate worst prices strictly between 22 and 25 at $r=1$, or 15 and 17 at $r=2$. The [earlier exact cover](../artifacts/campaign60/calibrationskits.json) rules out any lower price in either column.

At either improved cap, over all $\binom{21}5$ kits retain the 132 passing the necessary simultaneous-extension tests. For every old pair form the union of rights available from **any** individually affordable attachment or singleton in that kit. This relaxation can assign one leaf in contradictory ways. Hence any absent right is genuinely impossible, and a present one still needs a simultaneous witness. Only 84 kits at $r=1$ and 132 at $r=2$ can give every pair a nonempty union. They all lack $(p_*,17)$. All but eight of those in either column lack $(p_*,c)$ too. Each remaining kit lacks every B right. This proves the lower bound without assuming that independent choices can coexist.

To find a simultaneous witness, keep only assignments preserving the old rights in those unions. Require a grouped attachment for every compulsory leaf violating the singleton cap or failing to retain an attainable old right alone. Branch on a forced requirement or a remaining marked–ordinary pair with fewest choices, using any leaf at most once. Serve one or both eligible attachments. At success check all the actual options and the exact missing set. A representative winning B kit is $(12,19,23,25,31)$ on the first start.

## Erasing the recommendation

If the entire early message can disappear before a reliable final delivery, the sharp guarantee is the first column $r=1$, regardless of booked width. Erase it on every play for the lower bound, ignore it for attainment. Even disclosure of the erasure **before** the spare is selected, or refitting after that disclosure at the same cap, leaves the same worst frontier. The buyer must still allow every legal choice on the selected leaf. My prediction of a row penalty from the later notification fails. This concerns adversarial erasure and no retransmission.

A separate control erases at most one individual bit among $b$ early bits and marks its position at the receiver. Fixing the erasure location leaves $r=2^{\max(b-1,0)}$ possible messages at most. A parity coordinate attains this bound for $b>0$. This gives the entire loss and delivery tariff by substitution. For example, with just two booked bits the robust faster design needs 15 terminal messages, and the original needs 17. Whole erasure forces 22 or 25. No previously purchased row is silently counted as a free replacement.

**Return.** A right that survives separately can still require a wholesale reallocation of leaves. Test the same union relaxation on the triple of whole permutations in [the two-revocation game](campaign61_calibrationsjets.md). In reverse, retain two successive forbidden correspondences there and let today's purchase be tomorrow's damaged spare. Compare the exact new-row fee with the bound obtained by just deleting options from today's kit.
