# LIV · Charging partially installed indexes and restarted processes

The [forecast](fiftyfour/prospective.md#gradual-installation-and-restart-prices) for gradual installation failed. Every packed alternative lost against native lookup in the scheduled comparison. A [mathematical explanation of the common misses](campaign54_shears.md) led to a second, separately registered, more useful intervention. In display, the first twelve calls predicted every process decision in two passes. Buying the sample could still consume the entire gain.

Times below are observations on one shared 16-logical-CPU host. A pair of numbers gives the two runs in order. All alternatives perform the same physical tasks within a run. Their separate deployment bills come from interleaved measurements. Timings do not imply portable thresholds.

## Exchange

Use all 28 physical graphs and the [LIII](fiftythree/exchange.py) order of the 18,750 prefixes on each. The sparse order takes the first of each group of five, the dense order takes the other four. There are eight map requests per path. The native solver checks the selected suffix address at every candidate and replays every winner. Both [original comparison](fiftyfour/direct.py) and [full horizon](fiftyfour/arrivals.py) match the entire L path and cost archive. Timings below price the lookup component. Building the common suffix map, its pruning, routing and materializing winners remain real work outside those bills.

### Installation

Keep the sorted repeated-key index and both two-round pilots. The [new index](fiftyfour/_gradual.hpp) uses $L=\min(8n,\lfloor C/4\rfloor)$ two-byte occurrence IDs and up to $\min(65535,\lfloor(C-2L)/16\rfloor)$ slots under cap $C$ of 256 KiB or 1 MiB. The first occupant keeps a slot. A collision with a different key gets a permanent fallback ID. Each 16-byte slot retains the key, layer and pointer to a map value. The map only grows inside an epoch and existing values can change, so the pointer stays current. A failed search is reusable only in its own layer. At the second epoch invalidate pointer use by layer number before reading it. Keep paid IDs and claims. Reserve the full capacity up front and charge that time even on immediate termination. Cap figures count array payload for one deployed alternative. Validation holds alternatives together.

For any prefix of $r$ rounds let $P_r$ count actual map accesses, $I_r$ attempted installations through the last scan and $H_r=8nr-P_r$ the saved accesses. Eager installation buys $L$ in the first round. Gradual installation buys through

$$I_r=\min(L,\lfloor P_{r-1}/4\rfloor).$$

Every failure costs one attempt. For map price one, installation price $c\ge0$, access price $a\ge0$ per covered occurrence per round and setup $S$, the exact charge and a prefix bound are

$$
S+P_r+cI_r+a\sum_{j\le r}I_j
\ \le\ S+(1+c/4)P_r+a(8nr)
\ \le\ S+(1+c/4+a)8nr.
$$

Any extra price for updating a slot must also be charged, for example by increasing $a$. The inequality includes the terminal purchase. At unit attempt cost and free slot access the excess over baseline before setup is exactly $I_r-H_r$. It can be positive. [Prefix accounting](fiftyfour/installs.py) checks every increment. At the two-round horizon there are 4,775,008 uninstalled occurrences summed over the distinct cap, order and graph deployments. By round twelve they are all installed. The slot hits alone give no wall guarantee.

**First test.** Compare horizons 2, 12, 20 and 40. Recreate the map in the second twenty. The 40-round version replays the first twenty rounds on that fresh map. There is no physical fortieth suffix layer. Rotate the timed reference among seven methods. In each pass there are $28\cdot2\cdot2\cdot4=448$ comparisons per candidate. Every query at these horizons yielded zero suffix candidates. The total path length in an epoch is at most $6+19=25$.

| Candidate | Wins against direct, first and repeat | Changes in winner |
|---|---:|---:|
| Sorted duplicates | 14 / 5 | 11 |
| Packed from first scan | 0 / 0 | 0 |
| Gradual | 0 / 0 | 0 |

For a full pilot, pay setup and scan both methods in the first two layers. Buy further use if the observed two-round saving times $h/2$ exceeds setup. For the small pilot pay 32 KiB setup and both scans on the first 256 paths. Require duplicates and an estimated further saving exceeding that pilot setup. A positive decision pays the full alternative. The [bills](../artifacts/campaign54/installs.json) include both pilots. Only one full sorted pilot beat direct in the second run. Neither paid pilot beat direct on a packed method. Across the two runs the tiny pilot changed two purchases for each method. This is different from reversing a realized gain.

### Start when a response becomes possible

Pay a reverse BFS over 16,464 label states, 49,392 peak payload bytes with queue. All eight origins require 28 steps. Hence the common test can skip rounds 0 through 21 after any six-step prefix. Charge every bound check. When responses become possible, compare direct lookup, a five-byte calendar per path holding the masks of admissible labels in the last five rounds, and the two 1 MiB packed policies started at this point. The calendar adds 16,464 resident distance bytes and fits under 256 KiB on both orders. The packed deployments need only the common scalar after the initial BFS. The validator retains all arrays for cross-checks. The active calendar uses a lower bound, so it admits extra paths and never suppresses a possible winner.

| Full lookup time in ms, with a separate BFS in each deployment | Direct from round 0 | Common gate | Gate and calendar | Gate and eager | Gate and gradual |
|---|---:|---:|---:|---:|---:|
| Sparse, 23 rounds, 24 graphs | 456 / 815 | 35 / 60 | 26 / 51 | 59 / 115 | 44 / 88 |
| Dense, 23 rounds, 24 graphs | 1514 / 2838 | 95 / 159 | 69 / 143 | 174 / 318 | 130 / 230 |
| Sparse, 27 rounds, 4 graphs | 94 / 97 | 25 / 25 | 20 / 19 | 37 / 35 | 38 / 36 |
| Dense, 27 rounds, 4 graphs | 324 / 329 | 92 / 85 | 75 / 67 | 129 / 118 | 136 / 129 |
| Total | 2388 / 4079 | 247 / 329 | 191 / 278 | 400 / 586 | 348 / 483 |

The forecast that the extra calendar setup would lose a group failed. It took 50 / 104 ms to build and still saved time overall on **all four groups in both passes**. Sharing the BFS within each graph gives 182 / 264 ms for the calendar. Charging just the first graph's BFS once gives 173 / 250 ms. Against the common gate the calendar won 53 of 56 individually in each pass with six reversals, all dense. Gradual won two in the first pass only. In the 48 one-active-round deployments the gradual method pays setup before it has any installation credit. Across the other eight deployments 144,518 entries are still uninstalled at termination.

The common gate leaves 6,600,000 requests. The calendar asks 2,524,183 of them, reading 4,909,157 nonempty suffix options. There are 401,860 winning prefixes at length 28, agreeing on each graph and order with [the independent joint solver](../artifacts/campaign54/obligations.json). A further 13,672 win one step later on the four extended graphs. The other 24 terminate at length 28 in this timing test. The separate mathematical computation extended **all** of them. These tests are on overlapping inputs. The later comparison does not repair the failed first forecast.

## Display

[Restart workers](fiftyfour/restarts.py) alternate Python and compiled order on a cycle of 13, 14 and 15 labels from the pinned A15 source. For each of three lifetimes, divide 288 calls into fresh processes. Within a block rotate between forward and reverse order of the three treatments. Cold pays a fresh Cython build at every process, reuse pays one build at the start of that series, ready uses an existing binary acquired once outside the treatment. All compiled deployments pay a fresh load in every worker. There are sixteen actual builds and 36 fresh workers per pass. The 2,592 paired calls per pass include serialization and decoding with equality and size checks. Reference sizes match LIII.

| Series of 288 calls in seconds | Paired Python | Compiled including applicable fees | Freeze after buying first pair of 12 | Buy 12 pairs every process |
|---|---:|---:|---:|---:|
| 36 cold | 39.25 / 43.69 | 145.26 / 170.68 | 54.12 / 61.76 | 158.13 / 185.58 |
| 36 reuse | 36.59 / 45.77 | 41.33 / 51.28 | 51.63 / 63.87 | 53.44 / 66.50 |
| 36 ready | 36.64 / 46.24 | 27.30 / 34.64 | 28.74 / 36.38 | 39.39 / 49.96 |
| 96 cold | 40.85 / 43.34 | 79.73 / 81.62 | 60.24 / 61.76 | 84.53 / 86.88 |
| 96 reuse | 38.61 / 42.29 | 43.78 / 50.75 | 54.75 / 62.88 | 48.48 / 55.79 |
| 96 ready | 64.12 / 99.94 | 47.24 / 76.03 | 48.85 / 77.81 | 52.15 / 97.26 |
| 288 cold | 43.56 / 88.82 | 49.12 / 83.06 | 61.40 / 97.95 | 50.87 / 97.95 |
| 288 reuse | 55.06 / 38.60 | 58.38 / 44.27 | 72.57 / 55.35 | 60.06 / 45.86 |
| 288 ready | 79.77 / 42.15 | 61.35 / 31.57 | 71.99 / 33.29 | 71.99 / 33.29 |

Let $s$ be the paired time saved on the first 12 calls, $F$ the external build bill and $L$ the load. Predict the sign of $ns/12-F-L$ before reading the other $n-12$ calls, using zero $F$ for a previously purchased binary. Compare both the actual total and the remaining measured saving scaled by $n/(n-12)$ less fees. The sign was right for all 36 processes in both passes. Using the previous worker's sample and loader, charging its build price again only for cold, gets all 27 next-process signs in each pass. This last result is a sequence of predictions on paired data. A deployment that abandons paired sampling cannot obtain new paired forecasts for free.

For the third column of deployment costs, project the first saving over all 288 calls, multiply the first observed loader fee by the process count and the first build fee by the number of builds. Freeze the choice. Spend both first samples and the actual initial fees in either branch. If the fees are treated as sunk when deciding, the alternative is to project $23s$ against future fees only. For the last column, always pay all process fees and both first samples, then choose by the sign of $s$. [Lifetimes](fiftyfour/lifetimes.py) also prices an implementable repeated forecast. Buy a pair of samples in the first process and whenever the previous estimate is positive. Use only Python after declining. On 36 cold this costs 53.38 / 60.93 seconds and buys just one build. The forecast about avoiding rebuilds holds here. Neither this rule nor a frozen pilot beats the always-Python 36 cold control. The supplied binary's original build cost 13.58 / 16.56 seconds, separate from the ready treatment. Charging it to a single 36 ready series would reverse both savings.

**Limits and concurrent work.** Compilation fees include the external interpreter, build and copy. All sixteen cost 240.02 / 271.19 seconds combined. Total module loads cost 0.0165 / 0.0189 seconds. Common graph preparation and worker startup outside the inner worker cost 2.56 / 2.86 and 7.43 / 8.37 seconds respectively. Paired process walls including those costs sum to 771.56 / 871.42 seconds. The per-call CPU, wall, build and process ledgers are in [pass one](../artifacts/campaign54/restarts.json) and [pass two](../artifacts/campaign54_repeat/restarts.json). The direct trials overlapped display and the terminal tests overlapped the repeat. From system counters the mean busy logical CPUs during the direct, terminal and display trials respectively were 6.32 / 8.95, 9.34 / 10.01 and 6.66 / 9.31. Other host workloads and clock rates were uncontrolled. The cold 288 sign changes between passes even though the one-build reuse treatment at the same lifetime loses twice. Treat each paired comparison locally.
