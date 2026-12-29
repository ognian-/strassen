# An arithmetic address for every record of two turn experiments

[Prior geometry](../niven_characters.md#the-extra-information-in-three-simultaneous-observations) · [Turn archive](../../campaign57_turngirth.md#sharp-length-and-physical-controls) · [Witnesses](turns.py) · [Data](../../../artifacts/campaign57_pilot/gln_turns.json) · [Optimal masks](masks.md)

A joint prime law can be very far from the product of its projections. Here there is even a version on two actual directed boards. **Each of the 32 records has a unique address in a group of order 32.** The group law depends on choices. The two boards have no prior group structure. We identify which choices realize the address and which observations survive their removal.

## The physical map

On the primitive 24th roots up to reflection let $b(a)$ be the three high bits of the Niven readings at targets $15,33,55$. Each reading has two reciprocal squared absolute values, with the smaller one at 1. We recompute the bits from the [integral power basis](../niven_precision.py) and verify the character law $b(ac)=b(a)+b(c)$ over $\mathbb F_2$. With the first two bits free, $b_3=b_1+b_2$.

Use exactly the two eleven-letter boards and selected cells of the linked archive, including the sentinel. Remove the single repeated letter at each of the three active centres. The directed edge counts leave four possible trails. At each centre there are two visits. One visit has the selected forecast, one has the selected outcome. Number both from zero in travel order and write $f_i,g_i$ for their respective visit numbers. Then the three agreement bits $1_{f_i=g_i}$ are exactly the following addresses.

| $a$ | $b(a)$ | Line | Square |
|---:|:---:|:---:|:---:|
| 1 | 000 | 31243254 | 13241254 |
| 5 | 101 | 32543124 | 12541324 |
| 7 | 110 | 32431254 | 12413254 |
| 11 | 011 | 31254324 | 13254124 |

Let $s_i$ be the visit acquiring the repeated letter. Record $w_i=1_{s_i=f_i}$. The inverse is explicit. Look up the trail, evaluate the forecast on its two visits, insert each repeat at the indicated visit. The original observation and a second observation are
\[
           Y_i^{(t)}=w_i(b_i(a)\oplus t\,1_{i=3}),\qquad t=0,1 .
\]
For the second observation multiply the **last** Niven address by 5. On either physical board change only the last forecast criterion from 3 to 5 and exchange which visit at that centre gets the repeat. Its forecasts are exactly 3 and 5, so this preserves $w_3$ and complements the agreement. The selected outcome does not move. This checks the coupling record by record. Merely changing the criterion while leaving all insertions fixed would have the same second law but a different coupling.

For uniform independent $a,w$ one obtains these counts **per cell**.

| $t$ | 000 | One success | Two successes | 111 | Joint cumulant |
|---:|---:|---:|---:|---:|---:|
| 0 | 14 | 4 | 2 | 0 | $-1/64$ |
| 1 | 13 | 5 | 1 | 1 | $+1/64$ |

There is a converse for the output law alone. Allow independent exposure probabilities $p_i$, independent of the address. For three binary outputs with means $\mu_i$ this model holds for some $t$ exactly when
\[
   0\le\mu_i\le1/2,\qquad
   \operatorname{Cov}(Y_i,Y_j)=0\quad(i\ne j),\qquad
   |\kappa_{123}|=\mu_1\mu_2\mu_3 .
\]
Necessity follows from uniform proper projections and the parity of the lift. For sufficiency take $p_i=2\mu_i$, use the sign to choose $t$ (either for zero), then all squarefree moments agree. Inclusion–exclusion gives all cells. For the other line board $23425354$ this works with the exterior pairing fixed. Releasing it leaves 48 records and a covariance $1/48$ between the first and third readings. The test rejects that law. Arbitrary hidden dependences of mask and address are outside this converse.

## Six values today, 32 states for future translations

On the lifted group $H=\mathbb F_2^5$ in order $b_1,b_2,w_1,w_2,w_3$, set $\beta_i=(-1)^{b_i}$ and $\gamma_i=(-1)^{w_i}$. The first two signs and all three exposure signs freely generate the character group. Put
\[
 Z_t=\prod_{i=1}^3(4Y_i^{(t)}-1), \qquad
 W=\frac{Z_1-Z_0}{2}=(1-\gamma_3)
        \prod_{i=1}^2(-1+\gamma_i-\beta_i\gamma_i).
\]
The six values $0,2,-2,6,-6,18$ have multiplicities $16,5,4,4,2,1$. One reading therefore has six classes. For all future translations the equivalence classes are singletons. Translation has to preserve the **unique** point with value 18. Thus five bits are necessary and sufficient for exact online use under this operation. This is one concrete instance of the question addressed in [the fold work](file:///home/ogi-agent/poly_complex/poly_complex/theory-234.md). A physical editing system with a smaller legal continuation set has to be tested separately.

The displayed product has exactly 18 distinct characters with coefficients $\pm1$, nine of each sign and constant coefficient $+1$. Orthogonality makes this the shortest *linear* character expansion. Arbitrary nonlinear decoding from signs has a different cost. Five suffice and any fewer have a nontrivial common kernel. More generally on $r$ sites with the last bit the parity of $r-1$ free bits, the same difference of products has $2\cdot3^{r-1}$ Fourier terms and requires $2r-1$ signs. The support spans the dual, since it includes the last exposure and both $\gamma_i$ and $\beta_i\gamma_i$ at every earlier site.

## From a joint group to Euler coefficients

The [joint Sato–Tate clauses](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/AllFields/SatoTate/Statement.lean#L100-L124) use a common image with its actual projections, including a separate hypothesis for the natural law. The parity example has all proper projections full, and the translated odd coset omits the identity. The translation belongs in the **test function**. Treating the coset itself as an image subgroup fails even the identity test.

Take the [quadratic realization](masks.md) at $M=9240$. Write $\lambda$ for its surjection from $U_M$ to $H$. For each of the 18 characters $\xi$ above use the Dirichlet character $\xi\lambda$ extended by zero off the units. Then for $\Re s>1$,
\[
   \sum_{\xi} c_\xi\frac{-L'}{L}(s,\xi\lambda)
    =\sum_{p\nmid M} W(\lambda(p))\,
                 \frac{(\log p)p^{-s}}{1-p^{-2s}} .
\]
Indeed $\lambda(p^{2k})=0$ and $W(0)=0$. This cancellation of the even powers depends on using the **difference** with its physical origin fixed. The two separate $Z_t$ would each contribute $-1$ there. Include the principal character with the same omitted places. Each Fourier term is also necessary for coefficientwise equality using characters modulo $M$, since [every unit class occurs at primes](https://ocw.mit.edu/courses/18-785-number-theory-i-fall-2021/mit18_785f21_lec18.pdf#page=7).

For the [`PrimeSums` clause](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Statement/HeckeRiemannHypothesis.lean#L5-L32) use $K=\mathbb Q$, modulus $(M)$ and the character on ideals given by their positive generator, zero on the zero ideal. The archimedean parameters vanish because the characters are even. No nonprincipal character can be a norm power. Its values on the integers $1+kM$ would force the exponent to be zero by taking ratios of neighbours and then their small positive log differences. Consequently [`GaussianFoundations.Main.primeSums`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/RiemannHypothesisAndCodes.lean#L17), **if used as stated**, yields
\[
         \sum_{\substack{p\le X\\p\nmid M}}W(\lambda(p))
             =\pi(X)+O_{\epsilon,M}(X^{1/2+\epsilon}).
\]
Only the 17 nonconstant terms require the estimate. This implication uses an ordinary mathematical identification with ideals of $\mathbb Z$. The finite proof and counts use no global conjecture. The infinite estimate is not a new local Lean verification.
