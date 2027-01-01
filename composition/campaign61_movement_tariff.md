# Waiting for prices has an exact cost

[Movement](campaign61_movement.md) · [Prediction](sixtyone/movement.md) · [Search](sixtyone/movement_tariff.cpp) · [Verifier](sixtyone/movement_tariff.py) · [Cases](../artifacts/campaign61/movement_tariff.json) · [Checks](../test_composition61_movement_tariff.py)

A finite surcharge **up to two** allows the price label to remain hidden forever. Above two the optimal deadline reverts abruptly to reply 24. With a one-bit notice at that time, there are exactly six choices of opening cohort and singleton signal that protect *every* tariff. The opening must take eight of a nine (T29, T33, T34), the bit must single out a ten (T31, T35). Which eight positions among the nine is immaterial.

## Benchmark and answer

The [LX clients and tariffs](campaign60_movement_cohort.md) are unchanged. Before fitting anything, T32 still has no native prefix and there is no later table past T38. Replaying all 440 clients with the first read and bit costs 880. Keep the 97 high addresses and the promise of exactly six exceptional addresses, at most one per cohort. The 185,464,547 possible masks require 28 storage bits. Individual questions need 96 in the worst case, subset questions within a single cohort need 31 if each cohort must be finished before moving and 29 with returns. The new result uses this last hypothetical instrument. Rank probes cost the same as other queries. The training rule still has zero successes among its six nominated reserve clients and misses both reserve exceptions.

Each history must finish within 29 queries, with no price clue in the answers. Let $d$ be its length and $f_i$ the number of interrogations of cohort $i$. Once cohort $i$ is expensive each such interrogation adds $λ≥0$ to the bill. Knowing $i$ from the start gives optimum $29+λ q_i$, with $q_i=3,4,5$ for sizes 4, 5 through 10, and above 10 respectively. LX forces each $q_i$ even counting only paths of length 29. For any strategy define its regret as the maximum of

$$
d+λ f_i-(29+λ q_i)
$$

over histories and marks. This is a minimax **difference of worst bills** compared at the same mark. Keep common storage and the 880 baseline outside it.

| Notice available | Minimum regret |
|---|---:|
| Singleton after 24, chosen with the opening | $0$ |
| Full price label after 25 | $\max(0,λ-2)$ |
| No notice | $\max(0,λ-2)$ |

Consequently at $λ=3$ a fixed one-unit transmission fee exactly erases the minimax gain of early advice. This comparison charges the message on every run. A scheme paying only upon reaching certain nodes would need a separate stopping calculation.

## Short paths pay for a fifth question

The common undisclosed tree has 1,050 distinct decisions before forced rank resolution. Of all possible masks, 80,560,784 finish at 29 and 75,533,526 at 28. Exactly **4,381,696** exceed some $q_i$, all at depth 27, none by more than one. This proves the upper bound. The replay counts every mask by induction, including those finishing as early as 16. The physical tape itself finishes at 29 without exceeding any cap, whether tied names are taken in ascending or descending order. These realized costs alone would miss the critical histories.

Conversely, try to force every path with *any* overrun to end by 26. Before notice, allow even an idle step consuming a slot without incurring a marked charge. At the first overrun require three fewer total steps but waive **all** further marked limits. After disclosure at 25 require just a separate plan for each possible mark, imposing the same three-step shortening only for an overrun of the actual mark. This relaxation fails in a recursion storing 6,951 common states. Thus some possible mark forces $f_i≥q_i+1$ at $d≥27$, giving regret at least $λ-2$. The known-label lower bound supplies zero. An opening on a ten already has the [earlier one-step penalty](campaign60_movement_cohort.md#the-exact-prices) against the other ten. Its knee at one does not determine the present optimum.

### Reproducing the lower test

Store the sorted pairs of residual size and unused allowance, remaining positives $k$, steps $b$ and delay to disclosure. For each distinct pair try a subset of size $m$. A yes costs $1+\lceil\log_2 m\rceil$, removes this group and one positive. A no costs one and reduces the size by $m$. Debit the same cost from this group's allowance. Counts are exact because the positive child has multiplicity $m$ and the negative child multiplicity one. If all residual groups must be positive, charge each its rank length. Zero positives terminate immediately.

For lower bounds an adversary keeps the larger of the two remaining rank sets in a known positive subset. This forces at least the indicated rank length for every continuation. One can front-load those steps and simulate the old answers, skipping that many later rank questions and ignoring any earlier notice until needed. Extra or vacuous questions can be simulated as idle slots. On each branch the remaining rank subset is nonempty. The shortening constraint depends on terminal totals. Front-loading charges cannot evade it. Among feasible positive choices it suffices to check the largest $m$ since its negative child only restricts locations. This gives the size itself and powers of two. Ordinary depth, the exact one-mark tests for each possible active label and the record count cut discard only impossible boards. After notice use those individual tests. If an already removed group is marked and all its costs have been paid, only ordinary depth remains.

The upper search instead forbids more than one extra question per mark and carries a bit requiring two spare steps if any allowance was exceeded. All terminal sums and debits are checked independently of the cuts. In particular the 4,381,696 count measures histories with at least one such debit, without adding one history twice for multiple marks.

## Which signal can actually be sold?

Require uniform validity for all $λ$, hence no overruns for the real mark. The notice after 24 is a fixed singleton predicate of that mark. Redesign the entire prefix and both suffixes for each choice. Tag the singleton through all size changes, including ties. In the last five steps protect every surviving cap in the indicated class, discarding the other caps. The suffix verifier tries **all** subset lengths at this point. If an answer arrives during a rank code the upper strategy can ignore it until the code finishes.

| Opening | Singleton | Positive opening possible | Negative opening possible |
|---|---|---|---|
| Eight of a nine | A ten | yes | yes |
| Eight of a nine | Any other size | no | no |
| Eight of a ten | Any | yes | no |

These are all 18 symmetry cases, repeated with and without free idles in the lower test. Keep same-name and different-name choices separate when the opening and singleton have equal size. The successful cases share 882 pre-notice decisions after the first query and 654 distinct post-notice decisions. All six physical choices were played in both tie orders and for both bit values. Every such realized tape took 27 queries. The bit was unnecessary on those particular ranks. Its necessity comes from other legal histories. The old T31 signal was an artifact of a particular tie choice among the two tens. The size of that singleton is forced even with a redesigned prefix.

The direction back to [display](campaign61_movement_display.md) is to ask how much a later notice costs, with any shorter successful scripts credited. Here the exact price comes from paths two probes shorter than the worst. In reverse a second tariff could distinguish **histories** by the time at which a message is purchased. Compare a fixed message charge with one levied only at unavoidable suffix conflicts. Include every short leaf in both prices.
