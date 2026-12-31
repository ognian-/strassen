# How much history can be hidden by returning to the same stock?

[Prediction](fiftynine/participants.md#closing-a-physical-loop-on-word-538) · [Graph](fiftynine/_returns.cpp) · [Guards](fiftynine/_signed538.hpp) · [Integer filter](fiftynine/_span.hpp) · [Replays](fiftynine/loops.py) · [Tables and walks](../artifacts/campaign59/loops.json) · [Dated payments](campaign59_dates.md)

Start inside the [65-join execution](campaign56_ledgercut.md) of 538. Count auxiliary actions from zero. Slot $j$ is immediately before action $j$, with $j$ previous actions already paid for. A fixed date is the number of fixed calls already executed. At a slot allow extra reversible actions on the [630 signed operand pairs](campaign58_choices.md#sequential-payments-and-actual-double-openings-on-538). The physical state consists of the date, exact live inventory and multiset of midpoint loans. The observer sees the whole state. The missing information is the signed count of each pair, positive for an opening and negative for a payment. Terminal success requires every balance zero.

A reversal has to be legal *immediately*, with the opposite pair sign and the original physical state restored. Require the extra actions to leave the fixed date unchanged. Thus an allowed loop can always be followed by its reverse and the regular paid suffix. These are closed excursions on an installed program. They can add work. The original task of finding the fewest joins is a different optimization.

## Which part of the ledger is physical?

Let $B_k(x)$ be the nominal count of the signed term $x$ at date $k$. Subtract the remaining fixed increments from the required terminal inventory. This is a formal count. It need not describe executable stock at intermediate dates. Let $L_x$ be its actual live count and $D_x$ its outstanding midpoint multiplicity. For the entire auxiliary prefix, denote signed counts with $x$ as result by $R_x$, as input by $A_x$. Direct summation gives

\[
 D_x=R_x,\qquad L_x=B_k(x)+R_x-A_x.
\]

Thus both aggregate counts in the [stopped search](campaign58_choices.md#sequential-payments-and-actual-double-openings-on-538) can be read from the physical state. No extra register for either is necessary. For an exterior term the only possible contact with a fixed instruction in this alphabet is 2164243. The native check reconstructs its formal count at every date. All other terms in the exterior labels have nominal count zero. The **serial** restriction below permits at most one exterior term with $(R_x,A_x)\ne (0,0)$ and changes exterior term only after settlement. Multiple individual pair balances can remain.

At slot 11 the three added actions $-368,366,-311$ have operand pairs and results

| Action | First input | Second input | Midpoint |
|---:|---:|---:|---:|
| −368 | 360761 | 2539833 | 1179961 |
| 366 | 360761 | 852281 | 295225 |
| −311 | 313 | 2326841 | 295225 |

The first payment consumes the old loan. The next join opens a loan which the third instruction pays through another pair. No physical debt remains. Both aggregate counts of 360761 are zero, yet two signed entries on it persist while the new term 313 is active. All three actions undo legally. There has been no exterior midpoint loan. This is the shortest possible overlap with one term fully aggregate-settled starting with zero exterior balances. Such a term needs at least two signed actions of its own. The other term needs at least one, and no label in this test can touch both.

## Complete returns

First permit no exterior midpoint loan and impose serial aggregate use. Construct the undirected graph by testing physical actions and their inverses. A join with no date change can undo immediately. For a payment, retest the missing fixed input, fixed operands and operand debts on the return. Inventory restoration itself certifies the column test. For each new component, root a shortest-path tree at the first paid slot there. Every nontree edge gives a closed walk using its two tree stems. The full component has one visit in the table even when several paid slots reach it.

| First slot | Date | Paid slots | Physical vertices | All balances | Old projection | Exterior projection | Extra after old |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 18 | 73 | 3 | 3 | 2 | 0 |
| 19 | 3 | 11 | 30 | 1 | 1 | 1 | 0 |
| 30 | 5 | 14 | 11,581 | 161 | 155 | 87 | 6 |
| 44 | 6 | 32 | 10,259 | 129 | 127 | 49 | 2 |
| 76 | 8 | 27 | 11,663 | 111 | 106 | 64 | 5 |
| 103 | 8 | 2 | 34 | 0 | 0 | 0 | 0 |
| 105 | 9 | 13 | 61 | 2 | 2 | 2 | 0 |
| 118 | 10 | 12 | 86 | 4 | 4 | 3 | 0 |

All 129 internal slots are accounted for. The two components at date eight are an important control. The date alone cannot tell whether there is any hidden memory at all.

## A sharp memory law

Consider any such finite reversible component with integer vector labels which negate on reversal. Let $H$ be the subgroup of balances of closed walks at the specified slot. Reversing and concatenating give an actual subgroup. The root walks above generate $H$ over the integers. Insert cancelling paths through the root between every two successive edges of a loop. The labels telescope. Changing root in the component conjugates the loops and preserves this subgroup.

Two returns with the same balance admit exactly the same legal suffixes. Every suffix that closes one balance fails on a different one. Each balance has a suffix because the prefix can be reversed before the regular continuation. Consequently, if the sender sees a closed history of at most $T$ actions and the receiver must choose a successful suffix using the message and the physical state, the worst-case fixed-length message has size

\[
 \operatorname{rank}(H)\log_2 T+O(1).
\]

Indeed $r$ independent coordinate readings determine the balance on the rational span, and each reading takes $O(T)$ values. Conversely select $r$ independent realized walks and repeat each zero to $\lfloor T/C\rfloor$ times with $C$ the sum of their lengths. All results are different at the very same physical state. The conclusion persists if elapsed length is public. Round the repetition counts down to even multiples and pad the walks to the same length by traversing an edge and its inverse. The zero-rank case needs no message.

If all old balances are public, the remaining coefficient is the rank of the kernel of that projection. Choose independent supplementary coordinates for the upper bound. Integer combinations of walks realize independent kernel directions for the lower bound. If only exterior counts are requested, project $H$ first. At slot 30 these three questions cost 161, 6 and 87 times $\log_2 T$ respectively. All use the same physical operations. The [replay](fiftynine/loops.py) rechecks an independent generating set of the rational span at each anchor by inserting a walk and its inverse separately, testing both physical returns and the signed ledger of the completed program.


## Changing just the permission

Now allow one exterior result loan at a time, keeping serial aggregate use. Reversibility and all individual signed rules stay fixed. All components still close. At the three largest anchors the outcome is

| Slot | Physical vertices | Full rank | Rank on old | Rank on exterior | Extra after old |
|---:|---:|---:|---:|---:|---:|
| 30 | 12,291 | 174 | 166 | 99 | 8 |
| 44 | 10,998 | 142 | 139 | 61 | 3 |
| 76 | 820,551 | 178 | 172 | 96 | 6 |

The full graph now has 844,130 vertices. The most information-intensive date changes. The increase at slot 76 is 67 directions, of which 66 appear on old readings. Learning the full old ledger therefore limits most of the extra uncertainty even though the new permission concerns exterior terms. The other five components keep their previous ranks. At the large components we discard redundant generators by exact integer elimination. Each update subtracts a multiple or swaps two rows, with intermediate products in wider checked arithmetic. The retained rows generate the same subgroup.

A distinct intervention drops the serial restriction. A first traversal reached the 1.2 million vertex limit while processing slot 76 under each loan cap. It does not give the full rank there. Instead compute all excursions of length at most 24 at the same three specified anchors, allowing repetition. It suffices to keep the graph through distance twelve. The three ranks at zero exterior loans become $26,98,15$, and with one exterior loan they are $33,110,15$. Every one of these directions is seen on old labels. With serial use at zero loans they were $26,94,15$. Slot 44 gains four directions just from removing the aggregate restriction at short depth. The last comparison uses a different horizon from the preceding complete table.
