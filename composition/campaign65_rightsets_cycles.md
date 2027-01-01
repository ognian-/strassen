# A five-cycle of admissible damaged commands

[Forecast](campaign65_rightsets_predictions.md) · [Earlier fixed-decoder rule](campaign64_rightsets_steer.md) · [Two installed tables](sixtyfive/rightsets_cycles.py) · [Certified commands](../artifacts/campaign65/rightsets_cycles.json)

Tell the actuator **one bit about the puncture locations** before the receipt arrives. Choose that bit once for every puncture, independently of the true message, the received word and which command will later be requested. Retain the 110 advice placements, the same consultation rule and the original physical control names 6 through 16. The following are sharp lengths of the subsequent binary command, in addition to the one advance bit.

| Command damage | Disclosed destination | Hidden destination |
|---|---:|---:|
| Clean | 2 | 3 |
| One announced erasure | 3 | 4 |
| One unknown substitution | **4** | 6 |

The only saving against one common decoder is one late bit in the bold case. Both independent advice and command faults and one shared fault give this same table.

A legal response to a receipt may be **any** donor outside its forbidden set, consisting of the two removed positions and the compulsory consultation indices before the last candidate. Use four-bit substitution centers numbered
$$
          0,1,7,14,10 .
$$
Consecutive radius-one balls, including the last and first, intersect. Other pairs do not. For each of the following cycles of five donors, assign its successive edges to these five balls.
$$
    (6,12,10,7,16),\qquad (6,9,8,14,13).
$$
A vertex in two balls gets the common donor. A vertex in one gets an allowed endpoint of its edge. Unused received words can be arbitrary. The ledger checks the exact two-donor range of each ball. A sender can use a ball precisely when **neither endpoint** is forbidden. Equivalently a failure against one cycle would require the forbidden set to contain a vertex cover of that cycle.

Before the receipt, choose the first cycle covering **all** possible receipts on this puncture pair, using the second when necessary. The witness chooses them on 36 and 19 unordered pairs respectively. All 2,992 receipt cases are checked. The two placements at a given puncture pair may change the sender’s choice for a receipt. They use the same advance bit. The ledger records commands in placement order and then increasing receipt order.

## Lower bounds

No two lists of two donors apiece cover every puncture. For each list record the punctures on which some legitimate receipt forbids both members. Even restricting to receipts actually sent without corruption, the smallest intersection for two lists is four punctures. There are 55 donor pairs. Repeating the calculation with **all 110 placements distinguished** leaves a minimum of eight common failures for independent faults or five for shared faults. The lower bound therefore holds even if the advance bit can distinguish two placements with the same punctures.

For a disclosed destination this excludes one clean command bit or two bits with a specified erasure. With three bits and substitutions, two antipodal **received** vertices together meet every possible radius-one ball. Their donor labels would form a two-list, again impossible. In four bits the displayed solution must permit the actuator's choice to vary across one ball. If every transmitted ball had a fixed answer then different answers would need disjoint balls. Three words at mutual distance three would extend by parity to three at distance four in five positions. Their distance sum is at least twelve while five cuts give at most ten. Thus each table would again offer only two donors.

For a hidden destination, two clean bits or three with a specified erasure would in each table leave at most two names for one of the two destinations. Both destinations must work on every puncture in that table, so those two names already cover the whole table's assigned punctures. Similarly, with five bits and substitution the two destinations have disjoint unions of balls. The smaller union has at most sixteen vertices. Every family of five-bit centers whose one-error union has at most sixteen vertices can be covered by **two** radius-one balls. To verify, translate any first center to zero and extend in increasing order, pruning only when the union exceeds sixteen vertices. For sizes 1 through 6 this visits 1, 31, 420, 485, 30 and 6 families. For each, the checker finds a covering pair among the 32 possible received vertices. Their donor labels contradict the same two-list obstruction. Upper bounds outside the bold case simply reuse the [old common code](campaign64_rightsets_steer.md#a-four-name-obstruction).

## If the notice itself can fail

Under a further independent advertised erasure or unknown substitution of the one-bit notice, a common received notice can be forced for every puncture. The prices therefore revert to the old table, with five required for the disclosed substitution case. To preserve four later bits, two copies of the advance bit suffice and are necessary against one advertised erasure. Three suffice and are necessary against one unknown substitution. The two-bit obstruction concerns protecting the **binary choice of two installed tables** by assigning one codeword to each choice. Two words at distance at most two have intersecting one-error balls. General additional partitions with more than two initial messages are a separate problem.

The [four-warning comparison](campaign65_issued.md) uses the same physical prices on eligible responses. Its four separated demands have no shared legal decisions. The overlapping-ball trick therefore cannot compress the warning selector into four bits without advance information. Conversely letting the warning operator announce **which pair of warnings** is relevant first lets the final selector use three repeated bits. That anticipates part of the actual decision. Here the prior signal can depend only on the punctures. The paired obstruction rules out that same three-bit price.
