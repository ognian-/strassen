# LV · One retained pair after a hidden edit

[Commitments](fiftyfive/operations_plan.md#prospective-steering-orders) · [Single-edit checks and prices](../artifacts/campaign55/guardproof.json) · [Fresh physical tapes](../artifacts/campaign55/guardstreams.json) · [Per-prefix bills](../artifacts/campaign55/guardpairs.json)

**The old global winners can both keep their scores and still become the wrong pair.** In the first of the 144 schedules the top two cuts are 4 and 5, both scoring 17. One legal exchange at positions 2 and 3 raises cut 3 from 16 to 17, leaving those scores intact. The correct answer becomes 3 and 4 by the tie rule. The empty history and this edit defeat checking just the two former winners. On the fresh stride-one stream a certified local pair survived 12,672 checks with an actual write and saved 31,680 more visits than the global control.

## Which pair can survive?

The score $V_i$ is the number of live values immediately before operation $i$ in the [physical schedules](fortyfive/steering.py). Every operation has a later use or output, verified on every plan. Reading the schedule backwards replaces its result by at most two operands, so adjacent counts differ by at most one. A legal adjacent exchange at $i-1,i$ changes only cut $i$. Cut zero is immutable.

A decision is made after serving a check and before learning whether an edit will occur. Only consider blocks of eight whose values were all read in that service. Use the values of neighbouring blocks only when paid. For each cut $i$ in the block let $L_i$ be the maximum observed neighbour minus one, and $U_i$ the minimum observed neighbour plus one. For cut zero fix both at $V_0$. Order pairs $(V_i,-i)$ lexicographically with larger better. Let $u,v,z$ be the best three in the block.

* Require the lower bound of **each winner**, with its tie key, to exceed $z$.
* Require the upper bound of **each remaining cut** to lie below $v$.

These conditions exactly certify the same two winning addresses under any one-coordinate change respecting the observed neighbour inequalities. Indeed an edited winner competes against the old third and an edited outsider against the old second. Failure admits an endpoint changing the winner set in this relaxed model. Actual legal moves may realize fewer changes. If both winner intervals are singletons the two scores are also known. Otherwise reread both winning addresses and reorder. Among all eligible blocks prefer the fixed-score case then the first address. The pair is stored in descending order for a fixed answer and reversed for a reread. No address mask or old score profile crosses the interruption. The [small-model test](../test_composition55_guardpairs.py) exhausts all $3^7$ normalized eight-step profiles with and without a fixed initial cut, independently varying one value.

[Checking every legal adjacent exchange](fiftyfive/guardproof.py) from all initial schedules gives 5,184 legal moves. All schedules offered a certified block on a full read. Of the moves, 3,240 leave every score unchanged, 792 change scores without changing the global pair, and 1,152 change the global answer. Every certified repair reproduces the global pair after scanning the other blocks. The tests compare scores and addresses before crediting savings.

## Charging a failed refresh

Use the [LIV visit tariff](campaign54_steering.md) with a specified extra counter service. A promise of at most one edit suffices for the certificate alone. For arbitrary bursts we pay for that information. Retain one local pair if available for a copy fee $p$ and lock two more units of the balance. Failing that, the global pair needs $p$ and a lock of one. Smaller balances buy nothing. The lock identifies the kind of pair. A hidden counter debits one for each actual write until reaching the lock. It discloses no address. At resumption the price $q$ of a validity bit becomes public. Request it only when the balance outside the lock suffices. Decide before seeing any write debit. The bit indicates that the lock was not exhausted.

Charge $q$ on failure too. On success a global pair costs one retrieval and saves 47 visits. A local pair saves seven, or five if the winners must be reread. Otherwise scan all 48. Release unused lock credit only after service. A new copy requires a new certificate from paid values, even after a successful read. Sorting and local computation remain outside this logical-visit tariff. The counter, the lock state and its response are an explicit additional service. A solitary pair with unbounded invisible writes cannot supply this service.

For any interruption of the LIV reader let $A$ be initial reserve, $z$ its balance and $e=A-z$ its excess. After the copy the excess is $e+p$ if purchased. After one resumption add $t+q'-s$ for actual tracker debit, actual validity payment and certified saving. Since $p+t+q'\le z$ this is at most $A$ even on failure. The same induction works over arbitrary repeated renewals and adaptive writes. It counts a last purchase with no resale and no future savings. A sharp case starts with reserve 11 and two write-free checks, spending seven on the first partial tree. One retained pair costs one. A legal swap and its inverse exhaust the two-unit tracker without changing the final schedule. The failed response costs one, for excess exactly **11**. This replay is checked on all 144 schedules.

[Every interruption](fiftyfive/guardpairs.py) tries this protocol after each of 121 possible last checks of the waiting partial reader, independently, for starting balances 0, 3, 8, 16 and 48. Only a fresh block or a scanned block can issue a certificate. No reads of surviving unpaid leaves are granted. The full balance-48 prefix record gives copies, local copies, successful recoveries after a write, failed queries, wrong answers from unchecked reuse and incremental visits against discarding. The final row of each tape charges only the copy. In the old stride-one population the 17,424 alternative interruptions together save 68,400. On fresh stride one they save 27,072. On fresh stride 43 they lose 69,264. Such sums compare different restart locations, each with its own prefix.

Both third-check histories from LIV are retained. For initial reserves 8 and 16, writes at 1 and 6 give excesses 8 and 9. Two writes at 12 give 8 and 2. The separate 41-write burst still attains excess 48 on the original reader. More budget can continue to hurt when it changes the choice to pursue a repair.

## Repeated renewal

Run the new seed 55,063 and the old tapes, including each physical multiplicity. The burst schedule reacts to the original waiting reader. All comparisons see the same resulting tape. The global control always tries a global pair. The guarded rule prefers a certified local pair and falls back to global. The table charges their final copies. Each scan baseline is 836,352. The older data informed the choice, the fresh data were scored after the [freeze](fiftyfive/operations_plan.md). The last column changes replacement prices to 1,3,6,2 and response prices to 3,1,2,4, cycling separately.

| Stream | Old global | Old guard | Fresh global | Fresh guard | Fresh successful edited checks | Fresh failed responses | Fresh guard, changing prices |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 763,920 | 789,552 | 798,480 | 766,800 | 12,672 | 2,736 | 827,280 |
| 5 | 843,264 | 843,264 | 843,264 | 843,264 | 0 | 1,728 | 843,264 |
| 43 | 843,264 | 843,264 | 843,264 | 843,264 | 0 | 1,728 | 843,264 |
| Equal bursts | 843,264 | 843,264 | 843,264 | 843,264 | 0 | 1,728 | 843,264 |
| First unequal | 843,264 | 843,216 | 843,264 | 842,952 | 3,288 | 6,396 | 843,216 |
| Second unequal | 843,264 | 843,264 | 843,264 | 843,223 | 83 | 1,790 | 843,243 |
| Reactive | 757,008 | 774,288 | 791,568 | 782,064 | 13,536 | 1,728 | 843,264 |

Global reuse won on old stride one. The fresh order reversed the comparison. The guarded fresh reader there paid 17,424 copies, 15,408 tracked writes and 17,280 validity visits and recovered 119,664 visits. Simply trusting each cached pair would give 864 wrong answers. The budget limits repeated failures to 48 per schedule. It does not imply a saving. These 144 schedules share histories, even a single tape for the fresh stride-one row.

## Contexts after the interruption

Fix one dynamic local pair, with no global fallback. Expose reserve $A=0,\ldots,12$, replacement price $p=1,\ldots,6$, and later response $q=1,\ldots,4$. A keep or discard answer takes two classes. To determine also whether to pay for validation, the residual $A-p-2$ has exactly **six** distinguishable classes

$$
(-\infty,0),\quad 0,\quad 1,\quad 2,\quad 3,\quad [4,\infty).
$$

A negative residual prevents retention. Otherwise the validation decision is $q\le A-p-2$. Each adjacent cut has a separating continuation. Exact balances would require a finer quotient. When reserve and price must be sent separately, equal answers in every other context force **11** reserve classes and all **6** price classes. The archive gives every signature. [Display](campaign55_quotes.md) tests the reverse direction by charging quote refreshes before a new worker. A next test should allow missing tracker updates, measuring the least redundant disclosure that restores a one-edit guarantee without revealing the address. The counter exhaustion after a swap and its inverse is a control for that question.
