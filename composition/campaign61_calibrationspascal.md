# A returning optimum, a shared dormant slot and a paid forecast

[Guide](campaign61_calibrations.md) · [Predictions](sixtyone/calibrations.md) · [Tests](../test_composition61_calibrationspascal.py)

## Five entries return even after a second disappearance

[All menus](../artifacts/campaign61/calibrationsweight.json) · [Pricing](sixtyone/calibrationsweight.py) · [Length graph](sixtyone/calibrationsweight.cpp) · [LX baseline](campaign60_calibrationspascal.md)

Price a file at its stored bytes plus $p$ times the word sweep, and pay $f$ for each installed length pair shared across the twelve actual files. Permit any assignment, including nonminimal byte schedules. Within $0\le p\le1/8$ the five-entry stock wins strictly for some nonnegative $f$ **exactly when $p>1/35$**. With an integer fee this becomes $p>3/98$ and the single price $75$ suffices throughout that range. The forecast that full optimization would shrink the near-zero interval failed.

At $p=2$ five loses at every fee. Yet for **all $p\ge46564$** the choice $f=5p-100$ makes five strictly best again. At sweep-only prices five is collinear with four and six. This reappearance uses the unequal byte offsets even when the sweep is priced arbitrarily high. The previous restriction to byte minimizers lost five permanently at $p\ge 7/5$.

### Why these are complete comparisons

For each of 1,326 length pairs, each file and all eleven tariffs, solve the [LIX physical recurrence](campaign59_sharedlengths.md). Count aligned payloads, pinned last records, reserved escape ordinal, no initial shift, and the header, directory and actual schedule rank reads. Test all $1\le u,v\le12$ and every allowed shift. At fixed $w=u+v$ minimizing the feasible escape count minimizes both charges. A new escape appends a 22-bit record to the same packed prefix. Existing reads cannot become cheaper. For the sweep count the internal boundaries of the $h$ primary records aligned to a 64-bit word occur every $64/\gcd(64,w)$ positions. An escape start $j$ is aligned exactly when $hw+22j=0\bmod64$. If $hw$ is even this gives $j=-3hw/2\bmod32$, otherwise no start qualifies. Hence words crossed internally equal payload words minus one minus the number of aligned internal boundaries. This is the count in `form`, including $j=0$ only when there is an escape.

Minimize the sum over paths of at most 48 blocks, indexed by block count and number of longs. Termination charges the rank using **every** legal word at that count. For each subset take its cheapest single pair, then partition the twelve indices by the part containing the least remaining file. This solves every stock cap from one through twelve. Integer scores use a radix $2^{24}$ for secondary sweeps (bytes at sweep-only). Even 12 files of 65,535 records with 46 bits per record, 48 blocks each, are well inside the radix for either secondary charge. The zero-price grid equals the archived [LIX matrix](../artifacts/campaign59/sharedlengths.json) entry by entry. Independently repack the five-stock witnesses at all tariffs plus four and six at $p=1/32$. There are 137 distinct file, pair and tariff triples. The latter three stock sizes use 17 distinct packed schedules together. Their recorded changes of the two width settings in file order are $8,10,12$, respectively. Grouping by date gives $16,16,16$. Changes carry no fee in this first experiment.

### Certificates between the sampled prices

Write $F_j(p)$ for optimum content cost at cap $j$. For $f>0$ the condition

$$
\max_{j>5}\frac{F_5-F_j}{j-5}< f <
\min_{j<5}\frac{F_5-F_j}{j-5}
$$

is exact for a strict optimum on stock size. An unused slot cannot beat the same installation charged at its actual size. The cap values are minima of affine functions, hence concave. All twelve caps have the same optimizing byte and sweep **pairs** at $0$ and $1/16$, so the functions are affine in between. The displayed extrema are then $76-42p$ and $72+98p$, as seen by checking stocks six and four against all others at both ends. They cross at $1/35$ and first admit an integer strictly above $3/98$ in the price variable $p$. At $p=1/32$ the fee interval is $(1195/16,1201/16)$.

From $1/16$ to $1/8$ bound every rival below by its chord. Bound five above by the minimum of its two available plans
$633100+787397p$ and $633112+787217p$. At the endpoints and their intersection $p=1/15$, the resulting sufficient open intervals are respectively
$(587/8,625/8)$, $(8879/120,9337/120)$ and $(577/8,671/8)$. Linear interpolation on the two subintervals proves the uniform claim. At $p=2$ the required lower bound is $88$ and the upper bound $76$.

Finally let $(B_j,S_j)$ minimize sweep first and bytes second. Any schedule with a worse sweep costs at least $F_j(2)+(p-2)(S_j+1)$ for $p\ge2$. All twelve $F_j(p)$ therefore equal $B_j+pS_j$ for

$$p\ge 2+\max_j(B_j+2S_j-F_j(2))=46564.$$

The four, five and six entries are $(749556,737523)$, $(749632,737518)$, $(750396,737513)$. Check all rivals at this last endpoint and check slopes. The interval stays $(5p-764,5p-76)$ for the whole ray. This is a sufficient onset bound. Locating the intermediate transition prices needs further optimization.

## The owner of a dormant place matters only on certain orders

[Joint witnesses](../artifacts/campaign61/calibrationsdual.json) · [Replication](sixtyone/calibrationsdual.py) · [Previous date schedules](sixty/renewdates.py)

Use two physical copies of the three-date service with separate bodies and active memories of three settings apiece. Either can use a spare place to carry a setting through the middle date on which it is inactive. The services are simultaneous and the contents cannot cross between them. Minimize bytes at a bound on total loads. There is no sweep charge here.

For installation $P$ let $k$ count distinct settings and $H_i$ count loads with date $i$ in the middle under either orientation. Each setting absent in the middle but required at both ends adds one to $k$. A spare saves exactly one load if $H_i>k$. Take a second installation with $l,G_j$. With one spare assigned after the dates are known, the common bound for a pool of possible middle pairs is

$$
\max\{k+l,\ \max_{(i,j)}(H_i+G_j)-1\}.
$$

With a fixed owner on the first side instead, take $\max_{(i,j)}\big(\max(k,H_i-1)+G_j\big)$, and symmetrically for the other. When the pool is a Cartesian product, these maxima separate. Give the spare to a side whose worst order requires an extra load, if there is one. **Late disclosure is then worthless for every pair of plans.** This includes all 36 known orders taken individually and the robust experiment where both orders are independently hidden.

Run the original 1,308 proposals through joint dominance in bytes, $k$ and the three $H_i$, after enforcing the active bound. Twenty representatives suffice. Enumerate all their ordered pairs, including common order, cyclic offsets and independent orders. All 16 used installations are covered by the [physical receipts](../artifacts/campaign60/renewphysical.json).

| Middle dates | No spare at cap eight | One fixed | One assigned late | One per service |
|---|---:|---:|---:|---:|
| Independent | 1266412 | 1266392 | 1266392 | 1266344 |
| Equal | 1266412 | 1266392 | 1266356 | 1266344 |
| Either fixed nonzero offset | 1266412 | 1266392 | 1266344 | 1266344 |

For a nonzero offset, buy receipt 5 twice. Its load vector $(4,4,5)$ exceeds the floor on just one middle date. The two sides can never need the spare together. The optimal late load curve equals that with a dedicated spare on each side at **every cap** in this experiment. For equal dates choose receipts 10 and 5 instead. The extra bytes buy a different peak. Independent hidden orders and a single spare support a strict nine-load installation at fees $(74,82)$, with receipts 5 and 15 at 1,266,296 bytes. Removing the spare shifts this interval to ten loads. Two dedicated places favor eight at fees $(74,116)$. This is an installed analogue of the joint stock experiment above. A missing simultaneous use can replace a physical copy, while a shared set of prices alone cannot.


## A prefix seen on the same calls, or independently

[Forecast code](sixtyone/calibrationsorder.py) · [Held decisions](../artifacts/campaign61/calibrationsorder.json) · [Packet comparison](campaign61_calibrationsflags.md)

Seal the five [LX ordered witnesses](campaign60_calibrationspascal.md) for each of the 240 layouts and kernels. A provider with advance access to the first $t$ transitions transmits which witness to install, and only then are the 4,096 calls served. Charge one bit if the shortlist is the top two under the prior, three bits among all five. Both include the entire original installation and traversal bill. The forecast adds observed prefix charges and the **stationary** expectation on each remaining transition. That is a rule for choosing a witness. Conditional Markov prediction would be a different rule. Also try sending all $t+1$ addresses at fixed width and letting both sides compute the same choice. The sender's observation and computation are free throughout. These experiments do not allow waiting until service has begun.

| First transitions | Net wins with one bit | Net saving with one bit | Net wins with three | Net saving with three |
|---:|---:|---:|---:|---:|
|1|1|−6584|1|−21944|
|32|5|−776|5|−16446|
|256|19|2544|18|−11044|
|1024|32|8700|40|−1622|
|4065|62|20724|81|25078|
|4096|63|20778|81|25242|

Savings sum over the 240 trials in units of $1/32$ bit, relative to choosing privately under the prior. One bit beats three at 1,024 despite **fewer** successful trials. By 4,065 the wider purchase overtakes it. Of the thirteen earlier adjacent reversals, six pay at one bit and twelve at three at that date. On layout 27 kernel one, the first 32 transitions already change the choice from the disjoint rotations to the separately installed second tree and save 3,640 units after the one bit. Layout 35 kernel one changes after the first transition and nets 1,064. Charging full addresses leaves one, two and one net wins for $t=1,2,4$ respectively, then none on the remaining tested prefixes.

Two controls mark the limits. First use the **other** seed 56311 to pick, still bill 59311. The one-bit rule at 4,065 now loses 32,336 units and the three-bit rule loses 85,680. This is a fixed held comparison with an alternative observation, without any population guarantee.

Second, test exactly the value of one transition when the remaining $h-1$ have independent-of-first stationary marginals. Write $D$ for the kernel denominator, $m_c$ for the expected traversal numerator, $b_c$ for the added bits and $C_c(i,r)$ for the local traversal charge. At $h=4065$ and $4096$ average the minimum of

$$
(h-1)m_c+D(32 b_c+C_c(i,r))
$$

over $(i,r)$ with integer kernel weights and divide by $32D^2$. The common core cancels. Compare the best fixed witness to this disclosed minimum over all five and over each fixed two-element shortlist. Even allowing **all five after the draw**, only 33 cases have any improvement at each horizon. The largest gross savings are about $0.108$ and $0.122$ bits on layouts 24 kernel zero and 16 kernel one, respectively. Neither pays for one bit. The first is exactly where the adjacent pair loses its prior advantage after 4,065 calls.

This returns a falsifier to packet acquisition. A mandatory bit can destroy every *expected* first-step win while a single fixed held transition still pays over thirty bits. The two questions separate sharply. Next ask for the first self-financing conditional decision under the actual Markov suffix, allowing public stopping dates and charging a changed selection separately. On the storage side, hold $f$ fixed and find where the second interval for stock five first opens, then test whether the same prices survive an order-dependent load budget.
