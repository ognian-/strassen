# When one high coefficient bound cannot be attained

[Questions](fiftyseven/switches.md) · [Earlier lower bound](campaign56_switchdegree.md#best-complete-schedules) · [Menus and replay](fiftyseven/markcarry.py) · [Two-direction search](fiftyseven/_markcarry.cpp) · [Receipts](../artifacts/campaign57/markcarry.json) · [Independent full-column tests](../test_composition57_switches.py)

The earlier lower bound is attained through 17. **It fails at 20, and on five infinite arithmetic progressions.** Even optimizing the two directions separately cannot meet it there. The phenomenon concerns the same calibrated fractional log, with order and sign of both marks chosen for each switch and all words required to be distinguishable. Normalizing the whole report by a chosen unit or paying for an extra bit changes the question.

## A bounded, periodic initial test

Write $W_t$ for the LVI menu of odd residues at the $t$-th tail. The lower bound on both Boolean degrees is $k-d(k)$ where
\[
 d(k)=\min\left(k-1,\min_{i<k}\{i+\max_{w\in W_{k-i}}v_2(w-1)\}\right).
\]
Use infinite valuation at one. With $u_j$ the trace sequence and $\alpha$ the unit root of $T^2-T+4$, the two-root formula gives
\[
 W_t=\{\pm(\alpha^t-2^g\alpha^{t-g})\bmod 2^t : 1\le g\le t\}.
\]
Indeed the other root has valuation two, so its contribution after the shift has order $2t-g\ge t$. A menu required only modulo $2^h$ for $h\le t$ needs gaps only through $h$. This is an equality of available projected marks. It does not merely enlarge the feasible set.

For $t\equiv1\bmod4$, $t\ge5$, use $\alpha\equiv13\bmod16$. At gap two the better sign gives $9\bmod16$, and no gap gives $1\bmod16$. Thus the maximum valuation there is three. For every $k\ge8$ such a tail occurs within the first four slots, so $d\le6$. It suffices to inspect the first six terms modulo $2^{6-i}$. The powers of $\alpha$ have period dividing sixteen modulo 64. Consequently, starting at **six**, the values $d(k)$ in order of residue $0,\ldots,15$ are
\[
             (5,3,4,5,6,3,4,4,\quad 5,3,4,5,5,3,4,4).
\]
For the start at six one checks six and seven separately.

## Check a bounded face, lift the exclusion forever

A proposed cap $k-d$ forces every scaled weight $2^iw_i$ to agree with $2^i$ through the low $d$ bits. Otherwise the earlier bound on that particular tail defeats it. Check each subsequent bit $h=d,\ldots,k-1$ against degree $h+1-d$. This is necessary because high monomials propagate by adjoining the next variable, and sufficient by the final length. More explicitly the next forward carry as a function of $x_h$ has first difference the previous carry plus a constant. For the inverse, writing $x_h=y_h$ plus the previous carry on recovered lower inputs gives the same first-difference identity in $y_h$. The constant is the second bit of $w_h$. These statements follow by adding the odd multiple of $2^h$ on the two faces. This also proves that, once bit $h-1$ passes, only the faces $x_{h-1}=0$ and $y_{h-1}=0$ need checking at $h$.

Reduce the scaled weights modulo $2^h$. This can change the new bit only by a linear combination of inputs. In inverse coordinates the same inputs are the lower inverse bits, already within budget. For $x_{h-1}=0$, write $z$ for the sum on $h-1$ free low bits. The forward face is bit $h$ of $z$. The inverse face, indexed instead by $z\bmod 2^{h-1}$, is this bit XOR bit $h-1$ of $z$. Indeed the low permutation is bijective and an extra $2^{h-1}$ is added exactly when the latter bit is one. The program checks parity and the first omissions, then the remaining coefficients by binary differences. It extends every surviving tuple by one bit in all ways permitted by the menus. Duplicates at a given precision have identical possible continuations because the choices at different slots are independent.

At $k=20$, $d=6$, the numbers reaching and passing that test are as follows for either direction or both.

| $h$ | Reached | Passed |
|---:|---:|---:|
|6|1|1|
|7|8|8|
|8|48|8|
|9|96|8|
|10|72|48|
|11|744|0|

Only the menus modulo $2^{11-i}$ have been used for the last exclusion. Hence the same test repeats for $k$ modulo $2^9$ by the unit-root formula. The complete comparison on all 32 residues with $d=6$ at sufficiently large $k$ excludes exactly
\[
           k\bmod128\in\{4,20,36,84,100\},\qquad k\ge20 .
\]
In each one **both degrees are at least $k-5$**. On the other three residues the twelve-bit test has a shared survivor. This last assertion concerns just the truncated problem. Further trials at bit 13 are stored with their own stop flags, and a stopped prefix does not exclude anything.


## Further full-length choices

The [main archive](../artifacts/campaign57/markcarry.json) verifies the actual two-way degrees from literal signed marks at 18, 19, 20. The [longer replay](fiftyseven/twomore.py) adds [21 and 22](../artifacts/campaign57/twomore.json). The search used capped expansions in low-residue order, then shuffled candidate orders for additional upper bounds. The final claims use the saved choices and recompute both full transformations. A failed cap does not raise a lower bound.

| Length | Lower after the face test | Achieved jointly |
|---:|---:|---:|
|18|14|14|
|19|14|15|
|20|15|16|
|21|18|18|
|22|18|18|

Thus failure at 20 does not indicate a permanent change beyond some length. The remaining one-degree gaps here concern the optimum, not the exclusion of the former bound at 20.
