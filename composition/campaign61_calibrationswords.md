# Restore an arithmetic price before the space stops growing

[Forecast](sixtyone/calibrations.md#before-varying-the-two-physical-masks-and-the-missing-matrix-list) · [Enumeration](sixtyone/calibrationswords.py) · [Physical addresses and purchases](../artifacts/campaign61/calibrationswords.json) · [Checks](../test_composition61_calibrationsgold.py)

Return to [the pooled golden service](campaign60_calibrationssupport.md). A simple tensor of four rational or integral linear readings is one branch. Each site first multiplies its own entries across the visits in $\mathbb Q[\varphi]$, $\varphi^2=\varphi+1$. The sum of the branches must agree with $h\pi$ on every allowed product of physical rows, where $\pi$ multiplies the four sites and $h$ is nonzero. The targets are rational there. Commit to one sum across the possible histories before learning which occurred.

A common **rational** answer already costs four on a two-visit space of dimension fourteen. Using one further diagonal visit gives the same space with each individual history costing just two. An odd integral price of six is restored with four possible histories, each costing at most five. No individual row space in that experiment has reached its final dimension. The distinction between *individual* and *common* dimensions matters for what the binary test can establish.

## Order is a control

Use $A,B,C,D$ for the four previous masks $(63,63),(63,95),(95,63),(95,95)$. On a different visit restrict each side to one label, giving the single diagonal physical row at
$$
             d_0=(0,0),\qquad d_1=(0,1),\qquad d_2=(0,3)
$$
in label notation, not bit-mask notation. For example $d_2$ uses masks $(1,8)$. Reversing any two visits has exactly the same price and space by commutativity. Changing which different masks occur can have a large effect.

The three rows are independent, involve only legs one and three, and span the width-three space of the mask $(31,31)$. For instance $d_0$ is $(3-\varphi)\otimes(2+\varphi)$ there. Each maps to five under multiplication. Their two-by-two determinants are $0,0,50$ respectively. The third is a useful control. Invertibility in the pooled algebra need not give a separate inverse on each leg. All three are units in the rational algebra by the [physical diagonal check](sixty/calibrationssupport.py), so the dimensions stay 8, 10, 10 and 12 on each separate diagonal. Appending a further visit to the same broad mask as the first one gives dimension fifteen individually by the old square calculation.

There is an alternative realization using only the two simple diagonals. Take $d_0^2,d_0d_1,d_1^2$. The archive checks their span is exactly the same three-space. Each of these rows, and either of the first two individual diagonals, is invertible separately on each leg. Hence under each such displacement the [single-mask prices](campaign60_calibrationssupport.md#lower-prices-from-a-smaller-physical-support) return unchanged over the rationals. A costs two and B, C, D each cost three. Thus the rational price on the three-history union below rises from two to four for A with these doubled diagonals. This argument alone gives no integral price when five is not a unit and no separate rational price at $d_2$.

## Hide only the diagonal choice

For any fixed broad mask $F$ allow all three histories $F d_j$. This has the same span as $F$ followed by $(31,31)$. The exact prices are

| $F$ | Dimension | $(a,b)$ | Rational or even integral | Odd integral |
|---|---:|---|---:|---:|
| A |14|1,2|4|4|
| B |14|0,1|4|5|
| C |14|2,3|4|5|
| D |14|3,5|4|4|

Indeed the two arbitrary coordinates of a solution are the old field parameter $r$ and an extra parameter $u$. In the order of the second and fourth legs the four blocks on the first and third are
$$
 \begin{pmatrix}P&Q\\Q&P+Q+uW\end{pmatrix},\qquad
 P=\begin{pmatrix}h&r\\r&h+r\end{pmatrix},
 \quad Q=\begin{pmatrix}r&h+r\\h+r&h+2r\end{pmatrix},
 \quad W=\begin{pmatrix}a&b\\b&a+b\end{pmatrix}.
$$
The second annihilator lies entirely at block 11. The checks annihilate every product on a basis and verify dimension fourteen, so these exhaust the freedom. The determinant of $W$ is a unit. Since $QP^{-1}Q=P+Q$, every $u\ne0$ has matrix rank four. At $u=0$ the [full pencil](campaign59_gocstep.md#upper-and-lower-prices) needs four rationally and supplies four at every even multiplier. At odd multiplier, the archived branch lists at multiplier one give the upper prices. The D witness comes from the A witness by multiplying the **first** input by $\varphi^2$. This sends $(a,b)$ to $(a+b,a+2b)$ and preserves $h=1$ since $r=0$ in that solution. The parity calculation on a saturated basis as in [LX](campaign60_calibrationssupport.md#how-to-build-the-upper-prices) gives matching lower bounds.

Thus even a known collection of three diagonal labels can hide enough context that distinguishing the two projected end coefficients acquires the full rational price a visit early. The four exceptional matrices are field multiples with values on $1,\varphi$ equal to the displayed pairs. They encode successive steps of the same Fibonacci recurrence with different offsets.

## When six returns

With possible histories
$$
                  A d_0,\quad A d_1,\quad A d_2,\quad B d_0
$$
the joint dimension is fifteen. No one history reaches even thirteen, and the preceding lists give integral odd upper bounds four or five individually. The joint price is exactly six for every odd multiplier. The [archive](../artifacts/campaign61/calibrationswords.json) checks every subfamily of these four, as well as the dimension census over all twelve two-visit choices. No triple among the twelve spans fifteen. Of the 495 four-subsets, 475 do. This concerns restoration of **the entire space**.

In fact the modulus-two lower test for six cannot disclose a strictly earlier restoration at any proper rational subspace of the full golden obligation. Enumerate the 81 nonzero binary simple tensors in four binary legs. After one through five sums, retaining shorter sums, the cumulative counts are
$$
                  82,\ 2350,\ 24094,\ 61624,\ 65512.
$$
Only 24 of 65,536 tensors are absent. Identify a tensor with the integer mask having its first entry in the low bit, using the product order of the four leg bases. The two full-space answers are $a=32489$ and $a\mathbin{\mathrm{xor}}b$ for $b=38782$, the second field coefficient. Exactly those two members of the 24 have their partner under addition of $b$ also absent. The full annihilator has an integral primitive generator with this reduction. On a smaller saturated space the affine set of binary answers contains at least four points and is still closed under addition of $b$. Some member therefore costs at most five. An arithmetic obstruction to lifting those shorter sums could still differ from the binary test.

**Return.** The cross readings for [two conjugate copies](campaign61_calibrationsconjugates.md) depend on the order in which the five-cycle is presented, even though the direction of traversal may be reversed. Here changing the order of visits alone cannot matter. Varying one diagonal **label** suffices. For the next transfer determine whether a price of six at odd multiplier can occur below full width through an integral lifting obstruction, keeping the even four-term answer and the binary bound as controls. The 21 added purchases with one or both operand maps moving concern the separate recursive matrix experiment.
