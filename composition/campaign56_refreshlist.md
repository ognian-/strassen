# LVI · Refreshing the same addresses over many words

[One-use frontiers](campaign55_stalerows.md) · [Raw physical decisions](campaign54_walsh.md) · [Program](fiftysix/refreshlist.py) · [Certificates](../artifacts/campaign56/refreshlist.json) · [Checks](../test_composition56_refreshlist.py)

Install a multiset of four possible OR addresses before seeing any posting. Reuse those slots on each of $k$ services. Each service receives a new, arbitrary one of the same 336 physical twelve-bit words and must decide before seeing the next. Posted ORs can be stale in any one group in a public set $S$, including staying correct. A second service can have another stale group. The result also permits stale addresses to accumulate, up to arbitrary corruption inside $S$. Non-stale positions outside $S$ must remain correct.

A write is one refresh return in a reserved slot, before adaptive raw questions. Count $n$ installed slots and $kn$ writes. Repeated exposed writes consume separate slots. There is one adversarial false answer shared among the raw and exposed reads of all services. In the reset control the adversary receives one such lie **per service**. Verified writes always tell the truth. All posting errors and any errors in a location clue are separate from this budget. The target is the best worst total number of raw questions with unlimited writes, followed by the fewest slots attaining it. These are service decisions. They do not require permanently certifying the value in every exposed slot.

## Sharp prices

Let $a=|S\cap\{0,1\}|$, $b=|S\cap\{2,3\}|$.

| Service | Shared lie | Reset | Verified slots | Exposed slots |
|---|---:|---:|---:|---:|
| Exact | $4k+1$ | $5k$ | $a+b$ | $2(a+b)$ |
| Loss at most one, $r>2$ | $2k+1$ | $3k$ | $\min(a,b)$ | $2\min(a,b)$ |

At $k=2$ the raw bills are nine versus ten, and five versus six. Without advice these use four and two verified slots respectively. The same addresses remain sufficient if a new fault occurs **without repairing the old posting**. One preselected refresh without advice still never attains these targets. On a single service with one possible stale group anywhere, [the full frontier](campaign55_stalerows.md#exact-frontiers) gives no improvement at all from a single write, even free, at 11 and 5.

### A lower bound from a truthful path

Write $d=2$ for exact service and $d=1$ for loss one. Consider word 118 in the first case, word 115 in the second. Both have OR vector 3. Use a correct posting and completely truthful refreshes. Restrict the adversary to the 24 words sharing that vector. After any fixed list of $2d-1$ raw questions, take **all** the words disagreeing with this truthful transcript at most once. Their acceptable actions have empty intersection. The archive checks all 364 multisets of three positions and all 12 individual positions, including repeated questions in the former check. The unit test needs this whole intersection. In the unit problem every pair of action sets intersects.

An adaptive policy reaching a leaf on this truthful path must therefore spend at least $2d$ questions. Indeed each such alternative word follows the same path by lying once where necessary. A shorter path could be padded. The adversary has spent nothing on the actual word. Repeat on the first $k-1$ services while preserving every permitted location. A robust policy must face the full one-service problem on the last. Even with perfect ORs this costs at least $2d+1$ by the [one-use minimax calculation](campaign55_stalerows.md#verification).

Moreover, to attain the bound, the installed list must meet $2d+1$ on that last single service. Read the last point of every LV frontier for the 15 choices of $S$, both objectives and both return contracts. Its least number of slots is exactly the corresponding table entry. This use of LV needs only one possibly stale group on the last service. It applies also when distinct stale addresses can persist, since a correct earlier posting was always allowed. With resets the adversary can independently force the one-use minimax depth every time.

### Attainment with a damaged posting

For exact choice acquire all suspect ORs. For unit loss make **one half** of the OR vector fully reliable by refreshing its suspected positions, choosing the half with fewer. With no lie, two raw reads suffice for the exact decision given the four ORs. A single raw read suffices at unit loss given either intact half. The archive gives full decision trees in both cases. They intersect every matching action set at the leaves.

Use one verified or two exposed writes at each chosen address. Agreement certifies the true OR. Disagreement spends the lie and identifies the sole uncertain refreshed OR. Two honest raw bits recover it directly. The remaining reads that service cost at most $d$, so that even this branch costs at most $2d+1$. As long as a lie remains possible, repeat each requested raw bit twice, breaking disagreement by a third purchase. Once a disagreement occurs all remaining requests can be made once. In particular every earlier round used at most $2d$ reads. This proves the total bound with or without adversarial replenishment.

## A paid location list

One designated group is encoded before installation. After a received clue, the list $S$ consists of **all** compatible names. The contract in this table permits subsequent faults anywhere in that same list. No inference is made that subsequent faults must repeat the first name. If the advice expires after one service and later faults can lie anywhere, the last-service argument immediately forces the full unassisted installation, for $k\ge2$.

Allow two known holes anywhere, or a single unflagged flip including no error. The following entries are minimum verified slots. Double them for exposed returns. Each pair is exact then loss one. Pooled names are allowed unless marked distinct.

| Clue bits | Two holes | Two holes distinct | One flip | One flip distinct |
|---|---|---|---|---|
| 2 | 4,2 | 4,2 | 3,1 | 3,1 |
| 3 | 2,0 | 2,1 | 2,0 | 2,1 |
| 4 | 2,0 | 2,0 | 2,0 | 2,0 |
| 5 | 1,0 | 1,0 | 1,0 | 1,0 |

Translate all words to put the first at zero. Enumerate the remaining three words through length four. Compute every list and minimize its worst required installation. At length five the four words $0,7,25,30$ have pairwise distance at least three, enough to reach the singleton lower bound. At length two the two holes leave the whole square, whereas any one-flip ball catches only three corners. At length three repeating the half-name suffices for loss one if pooling is allowed. Requiring distinct words would need both names in the other half to be the unique antipode of the first word.

The reverse test for [site prices](campaign56_flipcell.md) is the triple of unit coordinate words together with zero. They do share a one-flip ball, yet no two failed positions erase all their differences. Equal direct-action distance requirements impose different obligations on a repair list. The service table charges the clue separately and keeps the raw target fixed. Optimizing total cost at a positive write fee while allowing extra raw questions remains a different tradeoff.
