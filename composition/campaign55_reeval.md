# Campaign LV · Third requests and one repeated gate

[Prediction](fiftyfive/interlock.md) · [LIV box, costs and tree convention](campaign54_edits.md#every-proper-cut-of-twenty-programs) · [Partition and boundary search](fiftyfive/reeval.py) · [Refinement engine](fiftyfive/_reeval.cpp) · [Replays](../artifacts/campaign55/reeval.json) · [Direct enumeration](../test_composition55_reeval.py)

## Seven names and all exterior assignments

Use the same supplied Jones settings with $k=0$. Vary $a,c,d,n,u,x,y$ in shape $(3,32,2,3,2,3,3)$. For every setting query the initial reply and every word of up to three signed unit edits on the 25 nonparameter inputs. Return the first illegal step or the resulting observation. The three observations are the nonzero mask, the signs, and the 14 signed integers. At a proper region the answer is the complete row of replies over all exterior assignments. A new setting reached by an edit can be outside the initial box.

| Maximum edits | New words tested | Mask classes | Sign classes | Signed classes |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1 | 58 | 145 | 2,727 |
| 1 | 50 | 879 | 960 | 10,368 |
| 2 | 398 | 1,329 | 1,914 | 10,368 |
| 3 | 1,722 | 2,043 | 3,990 | 10,368 |

To prove sufficiency of this reduction, a first discrepancy in legality implies a distinguishing word of consecutive decrements on the affected variable, no longer than the offending prefix. A discrepancy on a legal prefix changes at least one of the 14 replies. Keep only the net edits to variables occurring in that reply. Apply them monotonically, in alphabet order. Both resulting settings on those variables are unchanged and nonnegative. Every resulting word occurs in the refinement, including single-variable decrements for legality. Thus comparing an illegal flag at each queried word suffices even for the first-illegality contract. Signed classes stop refining once all are singletons.

The C++ checker evaluates these small settings directly. In the largest-degree expression $a\le5,u\le4,d\le4,y\le9,n\le6,c\le34,x\le5$. The absolute value of its eleventh reading is below $10^{10}$, the remaining expressions are below $10^{10}$ by substitution of absolute bounds and all 14 fit signed 64 bits. The reported vetoes have independent replays in the original polynomials. Two slower array implementations were replaced during development. Their partial tables supply no rows here.

For each cut the row classes are necessary by the common exterior witness, and sufficient by substitution of any representative. Among the 10,395 unordered binary trees the smallest possible peak fixed-width class label through three requests is **seven bits** for all three observations. There are 1,050 attaining trees for masks and 465 for each other observation. The mask price was six through two edits. This is a genuine change even though the integer responses already identify the full box at one edit.

## Replacing one edge of the computation tree

Take each of the 20 physical programs from LIV. Varying nodes belong to the first ancestor containing all their syntactic input support. At every proper region send each crossing value or contained output once, without auxiliary retention. Constant-only subgraphs are public. The price is the largest payload on an actual setting across these regions. Charge one sign and at least one magnitude bit per stored integer, including zero. This measure excludes join scratch, the final result and decoder dictionaries.

Permit at most one additional arithmetic evaluation in the entire tree. On one edge suppress one exported arithmetic value, transfer its nonpublic operands in addition to the remaining list, with sharing, and recreate it at the receiving parent before ordinary processing resumes. The prescribed original computation still runs even when all consumers are outside. Repeated ports using the same node cost one transfer. Only this edge changes. Programs and choices of the edge and gate are preinstalled. Loading a missing input again is outside this operation. This is a deliberately different contract from repeating an instruction in a [time schedule](campaign54_memory.md).

| Program | Original | With one repeat | Original sufficient | With one repeat sufficient |
| --- | ---: | ---: | ---: | ---: |
| Shared | 58 | 54 | 58 | 54 |
| Trees | 63 | 61 | 63 | 62 |
| Seven-coordinate cubic | 65 | 63 | 72 | 65 |
| Six-coordinate cubic | 76 | 72 | 76 | 74 |
| Both quadratics | 59 | 54 | 60 | 56 |
| $\rho=17$ | 61 | 57 | 69 | 61 |
| Single new $Z$ | 94 | 89 | 109 | 94 |
| Separate auxiliaries | 86 | 81 | 98 | 86 |

**Sufficient** means that each exported vector by itself identifies its row class for the future service. There is a simplification across *every* region and candidate gate of *all twenty programs*. A profile that passes the three-edit mask test also passes the signed test. Indeed signed success implies mask success, and the rejection counts coincide separately with and without repetition. Since signed through one edit identifies the whole setting, every successful profile distinguishes all local assignments. It therefore supplies arbitrary subsequent input histories with a public recomputation rule. This implication for physical profiles does not extend to the smaller abstract class labels in the table above.

The optimizer tabulates both edge costs with and without the service requirement. For region $S$ and budget $k$ choose an edge option using $e\le k$, then a split with the least leaf on the left. Minimize the maximum of the edge cost and the two child optima with budgets summing to $k-e$. Leaves have no children and the root no priced edge. This exhausts the allowed operations. Count achieving trees and placements by a second dynamic program using the **global** peak cap and exact numbers of placements, adding the zero-placement term if affordable. Different gate ties on the same edge are counted once. For the sixteen-coordinate program, repeating gate 87 at region 7 ($a,c,d$) gives 56 bits with service, one of 90 tree and region choices. Without service, gate 37 on region 122 gives 54. The tests independently enumerate all trees and the possible exceptional regions on both quadratics. In the archive `plans` runs unrestricted, mask, signs, signed. Each record gives the peak, count, one tree and placements. The region vectors for the two quadratics give the omitted gate ($-1$ for none), bits, number of physical profiles and four success flags.

A test in the other direction is immediate. The cut optimum predicts a benefit from suppressing a large product whose operands remain cheap. In a chronological implementation those operands must stay live long enough to make it again. The installed-order experiment tests precisely this additional requirement. A split into several recomputations with different operand lifetimes, or two edited inputs acting jointly, remains open here.
