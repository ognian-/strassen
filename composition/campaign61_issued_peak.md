# Emergency height for the full inverse

[Two dates](campaign61_issued_menus.md) · [One loss](campaign60_joint.md#how-large-must-the-decoder-be) · [Two-loss feasibility](campaign60_upgrade.md) · [Forecast](sixtyone/issued.md#after-eleven-28-step-choices-before-any-decoder-or-subset-prices)

For each known first loss and legal installed list, ask how large a coefficient is actually needed to return all 70 counts by **integer linear** decoding. The decoder sees both lost addresses. We optimize the maximum absolute entry, permitting a different decoder for each pair. With arbitrary nonlinear processing this particular price would not be an intrinsic obstruction.

## Full two-loss experiment

[Response matrices](sixtyone/issued_peak.py) · [Exact minimization](sixtyone/issued_peak.cpp) · [Every first-address peak and worst witnesses](../artifacts/campaign61/issued_peak.json)

Use the original 72 readings and the specified six extra rows. For each installation 22 physical lists can serve at least one address. They cover respectively 312 and 323 list/address combinations. With 71 possible other original losses and one option per purchased addition this gives **23,717** and **24,555** scenarios. Removed entries of an inverse are identically zero. The two tables of threats per first loss store height, other loss and a population row forcing that height. The worst witness per list and threat type additionally contains the full minimizing row.

| Installation and list | Other original lost | Purchased item lost |
|---|---:|---:|
| FIRST, all six | 304 | 164 |
| FIRST, early alternative 62 | 677 | 417 |
| ADVANCED, all six | 275 | 152 |
| ADVANCED, early alternative 59 | 1,103 | 336 |

These are maxima over the addresses served by that list. Losing a purchased item is a real test. For example in ADVANCED the full installation after loss 47 followed by 77 needs height 152 for count 65. The all-six maxima give immutable lower bounds on any complete emergency policy by ignoring purchases. The early alternative dominates the height on both installations when the first bill is optimal. The order of the two prices **reverses**. The first list was worse with all items, but is substantially better at the forced early recommendation. The largest height on any list/address is 13,739 or 3,721 respectively.

### Exact interval certificate

Use the primitive section and the two old relation rows from [LX](campaign60_upgrade.md), adjoining precisely the relations of the installed supplements. They form an integral basis by eliminating each purchased column with its own unit pivot. The inverse rows for one count form a translate of this lattice. To impose a lost coordinate, reduce that column by Euclidean row operations to a single unit, subtract the required multiple of its row from the section and keep the remaining relation rows. Every address pair admitted by the old test has such pivots. Two removals thus give **all** possible solutions. The code checks the full feasibility table independently before any prices are used.

One may change the remaining basis by any unimodular operations. Floating projections propose shifts and exchanges only. For the resulting basis $b_0,\dots,b_{s-1}$, the integer elimination chooses a functional $\ell_k$ supported on at most $k+1$ pivots, annihilating the earlier rows and evaluating to a nonzero $D_k$ on $b_k$. These identities are checked on each actual basis. Begin with a centered candidate of peak $P$. With the higher coordinates fixed and current row $r$, any improvement through \(z b_k\) and the earlier rows must satisfy
\[
           |\ell_k(r)+zD_k| \le (P-1)\|\ell_k\|_1 .
\]
Try all integers from the nearest center outwards until both ends fail the inequality. A tighter incumbent can only shrink that interval. At $k=0$ test the entries directly. This proves an exhaustive minimum whenever necessary. If a legal row already costs at most the established maximum for that first address and type of second loss, stop that row early. Only a genuinely higher maximum requires a completed minimum. Taking the maximum over independent rows prices the simultaneous decoder, since the rows impose no mutual constraint.

Storage checks bound basis entries, dual coefficients, adjusted rows and pivots by $2^{57}$ in magnitude. Dot products have at most 78 products and each functional at most eight terms. The finite searches use signed 128-bit intermediates. Each reported worst row per address and threat is multiplied against the original 78 by 70 table and verified as the specified coordinate with the two deletions and omitted supplements zero. The replayable minimization supplies the lower bounds. A single witness alone certifies only attainability.

## Return the bound to the menu

[Repricing](sixtyone/issued_caps.py) · [Books, bills and peaks](../artifacts/campaign61/issued_caps.json)

Remove a list **only at addresses where** its larger of the two emergency heights exceeds the cap. On the surviving incidence sets use the [subset proof](campaign61_issued_menus.md#why-the-enumeration-closes) with physical inclusion, allowing ties between lists. Among all assignments at minimum bill independently minimize the height at each address among cheapest available lists, then minimize the resulting maximum over books. In this experiment we optimize peak after bill, leaving prefix edits free. The earlier unconstrained bit and its groups are fixed. The cap applies to the **second date**. Applying the absolute cap to both dates would disallow the chosen early optimum.

Each entry gives **purchases / least peak** for the editable two-bit book.

| Advance per group | FIRST | ADVANCED | FIRST capped at 677 | ADVANCED capped at 1,103 |
|---|---:|---:|---:|---:|
| 0 through 3 | 371 / 3,219 | 366 / 2,616 | 377 / 677 | 369 / 859 |
| 4 | 373 / 709 | 369 / 859 | 377 / 677 | 369 / 859 |
| 5 | 382 / 818 | 376 / 1,103 | 386 / 677 | 376 / 1,103 |
| Full | 397 / 677 | 392 / 1,103 | 397 / 677 | 392 / 1,103 |

The extra coefficient charge at minimum volume is real. My prediction that FIRST would remain worse fails on the early alternative, then holds on the least-volume late book. Four compulsory early purchases remove the late peak penalty completely on ADVANCED. FIRST still misses its threshold by 32 there. This is an effect of changed optimal lists, and forcing the early purchases does not enlarge the feasible region.

At the absolute floor of 304 for FIRST the least late bill is 432 regardless of the imposed advance. On ADVANCED at 275 the minimum is 430 through four, 431 at five and 432 at full purchase. With no advance use the two lists 47,63. In contrast the retained-bit four-letter optimum with no height cap or advance can cost only 349 or 351, but forces peaks of 13,739 or 2,694 respectively. This bound distinguishes a change in the observer's legal memory from one in the geometric incidence of usable rows.
