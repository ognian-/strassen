# Repricing a 1,430-dimensional integral inverse after an exchange

[Question](fiftyseven/revise.md) · [Earlier schedule](campaign55_eightorders.md) · [Previous readback](campaign56_readback.md) · [Projection and cost](fiftyseven/_rebuilt.py) · [Receipts](../artifacts/campaign57/rebuilt.json) · [Construction](fiftyseven/rebuilt.py)

Retire the slot of the smallest coprime minor of LVI, install the LV extra, and optimize **one more** reading with these 1,430 readings fixed. Impose integer recovery for all primitive population coordinates. Ask separately for the least possible largest coefficient across those coordinates and across all physical addresses. Then total the least absolute sums on each winning design. A single address wins both peak questions on each receiver.

| Receiver | Replace by | Retire | Eligible new addresses | Winner | Peak gain over buying the retired reading back, population / catalogue |
|---|---:|---:|---:|---:|---:|
|Open|16862|9999|4917|21198|1679.75 / 1682.63|
|Frozen|3870|17591|2236|18930|56.93 / 56.83|
|Physical bins|746|395|302|1749|1650.38 / 1650.52|

The previous preferred addition still generates the lattice on open (639) and bins (1750). On frozen its index becomes **two** (12903). For windows the labels are canonical modulo complement. In particular slot 339 carried 47944, with representative 17591. Here complement preserves sign because the half size is even.

## Projection through the old square

With $A,d,Y(v)$ as in the [exchange proof](campaign57_binthree.md), write $w$ for the installed LV row and $j$ for the retired slot. Put $R=A$ with this row replaced, $a=Y(w)_j$, $D=|a|$. We have $\gcd(d,D)=1$. Modulo $D$ the homomorphism
\[
                        Z(v)=d^{-1}Y(v)_j
\]
kills the rows of $R$ and sends the retired row to one. The index is $D$ by expansion, hence this identifies the entire quotient. A supplementary $u$ works precisely for $Z(u)$ a unit. The possible coefficients on $u$ for target $v$ are $x\equiv Z(v)/Z(u)\pmod D$, with the other coefficients $(v-xu)R^{-1}$.

We need only certain projections of $DR^{-1}$, even when $D$ is even. For each requested row the $j$-th entry of $DvR^{-1}$ equals $\operatorname{sign}(a)Y(v)_j$. The entries away from $j$ are
\[
 \operatorname{sign}(a)\frac{aY(v)_k-Y(v)_jY(w)_k}{d}.
\]
The dual calculation against a column $c$ uses $a(dA^{-1}c)+(dc_j-Y(w)c)(dA^{-1}e_j)$ times $\operatorname{sign}(a)/d$. Thus the large integer lifts all use the original odd determinant. Exact divisions are checked.

## Screening and exact total

Let $Q$ be an integer trial for $sR^{-1}$, $E=RQ-sI$, $e=\|E\|_1<s$ using maximum absolute column sum. Certify the residual in integers, splitting $Q$ at 18 bits to keep each product exact. Then
\[
 \frac{\|uQ\|_\infty}{s+e}\le\|uR^{-1}\|_\infty
 \le\frac{\|uQ\|_\infty}{s-e},\qquad
 \|vR^{-1}\|_\infty\le\frac{\|v\|_\infty\|Q\|_1}{s-e}.
\]
These follow by multiplying by $sI+E$ and taking the reverse and forward triangle inequalities. Use the last bound rounded up to a common guard $H$. For each purchase let $M$ be the maximum absolute centered $x$ over the requested family. The peak over the family is within $H$ of $M\max(1,\|uR^{-1}\|_\infty)$. A partial maximum already gives a valid lower bound. Keep every lower bound overlapping the least upper bound. The floating trial affects the work and supplies no decision by itself.

For survivors, write $g=DuR^{-1}$. The term $-xg/D$ determines every nonzero-coordinate sign whenever $|x|\min_{g_i\ne0}|g_i|>DH$. A gap above $2DH/|x|$ in the two largest magnitudes, including $D$ for the last observation, also settles the maximizing position. Request a column for the largest entry, one for the signed sum against $\operatorname{sign}(g)$, and each zero column individually. These suffice for **both** prices. Short rows use direct integral reconstruction, accepting a rounded guess only after multiplication back. Other representatives have magnitude at least $D-|x|$. Check their lower bounds
\[
 \frac{D-|x|}{D}\max(D,\|g\|_\infty)-H,\qquad
 \frac{D-|x|}{D}(D+\|g\|_1)-1430H
\]
against both attained costs. The installed observations themselves cost one. The [archive](../artifacts/campaign57/rebuilt.json) retains all comparisons, including the number of short rows and the exact totals.

| Winner | Population peak | Population sum | Catalogue peak | Catalogue sum | Most expensive address requested |
|---:|---:|---:|---:|---:|---:|
|21198|$1.48429\,10^{69}$|$2.27210\,10^{74}$|$1.48402\,10^{69}$|$8.31977\,10^{74}$|14550|
|18930|$3.39822\,10^{57}$|$2.27607\,10^{62}$|$3.40384\,10^{57}$|$8.01733\,10^{62}$|27084|
|1749|$5.53910\,10^{980}$|$1.02999\,10^{986}$|$5.52719\,10^{980}$|$2.45235\,10^{985}$|1523|

## Physical realization

The forecast of two outward swaps fails twice. At checkpoint 162 use `465` with phase 6 and return by `564` on open. At checkpoint 45 use `2` with phase 11 and return by `2` on frozen. Those outward lengths three and one are minimal over the revised checkpoints. Including return the totals are 1,429 and 1,425 swaps. Both use a physical additional stop. On each trial bubble the designated half-window to the chosen cyclic phase by adjacent swaps of unlike bits. Matching equal bits in their original order is optimal since crossing equal bits can be deleted. In the frozen case require the correct half counts before moving and never cross gate 7.

Test the actual peak column of $DR^{-1}$ at address 6641 or 8446. Expand it on all signed primitive rows of the physical population. Its total and every lower marginal vanish, so the positive and negative parts are equal-size nonnegative populations agreeing on those marginals. Their masses are about $1.259\,10^{76}$ and $8.465\,10^{63}$ respectively. On the revised square they differ by $D$ at just the chosen address. At the new stop the raw linear reading has zero difference. The offset reading has difference $4^7$ times the signed response at the new address, in absolute value about $4.865\,10^{73}$ or $1.116\,10^{62}$. The open winner also has one zero minor, so losing a particular observation destroys even rational rank. None of the three winning frames has a unit minor.

## Lose the winner and prohibit a repeat

[Replacement programme](fiftyseven/replacing.py) · [All receipts](../artifacts/campaign57/replacing.json) · [Distance and price controls](../test_composition57_rebuilt.py)

Retain $R$, lose the last purchased reading and prohibit purchasing it again. Keep the condition of full integer generation even when charging only for that particular lost scalar. This separates the decision about one target from the service guarantee on the others. Now all three scalar optima disagree with both whole optima.

| Receiver | Radius | Eligible | Best for lost scalar | Best for both full lists |
|---|---:|---:|---|---|
|Open|0|1|9999|9999|
||1|1031|15960|12666|
||2|2859|15960|3309|
||3|4206|15960|3309|
||any|4916|15960|3309|
|Frozen|0|1|17591|17591|
||1|409|3483|3483|
||2|1191|29475, 29507|30113|
||3|1795|29475, 29481, 29507|30113|
||any|2235|29475, 29481, 29507|30113|
|Bins|any|301|1712|1616|

Radius measures swaps out from a revised checkpoint. The same number are charged on return. Compute the distance to the set of sixteen possible target positions by breadth-first search in the binary half-mask graph with or without the frozen gate. Relabel every revised order and minimize over checkpoints. This checks the direct ordered matching calculation on the winning addresses. At radius zero the retired measurement remains physically available even though it is outside the chosen square.

For the lost scalar try $x$ and $x-D$ with $0\le x<D$ satisfying the quotient equation. Further translates have magnitude at least $D$. Bound their cost below by $\max(D,\|g\|_\infty)-\|vR^{-1}\|_\infty$ and verify strict separation. For a full list compute the peak on the largest $g$ column and use the second-largest magnitude together with the common guard to bound all remaining positions. Check the other translates by the same separation as before. The records specify the maximizing target and charged slot of each full inverse. The three scalar prices on frozen tie exactly, even though 29481 needs one extra outward move.

| Receiver | Scalar peak at best scalar purchase | Full population peak at best whole purchase | Population penalty for scalar choice | Scalar penalty for whole choice |
|---|---:|---:|---:|---:|
|Open|$2.009\,10^{66}$|$1.912\,10^{69}$|1662.86|204.97|
|Frozen|$2.259\,10^{55}$|$6.022\,10^{57}$|4.56|186.95|
|Bins|$7.134\,10^{980}$|$1.536\,10^{982}$|3.60|10.58|

The penalties compare purchases on the **same request**. Two outward moves already attain every unconstrained minimum, including a scalar winner on frozen. The two-move forecast thus applies to replacing the winning supplement, while the initial installation on open genuinely needs three.
