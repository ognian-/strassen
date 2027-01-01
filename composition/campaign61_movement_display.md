# Which decision must know the receipt?

[Movement](campaign61_movement.md) · [Prediction log](sixtyone/movement.md) · [Game](sixtyone/movement_display.cpp) · [Inputs and prices](sixtyone/movement_display.py) · [Ledger](../artifacts/campaign61/movement_display.json) · [Checks](../test_composition61_movement_display.py)

A fitted optimum can hide different future decisions. Here the bit answers whether the continuing service uses **the posted A envelope and fees or the B receipt**. The qualification matters. A script is being selected retrospectively on the two archived schedules. The deployment fit is unchanged. I found no new compatible quiet receipt. None was collected on the shared machine.

Keep [the same nine dates](campaign60_movement_display.md), every possible public answer, stop and expiry, the intact A benchmarks at every date, and both spending limits on **every** script, before and after the answer. The posted limits are 600 for the rectangle and 570 for the skew fits. The actual bill must fit 600. A prepaid blackout is announced only after the early order. In the committed game the fallback in case of blackout has already been named. The current early order also commits the next fallback before seeing the current response. A notice can never rescind a commitment.

## Three release points at each date

At $3i$ give the bit before the early order on zero-based date $i$. At $3i+1$ wait until after that order, allowing different choices whether to purchase an immediate replacement. At $3i+2$ reveal the bit after that choice but before selecting the service action. At 27 it has no value. The initial committed name is chosen before point zero. A fully informed separate optimum permits naming it separately too.

Let $A_*,B_*$ be the two optimal worst premiums when disclosed in advance. At each delay impose $A_*$ at the root and compute the least possible worst B premium. Quote its difference from $B_*$. This prices each later announcement in units of sacrificed B performance while preserving the original fit. At the first conflict also hold $B_*$ fixed and price the loss on A. The zero-loss deadline must be identical either way.

The two original games, prepaid and committed, have the same prices in the next table. All amounts are exact half-nanoseconds. The reverse price is the necessary A sacrifice on preserving B instead. The last column prices permanent silence on preserving A.

| Fit | Last free notice | First late B | First late A | Never, B |
|---|---:|---:|---:|---:|
| Concurrency rectangle | 1 | 2,892,968,662 | 1,592,835,756 | 11,461,167,942 |
| Concurrency observed | 0 | 80,000,000 | 357,936,618 | 14,457,392,460 |
| Life observed | 8 | 8,976,440,536 | 1,138,788,106 | 10,132,154,514 |

Each of the three possible **types** of decision can be the first forced divergence. On the rectangle, at the immediate purchase of date zero A must decline and B must buy. On the observed concurrency fit A must install mask one in the first order while B needs mask zero. On the life fit both can proceed through the purchase on date two. After the reported label one, A must select route one and B route two. These are witnesses on adverse histories of the latest feasible common plan. The complete prefix, including the one blackout on date one in the life example, is in the ledger. Naming the initial fallback jointly is feasible in each committed example.

Changing the blackout experiment matters. For instance the life fit at the same cap 570 has last free notices zero, eight and fourteen when the disabled date is fixed at zero, one and two respectively. A universal number of dates cannot be inferred from that spending cap.

## Learning the bit from a purchase

In this variant the receipt becomes identifiable when a purchased fee separates the two price schedules. The $A$ fees are posted integer milliseconds. Every positive measured $B$ fee here is nonintegral. **After a payment** the test of integrality alone therefore solves identification. It even works on a pending fee that is subsequently lost to expiry. With no pending order on the initial date one must first elect to pay for an immediate quote, if that action is available. If this distinction is made only after rounding, identify the receipt only at the first fee where the two rounded amounts disagree. A blind route charge supplies no information. These are explicit extra observables, with the original unrounded amounts used to bill both experiments.

For both games the life fit achieves both separate optima with this paid rule. On the rectangle the loss is the same as for point two, because the identifying purchase was itself disputed. On the observed concurrency fit preserving A costs 3,245,685,110 on B, while preserving B costs 2,634,086,998 on A. The zero-date order precedes even the earliest possible purchase. The rounded variant gives the same four comparisons and the same life success. On the rectangle seven potentially informative fee entries round to ties. Neither observed fit has a rounded tie at positive cost. Thus the ability to identify the receipt is only useful together with the decision preceding its disclosure.

## Sharpness

At a public state keep date, outage availability or committed name, expiry credits, and both remaining spending credits. First compute the separate optimal pair by minimizing its coordinates independently at each private decision and maximizing at each adverse answer. Then, up to disclosure, pass the remaining A threshold $v$ and minimize B. A stop at date $i$ contributes the negative intact benchmark, plus the early order if a pending service was ordered. On serving, debit posted and actual costs from their respective credits and pass $v$ less the posted loss. At a public answer require every continuation. Choices that precede that answer must stay fixed.

Upon disclosure an independent pair is usable exactly if its A component fits the residual threshold. At a purchase this check comes **after** paying. In particular already buying a replacement quote cannot be undone for one receipt. A node below the separate A optimum is impossible. At all other common choices take the smallest B value from feasible children. This backward induction proves both attainability and the lower bound. The reverse check exchanges premium coordinates while preserving both budget equations. The computation uses the [same safe credit reductions](campaign60_movement_display.md#computing-sharp-endpoints), exact half-nanoseconds, and monotonicity only between proved equal endpoints.

For a concrete conflict, recompute both feasibility bits, early and late, along with separate feasibility. At an earlier choice follow an early success. Every such choice must fail late if its parent does. At an adverse node take a late failure, which must be an early success. At the separating decision list the feasible actions for each known receipt. They must be disjoint or the later disclosure would work on this branch too. In the archived path, early orders use $100m+10p+j$ for installed mask $m$, pending indicator $p$ and next committed name $j$ (zero when absent). Outage and expiry flags are one when active. The final value $-1$ marks the separating choice. The test file independently enumerates the attainable pairs at the last date under six disclosure contracts and three blackout modes.

The original [local tie and global price intervals](campaign60_movement_display.md#local-and-global-optima) remain separate. All 16 no-notice endpoints per model are checked against the solvent global lower endpoints. The unfiltered column is retained only as a control. In particular the 627.956279 and 622.846271 ms upper bills in the earlier two skew fits are insolvent extrapolations. They do not measure an incurred loss.
