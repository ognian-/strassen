# Campaign LIV · When a single reading costs more than the list

[Profile theorem and exact readings](campaign54_poles.md) · [Quantization](../artifacts/campaign54/polecuts.json) · [All fixed optima](../artifacts/campaign54/polemenus.json) · [Adaptive policies](../artifacts/campaign54/poleadaptive.json)

For the 12,376 six-entry profiles, the normalized second-pole coefficient $S_{2,2}$ identifies the list. **It takes 26 bits to use it directly** under the following instrument contract. A different fixed measurement needs 24. Choosing arbitrarily many registers in advance cannot improve that price. Letting the transcript determine the next register costs at worst **18 bits**, with a separate price for sharing the policy. A direct enumerative address needs 14 if the encoder has the entire list.

## Contract and results

Use the eleven lengths and 27 normalized coefficients of the [finite clock comparison](campaign54_poles.md#exact-small-integer-experiment). A sender sees their normalized displays. The required answer is the complete sorted list of $n$ labels from $1,\ldots,12$, with repetitions. Both parties know $n$, the instruments and the strategy. Subtract the public minimum on this support from each reading. Divide by the smallest power of two *strictly above* its new maximum. One purchase reads the next binary digit, using the expansion with trailing zeros at dyadic rationals. A later digit requires payment for all earlier digits of that register. Distinct instruments may use different numbers of digits. In the adaptive model both parties derive the next register from the transcript. The price counts every digit even when implied by other registers.

| Entries | Lists | Direct rank | Four bits per entry | $S_{2,2}$ | Best single | At most two | Any fixed | Adaptive |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 12 | 4 | 4 | 10 | 4 | 4 | 4 | 4 |
| 2 | 78 | 7 | 8 | 12 | 11 | 10 | 10 | 8 |
| 3 | 364 | 9 | 12 | 15 | 15 | 14 | 14 | 12 |
| 4 | 1,365 | 11 | 16 | 19 | 18 | 18 | 18 | 14 |
| 5 | 4,368 | 13 | 20 | 22 | 22 | 21 | 21 | 17 |
| 6 | 12,376 | 14 | 24 | 26 | 24 | 24 | 24 | 18 |

At six the closest $S_{2,2}$ pair is $(2,6,8,8,9,9)$ and $(1,3,4,7,10,11)$. The unscaled gap lies between 0.00012160745002 and 0.00012160745003. The [archive](../artifacts/campaign54/polecuts.json) gives integer endpoints with denominator $2^{160}$. All 52 leading bits were certified on every input by enclosing each readout, including the range selection. The upper bounds are below 52 bits, so stopping there cannot omit any cheaper solution.

**Both forecasts of a further fixed gain at six missed.** The best single choice is 24 bits of $S_{5,4}$. There are 22 optimal fixed allocations. They include one bit of $H_4$ and 23 of $S_{2,2}$, or two bits of $H_2$, five of $H_6$ and seventeen of $S_{3,2}$. The length readings genuinely participate. With five entries even the *only* optimal fixed allocation combines a length and a pole, five bits of $H_7$ and sixteen of $S_{5,2}$. Prices of varying the instruments from record to record without deriving the choice from the transcript are outside the table.

## Excluding cheaper fixed allocations

For [one or two registers](fiftyfour/polecuts.cpp), fix the first cut and group profiles by its reply. Within each group sort by the other display. The necessary second cut is one beyond the longest common prefix of adjacent readings, maximized over the groups. Equality through depth 52 counts as unresolved. A cut at which the partition does not change never improves the bill. [Replay](fiftyfour/polecuts.py) checks every cheapest allocation on every input.

To test **any** number of fixed registers introduce a bit $y_{i,t}$ saying that at least $t$ digits of register $i$ are bought, with the usual prefix implications. For a pair of different lists put $p_i$ equal to the first position of disagreement in register $i$. The exact obligation is
$$
               \bigvee_{i:\ p_i\le B} y_{i,p_i},
               \qquad \sum_{i,t} y_{i,t}\le B.
$$
Here $B$ can be the best bill just attained. The [checker](fiftyfour/_cutproof.py) uses a binary tree of unary sums and CaDiCaL. On a collision it adds actual pair clauses. A success is verified on every profile and blocked together with all extensions. A strictly cheaper success could not be lost by this blocking. After exhaustion a second solver, Glucose, uses a sequential counter, rebuilds the pair clauses from the recorded offending profiles, and excludes only extensions of the final cheapest plans. Unsatisfiability gives a lower bound even though the pair sample omits many constraints. The [ledger](../artifacts/campaign54/polemenus.json) stores all minima in register order, numbered from zero in the [instrument list](../artifacts/campaign54/principal.json). The solver checks are computational exclusions. No independent proof file from the solvers is assumed.

## Adaptive optimum and a complete policy

At a node keep the set $A$ of compatible profiles, the 38 depths $u_i$ and the remaining budget $b$. For register $i$ find the first varying position $p_i$. If no digit varies discard it. Buying through $p_i$ costs $d=p_i-u_i$. There is no need to interleave a constant prefix with a different measurement. Delay that prefix until its first varying digit is requested. This never costs more, because a known constant cannot choose a branch. Discard a choice if either child has more than $2^{b-d}$ profiles. A state succeeds precisely if some surviving choice succeeds recursively on **both** children, stopping at a singleton.

The [complete search](fiftyfour/poleadaptive.cpp) tries budgets starting at the rank bound. An interval of paid digits is represented by its ending depth. For a fixed starting budget the depth tuple determines the remaining price. Any one surviving profile and the depths also determine the whole fibre, by equality of the paid prefixes. The cache uses this exact key, with the depth tuple in unary. Eviction can repeat a failed branch. At six, the last losing budget of 17 required 475,434 expanded nonsingleton calls. The successful 18-bit run used 5,589,527. The [archived traces](../artifacts/campaign54/poleadaptive.json) give calls by budget and a policy encoded independently of the cache.

**Physical replay.** For a known $n$ the full binary decision tree has one fewer internal node than the number of profiles. Retain the register number at each internal node in six bits, in preorder, visiting the larger child first and the one child first on equal sizes. At each node derive the first differing position from the public profiles and already paid digits. Both child lists are now known. Stop at singletons. Pad the table with zeros to the next byte. [Reconstruction](fiftyfour/poleadaptive.py) checks the computed widths against the search transcript and decodes each resulting string through a separate prefix index. The reserve of 38 registers, the public finite profile dictionary and exact dyadic evaluation are assumed in both methods. Computing an optimal tree again from the rule avoids the table but incurs the search.

At six the policy uses 37 registers and 9,282 table bytes. Against a public fixed 24-bit policy with the count and $n$ known, strict savings in worst-case **whole bytes** start at 12,378 profiles, since the total is $9282+\lceil18m/8\rceil$ against $3m$. Over one copy of each list, the body uses 192,244 bits instead of 297,024. Paying for the tree yields 33,313 bytes against 37,128, a gain of 3,815. The 14-bit rank representation takes 21,658 bytes. It presupposes direct access to the profile or a separate observation step to recover it. These are noiseless instrument costs and model prices on a complete census. The [held-out byte comparison](fiftyfour/compression_plan.md) uses different sources and a full file contract.
