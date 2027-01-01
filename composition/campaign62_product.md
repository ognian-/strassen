# Quadratic characters from equations of degree ten

[Detection and the mixed problem](lxii_hodge/README.md) · [Period grades](lxii_hodge/grades.md) · [Baseline checks](../artifacts/campaign62/detection.json) · [Calculation](sixtytwo/product.py) · [Cancellation test](sixtytwo/product.cpp) · [Results](../artifacts/campaign62/product.json) · [Rational check](sixtytwo/rational.py) · [Data](../artifacts/campaign62/rational.json)

Work on the degree-33 Fermat fourfold. The subject is a divisor detecting the specified twenty-dimensional rational Hodge summand, allowing **arbitrary mixtures** of Hodge characters in the supported class. We use only the necessary first variation after the geometric reduction. None of the surviving lists proves existence. The pure support problem has different bounds.

## All fifteen products

Suppose an equation $f$ of degree ten detects the summand. It has minimal degree by the [degree-nine exclusion](lxii_hodge/README.md). Take it irreducible. Choose a rational primitive Hodge vector supported there with the required nonzero projection. Its coefficient polynomial $P=M+P_++P_-$ satisfies $Pf=0$ in the Jacobian ring. Use the normalizations of the [two-factor lemma](lxii_hodge/grades.md). For $i=0,\dots,5$ choose an automorphism of $\mathbb C$ over $K(\theta)$ sending $b$ to $\eta^i b$ with $\eta$ a primitive sixth root. Write $f_i$ for the image of $f$. All have precisely the same monomial support. Each obeys
\[
  (M+\eta^i P_+ + \eta^{-i}P_-) f_i=0.
\]
For $i\ne j$ subtract after multiplying by the other equation. Each $g=f_i f_j$ annihilates $P_+-\eta^{-i-j}P_-$. Its labels are exactly the active exceptional labels, a union of twenty-element orbits, with no change of support. This calculation makes no geometric claim about a conjugated equation.

**Every character of every such product is the character of a quadratic monomial.** Characters here are exponent residues modulo three, identified under simultaneous translation by a constant. Fixing total degree modulo three leaves an affine space of size 81. Among these, the 21 quadratic weights $Q=\{e_i+e_j\mid i\le j\}$ are distinct. The other sixty are a single permutation orbit with representative $(1,1,2,2,2,0)$, as the checker verifies. All active exceptional labels have constant residues so the cancellation problem splits by product character.

Here is the crucial improvement over testing each entry against a separate supply of partners. At the representative there are 630 degree-twenty exponents $u$ and 144 twenty-element orbits $o$. Start with every pair $(u,o)$ possible. If it is real then **every** $v\in o$ with $u+v\le32$ coordinatewise contributes a nonzero term. Another decomposition $u+v=t+w$, $t\ne u$, is necessary. Write $p$ for the orbit of $w$. Require all three pairs
\[
                        (t,p),\qquad (t,o),\qquad (u,p)
\]
to be possible. Indeed the true possibilities are the product of one monomial support with one orbit list. Delete any failed pair and repeat. Induction protects every actual pair even when the cancellation has arbitrarily many terms. We never prescribe the coefficients or which of the 144 orbits must occur.

Across 114,713 rows the successive numbers of possible pairs are

`90720 88464 84468 80724 76872 71988 65952 57948 47016 32508 15756 3720 36 0`.

The six coordinates of a surviving sum are in $1,\ldots,32$. The C++ index packs them minus one in five bits each, with no overflow or wrap.

## Return to a single equation

The projective stabilizer of $g$ in $H$ is exactly that of $f$. In one direction the two factors have the same support. In the other, the stabilizer permutes at most two irreducible factors and is a 3-group. Thus the affine dimensions of their character supports agree, being the codimensions of the respective stabilizers. This reasoning requires the polynomial product before passing to the Jacobian ring.

The earlier affine-plane test gives dimension at least three. In a hyperplane $m\cdot\chi=r$ for $f$, the product can use only the intersection of $Q$ with $m\cdot\chi=2r$. For 20 of the 70 candidates this has rank only two. The surviving list is now **50**. Forty-five have a normal with multiplicities $(2,2,2)$ and seven possible quadratic weights, five have multiplicities $(3,3)$ and nine possible weights. In the latter the weights are all pairs across the split into triples. The full four-dimensional case is still possible. The archived table uses the first four differences from coordinate five, since the total degree fixes the remaining difference.

One can read the obstruction without computing a product. In any strict additive order on the terms let $a,c$ be first and second. Then $2\chi(a)$ and $\chi(a)+\chi(c)$ are both quadratic weights. The first is forced by the leading coefficient. In $[x^{a+c}]f_i f_j$ only the two cross terms are possible. Dividing by the two leading coefficients gives the sum of the two second-to-first ratios. Among three nonzero ratios at least one pair has nonzero sum. This is a use of simultaneous conjugation which would fail for a single chosen pair.

## The first rational degree forces a sextic with wide support

For an equation **over the rationals** of degree eighteen the six conjugates now have the same normalized equation. The three coefficient grades separate by the Vandermonde argument of the pilot. In particular $P_+ f=P_- f=0$. Since also $P_{\rm exc} f=0$, the [degree-eighteen test](lxii_hodge/degree9.txt) leaves only the trivial $H$ character. Split the exponents now as $3v+r\mathbf1$, $r=0,1,2$. Inside each separate coefficient grade, contributing labels have constant and identical residues. Thus every cancellation keeps the same $r$. This is stronger than cancellation against the sum of the two grades.

Use each of the twenty mandatory labels in turn, deleting terms with an uncancelled contribution against all remaining terms paired with any of the 2,880 allowable exceptional labels. Of the initial $462,126,21$ exponents respectively only $462,0,0$ remain. Consequently
\[
                        f(x)=F(x_0^3,\ldots,x_5^3),\quad \deg F=6.
\]
We can now apply exactly the product-of-supports test above to the monomials of $f$ themselves, retaining both grades. Since their residues differ, they never supply each other's partners. Use the same 144 orbits in both grades, as required by rationality of the **class**. The resulting constraints on $F$ are permutation invariant even though the prescribed summand is marked.

* $F$ has degree at least four in every variable. At least one degree is at least five.
* Its restriction to **every** coordinate line is nonzero. Even allowing every term except those supported on the selected pair of variables fails.
* Its exponent differences span the full sum-zero lattice modulo two and modulo three. In particular the Newton polytope has dimension five and the lattice index of the differences is prime to six.

For the first two claims the tests with zero final pairs in the [face calculation](sixtytwo/rational_faces.py) are respectively $v_0\le 3$, $\max v_i\le 4$ and $v_0+v_1\le 5$. The [complete counts](../artifacts/campaign62/rational_faces.json) also give nonempty controls at $v_0\le4$ and $\max v_i\le5$. For the third, on the sum-six hyperplane use the first five coordinates. Take each projective normal and every offset. Of the 62 and 363 affine tests respectively the simpler twenty-label pass leaves only one survivor family each, with 145 possible terms. Every one lacks variable five, contradicted by the first claim. Conversely the forced substitution by cubes implies that in the **original** sum-zero exponent lattice the entire 3-part of the index is exactly $3^5$. Thus the obvious diagonal symmetry is present and cannot be enlarged by any further factor of two or three. This inference concerns the polynomial up to scalar.

These are restrictions on rational equations, independent of any proposed descent of actual cycles. The complete sextic list of 462 terms allows every term-orbit pair in this test. Any proof excluding all of them will need another constraint. A useful next test is to take two rows with only two possible partners and transport the resulting ratio around a cycle, using the same normalized conjugate coefficients throughout.
