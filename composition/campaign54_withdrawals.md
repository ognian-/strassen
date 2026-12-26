# Campaign LIV · Which copy can be withdrawn?

[Closure and the two-mark theorem](campaign54_priority.md) · [Profiles and one-event prices](../artifacts/campaign54/withdrawals.json) · [Private clauses](../artifacts/campaign54/essentialslots.json) · [Search implementation](fiftyfour/withdraw.cpp)

Positions are public names. An arriving letter has a fresh name. A withdrawal specifies a live name without revealing the priority, marks or current membership of any clause. After deletion the answer is the least closure from the original graph on the remaining letters. Keeping edges created by a departed priority would change this experiment. Compare histories with the same live domain. Record the current observation as well as future observations. Additions are unrestricted unless the horizon is explicitly one event.

## The exact information

Let $u$ be the union of clause hits in the active history. Write $u_I$ for the union with the named slots in $I$ removed. For a budget of $t$ withdrawals the minimum sufficient information is exactly
$$
      (u_I)_{|I|\le t}.
$$
Add an arriving letter's hits to each component that keeps it. For components deleting the new name, copy the component for the other deletions. When slot $i$ leaves, retain $u_{I\cup\{i\}}$ and decrease the budget. Conversely, delete the names in any component on which two histories disagree, then apply the additive separating test. This works even if only counts are read. In this example **at most one further addition** is needed after the deletions. With unrestricted withdrawals every individual letter class can be read by deleting the others. For $k$ slots and an alphabet of $m$ distinct additive letters this requires $m^k$ classes.

For one withdrawal store $u$ and one residual $v_i=u_{\{i\}}$ per live slot. Proper residuals are distinct because $v_i\cup v_j=u$ for different slots. Passive copies have $v_i=u$. Thus an unordered profile with $d$ proper residuals has exactly $(k)_d=k!/(k-d)!$ distinct namings. The operational count is for named slots, including the possibility of repeated priorities.

| Rule | Additions alone, nine live slots | Withdraw or add once, then stop, graph | Same, edge count | One withdrawal amid arbitrary additions |
| --- | ---: | ---: | ---: | ---: |
| Unmarked | 821 | 8,953,634 | 8,731,361 | 10,957,547 |
| Seed | 1,159 | 19,716,838 | 19,359,691 | 24,119,413 |
| Middle | 22,382 | 5,120,730,863 | 3,569,629,682 | 6,526,532,339 |
| Middle then seed | 29,747 | 8,353,544,087 | 4,921,986,140 | 10,528,013,414 |
| Seed then middle | 31,307 | 7,846,420,730 | 4,767,262,811 | 9,906,605,978 |

For one event, the answer for every possible addition already determines $u$ together with the present answer. Retain the graph or count of each residual. Residual observations can now coincide even at proper residuals. The [calculation](fiftyfour/withdrawals.py) sorts them, drops copies equal to the current observation, deduplicates and multiplies by the multinomial naming count. It separately records a removal-only horizon. With middle marks the full one-withdrawal problem costs 33 fixed-length bits at nine slots. The count observer stopping after one event needs 32.

## Exhaustion with no assumption on history length

Keep the sorted **proper** residuals. An addition of $x$ changes the full state to $w=u\cup x$. Replace each old residual by $v_i\cup x$ and append $u$ for the incoming slot, dropping all values equal to $w$. This computes the next unordered profile without the number of passive slots.

Enumerate by shortest length. If the result has at least one proper residual, permute a shortest list to put the copy with the largest proper residual last. The numbers used here are the ranks of the complete bit sets sorted as increasing integers. The predecessor full state is that largest residual. Its unordered profile must itself be shortest, since the update is deterministic and independent of passive multiplicity. Therefore only this predecessor full state must store the result for duplicate checking. A result without any proper residual is indexed by the full state alone. Every mode has new profiles through length eight and none at nine. The [independent triple calculation](fiftyfour/withdrawcheck.cpp) sorts the four actual states of every unordered triple with replacement in the unmarked, seed and middle alphabets. In the middle case 107,868,960 triples give 4,465,209 profiles with respectively 864, 474,331, 1,659,988 and 2,330,026 profiles at zero through three essential slots.

A profile reached with a passive copy extends to every larger length by repeating that copy. If every copy is essential, it can extend precisely when a letter is contained in every proper residual. Such a letter can be appended without changing the profile. Conversely any passive copy in a longer realization must have this property. The ledger records shortest length, number of proper residuals and extendibility. This yields counts at every length.

For instance the middle rule has, for $k\ge9$,
$$
 22382 + 1892285(k)_1 + 8785607(k)_2 + 5254023(k)_3
 +865454(k)_4 +40460(k)_5
$$
classes. **The order effect reverses.** With additions only, the reverse pair gives fewer classes than the chronological pair once every additive state is reachable. With one named withdrawal these two pairs tie at one and two slots, then the reverse pair requires more states at every $k\ge3$. The [table](../artifacts/campaign54/withdrawals.json) proves this through nine. The successive forward differences of the reverse-minus-chronological polynomial at nine, starting with its value, are
$$
 621407436,\quad437406494,\quad219072300,\quad75041346,\quad
 16260624,\quad1888680,\quad73440 .
$$
All Newton coefficients are positive.

## Growth for any fixed withdrawal budget

This argument applies to finite unions of tests giving the exact additive equivalence. Let $D$ be the largest number of letters each having a private clause hit relative to the others. For $t\ge1$ a clause with more than $t$ hits is permanently present through the allowed withdrawals. For every other clause the residual table records exactly its set of hitting names. That set is the unique least deletion making the clause absent, including the empty deletion if the clause was never hit.

Call a name active for this budget if it belongs to at least one such nonempty set of size at most $t$. **At most $tD$ names can be active.** Take an inclusion-minimal cover of the active names by these sets. Every set in the cover has a name private to that set among the cover. Choose one such name from each. The corresponding selected letters have private clauses, so there are at most $D$ sets, each of size at most $t$. This connects the withdrawal bound to the [union and private-test work](campaign54_plan.md).

Here is a stabilization bound. Keep a smallest sublist preserving the small hit sets and at least $t+1$ hits for every saturated clause. Each retained name now belongs to a nonempty hit set of size at most $t+1$, or it could be dropped. The same cover argument bounds the length by $(t+1)D$. Once $k\ge(t+1)D$, every profile at length $k$ has a passive name. Repeating it preserves the profile. In the opposite direction the small sublist can be padded using that original passive letter. Hence above this threshold exactly the same profiles occur up to renaming and padding. For $j$ active names, each fixed pattern contributes $(k)_j$ divided by the size of its permutation symmetry group.

If a private family of size $D$ has a filler letter preserving one private test for each member, take $t$ copies of each member and repeat the filler as needed. All $tD$ names lie in small sets and can be detected. The number of classes is therefore eventually a polynomial of **exact degree $tD$**, with fixed-length storage $tD\log_2 k+O_t(1)$ bits. The unrestricted-withdrawal answer above has linear storage in $k$. The alphabet and graph stay fixed in both statements.

## Which paths reach the bound?

The [second enumeration](fiftyfour/essentialslots.cpp) visits increasing sets of individual letter classes. Extend only while every member still has a private clause. If appending a candidate already fails this test, further additions cannot repair it. This enumeration shares the single-letter transition table with the first search but keeps the actual letters rather than merging their residuals.

| Rule | Five-letter private sets | Six-letter private sets | $D$ |
| --- | ---: | ---: | ---: |
| Unmarked | 42 | 0 | 5 |
| Seed | 428 | 0 | 5 |
| Middle | 124,509,434 | 0 | 5 |
| Middle then seed | 1,324,687,470 | 12,500 | 6 |
| Seed then middle | 1,324,640,454 | 11,500 | 6 |

There is no seventh. The [witness ledger](../artifacts/campaign54/essentialslots.json) identifies the private tests and a filler for all five rules. For the middle rule use $(0,2),(1,53),(2,53),(4,53),(39,2)$ and filler $(0,53)$, with the order index first.

All six-letter sets in either two-operand convention use middle operands drawn from **2, 4, 5, 6, 7, 8**. Every pair among these six occurs as the entire set of middle operands, with both seed choices available. No singleton works. With chronological order the pair supports eight sets if it excludes 8, four if it includes 8. In reverse order those counts are 88 and 44. Each admits padding using the same middle operands. These are precisely the six labels responsible for [LIII's seed increment](campaign53_priority.md#where-the-12-and-42-come-from). The two operands 2 and 53 that witness every pairing sensitivity from length three cannot realize a private family of six, even with both seeds. The count comparison uses full marked histories and keeps the withdrawal name public throughout.
