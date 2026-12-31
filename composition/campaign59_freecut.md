# LIX · At least 33 joins without restricting the alphabet on 538

[Earlier 31](campaign55_pricecut.md) · [Attainment at 65 in the restricted graph](campaign56_ledgercut.md) · [Other dates on 506](campaign59_swaps.md) · [Order control on 539](campaign59_passage.md) · [Physical states](fiftythree/loans.hpp) · [Two-ended search](fiftynine/_freecut.cpp) · [Inputs](fiftynine/freecut.py) · [Every layer](../artifacts/campaign59/freecut.json) · [Checks](../test_composition59_visits.py)

The unrestricted question retains the compulsory first action, 16 fixed calls in order with greedy progress, exact inventory, loan multiset, protected terms, missing-input and column restrictions and full unordered **signed** operand-pair balances. Count all auxiliary openings including the compulsory one. The physical search can forget the running signed balances if it keeps a suitable scalar charge.

Use the 897 nonzero integer [prices](fiftyfive/_returns538.json) of LV. Charge $1+z_e$ for opening pair $e$ and $1-z_e$ for any payment on that pair, taking zero for an unlisted $z_e$. Fixed calls are free. Thus charges are in $\{0,1,2\}$, and a balanced schedule of $j$ openings has total charge $2j$ even if payments precede openings. Move all the way to the first stalled state after each forward action. In reverse allow a fixed call to be undone separately, so a paid edge in the forward search can have many reverse steps.

## Cutting on the first entry into a cheap suffix

Set the trial price $C=64$, the reverse budget $r=7$ and the forward budget $C-r-1=56$. Compute shortest forward prices through this budget, beginning after the compulsory opening with its actual charge. Compute reverse distances through $r$ from the nominal terminal including zero-price predecessors. Reverse a fixed call by swapping inputs and outputs, checking live terms and columns. Reverse a payment by removing its two freely chosen live operands and restoring their joined result and debt, checking the stall. Reverse an opening by splitting a live owed result, removing that debt and checking the missing-input, owed-operand and protection rules. Only fixed positions from two through sixteen can occur after the compulsory opening. Every true suffix reverses in this search. Excess reverse candidates would weaken an exclusion.

The initial stalled state is outside the reverse set. Follow any alleged price-$C$-or-cheaper itinerary in elementary steps to its first entry into this set. It cannot enter on a free fixed call. Thus the predecessor $v$ is a stalled state and the crossing is an auxiliary edge of price $w$ to a state of reverse distance $i\le r$. We have
\[
          i+w>r,\qquad d_{\rm forward}(v)+w+i\le C .
\]
This accounts for a jump of **two** over the reverse boundary. The prefix price is at most 56. Inspect every incoming auxiliary edge from beyond the boundary while processing the corresponding reverse distance, comparing the entire predecessor with the forward table. The forward state includes fixed progress, live terms and the multiset of debts. An auxiliary inverse never changes progress, so a comparison outside the reverse budget at a date absent from the whole forward table can be skipped.

The two runs agree on 7,212,438 forward states, 978,969 reverse states and **zero** qualifying edges. A smaller trial at 62 also failed to match. An early allocation limit at five million forward states was insufficient at 64. The final traversal fits the larger table and the histograms sum to the numbers of distinct states. This proves the 33 floor. The [paid schedule](fiftysix/_paid538.json) still gives the upper bound 65. In particular we have no unrestricted exclusion of 63. Removing actual inventory or forgetting signs in the prices would change this test.
