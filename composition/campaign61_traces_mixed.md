# LXI · Integral support with one sign at each label

[Initial interpolation](campaign61_traces.md) · [Paired improvement](campaign61_traces_paired.md) · [Marked periods](campaign61_scroll_period.md) · [Lattice](campaign61_scroll_lattice.md) · [Certificate](sixtyone/traces_mixed.py) · [Data](../artifacts/campaign61/traces_mixed.json) · [Tests](../test_composition61_traces_mixed.py)

The degree-372 support can already accommodate the **integral** lattice in the twenty-character space. The all-plus construction alone would only provide the lattice of index 243 from that stock of generators. The point here is that the two signed stocks can be mixed before the missing phases are selected. An ambient correction is available on the same polynomial. The [matched-label construction](campaign61_traces_paired.md) improves the degree further to 359.

## A lattice test with ten independent choices

Write $\xi=\exp(2\pi\mathrm i/33)$, $R=\mathbb Z[\xi]$, $\Delta=\Phi'_{33}(\xi)$. Use the coordinates $u_+,u_-$ of the [two marked surfaces](campaign61_scroll_lattice.md). The prescribed field elements $\Delta u_\epsilon$ are integral and all integral vectors in the rational summand lie in $\Delta^{-1}R$ by the Pham trace test there. Under pullback by $\tau$ multiplying the first Fermat coordinate by $\xi^7$ the element $u$ becomes $\xi u$. For $j=0,\ldots,9$ and a chosen sign $\epsilon(j)$, take the three columns with coordinates
\[
                  \Delta u_{\epsilon(j)}\xi^{3j+11k},
                  \qquad k=0,1,2
\]
in the power basis of $R$. These three sum to zero. Replacing any pair by either other pair preserves the integral span and the absolute determinant, since the elementary two-coordinate change has determinant $\pm1$.

The [exact determinant test](sixtyone/traces_mixed.py) uses the coefficients of $u_\pm$ in the [marked archive](../artifacts/campaign61/scroll_normal.json) and fraction-free elimination. Take $+$ for $j=0,\ldots,4$ and $-$ for $j=5,\ldots,9$. The absolute determinant of the twenty columns retaining $k=0,1$ in each group is **one**. A single sign gives 243 in both cases. With five labels of each sign and this same set of ten projection labels, the distribution is

| Absolute determinant | 0 | 1 | 4 | 9 | 16 | 25 |
|---|---:|---:|---:|---:|---:|---:|
| Assignments | 54 | 107 | 64 | 12 | 13 | 2 |

Thus even rational spanning can fail despite the same number of labels from both stocks. This tests the marked families. The single-family internal pairing arrays cannot determine the alignment.

## Transport to the projection

Write $D_0=\operatorname{diag}(\xi^{3\cdot 9^i})_{i=0}^4$. On the cubic chart, $\tau^3$ rotates $y$ by $D_0^2$ since
\[
             7(16,1,-2,4,-8)\equiv 2(9^i)_{i=0}^4\pmod {11}.
\]
This uses the first column of $33W^{-1}$ and $w$ is unchanged. Pulling back the equations at label $j$ therefore substitutes $D_0^{2j}y$ into them. Also the five displayed exponents after multiplication by 7 are all one modulo three. Thus $\tau^{11}$ rotates all five $y_i$ by the same cube root, equivalently rotating $w$ by its inverse. Each omission in the integer test is precisely an omission above the corresponding projected scroll.

The signs of $C$ in the normalized surface charts agree. Indeed the [period normalization](campaign61_scroll_period.md) gives
\[
 \frac{C_-}{C_+}=\left(\frac{5-G}{6}\right)^3
                  \frac{11+4G}{11-4G}=1,\qquad G^2=-11.
\]
The degree-two extension for $C$ permits choosing the same specialization $C\mapsto80$ at $\xi\mapsto79$ in $\mathbb F_{331}$. No specialization of $\theta$ is used in the projection calculation.

Use the simultaneous restriction certificate from the [first interpolation proof](campaign61_traces.md#the-finite-interpolation-certificate-on-the-projected-surface). On each of the ten projected surfaces rotate it back to label zero and take the other nine labels of the indicated respective signs at their relative offsets, then the five length-three boundary cuts. All ten lists give the ranks
\[
                           1,5,12,22,35,51,70,92,96 .
\]
In particular these nine finite intersections on each surface are proper and simultaneous interpolation works in degree eight. The earlier argument for the mean size of pair overlaps works without any change of sign conventions. Hence the same cost 372 and surplus of nine hold. When both stocks are instead taken at the **same** label their quadratic quotient dimension is ten in the specialization. They share a directrix already in characteristic zero. The [next test](campaign61_traces_paired.md) uses this degeneration deliberately.

## An integral ambient representative at no extra degree

Suppose the first five exponents upstairs are $p=B_0^{\mathsf T}\beta+v$. For every retained monomial
\[
                 2p_i+p_{i-1}=33\beta_i+2v_i+v_{i-1}.
\]
This is $W_0^{\mathsf T}B_0^{\mathsf T}=33I$ on the first five slots. At $v=(32,32,32,32,35)$ the right side for $i=1$ is 30 modulo 33. Since $p$ is nonnegative, at least one of $p_0,p_1$ is positive. Consequently the whole space of sections vanishes along
\[
                          X\cap\{x_0=x_1=0\},
\]
a representative of $H_X^2$ with integral coefficients. The same test applies to any quota with $2v_1+v_0\not\equiv0\bmod33$. The [known correction](campaign61_scroll_graph.md#a-representative-with-a-known-ambient-correction) of $-891H_X^2$ can be placed here without dividing by the degree of the divisor. Combining this with the determinant-one test gives an integral algebraic cycle supported on that single divisor for every integral vector in the rational summand. All such vectors are attained on one fixed divisor. No assertion of descent of the divisor or cycles to the rational field follows from this integral Betti statement.

~~~sh
python -B -m composition.sixtyone.traces_mixed --out /tmp/traces_mixed.json
cmp /tmp/traces_mixed.json artifacts/campaign61/traces_mixed.json
python -B -m unittest -v test_composition61_traces_mixed
~~~
