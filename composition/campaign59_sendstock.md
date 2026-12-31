# LIX · When can one save the last repetition?

[Forecast](fiftynine/addresses.md#a-damaged-selection-can-beat-a-protected-name) · [Physical shelves](campaign59_binkit.md) · [Sign systems](fiftynine/_sender.cpp) · [Calculation](fiftynine/sendstock.py) · [Receipt](../artifacts/campaign59/sendstock.json) · [Tests](../test_composition59_bins.py)

On the 1,430 instrument, each of the sixteen cheapest stocks of five bins can repair any single failure by at most two contacts. Let $B_i$ consist of the slots where stock $i$ needs the second contact. A sender sees which slot failed. Its message selects the stock before the failure name reaches the repairer. Require **one** contact. The sender may use a different binary word for every slot and the decoder may use a different stock at every possible received word. The message has fixed length. Up to $f$ substitutions and $e$ erasures at known positions are allowed together, with no feedback. A new menu is allowed for each pair of budgets.

**The exact minimum number of bits is**
\[
 n(f,e)=
 \begin{cases}
 2f+e & f\ge1,\quad e\le1,\\
 2f+e+1 &\text{otherwise}.
 \end{cases}
\]
The usual binary repetition length can be shortened by one precisely in the first case. In particular two bits with one substitution work, while four with one substitution and two erasures fail. This last impossibility holds even if all sixteen stocks are installed. This calculation charges the message. The union of the stocks it needs is a second price.

## Four choices, a different reason to use a code

Stocks $0,1,5,12$ in [the archived order](../artifacts/campaign59/shelves.json) have pairwise disjoint $B_i$. Thus every client forbids at most one of them. Represent the stocks by four words. The sender transmits the forbidden stock's word, or any of the four when there is no restriction. Choose a stock whose word has **more** than $f$ mismatches at the surviving coordinates. It is safe. The experiment asks only that the receiver can discard a possible explanation.

Use balanced columns splitting the four stocks into two pairs. Up to complement, the three types are the three pair partitions. In sign coordinates they are orthogonal. With no erasure take odd multiplicities $1,2f-1$ of two types. With one erasure take $1,1,2f-1$ of the three types and erase an arbitrary column if the channel erased none. In both cases some surviving type has odd multiplicity. For any received signs the four sums of agreements minus mismatches have total zero and cannot all vanish by orthogonality. One is negative. There are exactly $2f$ remaining symbols, so that word has more than $f$ mismatches.

For all budgets one can always use two disjoint costly sets and repeat a binary decision $2f+e+1$ times. When $f=0$ erasing all $e$ bits prevents any choice in length $e$, since no single stock serves everyone in one contact.

## An exact physical price for saving one bit

The four chosen stocks have union **seventeen**. This is the least possible whenever the last repetition can be saved, even with arbitrarily many stocks drawn from the sixteen.

Indeed any three sent words on $2f$ surviving columns have a common word within distance $f$. Complement each column so at least two of the three bits are positive signs. Cancel pairs of equal columns by choosing opposite signs at those positions. Give all remaining types their positive majority. There is an even number of them and at most one negative entry in each row, so every row sum is nonnegative. Thus three clients cannot jointly forbid all stocks in the menu.

For each slot record the mask of stocks it forbids. Form unions of at most three such masks and discard all submasks of those unions from the $2^{16}$ menus. Exactly 30,276 survive this necessary test. The [finite check](../test_composition59_bins.py) finds just one of union size at most seventeen, the four stocks above. With one additional message bit the two-stock solution of union eight works and that union is minimal even with perfect messages.

## A five-client test on arbitrary messages

A collection of slots meeting every $B_i$ must never be compatible with a single corrupted message. Consider these three collections of five physical slots.

| Common slots | Further slot or slots |
|---|---|
| 10, 76, 201, 1047 | 1180 |
| 10, 76, 201, 1047 | 137 |
| 1032, 343, 423 | 1180, 137 |

Each row meets all sixteen costly sets. The [receipt](../artifacts/campaign59/sendstock.json) records the intersections.

Read five sent words vertically. Complement columns to choose one of sixteen sign types, fixing the last sign positive. At each unerased position the received bit selects the column or its negative. A vector sum of row margins at least $m-2f$ on every row means a common corrupted word on the $m$ surviving positions. Two equal columns can be signed oppositely. Keep only the odd-multiplicity set $O$ of types. Define
\[
 b(O)=\max_{\epsilon_i=\pm1}\min_{1\le j\le5}\sum_{i\in O}\epsilon_i v_{ij}.
\]
The reduced system supplies a lower bound on the best margin in the full one. Enumerating all $3^{16}$ choices of omitted, positive or negative types gives minimum $-2$ across all $O$. A directly reproducible recurrence starts at the zero vector, and at type $v$ passes each partial sum $u$ to $u,u+v,u-v$, recording the retained mask. Take the largest row minimum per mask. All row margins have the parity of $m$.

At $m=2f-1$ a margin of at least $-1$ therefore always exists. Padding a shorter scheme by ignored bits proves the lower bound $2f+e$ for every $f\ge1$.

## Two erasures force the centre of a star

It suffices to rule out length $2f+2$ at $e=2$. For larger $e$ first erase a prescribed $e-2$ positions. Now the $2f$ surviving columns must forbid all five margins from being nonnegative, whichever two positions are erased.

Let $F_0$ contain the masks with $b(O)=-2$. Form $F_{k+1}$ from the nonempty masks for which **every** deletion of one distinct type belongs to $F_k$. This tests just deletions from the odd types. The finite counts are

| Family | Number by size |
|---|---|
| $F_0$ | 30 pairs and 85 quadruples |
| $F_1$ | 30 triples and 5 quintuples |
| $F_2$ | 5 quadruples |

If $O$ were empty, erasing a repeated pair would leave a perfectly balanced signing. Otherwise it has at least two types by parity. Erasing any two distinct odd types requires $O\in F_2$. Each of its five possibilities is a star. With the smaller side of a column labelled by its two negative entries, all four pairs contain the same centre and the other endpoints are the four different leaves.

An even positive multiplicity of an extra type cannot evade this test. Erase one occurrence and one arbitrary odd type. Checking the resulting masks against $F_0$ leaves only the type with the centre alone negative. If present, erase two distinct odd types instead. Keep two copies of that extra type positive and negate the two remaining odd types, cancelling all other pairs. Every row sum is nonnegative. This contradicts the required separation.

Thus every column of the five words must be a star edge and all four edge types must occur. The restriction to **any four of those words determines the fifth word**. If the missing word is the centre, all four singleton splits appear on the others, with no balanced split. The fifth bit at each column equals its singleton bit. If the missing word is a leaf, all three balanced splits and a singleton split appear. The singleton identifies the centre. Append its bit on singleton columns and the opposite of the centre bit on balanced columns. This uses the actual bits and works without any consistent choice of column complements.

The first two rows of the physical table consequently force slots 1180 and 137 to have identical words. In the last row they must differ, since all four star edges occur. This proves impossibility at every $f\ge1$.

The lower bound transfers whenever three five-client obstructions with these substitutions exist. The short construction transfers whenever there are four choices with pairwise disjoint sets of refusals. Neither test assumes the client can be reconstructed afterwards. For the [knot calendar](campaign59_tappairs.md), refusals can involve a pair of different laws, so the transfer must first specify which clients can safely share a choice.
