# LVI · Which rank question is useful on the seven directions?

[LV zero flags and ordinary decision rules](campaign55_paidflag.md) · [LIV normalized chart](campaign54_unlabelled.md) · [Scope](campaign56_plan.md)

## Choice before pricing

Keep all $2^{36}$ keys and all old question permissions. Add **one** fixed binary question about the rank of a passed operator. Its truth set can be any proper subset of ranks 0 through 3 up to complementation. Test each both alone and alongside the old zero question. Charge the same nonnegative tariff per bit. A pass costs one and only a pass unlocks a rank question. Stop on either logically forced verdict. I predict at least one other rank question will be useful above the previous zero-only cutoff, and that asking about parity will be competitive because idempotents encode ranks in their trace. Test at $1/16$, including the two LV cohorts, as controls. For a transfer without refitting add two interleaved cohorts of 4,096 disjoint 36-bit keys sampled by Python `Random(560843)` after excluding the original shear and all LIV and LV held addresses. Use ordinary uniform candidate draws in both. On the second cohort fix a cycling direction from 1 to 7 to an independent uniformly selected rank-three idempotent killing 15. Use the increasing packed matrix order, selection by `randrange` after each candidate draw and the old first-coordinate correction. Reject duplicate addresses, advance the cycle on acceptance. The second sample tests physical action on a shifted population.

## The free bit and the last useful bit differ

A single question asking whether rank equals two saves 50,848 probes when free. **Parity by itself never saves a probe at any nonnegative tariff.** The trace prediction failed. With two available questions, one fixed to the old zero test, the answer depends on the tariff per flag. The following totals use the same uniform population and unnormalized charges as LV.

| Questions available after a pass | Minimum probes when flags are free | Last break-even tariff against probing alone |
|---|---:|---:|
| none | 71,823,655,907 | — |
| zero | 71,823,615,632 | $5233/187489$ |
| rank two | 71,823,605,059 | $4788/183569$ |
| zero and rank one or two | 71,823,601,680 | $5233/187489$ |
| zero and rank at most one | 71,823,604,880 | $1140/36797$ |

Among all seven choices of a **second** question up to complements (including the redundant zero), ask about ranks one or two below $3729/10116242$, then use rank at most one above it. At zero, asking about rank at most two also attains the best value. At every fee strictly below $1140/36797$ the best pair improves on zero alone. Above the cutoff even the best pair need not use flags. The hull has twenty intervals, counting the last, and the zero-only frontier agrees with LV in all eleven.

[Rules, trees and census](../artifacts/campaign56/rankflag.json) · [Panel](fiftysix/rankflag.py) · [Recount and tree executions](../test_composition56_rankflag.py)

### How to check sufficiency and optimality

A key is a binary linear map from three bits to the 4,096 matrices killing the all-ones vector. Its seven nonzero directions have grades zero for failure and $1+r$ for a rank-$r$ idempotent. Every direction must pass. Count the joint population on all seven grades. For any set of directions required to pass, take an independent basis of it, say of size $d$. Evaluate all $177^d$ idempotent assignments on their span. Off the span there are $4096^{3-d}$ completions each. Here the four idempotent counts are $1,56,112,8$ by choosing the kernel containing the all-ones vector and any complement. Subtract the pass totals on unspecified coordinates, one coordinate at a time. This inclusion-exclusion leaves **3,012** distinct grade tuples with positive weight. Forgetting ranks reproduces all 128 [LIV mask populations](campaign54_unlabelled.md).

For each direction retain either untested or the remaining subset of ranks after a pass. Counts of all keys and of successful keys satisfying those predicates decide whether to stop. If both verdicts survive, probing an untested direction adds the current population to the probe total and continues only after a pass. A purchased rank predicate splits the passed direction in two, adding the population once to the flag total. A forced pass may still be worth buying to unlock a flag. At each state add the child totals and retain the lower envelope of affine charges in the fee. The finite recursion exhausts all deterministic first actions. Randomizing cannot lower a minimum. Changing the three-bit basis permutes directions without changing population or future actions, so each orbit needs only one evaluation. Flag codes in the archive have bit $r$ set for accepted rank $r$. Tree nodes list zero-based direction index, flag code (zero for probe), then the true and false successors. Enter at the last node.

At the exploratory price $3/100$, chosen after inspecting the hull, the winning pair probes directions $1,2,4,7,3$ in order. All five pass for 187,489 keys. Its next question is rank at most one on direction 1. Across the remaining decisions it pays 441,564 flags and saves 13,680 probes, giving the last break-even ratio. The sixth probe when needed is direction 5. The same tariff buys no useful standalone rank test. Thus two partial individual measurements can jointly change the best action even when neither alone can do so profitably.

### Reverse test on actual keys

The new ordinary and shifted samples were drawn successively and then interleaved as in LV. All four cohorts were independently checked against direct chart validity. At the pinned $1/16$, each rule uses probes alone. Probe totals on LV ordinary, LV forced kernel, new ordinary and new forced rank-three cohorts were 4,267, 4,912, 4,288 and 4,888. At $3/100$ the winning pair changes only the LV kernel cohort, saving one probe at the price of four flags. With free flags the selected pair saves two there and zero on each of the others. In particular the exact gain over all keys gives no evidence of practical improvement on the fresh shift. The tests compare the old populations, all independent-coordinate rank marginals, and execute every archived tree on every grade tuple. Arbitrary joint predicates, different prices per question and learning a new population are outside this result.
