# Three angular transitions, two changes of the fifth difference

[Predictions](fiftysix/triples_plan.md) · [Pilot and multiplication convention](campaign56_octonions.md) · [Panel](fiftysix/anglesweep.py) · [Evidence](../artifacts/campaign56/anglesweep.json) · [Six and seven marks](campaign56_sliding.md) · [Checks](../test_composition56_anglesweep.py)

Rotate all five imaginary inputs in the pilot's $(1,3)$ plane. Set $t=\tan(\theta/2)$ and keep $0\le t\le3/7$. Use the same two triples $123,345$, repeated periodically, with complex parameters $a,b$ equal to the respective squared associator norms divided by 320. First take zero displacement. Code a word by its five bits in order, first bit most significant. A one in the response means disconnected.

| $t$ approximately | Words on the boundary | Fifth difference before | At | After |
|---|---|---:|---:|---:|
| 0.0678899454 | 1 | −2 | −2 | −1 |
| 0.3369619035 | 5,21 | −1 | −1 | −1 |
| 0.3442110011 | 3,29 | −1 | 1 | 1 |

In particular the first unit occurs **immediately to the right** of the first threshold. At the second threshold two decisions change and the signed reading misses both changes. The pilot's four selected supports pair unimodularly with the four missing directions. The reading on each support is multiplied by the top difference, since every lower monomial cancels. Before and at the first event the quotient is $(\mathbb Z/2)^4$ of length four at two, so all four directions vanish modulo two. Everywhere else the readings have an integral inverse, including the two later boundaries. The sign of that inverse changes at the third event.

## Why this list is exhaustive

The first return at zero iterates $F(x)=(x^2+a)^2+b$ and the other phase interchanges $a,b$. For $a,b\ge0$, $F-x$ decreases up to its unique positive minimizer and then increases. It has no negative root. Iteration from zero increases to the first nonnegative fixed point if one exists, and diverges otherwise. Its discriminant is
\[
  256(a^3+b^3+a^2 b^2)+288ab-27 .
\]
An off-real double root would force a conjugate double root and a monic quadratic square, impossible from the cubic and linear coefficients. At the unique real tangency the second derivative is positive. Thus the discriminant is negative for two simple real roots, zero at tangency and positive for no real roots. It is symmetric in the two phases. All critical points of the return map enter a zero phase by the chain rule, so the usual polynomial connectedness test gives precisely the strict positive test, including the boundary convention.

The alternating form $\varphi$ has a constant contribution from terms using neither plane index or their oriented area. The remaining terms are linear in sine and cosine. It therefore takes the form $(u+vt+wt^2)/(1+t^2)$, with coefficients recovered from the identity, half turn and quarter turn. The Gram determinant is 24 on both triples, giving $a=(24-\varphi^2)/80$ and likewise for $b$. After clearing the common positive denominator, the checker factors each polynomial over the rationals, isolates every real root on the segment in a rational interval of width at most $10^{-11}$, and checks strict disjointness for the distinct roots. The evidence retains the defining factors, isolating intervals, coincident words and the table to the right. Testing the zero factors as connected also handles tangencies in the angular variable.

## A positive error allowance

The whole interval $|t-3/7|\le2^{-15}$ keeps the endpoint table with independent complex parameter errors of modulus at most $1/1024$ from the clock. In angle units a sufficient condition is $|\theta-2\arctan(3/7)|\le 2^{-15}$ radians, since $dt/d\theta=(1+t^2)/2<1$ there. Indeed on $|t|\le1/2$ each fitted coefficient has magnitude at most six and $|\varphi|\le\sqrt{24}$. Differentiating gives $|\varphi'|\le 12+\sqrt{24}$ and $|a'|,|b'|<8$. Add $8\cdot2^{-15}$ to the clock allowance. This is a sufficient interval. Failure of an interval test with a wider bound would not certify a change.

For a nominal nonnegative periodic sequence $c_i$ with complex perturbation at most $\epsilon$, either verify cyclic discs $r_{i+1}>r_i^2+c_i+\epsilon$, or follow the nominal real orbit from zero for each phase. If the nominal position is enclosed by $[l,h]$ and the perturbation radius is $e$, the next error is at most $(2h+e)e+\epsilon$. Round all bounds outwards on a grid of mesh $10^{-14}$. A lower bound $l-e>2$ certifies escape, since all the perturbed parameters have modulus below one. This procedure certifies each of the 32 decisions. Independent, nonrepeating errors still satisfy the disc or escape statements. A Julia decision here uses a periodic return.

Finally, transporting the multiplication as $R((R^{-1}x)(R^{-1}y))$ preserves every form on the transported inputs, and hence the pilot index throughout. The checker reverses the endpoint rotation exactly for all 64 triples. The measured transitions require moving marks **relative** to the multiplication law.
