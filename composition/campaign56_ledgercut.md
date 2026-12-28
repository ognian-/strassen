# Word 538 costs exactly 65 joins in the 129 old terms

[Prediction](fiftysix/ledger_plan.md) · [LV prices](campaign55_pricecut.md) · [Executable witness](fiftysix/_paid538.json) · [Verifier](fiftysix/ledgercut.py) · [Middle search](fiftysix/_ledgercut.cpp) · [Counts](../artifacts/campaign56/ledgercut.json) · [Controls](../test_composition56_ledgercut.py)

The prediction of 67 fails. **65 joins suffice even with just the three extra pairs of LV.** Allowing *all* legal sums in the 129 terms cannot improve this. Any cheaper solution must use at least one exterior signed term as an operand or midpoint. In particular this forces new terms below 63. With exterior terms allowed the third extra pair can be removed at the new price.

Use the [signed rules](fiftyfour/_signed.py) of LIV. Start from the same 25 live terms and compulsory loan. After each instruction advance the 16 fixed calls greedily. Keep their inputs, occupied unsigned columns and the multiset of outstanding midpoints, together with the protections and the missing-input rule for new loans. Each opening changes its unordered **signed** operand-pair balance by one. A payment subtracts one from its pair. The terminal must have the nominal live terms, empty debt and every balance zero. A payment can clear the right midpoint while changing the wrong balance.

## Lower certificate for all 310 legal pairs

Generate the whole physical graph for the alphabet, starting with a synthetic vertex just before the compulsory opening. Of 33,868 vertices and 134,515 directed edges, 12,436 vertices and 48,292 edges can reach the required terminal. The fixed progress determines live size plus debt, bounded by 31, so lifting the storage limit would leave the graph unchanged.

Give an edge using pair \(e\) with sign \(\sigma=+1\) on an opening and \(-1\) on a payment cost \(2-\sigma z_e\) with [LV's limited1 prices](fiftyfive/_returns538.json). This can be negative. Compute physical distances forward and backward by relaxation until every edge inequality holds. Every finite label is a path cost, hence the inequalities prove optimality. The least complete physical price is 248. On a balanced path of \(j\) joins the total is \(4j\).

Suppose \(j\le64\). Split the at most 128 auxiliary instructions in two, each of length at most 64. Search separately from both ends, recording the current physical vertex and a vector of 310 integer balances. In reverse negate each balance change and retain the price. Discard a record if its price plus the cheapest physical completion exceeds 256. At identical physical state and vector keep the first record reached in breadth-first order. The cost difference at this key is twice the length difference. Thus a discarded duplicate can always be replaced and all depth and price bounds remain valid. Hashing only chooses buckets, with full equality checks. Entries and their grouped sums have absolute value at most 64.

| Test after this pruning | Result |
|---|---:|
| Forward records | 86,967 |
| Reverse records | 588,194 |
| Physical vertices common to both | 3,959 |
| Possible record pairs there before comparing balances | 21,027,352 |
| Reverse records matching a prefix after adding balances by unordered operand column pair | 0 |
| Reverse records matching a prefix with all signed balances | 0 |

An exact solution gives equal vectors from both sides at a common vertex. The empty intersection rules it out. Even the intermediate comparison of only 241 pairs of unsigned supports suffices **after** signed pricing. The prices and the legal edges still use signs throughout. The older nominal test that discards payment balances entirely attains 24 joins.

## Attainment and changing the vocabulary

Widening the search to 65 from either end produced the [130 instructions](fiftysix/_paid538.json). Verification checks their 70 terms, exact pair balances, full signed replay, original selector, 146 total operations and peak 31. The three pairs beyond the old 161 are precisely the LV additions. This proves sharpness also for that smaller list of 164. The LV omission tests still make each addition necessary *within that list* at 65.

In every auxiliary instruction move coordinate three of the second factor to any one signed coordinate in \(\{\pm5,\pm7,\pm8,\pm9\}\), leaving the initial inventory and fixed calls untouched. The [eight signed replays](../test_composition56_ledgercut.py) check every addition and guard, pair balance and terminal. Each uses 16 terms outside the 129 and drops the pair \((2867513,2872889)\) with midpoint 2867385 while retaining the other two additions. So the identity of the needed pairs depends on which coordinates may be introduced.

The unrestricted interval is **31–65**. Deletion from the original 225-join witness or its 206-join subsequence still costs exactly 206. The old ranges 118–157 under deletion and reordering and 44–102 for insertion into the nominal path remain separate. An attempt to price a wider neighborhood by linear programming did not finish. A proposed replacement of a short excursion also failed to shorten the route. Persistence of the 63 lower bound in the full signed alphabet remains open. A next test is to allow one new term at a time and decide if the first lower price requires two simultaneous exterior terms.
