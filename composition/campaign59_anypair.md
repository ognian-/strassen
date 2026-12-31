# Can an arbitrary new operand pair save work on 538?

[Prediction](fiftynine/anypair.md) · [Initial incidences](fiftynine/anypair.py) · [Physical graph](fiftynine/_anypair.cpp) · [Counts and representatives](../artifacts/campaign59/anypair.json) · [Independent arithmetic checks](../test_composition59_anypair.py) · [LVIII control](campaign58_choices.md#sequential-payments-and-actual-double-openings-on-538)

**The minimum stays 65 when the entire signed alphabet is available and at most one exterior label may be out of balance at any date.** This includes first payments with two new inputs, and permits arbitrary many successive changes of label. A saving on the [unrestricted problem](campaign59_freecut.md) would therefore require simultaneous signed obligations on at least two exterior labels.

The word, operands, protection, compulsory first loan, inventory, physical guards, exact signed final counts and terminus are unchanged. The price counts auxiliary joins. A label denotes the unordered pair of signed operands and its determined result. An exterior label means at least one of the three terms lies outside the 129 terms $S$ of the old auxiliary computation. Both signs of any label are permitted subject to the actual guards. The restriction concerns the signed count of that label so far. Distinguish the physical loan multiset, which counts results and can be altered by payments through other pairs.

## How to enumerate the first exterior actions

Let $B$ contain $S$, the initial and protected terms and every term of a fixed instruction. For each term, the [stock identities](campaign59_loops.md#which-part-of-the-ledger-is-physical) express its current multiplicity as its nominal multiplicity plus the signed count as result less the signed count as operand. Physical debt is exactly the signed count as result. Consequently at settlement of **all exterior labels**, live terms lie in $B$ and debt is supported on $S$. This holds before the first exterior action too. From that boundary the next exterior episode starts either with two live operands from $B$ or by splitting an owed result in $S$. Once chosen, no other exterior label can enter until this one settles.

Enumerate joins of unprotected elements of $B$ and all two-input splittings of the elements of $S$. The latter vary one axis, keeping the other two fixed. Enumerate signed vectors in the original 162-element list and require their sum on that axis to equal the signed result there. Reject protected operands. This is a list of candidates, including unreachable ones.

| Terms outside $S$ | Candidate letters | Letters supplied to search |
|---:|---:|---:|
| 0 | 310 | 310 |
| 1 | 320 | 320 |
| 2 or 3 | 5,270 plus 1 | 753 |

For the last row, keep each term in $B$ by name. For every other term keep its column if shared with $B$, and a blank otherwise. Retain the result position and the unordered pair of operand entries. This renaming preserves every physical test. Indeed all three columns in any legal letter are distinct, verified by the [signed axis check](fiftyfour/_signed.py). Even two blanks cannot represent coincident columns within the letter. A bijection of these three positions preserving the recorded data and fixing $B$ preserves term equalities and column conflicts throughout an episode. Only the chosen letter can introduce a term outside $B$ and only its own actions can use such a term. No such name remains when the episode settles. Therefore we can rename independently on each episode. This proves both directions, including maintenance of the original signed final condition. For one direction replace the letter by the representative every time it is used during the episode. In the other direction the representative itself is a permitted letter.

## Excluding all cheaper walks

Expand the reachable [guarded transitions](fiftynine/_signed538.hpp), augmenting each physical state by the unique outstanding exterior label and its signed multiplicity, or zero. The search imposes no multiplicity-one cutoff. It observes maximum magnitude one, with 821 exterior representatives visited, including 620 of the additional classes corresponding to 4,362 distinct labels. The graph reaches 281,728 vertices and 1,098,737 arcs. Of its vertices 162,501 have a new class active.

Every cheaper complete word has at most 128 auxiliary actions since all signed counts must balance and each join therefore needs a payment. Use the [prior filter](fiftyseven/_bank.hpp) with costs 1, then $2-z_i$ for joining and $2+z_i$ for paying on letter $i$. Use the old signed table with entries 142 and 259 set to $-5,-8$ respectively. For the new classes identify their **price and balance coordinates only** with 311. The physical search still has their individual registers. All genuine solutions pass the projected equalities. Delete over-budget arcs using shortest arrival and departure costs, and remove labels without an opposite occurrence. At the two fixed points 333,286 and 73,552 arcs remain. The last shortest price is 248 against 256 allowed.

The [two lists](fiftyseven/_bankcut.cpp) go forward at most 70 actions and backward at most 58. Split after 70 or at the end of a shorter word. In each list retain shortest prefixes with common physical vertex, signed price deviation and one additive residue modulo $2^{64}$ of the signed counts. These three data suffice to test for a **necessary** intersection. Each retained replacement has no greater cost or length. A complete walk must have the same vertex and cancelling deviations and residues at the split. Residue collisions may give extra intersections. They cannot destroy the last one. The two lists have 516,155 and 834,326 entries without reaching either cap. They have **zero** intersections.

Finally replay the [130 actions](fiftysix/_paid538.json) through the original independent interpreter. They use only the old alphabet, attain the required terminal state and have zero signed ledger. The peak inventory is 31 and peak physical borrowing is two. This gives the upper bound.

## What changes after a new label has settled?

The [second enumeration](fiftynine/forty.py) counts the concrete representatives before quotienting and compares the two reachable sets. When a new class is active its multiplicity weights its vertex and each incident arc. An arc entering or leaving a class has the same multiplier, since no other exterior label can be active at either end. Every member can stand in for every other member on the whole episode. This gives **1,343,124 vertices and 5,473,805 arcs** if all operand names are retained.

With the old 630-label alphabet, 119,187 vertices are reachable under the one-label rule. The enlarged alphabet reaches 281,728 after renaming, with a new label active at 162,501. That leaves **40** additional states in the old coordinates. The [full traces](../artifacts/campaign59/forty.json) and [independent interpreter](../test_composition59_anypair.py) locate all forty at date six, after 76 through 97 actions. Three have all exterior labels settled. The other 37 already have an old exterior label active again.

Can a successful history ever use one of these extra states? Reverse reachability from the required terminal in the [whole quotient](fiftynine/_forty.hpp) contains 85,450 vertices and **none** of the forty. This test even waives the final payments on the internal signed labels. Thus the enlarged alphabet changes forward reachability after settlement, but every old-coordinate state on a successful walk was already forward reachable without the new episodes. This assertion alone would still allow a new episode to shorten a route, or to change which payments can be made on time. The preceding price test is essential.
