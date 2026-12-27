# LV · A display quote bought before the next worker

[Forecasts](fiftyfive/operations_plan.md#display) · [Pre-launch decisions](../artifacts/campaign55/quotes.json) · [Asynchronous decisions](../artifacts/campaign55/mailquotes.json) · [Prefix optima](../artifacts/campaign55/quotecredit.json)

**The delayed quote was forecast to lose to fixed deferral by 103 ms. It won on both measured runs.** If service must always use a valid quote and at most two of five postings expire, a pending read has to cost less than 60 ms to improve on immediate 100 ms reads in the worst case. If the endpoint is unknown there is an exact formula for the premium over the better constant choice on every realized prefix.

## Twelve price decisions

A build at a stated price includes compilation. Renting an already installed binary requires compatibility and an offered lease. Deferral runs Python. Either compiled route requires a fresh loader. The [LIV control](campaign54_repeat.md) is recalculated from the four historical passes. The local sign admits two pass classes. Crossing pilot and fee sources forces three, then four at the exact fee multiplier $2776799888/2754277553$. The [checker](fiftyfive/quotes.py) verifies the witness for a 288-call cold worker.

Before starting any current trial, take the registered prediction $V=50n-1$ ms for the saving from compiled calls after loading but before fees, with $n$ equal to 36, 96 or 288. This uses a rounded historical per-call value. It requires no current pilot. A publicly supplied copy predicts reuse throughout. With a cold estimate of 20 s and no copy, it predicts deferral. In the separate posted-price experiment let $(r,b)$ be rental and rebuild fees. The gains over deferral are $V-r,V-b$ for available actions. At equal projected speeds a free valid installation always weakly dominates rebuilding. The following tariffs create a choice.

| Round | Rent / rebuild in seconds | Fixed choices at 36, 96, 288 | Paid fresh choices |
|---|---|---|---|
| 1 | 3 / 10 | Defer, rent, rent | Defer, rent, rent |
| 2 | 1 / 16 | Defer, rent, rent | Rent, rent, rent |
| 3 | Withdrawn / 3 | Defer, defer, defer | Defer, rebuild, rebuild |
| 4 | 12 / 8 | Defer, rent, rent | Defer, defer, rebuild |

The fixed policy keeps the sign and action from initial prices with deferral on withdrawal. Others can pay 100 ms to query the current posting. The public price ranges in seconds are [1,12] when rental is possible and [3,16] for a rebuild. A stale policy uses its last quotes and the public availability flag, keeping its last valid rental price across a withdrawal. Refresh when the current decision's worst posted loss on the public bands exceeds the fee and there is credit. Each loss is the maximum of affine functions of price, so checking the corners suffices. No free update is received on a skipped query. The alignment with worker length is scripted. Fresh subprocess and host clocks are independent measurements.

| Registered rule | Queries | Total regret against the best posted choice, ms | Sum of per-decision upper bounds, ms |
|---|---:|---:|---:|
| Fixed | 0 | 25,198 | 69,595 |
| Limited to 300 ms | 3 | 14,099 | 41,298 |
| Every step | 12 | 1,200 | 1,200 |
| Unlimited threshold | 11 | 1,100 | 1,100 |

All three limited queries confirmed the initial menu and exhausted the account before the first change. Its improvement over fixed here relies on switching to the old rebuild quote when the lease disappears. A fresh quote was provably unnecessary on the withdrawn 36-call job. The minimum possible rebuild price already exceeds projected savings.

## The exact premium for an unknown stopping time

After the experiment we asked how well three reads could have been placed *using only the public bands and the announced availability schedule*. Let $v_i(a)$ be the posted gain for action $a$ and let

$$
R_i=\min_a\max_{r,b}\left[\max_c v_i(c)-v_i(a)\right].
$$

Unobserved prices at distinct jobs can vary independently. Use a minimizing blind action if skipping a query. Its worst loss is $R_i$. A query replaces this by 100. For a known endpoint $t$ the best possible saving over always acting blind is the sum $B_t$ of the largest three positive $R_i-100$ through $t$. This holds against deterministic adaptive strategies too. On one path an adversary can independently make each blind decision pay at least $R_i$, and a read costs its full fee even if it confirms the prior choice. Thus the adversary realizes the corresponding lower bounds simultaneously across all prefixes.

For a fixed purchase set $S$, the premium above the optimal robust guarantee at each prefix is

$$
B_t-\sum_{i\in S,\,i\le t}(R_i-100).
$$

Minimizing the maximum over $t$ and $|S|\le3$ gives **5,201 ms**, attained at one-based jobs 2, 3 and 6. The same adversary argument rules out improvement by conditioning the purchase times on earlier returned prices. Optimizing only the terminal bill selects jobs 3, 6 and 12 and risks 7,398 ms above the best known-horizon prefix. The corresponding robust terminal bills are 22,695 and 17,494 ms. Their realized posted losses on this menu were 10,697 and 8,496 ms. [Enumeration](fiftyfive/quotecredit.py) covers every budget. An [independent dynamic program](../test_composition55_deployment.py) checks the prefix optima.

This guarantee concerns pricing under a frozen speed estimate. If the measured gains have errors $d_i(c)$, the regret of the same selected action rises by at most $\max_c d_i(c)-\min_c d_i(c)$ in job $i$. Sum those spreads to extend the bound to any measured prefix. Arbitrary future machine load has no stated deterministic bound.

## Measured workers

Two passes rebuild eleven times after the first cold launch and pay for one separate installation each. In each pass there are twelve cold and twelve installed workers. Each executes both literal and compiled routes on the original blocks and checks equal replies, serialization round trips and encoded lengths. Byte-for-byte identity of the two serializations was not required. The paired routes alternate order. The worker pair is concurrent on the six even-numbered jobs and serial on the other six. Across the two passes there are 6,720 call pairs. The [first](../artifacts/campaign55_replay/quotes.a.json) and [second](../artifacts/campaign55_replay/quotes.b.json) receipts include call clocks, preparation and comparison overhead and load counters.

Totals are seconds across four workers per row. Gain charges the compiled route its loader and any new build. The installed control uses an existing copy, so the cost to supply that copy is accounted separately. Preparation and equality verification are common and omitted from the route comparison. Wins require positive gain.

| Pass | Calls | Worker | Literal | Compiled | Load | Build | Gain | Wins |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| A | 36 | Installed | 58.14 | 44.98 | .0050 | 0 | 13.15 | 4 |
| A | 36 | Cold | 66.98 | 47.57 | .0034 | 84.66 | −65.25 | 0 |
| A | 96 | Installed | 80.31 | 61.34 | .0025 | 0 | 18.97 | 4 |
| A | 96 | Cold | 113.08 | 83.36 | .0098 | 140.28 | −110.56 | 0 |
| A | 288 | Installed | 241.26 | 187.04 | .0021 | 0 | 54.22 | 4 |
| A | 288 | Cold | 339.57 | 262.38 | .0022 | 82.16 | −4.97 | 1 |
| B | 36 | Installed | 34.56 | 25.42 | 0.0023 | 0 | 9.13 | 4 |
| B | 36 | Cold | 37.07 | 29.41 | 0.0021 | 92.52 | −84.86 | 0 |
| B | 96 | Installed | 99.70 | 77.73 | 0.0026 | 0 | 21.97 | 4 |
| B | 96 | Cold | 87.34 | 68.03 | 0.0022 | 190.99 | −171.68 | 0 |
| B | 288 | Installed | 428.43 | 332.45 | 0.0026 | 0 | 95.98 | 4 |
| B | 288 | Cold | 407.31 | 316.79 | 0.0026 | 107.64 | −17.12 | 1 |

The first pass used 1,573.1 s on a 16-logical-CPU host with 13.18 busy CPUs on average from aggregate host ticks. Concurrent pairs had measured overlap from 16.5 to 128.9 s. The twelve new builds cost 307.09 s. The installed copies saved 86.35 s gross, enough to repay one installation of 13.53 s. On the final 288-call job a cold build paid for itself with 3.79 s to spare. Pass B took 1,901.7 s with 14.38 busy CPUs and overlaps from 13.0 to 241.6 s. New builds cost 391.16 s. The existing installation saved 127.07 s gross against an installation charge of 83.40 s. Its sole cold miss also came at 288, on job six, by 7.91 s. Thus both passes confirm all twelve installed predictions and miss one cold case at the longest length.

### A reversal when the literal bill is shared

Apply the scripted fees in place of observed build charges. Charge each route its own loader. For each job record two gain conventions. The first uses each worker's paired literal bill. The second uses their mean as a common price for literal execution. The former compares two contemporaneous savings, the latter compares mutually exclusive actions against the same baseline. This matters when competing workers experience different loads.

Total regret is in seconds. Each entry gives the result at 100 ms per query and then at actual subprocess time, summed as work. Actual fees for all twelve queries were 0.563 s and 1.252 s in passes A and B.

| Rule | A paired | A common | B paired | B common |
|---|---:|---:|---:|---:|
| Fixed | 68.438 / 68.438 | 13.121 / 13.121 | 34.590 / 34.590 | 63.792 / 63.792 |
| Limited | 42.501 / 42.299 | 22.863 / 22.661 | 11.629 / 11.464 | 65.623 / 65.458 |
| Every | 18.090 / 17.453 | 43.589 / 42.953 | 1.200 / 1.252 | 52.885 / 52.937 |
| Unlimited threshold | 17.990 / 17.388 | 43.489 / 42.888 | 1.100 / 1.220 | 52.785 / 52.905 |

In A the unlimited threshold is best of the four by paired gains. By common price it loses even to leaving the sign fixed. In B both conventions favor the unlimited threshold, with a much smaller improvement over fixed when using the common price. These experiments support the need to keep the service contract visible whenever posted-price guarantees are transferred to live timings.

## Expiry between issue and decision

In the [delayed experiment](fiftyfive/mailquotes.py) a subprocess reads a price while the previous 36-call worker runs. Receive the posting after that worker finishes. The initial rental of 3 s is public. Readings for the other five jobs give 1, 3, 3, 1, 1 seconds, but public revision flags precede jobs three and five. At decision time the six actual prices are 3, 1, 1, 3, 3, 1. The rebuild fee is always 10 s. Using an immediate read after a flag resolves the uncertainty before purchase. Each policy pays only for its own reads, including those that expire.

| Rule | Reads | Forecast regret, s | A observed regret, s | B observed regret, s |
|---|---:|---:|---:|---:|
| Fixed deferral | 0 | 2.397 | 2.943 / 2.943 | 15.433 / 15.433 |
| Trust previous posting | 5 | 2.500 | 2.368 / 2.159 | 2.187 / 2.079 |
| Recheck both flagged jobs | 7 | .700 | .700 / .394 | .700 / .511 |
| Immediate on every job | 6 | .600 | .600 / .325 | .600 / .358 |

The forecast that a delayed read without rechecking loses to fixed deferral holds at posted speeds by 103 ms. It fails on both measured runs. In B, accepting on the sixth job alone saved 12.847 s after its 1 s lease. Both the delayed and immediate policies took this offer. The two rechecks together avoided one missed lease and one paid loss in each pass. The [A](../artifacts/campaign55_replay/mailquotes.a.json) and [B](../artifacts/campaign55_replay/mailquotes.b.json) receipts establish at least 47 ms of actual overlap per posting after deducting the entire interval outside the worker. These are summed charges even if the delay can be hidden from the critical path. The common installation was 127.49 s and 25.33 s respectively. The immediate rule deliberately pays on the public first job as a control.

Expiry is also a test of [steering](campaign55_guardpairs.md). Tracking whether a price was edited can protect the next action even though the obsolete price has already been paid for. In reverse, an edit followed by its inverse can make that protection unnecessary in hindsight. To test a tracker, hold the final price fixed and vary the history of edits. Treating every returned value as still binding would erase that distinction.

## Exact cost when the next posting may expire

Can overlap rescue asynchronous service? Use the same public revision flags, with a binding offer if unflagged. Charge $P$ to issue a pending query and $D$ for a reliable immediate answer. The first job is already public. The following theorem compares services that guarantee a valid quote when needed. For the posted forecast, even a blind optimal decision can lose 799 ms against the independent price extremes of 1 and 3 seconds. Thus a 100 ms immediate query also dominates the worst cost of acting blind. Assuming perfectly reliable flags matters.

Suppose at most $k$ of $n$ later jobs are flagged. The reader chooses whether to issue a query **before** each flag is disclosed. Every flagged or unqueried job needs immediate service. The minimum deterministic worst bill through $n$ is

$
\min(nD,nP+kD).
$

Both constant choices achieve their respective bounds. Against any adaptive rule, flag each issue until the $k$th. If there are at most $k$ issues, all jobs incur $D$. Otherwise all $k$ flagged jobs cost $P+D$ apiece and each of the other $n-k$ jobs cost at least $\min(P,D)$. This proves the matching bound. Here $n=5,k=2$, so the posted issue charge must fall below 60 ms to improve the 500 ms robust bill. Starting with an immediate read even on the public first job explains the extra 100 ms in the preceding control.

For an unknown stop, compare on each prefix with the better of these two constant rules for the **actual** number of flags. Through $t$ jobs with $j$ flags, that benchmark is $\min(tD,tP+jD)$. The exact smallest possible worst excess over all prefixes is

$
\boxed{\min\left(\{kP\}\cup
  \left\{\max(iP,(n-i)(D-P)):0\le i<k\right\}\right).}
$

To see sufficiency, issue always for the first bound. For the bound indexed by $i$, use immediate service on the first $n-i$ jobs and issue on the remaining $i$. Relative to always issuing the excess is at most $(n-i)(D-P)$ for $P\le D$. Relative to never issuing, it is at most $iP$. For necessity let the same adversary flag each issue. If there are at least $k$ issues, stop on the $k$th. Every job so far has paid $D$, and the extra paid issues cost $kP$. Otherwise there are $i<k$ issues, all flagged. Stop at $n$. The comparator that never issues saves exactly $iP$, and the other saves exactly $(n-i)(D-P)$. For $k=0$ or $P\ge D$, one of the constant rules itself achieves zero.

For $P=70$, $D=100$, $n=5$, $k=2$, a single final issue guarantees an excess of at most 120 ms. The two constant rules risk 140 and 150 ms. In this example a nonconstant issue calendar is necessary, while adaptive timing offers no further improvement over a carefully chosen fixed calendar. The [backward recursion](fiftyfive/quoteflags.py) solves both objectives separately. [Tests](../test_composition55_deployment.py) check all flag histories in this example across integer fees 0 through 120 and compare both formulas at each horizon through ten on a second price grid. This theorem concerns guaranteed valid information, so trusting an expired answer in the preceding experiment falls outside it.

## Replay

Run the [LV driver](campaign55.py) for `quotes`, `quotecredit`, `quoteflags` and `mailquotes` using the pinned A15 tree under `OGI_PHYLO` and the [LIV environment](fiftyfour/protocol.md). Each worker comparison is expensive on a shared host. Save each run's `--seconds` file separately. Audit an existing clock receipt with

```sh
PYTHONPATH=. python -B -m composition.fiftyfive._deployment quotes artifacts/campaign55_replay/quotes.a.json
PYTHONPATH=. python -B -m composition.fiftyfive._deployment mailquotes artifacts/campaign55_replay/mailquotes.b.json
```

The [auditor](fiftyfive/_deployment.py) checks all forecasts, lengths, work sums and ordered intervals against the deterministic archive. A new measurement need not reproduce the timing rankings.

