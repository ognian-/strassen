# Choosing a base before adding planar walks on 506

[Prediction](fiftysix/ledger_plan.md) · [Earlier obstruction](campaign55_operandcharge.md) · [Verifier](fiftysix/paidbase.py) · [Deleted and reinserted indices](../artifacts/campaign56/paidbase.json) · [Controls](../test_composition56_paidbase.py)

There are two distinct optimization questions. First minimize the complete repair by deleting occurrences from the [394-join LIV solution](fiftyfour/_returns.json), with the compulsory first loan kept. Then ask how small a base supports one of those cheapest repairs by attaching walks using at most two axes each. This second minimization keeps the selected order. A base can have outstanding signed pair balances, which all insertions together must correct.

| Required nominal occurrences | Minimum total joins | Minimizing index sets | Original instructions retained per set | Minimum base joins |
|---|---:|---:|---:|---:|
| Only the compulsory opening | 346 | 2 | 31 of 62 | 170 |
| All 62 through both stages | 377 | 1 | 62 of 62 | 179 |
| All 62 through the first stage only | 377 | 1 | 62 of 62 | 169 |

The same answers hold on freezing all dates or letting the greedy calls determine new dates. The previous base price 181 concerned the complete 394-join list. All the displayed bases have partner charge zero and 64 remaining signed balances of total absolute weight 66. The 170-join bases admit nine actual planar insertions. These conclusions concern ordered subsequences of this repair. The unrestricted joint optimum remains open.

## Why these two minimizations are exact

At each occurrence try skipping it when permitted, or executing it from the actual greedy stopping point. A state retains the live signed terms, debt multiset, fixed progress and the full signed operand ledger. Discard a balance if the remaining occurrences of the opposite orientation cannot clear it. At a fixed index future feasibility is a function of precisely these retained data and the remaining list. Keep the minimum number of instructions with **all** tied index sets at each key. Select the nominal endpoint with empty debt and zero balances. Independently replay each selected and retimed word by the LIV verifier.

For each resulting word let the vertices be gaps between instructions. Moving forward one instruction costs one. An interval from gap \(i\) to gap \(j\) has an additional edge at cost zero exactly when it contains no locked occurrence, preserves live terms, debt and date, and uses at most two axes. A last interval ending at the terminal after all calls cannot close, since openings then are forbidden. A path is precisely a decomposition into retained instructions and disjoint removable intervals. Thus shortest distance divided by two is the minimum base join count. Recheck the shortened base and reattach the walks with the same signed interpreter.

## Predicting an obstruction without searching for insertions

Take the 31-join nominal word, then add the second, first or both of the first two LIV insertion blocks. These give bases of 39, 45 and 53 joins. Each still has partner charge one. Apply the [LV potential proof](campaign55_operandcharge.md) to each frozen axis, projecting onto the slice through its tensor 1179705. For frozen axes one and two there are no new projected roots. For frozen axis zero there are respectively 9, 5 and 14. For each new root the walk from an inherited root stays at its date, uses permissible axes and obeys the reversible payment exclusions. Steps entirely outside the slice leave its state unchanged. This certifies membership in the same previously checked potential components. Each planar walk therefore has charge zero at every possible attachment. No mixture of such walks cancels one even with unlimited storage.

This gives both a negative test before route construction and executable bases on the other side. Vanishing charge alone has no demonstrated converse. A stricter follow-up would minimize the base size at a succession of complete price bounds and test which charged components cease to be inherited.
