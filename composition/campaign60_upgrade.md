# Two losses and the price of keeping a signed repair

[Try the warning bits](context/driver/warning.html) · [Prediction](sixty/upgrade.md) · [One-loss drawings and role lists](campaign60_joint.md) · [Primitive subspace](campaign60_middle.md) · [Exact check](sixty/upgrade.py) · [Relations and decisions](../artifacts/campaign60/upgrade.json)

**The full population needs 77 readings after two disclosed losses. Keeping either of the optimal 72-reading installations costs 78. Retiring one old reading removes the premium on the second installation.** There is an analogous effect on the primitive target. It costs two coordinates there and one here.

Use precisely the [two types of physical readings](campaign60_joint.md#the-contract), with unknown total. Each spot is purchased in advance. Require a linear integer reconstruction for every pair of missing addresses. The result also applies to a linear decoder with one erasure and one other disclosed position of unknown multiplicative gain [as before](campaign60_middle.md). To see the reverse implication, subtract the required decoder identities at two distinct gains. The coefficient on the uncertain position must vanish because each reading is a nonzero functional. There is no assumption of real-valued calibration noise on the intact positions.

## Why an old check can cost an extra slot

Let $A$ be the $n$ by 70 table and $H$ a matrix whose rows are an integral basis for the relations $hA=0$. Given an integer left inverse before damage, a pair $i,j$ is correctable exactly if the corresponding columns of $H$ have two-row minors of gcd one. Indeed the old rows generate the entire lattice. The surviving rows still generate it precisely when the integral relations project onto both missing coefficients. This is equivalent to the gcd condition by Smith form. It gives a decoder directly. Combine the two-row adjugates with Bézout coefficients to cancel the two missing positions of any old decoder.

Over the binary field these check columns must be distinct and nonzero. Thus $n\le 2^{n-70}-1$, forcing at least 77. A signed trade on all 72 old positions is primitive and can be taken as the first check. With 77 total positions, every old check column then starts with one, leaving at most 64 choices. So at least 78 are needed with either old list intact. This is a general test on a retained relation. In a rank-$r$ problem, retaining **any** relation with $m$ odd coefficients costs at least $r+1+\lceil\log_2 m\rceil$ positions for two-loss integer recovery. Divide a nonprimitive relation by its odd gcd first.

At least three octonion readings are necessary as well. If the last two could be deleted, the surviving Jones readings would all have sum 19. Similarly at least three Jones readings are necessary because each octonion row has sum 161. These statements also give lower bounds with unequal costs.

## Physical constructions

Append the following readings to the named [one-loss installations](sixty/joint.py). The letter O indicates the octonion dimension reading on that support. All other words give the four Jones roles in order. Number the original 70 supports lexicographically from zero.

| Original list | New readings in order | Total |
|---|---|---:|
| FIRST | O0236, 3015, 7401, 0527, 1436, 1703 | 78 |
| ADVANCED | O1235, 3516, 7415, 6201, 3712, 6324 | 78 |
| ADVANCED without position 58 | O1235, 3516, 7415, 6201, 3712, 6324 | 77 |

Each meets the minimum count and the three-dimension lower bound for its contract. Consequently each also minimizes the corresponding nonnegative additive bill whenever an octonion reading costs at least as much as a Jones reading.

Here is a short way to generate the certificate. Keep the two original checks, the signed trade and the primitive relation on the first 71 rows. They span the old relations because the trade has a unit at position 71. For each new row $r$ append $(rL,-1)$ with zeros in unused positions, using the original 71-address section $L$. These checks span by eliminating new positions via their unit pivots. The [archive](../artifacts/campaign60/upgrade.json) gives all eight rows. For each installation the checker tests all 3,003 pairs. To retire old role $i$ first, eliminate column $i$ from the other seven checks using the signed trade. The remaining rows are an integral basis on the survivors and we can rerun the criterion for all 2,926 pairs.

The search for six rows grouped old addresses by their first two binary checks. After choosing four candidate supplements, groups larger than four are impossible to finish. Require the next reading to split every group into parts of size at most two and the final one to separate every residual pair. All choices for the last two readings can be tested using intersections of sets of physical roles. Only the displayed installations and the tests on them enter the proof. A separate attempt to extend the original determinant-19 pilot directly with seven readings gave no witness in the sampled trials. This leaves its own optimum open.

## Retiring an old reading

On the first 78-panel, no old position can be retired while retaining two-loss recovery, even modulo two. On the second panel all but two fail the binary test. Of the two survivors only **58** succeeds integrally. This removes role 6325. The replacement need not use that support. Retiring **33**, then losing 2 and 4, leaves index three. This is a failure of a fixed integer-linear inverse, even though on that particular triple the rational population is still identifiable.

There is a useful geometric explanation for the binary test. Group the old addresses by the second check bit. In each class retain the six new bits as the coordinates of a vertex of the binary cube. All vertices in each class must be distinct. To retire an old position and allow two further losses, it must be isolated within its class at Hamming distance one. Indeed two other old positions cannot sum to the retiring column because its trade bit is one. Two supplements cannot either. The only possible sum uses an old position of matching class and a supplement, which toggles one of the six bits. This proves both directions over the binary field. The failure at 33 measures exactly what this geometry missed.

**A further limit.** To tolerate three erasures everywhere while retaining the whole signed trade, every old vertex would have to be isolated. Each class could contain at most 32 points by pairing neighboring vertices in any one coordinate. With 72 old positions this is impossible. Thus at least 79 slots are necessary for the upgrade to three losses. Sufficiency is open.

## A decision after the first loss

Hold the original list of 72 fixed. The first loss occurs on it. Permit the installer to buy a subset of the six new positions in the corresponding row of the table, then lose any one remaining reading. The final decoder always learns both erased addresses. At purchase time the installer may get only a short message about the first loss. No repurchase of a failed instrument is allowed in this experiment.

Multiply each old check column by the sign of its trade bit. For old $i,j$ take the difference of these normalized columns. Its first entry is zero. Keep the second entry and those indexed by the chosen supplements. Their gcd must be one for every $j$ other than the first loss $i$, exactly the two-column criterion after eliminating the trade pivot. Losing a new reading second is harmless by the original theorem. Thus we can price every purchase against every old loss using just the displayed relations.

| Original list | Four sufficient and necessary | Five | Six | Old positions forcing all six |
|---|---:|---:|---:|---|
| FIRST | 40 | 27 | 5 | 14, 60, 66, 68, 69 |
| ADVANCED | 34 | 37 | 1 | 14 |

Waiting for a full report leaves the worst-case price unchanged, including on the list admitting a retirement. Retiring position 58 permitted two *further* losses with the other 77 readings. Here 58 can be the *first* loss and only one further loss is demanded.

## More purchase options and more warning bits

Sum the bill over all 72 first failures with equal weight. Divide by 72 to get the average. For $m$ possible messages, let the sender disclose any one of $m$ menus. The receiver then buys that menu. In the [full enumeration](sixty/warning.py) both installations **admit an ordering of the menus** whose every prefix is optimal at its own message count. Represent a menu by the mask of the six supplements above with bit zero on the leftmost supplement. Here are two such orders, checked [at every step](../test_composition60_upgrade.py).

| List | Masks in order |
|---|---|
| FIRST | 63, 62, 31, 51, 61, 60, 23, 45, 58, 47, 54, 15, 46, 55, 57, 27, 29, 39, 53 |
| ADVANCED | 63, 59, 31, 46, 55, 30, 15, 27, 23, 57, 62, 29, 39, 45, 47, 53, 58, 61 |

Mask 63 is mandatory. Of the 63 others, exactly the 21 having size four or five are useful. A menu saves one unit wherever it works and another unit if it has size four. Count the union of these two layers of savings over all $2^{21}$ collections. This proves the minima and makes the [inclusion–exclusion problem](campaign60_observations.md) literal. The [totals](../artifacts/campaign60/warning.json) agree for one message. ADVANCED wins at two through thirteen, they tie at fourteen, then FIRST wins. With full disclosure FIRST costs 325 and ADVANCED costs 327. We predicted an earlier reversal.

**It is impossible on either list to extend an optimal one-bit report to an optimal two-bit report.** Send a first warning bit about the loss. If called now the installer must decide with that bit alone. Otherwise one further bit arrives. The first is fixed and its sender cannot anticipate which call will be made. The bills are for these two alternative call dates. There is no charge for a purchase on the unused branch. Here are all efficient pairs of total bills for deterministic reporting.

| List | Best early decision | Intermediate | Best late decision |
|---|---:|---:|---:|
| FIRST | (397, 376) | (405, 375) | (432, 371) |
| ADVANCED | (392, 371) | (401, 370) | (432, 366) |

On each list retaining the best first bit adds five to the late bill. Requiring the best late decision wipes out **every unit** saved early. Allowing the second message to overwrite the first as well gives the componentwise minima. This proves the loss comes from the information required at the two dates. The physical choices can themselves be nested.

The intermediate point on each line lies strictly above the segment joining the extremes. Thus neither is optimal under any nonzero nonnegative linear price on the two bills. A hard early cap at 405 or 401 respectively makes it the unique best late bill. This recovers the [Pascal stock phenomenon](campaign60_calibrations.md) from a different physical purchase. The distinction concerns deterministic decisions. A lottery over the extremes changes an expected-cost question.

For exactness, orient the binary tree so that position 14, which forces 63 on both dates, receives 00. This fixes two of the six actions, one at the first split and one at its left child. Try every other label including repeated actions, taking the two right children unordered. For fixed actions send each address to the cheaper feasible leaf under the chosen parent. Branch zero is always available. Moving an eligible address to branch one saves a constant early amount and changes its late savings by an integer from $-2$ to 2. At every number moved, taking the largest changes first is optimal by exchange. When the next change is nonnegative, the end of its tied group dominates the intervening choices. The [exhaustion](sixty/bitbybit.py) retains the [actual messages](../artifacts/campaign60/bitbybit.json), including a 72-bit set specifying the first split. Any assignment using an empty action on an unreachable branch can instead repeat a valid action there.

For these last two comparisons the six spares are a prescribed stock. Allowing a different six in each branch, a direct repeat of a damaged reading or a nonlinear decoder is a change of experiment. The bounds 77 and 78 for preinstallation apply without that stock restriction.
