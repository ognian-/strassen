# Campaign LVI · Which extra reading minimizes the integer inverse?

[Window prices](campaign56_windowpairs.md) · [Bin prices](campaign56_binpairs.md) · [Prior commitment](fiftysix/measurement_protocol.md) · [Panel](fiftysix/readback.py) · [Exact prices](../artifacts/campaign56/readback.json) · [Tests](../test_composition56_readback.py)

For each of five fixed square instruments the same **unique** extra reading minimizes two different full coefficient prices. On the frozen 1,430-reading itinerary it reduces the original price by a factor above 24. Buying the most expensive missing row instead increases the price on all five instruments, even selecting only among eligible single additions. The choice of address was exploratory.

## Scope of the minimum

Retain the LV square and its measurement units. Buy one new physical reading. It is eligible if the extended rows span the whole integral dual. Price the largest absolute integer coefficient across all outputs, including coefficients on old measurements. Each output gets its own linear combination of the paid readings. The **population** outputs are all coordinates on the primitive noncrossing basis. The **catalogue** outputs are all possible actual readings in that experiment, normalized and modulo complement for windows. In particular signs, scalar normalization and all lower marginals have the [same interpretation as in LV](campaign55_eightorders.md#exact-schedules). Changing the original square, mixing proposed purchases or changing its normalization is outside the minimization.

| Base | Eligible addresses | Optimal address | Population cap relative to LV | Catalogue cap relative to LV | Digits in optimal population cap |
|---|---:|---:|---:|---:|---:|
| Eight open |4,853|639|0.129065|0.128956|72|
| Eight frozen |3,632|12,903|0.040768|0.040771|58|
| Six bin |56|234|0.462107|0.467707|46|
| Seven bin |37|474|0.551281|0.550929|234|
| Eight bin |315|1,750|0.246170|0.246935|984|

Ratios are rounded. The archive gives full integers, maximizing output positions and signed coefficients in both bases. The absolute prices are still large. Address counts for bins use the [ordered diagonal families](campaign56_binpairs.md#acquiring-a-real-bin).

## Exact certificate without a dense large integer inverse

Let $A$ be the original square, $d=|\det A|$ and $w$ the LV extra row. Its primitive relation is $yA=dw$. All $d$ and the physical catalogues are checked by the window and bin experiments. In each case some $y_j$ is a unit modulo $d$. Thus $w$ generates the order-$d$ quotient by the rows of $A$. For a requested row $v$ all restorations have coefficient vector
$$
     \left(vA^{-1}-x\,y/d,\ x\right),\qquad
     x\equiv z(v)=(dvA^{-1})_j/y_j \pmod d .
$$
Indeed writing the vector in the old basis gives the necessary congruence, and generation plus uniqueness modulo $d$ proves sufficiency. A fresh row $u$ generates exactly when $\gcd(z(u),d)=1$. Its new residues are $z(v)/z(u)$ modulo $d$. The same formulas hold with $y$ replaced by $duA^{-1}$.

Use the induced column-sum norm. For $s=2^{27}$ form an integer trial inverse $Q$ by rounding $sA^{-1}$. Verify the residual $R=AQ-sI$ with $r=\|R\|_1<s$ by exact products. Then
$$
 \frac{\|vQ\|_\infty}{s+r}\le\|vA^{-1}\|_\infty
 \le\frac{\|vQ\|_\infty}{s-r}
 \le h\|v\|_\infty,\qquad h=1+\left\lfloor\frac{\|Q\|_1}{s-r}\right\rfloor.
$$
Only the checked inequalities matter. For catalogue screening evaluate $VQ$ in 18-bit pieces. With $K$ the maximum target entry magnitude, the panel verifies $hK\le2^{40}$.

For a proposed generator $u$, let $Z$ be the largest least-absolute residue required by any target and put $J=\max(1,\|uA^{-1}\|_\infty)$. Its price lies in
$$
                        J Z\ \pm\ h K .
$$
For the lower bound take the target with that residue. Every legal coefficient on $u$ has magnitude at least $Z$. Use a largest entry of $(uA^{-1},-1)$ and the reverse triangle inequality. Taking centered representatives for every target gives the upper bound. The two bounds on $J$ from $Q$ suffice to isolate a unique winner in every case. The search stops reading a candidate's residues only when the running lower bound already exceeds an attained upper bound. A nonunit $z(u)$ is counted as a failure of generation before this comparison.

**Sharp endpoints.** For both LV and the winner, let $j_*$ maximize $|y_{j_*}|$. Lift the corresponding column of $dA^{-1}$ by the [exact integer relation check](fiftyfive/_oddminor.py) on the transpose. For every $v$ compare the actual coefficient at that address for $x=z(v)$ and $x=z(v)-d$ with $0\le z(v)<d$, using the appropriate generator. Keep the smaller absolute coefficient. Let $P$ be the maximum of these minima and $X$ the largest absolute chosen $x$. Two final inequalities are checked,
$$
 |y_{j_*}|-hK>P,\qquad hKd+X\max(d,\max_{j\ne j_*}|y_j|)\le Pd .
$$
The first excludes all further representatives and the second controls every other entry including the extra reading. Thus $P$ is the exact achieved global cap. The test on a small signed example also minimizes over complete inverses by direct substitution. This technique prices the whole inverse using a few exact columns.

## Motion and the failure of the largest-entry rule

There is a separate fee to reach the minimizing measurement. From the last checkpoint of the original rational schedule append 13 moves in either case. The open word is `4328cba9edcba`, the frozen one `0143298ba9cba`. Both observe the new address at phase 11 with the zero-based rotation used by the panel. For a round trip from an existing checkpoint, both need only two moves out and two back. At open checkpoint 45 use `08` and at frozen checkpoint 82 use `9a`, with phases 1 and 11. Pay one extra reading at the visited order and one additional measurement checkpoint, then retrace the detour. The checkpoint indices start at zero. These minima hold for the specified departure and return rules. For each phase align the binary membership string with its target half by stable adjacent exchanges. Each matched occurrence has to travel at least that distance and stable sorting attains the sum for the ones. In the frozen case counts on both halves must agree first. Enumerate all phases and permitted departures. The search does not charge a movement price to a fixed diagonal bin.

If the final LV batch may gain **only one** adjacent step at a new root, open step 9 instead of 1 reduces the population cap to about 0.599238 times its old value while retaining the same checkpoint count. Frozen step b remains the only eligible one. These are all extensions of the actual final batches under the distinct-root rule.

A complementary experiment chooses the most costly new reading on the LV inverse among the eligible ones. Open mask 6,507 requires 12 moves from the old last checkpoint, frozen mask 3,485 requires nine. For each, the signed population $H(dA^{-1})_{:,j_*}$ on the original middle addresses uses the noncrossing-product table $H$. Its positive and negative parts have equal total and identical seven-marginals. Predict each new phase by the population entry at its last half. The panel verifies all 16 by summing the actual positive shortcut representatives, with the public factor $4^7$. The raw binary-address control and the total vanish. This realizes the coordinate controlling the coefficient bound even though the populations are too large to list with multiplicity.

Replacing the LV supplement by that costly target increases the full population price by factors about 1.93 and 3.63. For the six-, seven- and eight-pair bins the analogous factors are 1.28, 2.84 and 4.95. At six bins the absolute worst target 174 even leaves index three, so the eligible comparison uses 171. At seven and eight use 456 and 1,515. The obstruction is the changed residues of **all** the other outputs. The next question is whether revising the square and then selecting an extra can simultaneously lower the cap and the movement charge.
