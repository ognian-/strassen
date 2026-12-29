# Buying one log bit and choosing the entire mark schedule

[Earlier measure on legal reports](campaign56_switchdegree.md#one-additional-bit) · [Raw schedule obstruction](campaign57_markcarry.md) · [Choices and direct log replay](fiftyseven/marktails.py) · [Census](fiftyseven/_marktails.cpp) · [Data](../artifacts/campaign57/marktails.json) · [Literal checks](../test_composition57_switches.py)

The sharp minimum inverse degree with the extra parity observation is one through four switches, two at five and six, three at seven and eight, **four at nine**. At nine the consecutive choice costs five. The best complete schedule on the fractional grid alone costs six. The baseline uses the measured log relative to the all-minus reference. The parity adds a bit to that log, with the original largest exponent still $k$. A shifted list with an exponent $k+1$ spends a different resource.

## Why entire subtrees can be rejected

At length $t$ let $Y(x)$ be the sum of $2^iw_i x_i$ modulo $2^{t+1}$. The allowed weights on the new first coordinate are the distinct elements
\[
  w=\pm(2^{t-r}u_r-u_t)\pmod {2^{t+1}},\quad 0\le r<t .
\]
The complete schedule classification on the low $t$ bits still applies. The two signs can now differ even if they agree on the fractional reading. Use the actual traces since a unit approximation at one fewer bit need not lift.

Fixing the new low switch to zero leaves the old paid report after dropping an identically zero bit. Fixing it to one instead leaves that report translated by $\lfloor w/2\rfloor$ modulo $2^t$, after dropping an identically one bit. In either case a degree-$d$ inverse restricts to a degree-at-most-$d$ inverse on those legal outputs. Thus every full solution must arise by appending to a successful tail and passing the translated test as well. Translation here is integer addition. Replacing it by a linear bit shift would miss carries.

For the decisive test, the lower bits form a permutation $y$, and the extra bit is $g(y)$. Reduce each target inverse coordinate modulo the columns of $g$ times every monomial of weight below $d$, keeping only coefficients of degree above $d$. This is an exact membership test because every degree-$d$ ambient polynomial has form $p(y)+g(y)q(y)$ with the indicated limits. The code computes $g$ by bitwise differences and multiplies monomials by union of their supports, cancelling repeated coefficients modulo two. For every exhibited word it returns to the literal ordered mark pairs and checks every physical switch reading. The independent small test builds the full evaluation matrix, including all paid columns, for every choice through five switches at budgets one and two.

| Degree cap | Last successful length with complete census | Distinct passing coefficient words there | First impossible length | Candidate extensions checked there |
|---:|---:|---:|---:|---:|
|1|4|36|5|360|
|2|6|240|7|3,360|
|3|8|2,348|9|42,264|

Each exclusion persists at every longer length by the zero face. At cap four the pilot visits at most 10,000 extensions per length. It finds ten witnesses at nine. No extension of those ten succeeds at ten. The earlier truncation leaves that larger question open. A trial count here counts distinct choices of weighted columns in canonical order, even when several physical mark pairs implement the same column.
