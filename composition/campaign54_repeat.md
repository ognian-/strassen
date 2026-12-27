# LIV · Which measurements survive a second run?

A local forecast gave the correct sign on **all 144 display workers** across four passes. To reproduce the observed decisions from a pass label, one bit suffices. To reuse either side of the forecast when another pass supplies the other side takes **three distinct labels**. A fee increase of about 0.818% creates a fourth class. The last two findings are retrospective deductions from these timings.

## What repeated

The [procedure](fiftyfour/protocol.md) specifies how to regenerate and check the archive. The [machine-readable receipt](../artifacts/campaign54_verification/checks.json) gives the inventory, counts, digests and unrounded measurements. There were two initial physical passes [I](../artifacts/campaign54) and [II](../artifacts/campaign54_repeat), then two further physical passes [A](../artifacts/campaign54_verification/a) and [B](../artifacts/campaign54_verification/b) inside the full replays. The second collection also includes 19 files of timing receipts only. Both full replays matched the archive byte for byte outside seven measured panels. For those seven, every retained workload and counter agreed and all charged decisions reproduced from the clocks of that pass. The [tests](../test_composition54_repeat.py) also try corrupted pilot choices, clock summaries, counts and bills.

| Observation | I | II | A | B |
|---|---:|---:|---:|---:|
| Sorted duplicates faster than direct, of 448 | 14 | 5 | 10 | 0 |
| Sorted with the full pilot faster, of 448 | 0 | 1 | 0 | 0 |
| Gate only, total ms | 247 | 329 | 546 | 304 |
| Gate with calendar, total ms | 191 | 278 | 436 | 229 |
| Calendar faster than gate, of 56 | 53 | 53 | 53 | 56 |
| Display workers with correct first forecast, of 36 | 36 | 36 | 36 | 36 |
| Correct next-process forecasts, of 27 | 27 | 27 | 27 | 27 |
| Compiled saving for 288 cold calls, s | −5.56 | 5.76 | −12.78 | −4.63 |
| Compiled saving for 288 calls with one reused build, s | −3.32 | −5.68 | −97.26 | −4.41 |
| Compiled saving for 288 calls with binary supplied, s | 18.42 | 10.58 | 14.30 | 8.93 |
| Mean busy logical CPUs during display, of 16 | 6.66 | 9.31 | 14.37 | 5.64 |

For [physical exchange](campaign54_machines.md) neither packed policy ever beat direct in the early comparison, with or without paid pilots. At the terminal layers the calendar saved time in all four groups every pass with a fresh BFS charged to each deployment. On the same graph and order it won all four times in **47 of 56** cases. The three exceptions in each of I, II and A occurred on disjoint sets of pairs. For [unlabelled chart reuse](campaign54_reuse.md), all 210 main and 208 cold configurations kept identical work counters. In each pass none of the 58 timed positive-capacity configurations per mixed lane beat the native uncached direct median of three orders on that lane.

The [restarted display](fiftyfour/restarts.py) pays for compilation in a child process. In A, the 288-call reuse worker had a 111.32 s build and load charge. Its two paired call totals were 60.86 and 46.81 s. Compiled calls saved about 14.05 s before fees. The single cold treatment at this same lifetime drew a different build. The host was shared and compilation times varied widely. Attribution of this outlier to a specific cause would require additional measurements.

## What a reusable observation must remember

Each pass has the same 36 worker addresses, given by lifetime $n$, treatment and block start. At one address let $s_i$ be the Python time minus compiled time over the first 12 paired calls in pass $i$. Let $L_i$ be load and $F_i$ the build fee charged at that address. A ready binary or an already paid shared build has zero incremental fee. Write

$$
V_i=(n/12)s_i-L_i,\qquad D_{ij}(x)=\mathbf1\{V_i>xF_j\}.
$$

At $x=1$ the diagonal predicts the sign of total savings. Each diagonal also agrees with the sign from extrapolating only the remaining $n-12$ calls, charging the same load and build. The [ledger](fiftyfour/lifetimes.py) prices the actual sampling policies. Correct predictions alone give no guarantee of a net saving once the samples are bought.

**Additional comparison.** Keep the worker address fixed and let another pass supply the quote. This pairs observed numbers after the fact. No mixed deployment ran physically. In pass order I, II, A, B, only two of the 36 resulting matrices vary at $x=1$. Each sign string is a row, with the column supplying the build quote. A plus means the compiled route is predicted cheaper.

| Address | I | II | A | B |
|---|---|---|---|---|
| 96 cold, start 96 | `----` | `----` | `++-+` | `----` |
| 288 cold, start 0 | `----` | `++++` | `++-+` | `----` |

For example, at 96 cold with start 96, pass A predicts 33.149 seconds of saving net of load. Its build costs 51.314 seconds. Every other pass at that address quotes below 16 seconds. This single worker shows why preserving the local refusal can discard a profitable answer to another quote.

For the decision target, two labels can merge precisely when all their answers agree in every permitted context. Necessity follows by asking a distinguishing question. For sufficiency, any representative of the class gives every answer. Thus the four complete local sign vectors need two classes, `{I,A,B}` and `{II}`. Across all disclosed fees the rows need `{I,B}`, `{II}` and `{A}`. The columns alone need `{I,II,B}` and `{A}`. Intersecting these partitions gives exactly three classes when either role may be requested later. The same partition works if both arguments will be compressed, by replacing each argument in turn. This result concerns finite binary decisions on these addresses. Exact monetary values would impose a finer requirement.

**Price stability.** [The checker](fiftyfour/_repeat_physical.py) enumerates ratios $V_i/F_j$ at each matched address with positive fee and positive $V_i$. All other signs are constant for nonnegative $x$. A strict positive decision switches off at equality. The largest ratio at most one and the smallest above one give the maximal interval preserving every sign,

$$
\left[\frac{11186780749}{13185129734},\
       \frac{2776799888}{2754277553}\right)
   \simeq [0.84843919,1.00817722).
$$

Immediately below the interval the A pilot for 288 reuse takes B's fee and still declines I's. At the right endpoint the A pilot for 288 cold declines I's fee and still takes B's. Both events split the only remaining joint pair, so the four classes are necessary at either adjacent change. The raw integer clocks give the fractions exactly. Their precision concerns these ledgers alone.

## Limits and a prospective test

The runs span separate invocations and resumed batches. The first restart attempt lacked the complete pinned checkout. The rerun used the full checkout and Cython. Interrupted panels were rerun, including the paused A measurements for `filtering`, `offers`, `pricebook` and `thirdcone` and the paused B measurements for `packing`, `pairfloor`, `paritytree` and `thirdcone`. The receipt excludes the abandoned attempts. Completed results were retained when work resumed. A repeated file comparison checks consistency and can expose a changed solver decision. It does not give a new proof of a search bound or an independent implementation of each solver.

The transfer test links display pricing to search with a later disclosed context. A next experiment can freeze the worker classes before a new workload, then request updated quotes with explicit fees and compare their regret with a frozen yes/no decision. In reverse, use actual build, sample and exchange-calendar setup charges to decide when recomputing a sufficient class costs more than the saved work. Keep a supplied binary and direct lookup as controls. Record the first separating quote and charge both samples even when the algorithm declines.
