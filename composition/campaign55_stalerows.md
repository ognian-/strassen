# Choosing repairs before seeing a Walsh table

[Physical instance and adaptive prices](campaign54_walsh.md) · [Prospective comparison](fiftyfive/observer_protocol.md) · [Search](fiftyfive/stalerows.py) · [Raw policy replay](fiftyfive/stalerows.cpp) · [Certificate](../artifacts/campaign55/stalerows.json)

**With no location signal a single preselected refresh is worthless, even at zero fee.** At a fee of one, exact choice with a verified batch needs one honest location bit to recover the adaptive price. Limiting the batch to one preselected query needs two honest bits, or five transmitted bits under one independent corruption of the advice, for either verified or exposed returns. At lower fees even knowing the potentially stale group can fail to make a single exposed read competitive.

## The timing and information

Use the original 336 physical words with twelve raw bits and four adjacent-pair ORs of the eight cell bits. The posted OR vector can be wrong in one group. There is one adversarial false answer anywhere on the subsequent exposed questions including raw questions. These are separate faults. Each refresh costs $p\ge0$, each raw read costs one. The service targets are exact choice $E$ and loss at most one $D$ when $r>2$, on the same physical family as LIV.

An optional location signal comes **before** the posted table, refresh returns and raw inputs. It concerns a group allowed to be faulty. The bit in that group may still be correct. In an undamaged installation any group can be designated. Revealing an actual guaranteed flip is a different service. The signal depends only on the group index. It may be protected, or subject to one further independent bit corruption. Its price below is the fixed number of transmitted bits. Refresh requests are selected together after the signal, before any values. The one-refresh contract permits zero or one, the batch contract any fixed list with repetitions. After reading the table and these replies the policy may adaptively ask raw questions. A verified refresh cannot receive the transient lie. An exposed one can.

## Exact frontiers

Name groups 0 through 3 in low-bit order, and let $S$ be the nonempty set of possible designated groups after decoding the signal. Write **same** for a pair inside $\{0,1\}$ or $\{2,3\}$, **cross** for the other four pairs. An entry $(n,d)$ means $n$ refreshes and $d$ further raw questions in the worst case. Minimize $np+d$ over each cell. The list retains all strictly improving depths, even points above the lower price envelope. For the one-refresh contract ignore $n>1$.

| $S$ | $E$ verified | $E$ exposed |
|---|---|---|
| Singleton | (0,9), (1,5) | (0,9), (1,7), (2,5) |
| Same | (0,11), (1,9), (2,5) | (0,11), (1,9), (2,8), (3,7), (4,5) |
| Cross | (0,9), (2,5) | (0,9), (2,7), (4,5) |
| Triple | (0,11), (1,9), (3,5) | (0,11), (1,9), (3,8), (4,7), (6,5) |
| All four | (0,11), (2,9), (4,5) | (0,11), (2,9), (4,8), (6,7), (8,5) |

| $S$ | $D$ verified | $D$ exposed |
|---|---|---|
| Singleton or same | (0,3) | (0,3) |
| Cross or triple | (0,5), (1,3) | (0,5), (1,4), (2,3) |
| All four | (0,5), (2,3) | (0,5), (2,4), (4,3) |

A cross split and a same split exchange roles. Knowing which half of the groups can be stale needs no refresh for loss one at depth three. Splitting across halves instead guarantees exact depth nine. For example in the verified batch at $p=3$, a same pair gives 11 for exact service and misses the adaptive price 10. Either cross pair gives 9. Paying for the signal cannot be evaluated independently of the tolerance.

### Verification

For a posted vector $z$ retain exactly the true vectors $g$ of weight two or three with $g=z$ or $g\oplus z$ a singleton inside $S$. Use every physical word with that vector. Grouping by $g$ here is only for the refresh transcript. No distinction between words is erased in the adaptive raw game. A refresh outside $S$ is a known value once the table arrives. Such a question can be omitted by simulating an honest answer, since the adversary can do that too. One verified read or three exposed reads per location suffice. Three exposed replies give the majority truth, and a disagreement also proves the lie was spent. Any later request in that batch can be simulated as truthful without using more information than the original strategy could have received on that legal branch.

Enumerate the resulting 704 choices of possible location set, return contract and multiplicities. At each posted table, generate every possible refreshed bit string, also flipping each single position under exposure. Retain the set $X$ of compatible true groups and its subset $U$ on which the lie is unused. There are 394 distinct such states across all the choices, identified by two bit masks on the sixteen summary names. Expand each to every physical word. A raw answer with support $B$ gives
$$
      X'=(X\cap B)\cup U,\qquad U'=U\cap B.
$$
Stop only when some action is legal on the **whole** set $X$. Otherwise a depth works exactly when some raw bit has two successful continuations one level smaller. A constant bit can be skipped by simulating its truthful return. The [LIV exact solver](fiftyfour/askdates.cpp) handles both the exact and the three-action mask conditions. Its singleton lower bound counts disjoint transcripts only for genuinely forced actions. The [five-word obstruction](campaign54_walsh.md#a-minimal-counterexample-to-pairwise-tests) still has pairwise agreement without any common action. At each raw root the new checker also emits a policy and replays every compatible physical word honestly and with a false return at every still-eligible on-path question. The archive gives **227,545** such replays across the two objectives. Its per-set cost rows retain an attaining request vector.

## Minimum size of the location signal

Require a bill at most the [LIV adaptive price](campaign54_walsh.md#refreshing-an-or-under-a-second-fault) before charging the additional signal. The following are the exact honest bit counts. A dash means even exact location information is insufficient. Every interval excluded from the table needs **zero** bits.

| Contract and objective | Impossible | Two bits | One bit |
|---|---|---|---|
| One, verified $E$ | | $[0,2)$ | $[2,4)$ |
| One, exposed $E$ | $[0,1)$ | $[1,4/3)$ | $[4/3,2)$ |
| One, verified $D$ | | | $[0,3/2)$ |
| One, exposed $D$ | | | $[0,1)$ |
| Batch, verified $E$ | | | $(0,4)$ |
| Batch, exposed $E$ | | $(0,4/3)$ | $[4/3,2)$ |
| Batch, verified $D$ | | | $(1/2,3/2)$ |
| Batch, exposed $D$ | | | $(0,1)$ |

For each $p$ compare the linear forms in the first tables against the adaptive envelope. The permitted sets are downward closed. If the full set fails, try every binary split. When no split works, either every pair fails but every singleton passes, or some singleton fails. These exhaustive alternatives follow by comparing the lines on each interval and at every crossing. The archive gives each changing left endpoint, its own answer and the answer immediately to its right, including a split mask where relevant.

**Under one independent bit corruption the replacement lengths are 2, 3 or 5.**

* Replace each two-bit entry by five. At these prices only singleton cells pass. Four distinct length-four words at mutual distance three are impossible. Translate one to zero. Any two other words have weight at least three, hence distance at most two. Five bits suffice via $00000,11100,10011,01111$.
* Replace each one-bit entry for exact choice or for one exposed refresh at loss one by three. Otherwise replace each one-bit entry by **two**. In each case repetition of a suitable split three times suffices. One corrupted binary bit gives no information. For two transmitted bits each received string excludes just its opposite. If any symbol is unused, one received word can still leave every group possible. Otherwise all four symbols occur exactly once and every triple must pass. Reading the triple rows against the adaptive bills gives precisely the two-bit cases.

Thus the noisy signal need only locate a **list** of groups which admit common preselected repairs. The worst-case list can contain three of the four possible groups. This gives a direct analogue of the simultaneous site outage in [the removal problem](campaign54_harmonics.md) and a reverse test for representing posted summaries by a correction code. Requiring a unique decoded location would overcharge by three bits in these cases. Conversely, requiring only that every pair have a repair misses the obstruction when no triple can afford one. For example at $p=1$ all verified exact batch pairs meet 7, whereas every triple needs 8.

The tariff counts signal bits separately from the service bill. Verified and exposed refer only to the refreshed ORs. Neither repairs the posted table for a second instance, and the guarantee assumes the raw inputs stay fixed. A reusable permanent installation would have to price its writes and the lifetime of the location indicator.

Run `python -B -m composition.campaign55 stalerows` and `python -B -m unittest test_composition55_stalerows`.
