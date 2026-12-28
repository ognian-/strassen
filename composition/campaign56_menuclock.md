# Campaign LVI · Price changes while the display worker runs

[Selections and robust game](campaign56_menugame.md) · [Frozen control](fiftysix/reuse_plan.md) · [Calls, postings and flags](../artifacts/campaign56/menuclock.json) · [Reconstruction](fiftysix/_menuprofiles.py) · [Tests](../test_composition56_menuclock.py)

The 600 ms prefix policy beats deferral on the new script both at nominal service and in pass A. **It can stay within its measured purchase allowance and still exceed the loss bound.** The first such prefix has four jobs with separate reference loops and three jobs with a common reference. Cold service is another story. One of the three 288-call builds actually pays for itself.

## Native calls and independent reads

Use the LIII address series, A15 snapshot, native loader and literal Python reference. Each fresh interpreter starts at call zero. Verify every size and native answer against that reference. Reuse an installation in one trial and build anew for the other. Reverse the order in jobs four through six. Run the trials of even-numbered jobs concurrently, numbering from one. The new price postings and changes at jobs five and eight were chosen before timing. A subprocess reads the impending quote during the preceding job. Keep its reply hidden until that job is done. A separate subprocess obtains the current price. Validate the flags by exact equality. All readings are taken, even when a particular policy declines them.

Use each child process wall interval and its containment in the measured launch window. If that window has length $T$, the part of the reading clipped to the window has length $r$, and the two child walls are $u,v$, a lower bound for overlap with either child is

$$
\max(0,r-T+w),\qquad
w=\begin{cases}u+v&\text{serial},\\\max(u,v)&\text{concurrent}.\end{cases}
$$

This is inclusion–exclusion with the known measure of a subset of the union. There is no assumption of useful simultaneous CPU execution. On A each of the eight readings overlaps a child even by this lower bound, at least 3.800447 seconds in total on 3.893645 seconds of pending reads. The nine immediate reads take 1.038988 seconds altogether. Hidden charges are still paid.

The first installation costs 20.011 s. It pays back by the second job and returns 279.615 s over the nine jobs after that purchase. The nine fresh builds take 788.412 s. Across both routes preparation, loading and test checks take 13.656, 0.067 and 0.084 s respectively. The service comparison includes every loader and the cold build on the cold route. Preparation and answer checks belong to the shared measurement protocol. The table sums matched Python minus native service on the three pairs at each lifetime. A positive entry favors native service.

| A, calls | Reused gain, s | Jobs ahead | Cold gain, s | Jobs ahead |
|---:|---:|---:|---:|---:|
| 36 | 26.808 | 3 | −221.281 | 0 |
| 96 | 53.384 | 3 | −173.722 | 0 |
| 288 | 219.435 | 3 | −131.708 | 1 |

A fixed 20 s build and nominal service would recommend deferral in all three cold contracts. The 15.121 s exception on job six confirms the prospective cold exception. The large range of times on a shared host prevents a portable per-call recommendation. The [receipts](fiftysix/_receipts.py) retain wall, CPU, setup and host counters separately.

## Actual fees and the stopping contract

Now replace the physical installation prices with the two current postings. The service reference for a route is either its own matched Python sample or the arithmetic mean of the two Python samples at this job. Credit pays only for activation and reading. Keep the 40 and 70 ms activation tariffs and replace the 35 and 100 ms query fees by their observed times. In this counterfactual replay the preselected action sequence is fixed even at a measured overrun. Such a sequence would require additional credit. Do not silently substitute cheaper actions.

| A, loss over nine jobs in s | Nominal | Paired actual | Common actual | Measured purchases, s |
|---|---:|---:|---:|---:|
| Joint 600, terminal | 5.818 | 159.779 | 173.257 | 2.982 |
| Joint 600, any stop | 3.784 | 138.439 | 158.913 | 0.579 |
| Act for each lifetime at the first fee pair, free | 18.433 | 82.357 | 59.772 | 0 |
| Always defer | 20.164 | 265.058 | 306.858 | 0 |

The terminal policy buys four pending and two immediate readings. Their fees plus activation first exhaust the credit at **stop seven**, since that job already pays for the impending read on job eight. The prefix policy buys one pending and three immediate readings. It stays solvent at all nine stops. Yet both policies lose to free choice at the first prices on both measured references. At nominal service the ranking reverses.

### How much error can be charged to the interval?

For a job let $a\le b$ denote the two measured surpluses before service fees and after loading. For any common reference $u$ inside the announced interval $I$, the three gain perturbations, including deferral, are $0,a-u,b-u$. For a fixed action its regret is the maximum over competitors of a gain difference. Thus its regret can rise by at most the spread of these perturbations. The best common reference gives exactly

$$
(b-a)+\operatorname{dist}([a,b],I).
$$

Indeed the spread equals the length of the smallest interval containing $a,b,u$. This separates a failure of common service from a common shift outside the band. The bound is optimal using only those perturbations, since a tie between the extreme competitors can realize the whole spread. The frozen posting restrictions can make this an overestimate.

Add these per-job lengths to the appropriate nominal guarantee plus the signed excess of all measured purchases. A terminal guarantee applies to nine jobs. A stopping guarantee applies at every prefix and includes pending charges before the stop. This bound holds for every tested mode, credit, horizon and baseline. The A prefix guarantee at nine jobs is 14.770 s. The service perturbation adds up to 260.443 s paired or 309.211 s common. The raw failure is substantial even after separating the purchase account.

Run `python -B -m composition.fiftysix._menuprofiles RECEIPT` on a menuclock timing sidecar. Each prefix records job count, actual service gap, measured and posted purchases, applicable guarantee, cumulative spread and independent flags for the two overruns. All times there use nanoseconds. The sidecar includes the original activation-independent trials. The deterministic script alone carries no clock claims.
