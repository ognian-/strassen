# Which announced inspections actually raise the delivery price?

[Study](campaign61_rightsets.md) · [Prediction](sixtyone/rightsets.md) · [First dates](sixtyone/rightsets_dates.py) · [Output calculation](sixtyone/rightsets_live.cpp) · [Scripts](sixtyone/rightsets_inspect.py) · [Date bounds](../artifacts/campaign61/rightsets_dates.json) · [Orders and tests](../artifacts/campaign61/rightsets_inspect.json) · [Independent replay](../test_composition61_rightsets_rank.py)

On row 26 the answer for **any announced set of dates** is now exact in the two-register model of [LX](campaign60_rightsets_rank.md#what-does-an-intermediate-inspector-buy). Birth of each product occurs once. Keep free input units, arbitrary binary XOR within a leg, eight dedicated outputs with free first writes, and the same inspection clock. One date is one input XOR, product birth or internal output XOR, with immediate pushes on creation. Inspect just after each date, indexed from zero. A wrong contribution is a present product at an output outside its required mask. Registers themselves are uninspected. Extra waiting dates and separately timed pushes are outside this model.

Define

$$
H=\{7,9,10,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,34,35,37\}.
$$

* If an interval $[h,h+7]$ for $h\in H$ misses every inspection, the minimum is **44 XORs**.
* Otherwise the minimum is **45**. The clean two-register delivery from [LVIII](campaign58_rightsets.md#a-single-output-cancellation-buys-one-addition) attains it. Row 51 still delivers cleanly at 44, and row 26 with three registers at 41.

Exactly five four-date panels force the increase. They are $(13,21,29,37),(14,21,29,37),(14,22,29,37),(14,22,30,37),(14,22,30,38)$. The last is the old panel. The prediction that it could be evaded was wrong. No three dates suffice. Hidden nonadaptive inspection against 44-cost deliveries has value $\min(k/4,1)$ at $k$ checks, by mixing over any one of these panels and the four disjoint windows starting at 7,15,23,31 on the other side.

## Two new scripts matter at five announced dates

All 64 archived block orders produce the same 25 first dates as before. To obtain 16 and 28, compute input 26 for product 7 separately via 18. Change the shared input from 18 on products 1,7 to $144=128\oplus16$ on products 1,2. Before birthing product 1, hold 144 and $146=144\oplus2$. Overwrite the latter with the birth, then use its slot for 36 while taking 144 through 176 to 432. Product 2 now has both required inputs. Continue its old block from this birth. The first six blocks can now be split into lengths nine and twenty-one. The nine consist of the separate products 0,11,7 with their inputs. Moving the old last block between these two pieces in both orders gives the missing starts. The code checks the full register contents and output masks.

For example, $(14,15,24,32,40)$ and $(14,22,27,36,37)$ each meet all the old windows. Only the new start 16 evades the former, only 28 evades the latter. This changes the answer above the minimum number of inspections.

## Why an arbitrary 44-cost script must expose an error for eight dates

Use the [interval lower bound](campaign56_twoslots.md#a-lower-bound-allowing-arbitrary-recomputation). A double product requires both input slots. At most one input survives that birth, and no earlier output value can cross it. A shared output block keeps an old output live across the next birth. At this second birth both slots are outputs, so every later single-product input in the block must start from scratch.

The [eight-prefix certificate](campaign58_rightsets.md#a-single-output-cancellation-buys-one-addition) raised eight shared-prefix lower bounds by one and obtained 45. Consequently any script costing 44 must attain one of those unraised bounds with equality. An alternative already draining product 13 costs strictly more at every one. Thus the shared block starts at double 13 and contains 14 and 3, optionally 6,7,10. Product 14 must come immediately after 13 among births. Its mask 432 uses one sum from the surviving 304, saving two. None of the other possible first singles saves anything from 304 or 136. These are necessary conditions from the earlier bound, independent of any inspection requirement.

### Reconstructing the compulsory output

Use the live-mask calculation of [LVII](campaign57_rightsets.md#rank-nine--a-useful-cancellation-on-row-26), retaining every equality choice. The old row has pending uses $r$, the new product wants $a$. If the next live value uses the old and new values with bits $s,t$ and has future demand $d$, the immediate masks are $x=r\oplus sd$ and $y=a\oplus td$. With no sum, charge $|x|+|y|$ and forbid carrying both. With any internal sum charge at least $1+|x\cup y|$. At equality there is a single sum, with shared push mask $x\cap y$ and separate pushes on the two differences. This follows per bit, since an output requiring both values needs their sum to get by with one contribution. A nonterminal live demand is nonzero. A useless survivor would end the shared block. The final birth drains everything.

The transposed lower bills for this output group including pushes are eight without product 10 or ten with it, plus one per optional 6 or 7. Check all 49 possible orders after fixing 13,14. Every order omitting 10 exceeds its bill. Over the other orders there are 326 relaxed equality recipes. All require pushing product 14 on bit 8 at birth and carrying the sum of 13 and 14 with residual mask 201. This bit of product 14 is wrong.

Track the first later opportunity to cancel that bit. A push on a surviving value is granted as early as the creation of that value. A push on a new joint sum requires the birth and the sum. From the second birth onward the input costs are one for 3 or 6 and two for 7 or 10. Until correction, the carried value must still include product 14. The earliest possible correction is at least eight dates after its birth in **all 326** recipes. The counts at separations 8,10,11,12,13,14,15 are respectively 143,44,68,8,18,41,4. These counts describe the relaxation. We need only the lower endpoint.

### Pricing the two boundaries together

The preceding calculation alone does not locate the inspection dates. For the other intervals take doubles $0,2,4,5,11,12$ and singles $1,6,7,8,9$, removing any 6 or 7 used in the critical block. No output form crosses the critical block on either side. Outside it the direct push total is fourteen minus the number of such removals. Each other interval has at most one double and the single masks are disjoint. Its nonunit third-leg masks are distinct weight-two demands, so transposition charges at least this direct total even allowing arbitrary cancellations. Together the critical and other output groups thus cost at least 24 before the eight free initializations. The input budget is at most 28. Charge four to 14,3,10 inside the critical block and the scratch costs of any 6 or 7 there.

Let $I(i,j,F)$ be the [earlier input lower bound](campaign56_twoslots.md#small-linear-lower-bounds) from double $i$ to double $j$ through singles $F$, granting one surviving operand of $i$. Use a dummy boundary with no live input for the start and the end. On a given collection of doubles and singles, minimize the sum of $I$ over the next double and any subset of the singles assigned to the interval before it. Recurse on the remainder. For every choice of products before 13, end this recurrence at 13, including its inputs. Independently start the suffix recurrence at a dummy boundary, since both slots must be outputs at the last critical birth. Charge any later preparations to this suffix.

The minimum summed input bound including the optional products but excluding 14,3,10 is **24** in each of the four cases. Hence every preceding inequality must be tight. For optional sets empty, 6, 7 and both there are 96,48,32,16 minimizing prefix populations. For a prefix containing $d$ earlier doubles and $f$ singles and costing $p$ input sums through forming 13, the date of birth 14 is $p+d+f+2$ **plus any internal output sums before 13**. The two added instructions are birth 13 and the last input XOR for 14.

To exclude hidden date shifts, consider a prefix interval from $i$ to $j$ on $F$. An internal output sum at equality must save a push. Outside the critical block each requested output has at most two contributing products, one double and one single if two, and each pair shares at most one output. Saving a push requires creating their exact sum. Different saved pushes need distinct sums. Hence every internal sum must pay for a shared bit of the double with some single. Its operands require a live double up to a single in the interval. Up through that single let the nonempty set of singles be $P$, beginning with $u$. Both registers are occupied at each such birth, so the input charge is at least

$$
I(i,0,\{u\})+\sum_{t\in P\setminus\{u\}}D_x(t)+I(0,j,F\setminus P),
$$

where 0 in a boundary argument denotes the dummy and $D_x$ is the input cost from scratch. For every minimizing prefix interval the code tests all $P,u$ containing even one shared destination. Each of the 3,403 bounds exceeds $I(i,j,F)$ by at least one. Therefore there are **no** such sums before 13. The attainable formula without extra dates now yields exactly $H$. This is the [block-exchange test](campaign61_rightsets_routes.md) returned to registers. The ability to spend an extra local operation has to coexist with the optimal boundary state.
