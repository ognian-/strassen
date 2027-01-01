# The two cheapest releases can share only after a surcharge

[Forecast](sixtyone/choices.md#price-of-joining-the-releases) · [Final-action search](sixtyone/choicespayments.cpp) · [Replay](sixtyone/choicespayments.py) · [Prices and signed paths](../artifacts/campaign61/choicespayments.json) · [Older 103 entrances](../artifacts/campaign60/choicesbound.json)

Keep the [fifth-call stocks of 538](campaign60_choicesstock.md#the-first-payment-at-the-fifth-call). The auxiliary move triggering the sixth fixed call is the **release**. Assign tariff $1+z_i$ to joins and $1-z_i$ to payments using the same [897 prices](fiftyfive/_returns538.json), zero on unlisted pairs for $z_i$. Drop the final per-label balance only for the prefix price calculation. Keep the actual signed stock and loans, protected columns, greedy fixed calls and every physical guard. The two entrances of interest have the same inventory and different absent debts. Write
\[
 e=(2871097\to770361,2867257),\qquad
 f=(770075\to770067,2867257)
\]
for two **payments**, whose two returned operands form an unordered pair.

| Entrance | Debt | First five | Additional minimum | Distinct cheapest releases | Other releases through test cap | States |
|---:|---|---:|---:|---|---|---:|
| 119073 | Empty | 52 | 5 | $f$ | None through 5 | 1,672 |
| 137714 | 2871097 absent | 54 | 8 | $e$ | None through 10 | 33,105 |
| 132356 | 2868793 absent | 52 | 14 | $f$ | Thirteen more at 15, $e$ at 16 | 117,749 |
| 63739 | 3282608 present | 44 | At least 9 | Unresolved | None through 8 | 147,292 |

**The two individually optimal releases cannot share their last payment. A common payment costs at least two more in total or in maximum regret, and both bounds are attained.** Indeed the eight-tariff customer must use $e$ even with a two-unit surcharge. The fourteen-tariff customer first admits $e$ at sixteen. Thus the price sum rises from 22 to 24 and the worst additional charge from 14 to 16. Shared service is not the same as a fully shared path. The winning paths to $e$ have nine and seventeen actions and share the first seven signed actions. The two individually cheapest witnesses also share that opening. The second customer and the empty-debt control can already share $f$ optimally, despite the latter advancing through three calls on release.

For each of the 103 entrances keep the separate conditional bound $\max(33,\lceil(D+7)/2\rceil)$ where $D$ is the known floor through call six. The [previous cut](campaign60_choicesstock.md#what-the-next-charge-rules-out) has sixteen entrances excluding 33. At the two absent debts replace $D=60,60$ by the exact $62,66$ for the two relaxed prefixes. The corresponding bounds are **35 and 37**, the latter rising to 38 when $e$ is required. At 63739 replace 50 by at least 53. These local prices leave the unrestricted floor 33 unchanged. The separate [full-balance 65 proof on the repair class](campaign61_choicesrepair.md) includes all 130 paid actions in reverse.

## Why no other final action was missed

At each fifth-call state take every allowed auxiliary successor and run fixed calls until blocked. If the date advances, store the final action and its least total charge and then length. Otherwise keep a least path to this state ordered by charge then length. Nonnegative charges allow Dijkstra's algorithm. Equal-price alternatives reaching the same inventory, debt multiset and fixed date have exactly the same future actions since this **prefix** problem omits the signed ledger. The solver continues through the whole specified last price including free moves. The 400,000 processed and 800,000 discovered ceilings never bind. Each archive row includes the states, eligible transitions and exits by charge before the final edge, then one checked word per terminal action. The independent Python replay verifies every step and the actual new date.

A useful return experiment is to install a paid question on the common opening rather than naming a terminal action. Until the customer announces the debt, only dates where a physical operation differs can expose it. The [interior 506 script](campaign61_choicesquotes.md) supplies a control in which one more early read can change the number of openings that need prepayment.
