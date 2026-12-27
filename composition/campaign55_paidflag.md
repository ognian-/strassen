# LV · A paid answer on the unlabelled chart

[Chart and cost model](campaign54_unlabelled.md) · [Miss traffic](campaign54_reuse.md)

## Before the new keys

A binary pass/fail policy sees only a single continuing branch. Add the option, only after an operator passes, to pay for the answer to “was the operator zero?” for that tested direction. Permit asking later. The idempotence probe costs one. Fit the decision policy on all $2^{36}$ keys by exact counting. Freeze its deterministic tie order with probe actions first, then flag actions, in increasing direction order. I expect savings for a sufficiently small surcharge, but losses at a whole additional probe.

Test the policy at fee $1/16$ on an independent order of chart keys. Use Python `Random(550843)`. Start with the exclusion set of all old shear keys and both LIV fresh cohorts. Draw 4,096 new uniform 36-bit addresses by `getrandbits` with duplicates skipped. Add 4,096 addresses with a scheduled binary direction forced into the kernel. Cycle the direction from 1 through 7, clearing the first set bit's operator by the linear relation. Use the same random source and exclusion test. Interleave the two cohorts, nearest ordinary key first. Include natural order, uniform optimum with binary probes only, the shear-trained order and direct product verification. Keep every paid question and distinguish the fitted distribution from the two test distributions.

## The last useful price is exactly $5233/187489$

On the uniform chart the cost of the best pure order is 71,823,655,907 idempotence questions. Free flags save exactly **40,275**. At the pinned price $1/16$, the unrestricted optimum buys no flags. There is no forced loss at a whole additional probe because the option can be declined.

[Panel](fiftyfive/paidflag.py) · [Policies and traffic](../artifacts/campaign55/paidflag.json) · [Independent pricing](../test_composition55_paidflag.py)

In LIV notation let $T$ map the three binary coordinates linearly into the space of four-by-four matrices killing $e=(1,1,1,1)$. Direction $x\ne0$ passes when $T(x)$ is idempotent. Asking for the zero bit means $T(x)=0$. With only binary pass/fail probes the successful prefix is the sole continuing branch, hence a fixed order suffices. Here the second kind of answer changes that fact. The policy sees only the purchased answers, even though a full evaluator with access to the raw address could calculate other readings.

Let $P$ denote the directions already passed, $Z$ the flagged zeros and $N$ the flagged nonzeros. Compute the number $n(P,Z,N)$ of consistent keys by inclusion-exclusion on $N$. With no nonzeros specified, quotient the domain by $\langle Z\rangle$. At dimension three use the [complete LIV pass counts](campaign54_unlabelled.md#2-all-addresses-by-inclusion-and-exclusion). In dimension $d\le2$, let $j$ count distinct nonzero projected pass directions. If $j\le2$ there are $177^j4096^{d-j}$ keys. For $j=3$ there are 5,233 commuting pairs of idempotents. Every map on the quotient lifts uniquely by composition.

A state with positive count always has some accepting key. Embed the quotient into the three diagonal bits complementary to the fixed line of $e$ in a basis containing $e$. This has precisely the permitted kernel $\langle Z\rangle$ and all combinations pass. Thus the only nontrivial early stop without a failed answer is when $n(P,Z,N)=n(\mathrm{all},Z,N)$.

Compute the lower envelope of pairs (total probes, total flags) at each state. A probe adds $(n,0)$ and continues on success alone. A flag adds $(0,n)$ and combines both successor envelopes by pairwise addition. Take the lower convex hull across choices. The state strictly advances and a dominated continuation can never help at any nonnegative tariff. This gives **eleven** open price intervals including the final unbounded one. The [test](../test_composition55_paidflag.py) inverts both containments to recover counts by exact pass mask and exact kernel. It then bills every returned policy on these disjoint atoms.

The last transition has a direct explanation. After five probes 187,489 keys survive. Of the five passed directions choose one other than the sum of the two remaining directions. If zero, each untested direction is equal in value to a passed one. Exactly 5,233 keys take that shortcut. One flag offered at this point therefore saves one last probe on those keys, giving the threshold. The envelope establishes that no earlier strategy pays more per flag.

## Transfer without refitting

| Cohort of 4,096 | Increasing | LIV shear order | Binary uniform optimum | Paid at $1/16$ | Free flags |
|---|---:|---:|---:|---:|---:|
| Ordinary | 4,268 | 4,269 | 4,267 | 4,267 | 4,267 |
| Scheduled kernel direction | 4,986 | 4,942 | 4,912 | 4,912 | 4,910 |

The free policy uses zero flags on ordinary keys and 17 on the second cohort. Two duplicate draws were skipped in the latter. The archive reports bills also at each envelope breakpoint and its adjacent interval samples. A cheaper fitted reading can transfer poorly even when the new distribution deliberately supplies a kernel. The interleaving is fixed for replay. These are separate per-key decisions, so permuting entire requests leaves the bills unchanged. No index or shared cross-key state is priced. In reverse, observing a zero predicts an entire class of repeated responses. Every chart decision is checked against the actual product span in a remixed physical basis. A mismatch would directly refute the shortcut.
