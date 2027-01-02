# Actual contacts on the 358 residuals and the price of an erased coefficient

[Forecast](campaign66_product_forecast.md) · [Contacts](sixtysix/scroll_contacts.py) · [Unit ranks](../artifacts/campaign66/scroll_contacts.json) · [Six slots](sixtysix/scroll_slots.py) · [Nullities](../artifacts/campaign66/scroll_slots.json)

## The residual contact experiment

Use the [same three windows and ten projected surfaces](campaign65_scroll_pivots.md#a-residual-restriction-which-can-be-computed-completely) at 358, 358 and 359. Fix **one** of the ten surfaces. Read the coefficients $a,b$ after reduction modulo its retained quadratic in $w$, on the eight length-nine intersections with the other projection labels. Take their open parts where all five $y_i$ are nonzero. The result is:

* These values are freely specifiable, **even after** fixing all the first boundary jets at all ten surfaces to any attainable data and fixing any choice of the remaining $r=1$ coefficients.
* Already the $r\ge2$ coefficients do it. Thus the local observations do not decide whether the remaining $r=1$ combinations can survive a simultaneous solution. Reading *all* contacts incident to one label can still miss the obstruction from shared coefficients.
* The contact count is 72 per coefficient at every surface with all unit tests passed, at least 71 on the other surfaces in this design as explained below. The statement concerns the restrictions on that surface, not 1,440 independent scalars for the ten surfaces. On a common physical intersection the two images must agree.

Here is a direct proof on the actual source columns. Put $Q=(\prod_{i<5}y_i)^2$. In degree 17 use multipliers $Q$ and $Q/y_0$ for the slots $h=0,1$. In degree 18 use $y_0 Q$ and $Q$. Multiply each by arbitrary degree-seven forms with individual exponents at most four, then by $w^h$. All such terms have $r\ge2$ and clear the prescribed Laurent bounds. Indeed $Q$ adds 22 in every coordinate. A degree-seven term costs at most $4\cdot8+3\cdot2=38$ in any coordinate. Dividing by $y_0$ costs at most 16, allowed since $34+22\ge38+16$. Multiplication by $y_0$ costs at most eight, covered by $31+22$. The $w$ term never costs on these five coordinates. The two retained slots independently change $a$ and $b$.

The truncated degree-seven forms already span the entire restriction of degree seven. Each pure square $y_i^2$ can be reduced using a defining minor on that surface with a nonzero such coefficient. This is checked at 331, and diagonal shifts preserve it. For an exponent at least five the sum outside this axis is at most two, so reduction strictly lowers the maximum while keeping all other exponents at most four. By [the simultaneous rank 87](campaign61_traces_paired.md#the-remaining-relations-really-are-independent), degree seven interpolates the eight finite intersections and the five length-three cuts. The displayed multipliers are units on the chosen open parts. This proves the claimed freedom.

The checker computes multiplication ranks for the five individual coordinates on the old finite algebras. For the untransposed stocks all relevant nine-dimensional ranks are full except possibly the $y_4$ slot at relative shift 7 from plus to minus and its inverse. Each such case has rank eight at 331. A deficient specialized rank only bounds the dimension of the quotient by that coordinate upstairs, and **does not** bound the length of its entire primary component without an additional argument. For a conservative bound from full units alone one may therefore use **63** values per slot at an affected surface (seven intact intersections), and 72 elsewhere. The ninth power still has rank eight at 331 in both exceptions. The ninth power kills the full primary part at zero in any length-nine algebra. Its image therefore has length at least eight over characteristic zero, giving the stronger 71.

## A reverse use of the contacts at 396

For the untransposed plus stock take the [1,110 monomials at 396](campaign61_scroll_support.md#three-upper-bounds-and-two-failed-counts), $W^\alpha$ of degree twelve with $2\alpha_i+\alpha_{i-1}\ge2$ for all five positions. After dividing by $Q$ their restrictions are in $H_{26}$ of dimension 1,080. In fact there are **at least 75** independent kernel directions here.

Write $D$ for the diagonal order-eleven action preserving every $W_i$. On the plus projection $S$ take the ten schemes $S\cap D^jS$ of length nine each. By the [original finite interpolation](campaign61_traces.md#the-finite-interpolation-certificate-on-the-projected-surface) they are disjoint, and the 90 values are independent in degree eight, hence in degree 26 by a nonvanishing linear multiplier. All the coordinates are units on all ten schemes by the present test. Pair the $j$ and $-j$ schemes by $D^{-j}$. Since the $W$'s are preserved and $Q$ transforms by a scalar, these 90 values of the divided forms must occur in matched pairs with fixed ratios, in the corresponding trivializations. This cuts the target by 45 independent scalar conditions. Thus $1110-1080+45=75$ is guaranteed.

This is a robustness result about **available coefficients**. Delete any 74 individual monomials before choosing a relation and some nonzero degree-396 equation still works. Each is a genuine section on $X$ since it omits the last variable upstairs. The earlier degree-eleven injectivity remains the sharp lower check on the full physical union. In the reverse direction, transporting the [forced last coefficient of a nonlinear unit](campaign65_horizons_bank.md#an-individual-missing-coordinate-is-fatal) as a prediction of vulnerability here fails. Nonlinear Walsh lifting requires an odd unit with prescribed row parities. The paired geometric restrictions leave a linear kernel with substantial redundancy. Conversely the paired calculation predicts counting free directions only *after* enforcing the relation between the two readouts. In the Walsh example parity of the seven prescribed derivatives is exactly the missing comparison that cannot be inferred by solving each row in isolation.

## The six multipliers with unrelated omissions

At 395 keep the [virtual exponents of LXV](campaign65_scroll_modes.md#the-exact-answer-within-one-triple) whenever all six $b+B_0-B_i$ fit the cap and $|b|=98$. Here the $B_i$ are the Laurent exponents of the six coordinates $Y_i$. For the two tested address differences $d=1,3$ set
\[
 c_i=\xi^{d\delta_i},\qquad \delta=(0,6,27,18,3,13).
\]
Changing all signs swaps the two unknowns up to the common character normalization. The required simultaneous test, allowing every slot the entire $E_9$, is
\[
             P_i=Y_i(U+c_i V)\in E_9,\qquad 0\le i<6.
\]
We retain **both** unknowns. They are rational sections of degree 26 initially. At each prime divisor at least five of the $Y_i$ are units in a regular trivialization, by [the coordinate-divisor test](campaign65_scroll_modes.md#use-all-modes-to-find-a-divisor-then-read-four). Any two such slopes differ. Solving there and using smoothness gives regularity. Equivalently, on the dense open specify $P_0,P_1$ and demand
\[
 (c_1-c_i)(Y_i/Y_0)P_0+(c_i-c_0)(Y_i/Y_1)P_1\in E_9,\qquad i=2,3,4,5.
\]

Use 1,200 fixed chart points of the [earlier design](sixtythree/scroll_modes.py), retaining the 1,194 with the two denominators nonzero. At 331 the evaluation matrix for $E_9$ has independent 715 columns. Apply its left annihilator to each condition and reduce the first two blocks on the 1,430 input columns before adding the last two. The last coordinate's omitted nonzero scale does not change a membership condition. These nullities are **upper bounds in characteristic zero**, since every rank pivots on the original membership system including the independent right-hand coefficients.

| Missing difference | 0123 | 01234 | 01235 | 012345 |
|---|---:|---:|---:|---:|
|1|521|264|250|87|
|3|521|264|249|86|

The prediction of a zero residual was too strong for this finite comparison. Sharing the two amplitudes does substantially narrow the space. The surviving columns are insufficient for a positive conclusion. They have not passed every other mode, the original restrictions hidden by using virtual exponents, or a characteristic-zero kernel check. The interval for different projected omissions remains 378–396. The next comparison is to restrict these two residual spaces by the actual wraps in each block. The repeated-projection equality at 396 and the free-representative integral upper at 359 use different support demands.
