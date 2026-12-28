# A local moment can point the wrong way at the next integer

[Forecast](fiftysix/reflected_plan.md) · [Normalization and comparison theorem used](campaign56_guardlength.md) · [Same histories, octonion return](campaign56_signpaths.md) · [Exact calculation](fiftysix/rayorders.py) · [Ledger](../artifacts/campaign56/rayorders.json) · [Checks](../test_composition56_signpaths.py)

Already on **ABBA against BAAB** the first odd trace moment favors the first history near one, yet the opposite inequality holds at every integer above one. The sign changes exactly once, between $1224/1024$ and $1225/1024$. In this case the two denominator charges agree. One map gains a primary term of length $\log 2$ at every positive integer divisible by four. This supplies a local signal on a pair with identical unmarked two-torus length.

## Identical data and two choices of order

Keep each balanced list of $k$ switches and its distinct reverse-and-interchange partner once. The closing chord has squared length $16k^2$ and the block energies are $(1,4,8,1)$ for A and $(1,8,4,1)$ for B. On the cyclic $n=4k+1$ energies let
\[
 V_j=E_{7j+4}-E_{7j+3},\quad
 T(x)=\operatorname{tr}\prod_j
 \begin{pmatrix}1&x^{V_j}\\1&0\end{pmatrix}.
\]
Initially take $7\nmid n$. Then $\sum V_j=0$. Reversing the cycle and negating the weights takes one trace to $T(1/x)$ because the trace counts independent subsets of the cycle. This leaves the [two-torus average](campaign56_guardlength.md) unchanged. A marked positive specialization can distinguish them. Its adjusted length order is the sign of $T(x)-T(1/x)$ at $x>1$ by strict monotonicity of the inverse hyperbolic sine.

| Blocks | Pairs | First order of the difference | Exactly one reversal | No reversal |
|---:|---:|---:|---:|---:|
| 4 | 1 | 3 | 1 | 0 |
| 6 | 6 | 3 | 4 | 2 |
| 8 | 27 | 3 | 19 | 8 |
| 10 | 110 | 3 | 72 | 38 |

There are no other zeros on the open ray for these pairs. The eight-block pilot is among the stable cases. The ternary sign cannot decide trace equality. At ten blocks 22 pairs from different necklaces have equal based octonion returns, yet all distinguish at the third trace moment. Conversely, on the four-block pair even an origin-sensitive difference in return is compatible with a change of the trace ordering.

## A sign certificate for the full ray

Multiply the difference by $x^d$ to clear negative exponents. Sum coefficients from the highest power down, dropping a zero final sum, to divide exactly by $x-1$. Repeat until the remaining polynomial $F$ has $F(1)\ne0$. At order $r$ the difference of the $r$th moments is $r!F(1)$ by substituting $x=e^t$. Each moment weights an independent subset by its exponent to that power.

If all coefficients have one sign, that sign holds on $x>1$. In the other cases take one more sequence of partial sums, **retaining the last sum**. These are the coefficients of $y^{\deg F}F(1/y)/(1-y)$ for $0<y<1$, with the last coefficient repeated indefinitely. Zero changes imply fixed sign. One change implies at most one positive zero in this interval. Indeed divide by the power at the change and the two portions move monotonically in opposite magnitudes, with a strict change on at least one side. In each one-change case the endpoint signs are opposite, so a unique crossing exists. The checker verifies the sign condition directly in every row. The displayed four-block interval uses exact integer substitutions. For ABBA itself the third moment is 122,833,632.

### The twelve-block exception

Now $n=49$ and advancing by seven visits only seven sites. Use all seven components $r=0,\ldots,6$, with $7j$ replaced by $r+7j$. Reflection takes $r$ to $-r-9\bmod7$. Denote the component weight sum by $S$. To compare unimodular determinant magnitudes **change variables explicitly** to the per-component trace $x^{-S}T(x^2)$, scaling the whole return matrix by $x^{-S}$ after substitution. Each normalized determinant is $-1$. Matched traces are reciprocal again. These comparisons concern the new component readings. They do not give the total original length by adding the traces.

Of 3,010 component comparisons, 48 coincide, 2,769 split at first order and 193 at third order. There are exactly 131 reversals, all among the first-order splits. The equality cases occur only on component six. Keeping only one initial branch of the old stride would miss these distinctions.

## What is paid locally

For each trace write $T=x^{-a}C$ with smallest $a\ge0$ making $C$ polynomial. At two the realized integral map has symbol
\[
                 2^a(1-z^2)-C(2)z.
\]
Retain both this scalar and $e=\min(a,v_2(C(2)))$. The length formulas used here depend on the manuscript comparison stated in the [pilot](campaign56_guardlength.md). The coefficient and content calculations are elementary. Compare each actual map, each map after removing $2^e$, and the result of a common denominator. At a shared denominator $2^b$, $b=\max(a_1,a_2)$, scalar multiplication contributes $(b-a)\log 2$ to the primary part. Multiplication by $(2-z)^{b-a}$ gives the same total length addition with no extra content. In either version the common comparison has the adjusted order. The primitive correction subtracts $e\log2$ from the original length. Indeed the exponential of the realized length is the positive root of $R^2-C(2)R-2^{2a}=0$. The panel compares roots by substitution and one signed squaring, without rounding.

| Blocks | Unequal content exponents | Realized sign differs from common | Primitive sign differs from common |
|---:|---:|---:|---:|
| 4 | 1 | 0 | 0 |
| 6 | 5 | 4 | 3 |
| 8 | 25 | 21 | 20 |
| 10 | 101 | 82 | 77 |
| 12, by component | 1,170 | 1,690 | 1,690 |

For ABBA the exponents span $[-276,276]$, the extreme coefficients are 2 and 1 and the next coefficient above the minimum vanishes. Thus for **every even** $q>1$, the numerator at the first end is 2 modulo four, the second is odd. At two the first map reduces to zero modulo two while the second is a unit shift. After division by two the first is also a unit shift modulo two. Hence the address of the vanishing branch matters even for a single-bit check. At odd $q$ both symbols are primitive, by reducing their constant-in-$q$ numerator coefficients modulo every prime dividing $q$.

## Paying for the origin on one route

Here the observer knows the pair and moves forward through consecutive energy sites from an unknown phase, reading one energy per site. It must identify either the starting index alone or both that index and the member of the pair. Among all rotations, two candidates with different targets need one more reading than the length of their common prefix. Taking the maximum over adjacent strings in lexicographic order suffices because every prefix defines an interval. This is the exact worst-case number. The first reading needs no move, each further one costs a forward step. A compulsory forward return at positive distance completes one full lap. The unique chord anchors each schedule.

ABBA needs nine readings for either task. On the original eight-block pilot the origin needs 19 readings and the joint task needs 20. At ten blocks `AAAABBABBB` against `AAABAABBBB` costs 19 and 28. Here the two content exponents are 5 and 3. Once the joint reading identifies the schedule, the sign, branch and content can be looked up without another movement. Reading the actual length through a primary precision experiment is a separate operation. The archive fields per component record $S$, the order, near and far signs and extra partial-sum pass, then $a_1,a_2,e_1,e_2$ and the common, original and primitive signs.
