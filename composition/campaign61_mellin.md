# LXI · One simple pole carries four channels, another carries one

[Prediction](sixtyone/mellin.md) · [Normalization](campaign61_orbit_arithmetic.md) · [Integral marking](campaign61_orbit_lattice.md) · [Code](sixtyone/mellin.py) · [Exact tables](../artifacts/campaign61/mellin.json)

A Gamma product can recover the *whole* degree-33 exceptional input from five residues at the first negative integer, but needs twenty at zero. Each reading is an exact algebraic value after a stated calibration. If it is priced by rational coordinates, both require twenty. If it is priced by installation and a single erasure is possible, the five rise to six for rational decoding and seven for integral decoding. For the latter we give an optimal purchase sequence at **every** loss level, with no exchanges.

These are proposed measurements on the raw de Rham data of the [actual exceptional orbit](campaign61_orbit.md), not a new Hodge criterion. The use of a Mellin kernel and returning the pole coefficients to the incidence question are the transfers. No evaluation of the original Fox function at an arbitrary real argument is assumed.

## A legal measurement and a hidden assumption

Write $K=\mathbf Q(\zeta_{33})$, $H=\langle16\rangle$ in the unit group and $F=K^H$. This quartic field is the compositum of $\mathbf Q(\zeta_3)$ and the quadratic subfield of $\mathbf Q(\zeta_{11})$. Use $v(t), c_t,u$ and the Pham convention from [the arithmetic calculation](campaign61_orbit_arithmetic.md#what-is-measured). Insert one phase $j\bmod 33$ and take the residue at $s=-m$, $m\ge0$, of
\[
  \Gamma(s)\sum_t c_t\zeta^{jt}
          \prod_{i=0}^5\Gamma\left(s+v_i(t)/33\right).
\]
Each summand is a Mellin kernel of Meijer G type with unit slopes. Equivalently use inverse Mellin integration on any line of positive real part, which converges absolutely for positive argument by vertical Gamma decay. The integer poles of the individual summands are simple. A sum may cancel.

Remove the known factor $(-1)^m33^{6m}(4\pi\,33^5)/(m!\sqrt3)$. By (1) of the normalization and $\Gamma(z-m)=\Gamma(z)/\prod_{a=1}^m(z-a)$, the result is
\[
 R_{m,j}=\sum_t w_t(m)\sigma_t(u\zeta^j),\qquad
 w_t(m)=\frac{(-1)^{v_5(t)-1}}
   {\prod_{a=1}^m\prod_i(33a-v_i(t))}.
\]
All six factors matter. Dropping the last one would change both the scale and the operation. The weights are constant on cosets of $H$, the five rotations of the first five coordinates. Thus each reading applies a four-term rational group algebra operator to $Y_j=\operatorname{Tr}_{K/F}(u\zeta^j)$. Order the four cosets by representatives $2,5,1,7$, indexed by the residue modulo three and the two square classes modulo eleven. The Walsh sums in this order are the four eigenvalues up to fixed signs, since translation of the origin changes signs only.

At zero the weights are $1,1,-1,-1$. Exactly one Walsh channel survives. For every $m\ge1$ **all four** survive. At $m=1$ the signed denominators are
\[
                   10650640,\ 1091200,\ -9209200,\ -2776576.
\]
The second absolute reading outweighs the other three together. It continues to do so. Each of the other three polynomials $\prod_i(x+33-v_i(t))$ less that of the second has strictly positive coefficients through its actual degree, as the [integer differences](../artifacts/campaign61/mellin.json) verify. Substitute $x=33,66,\ldots$ to iterate. This is a distinction at identical prescribed pole multiplicity. For any finite selection of these readings one can even keep every observed pole nonzero by avoiding finitely many proper rational kernels.

## When the rational law is supplied

For $m\ge1$ invert the four Walsh multipliers. Five $Y_j$ recover $u$ if the phases have distinct residues modulo eleven. In fact the conjugates over $F$ of $\zeta^{j}$ form, up to column scalings and a relabelling of columns, a five-row submatrix of the eleven-point Fourier matrix. All five-column minors at different residues are nonzero by the [alternant argument](campaign61_weave_support.md#why-changing-triangles-does-not-save-a-divisor). Trace duality gives the assertion. Repeated residues are proportional over $F$. Four readings never suffice, even adaptively, by taking a nonzero vector in the kernel along the zero transcript.

At zero put $\rho=1+2\zeta^{11}$. Then $-\rho R_{0,j}=\operatorname{Tr}_{K/\mathbf Q}(\rho u\zeta^j)$. Consequently twenty consecutive phases suffice by the power basis and twenty are necessary. On the Pham grid this is the [same rational information problem](campaign61_orbit_lattice.md#the-full-integral-receiver) up to an invertible multiplier and phase relabelling. But on the actual integral target $u\in\mathfrak D_K^{-1}$, the integer readings just defined span only $\rho\mathcal O_K$ in the dual. Indeed the first five entries of $v(1)$ are units modulo 33 so $\Psi$ is a unit. The index is $3^{10}$ and the cokernel is killed by three. Even buying all 33 such integer readings fails to give an integer-linear inverse. Rescaling after seeing the entire vector of integer answers is a different contract.

## Testing the rational law itself

Drop the assumption that the twenty coefficients come from one Betti vector. Now there are twenty independent complex unknowns after multiplying each by its six Gamma factors at zero and the prescribed sign and scale. The displayed $R$ formula still holds with $\sigma_t(u)$ replaced by those free normalized unknowns. One pole order on five phases can no longer identify the vector. Any fewer than twenty complex linear answers have a nontrivial complex kernel and cannot even certify rational membership on all inputs. Add a generic complex multiple of a kernel vector to an accepted input.

Use orders $0,1,2,3$ on each of five consecutive phases. At each phase the four-by-four weight matrix is invertible. This decouples the four sums over $H$. The five phases then give an invertible Fourier minor on each of the four groups. Recover the twenty unknowns and test whether the first belongs to $K$ and the others are its prescribed conjugates. This assumes exact values with a meaningful field comparison. It is not a recognition algorithm on decimal approximations. The [free degree-29 witness](campaign61_orbit.md#the-first-arithmetic-failure-with-and-without-the-marking) passes the unweighted collision test but must fail here, since the nonzero minor forced by the field norm excludes its coefficient identity. An unknown common scale preserves this negative comparison but prevents absolute certification even with unlimited samples.

The [table](../artifacts/campaign61/mellin.json) clears a common denominator in each row and checks all 35 order minors through six. Thus adding one full fifth order protects against loss of one complete order and attains the five-order minimum for this fixed set of phases. For just one lost **scalar**, start from the twenty-grid and add position $(4,5)$ in order, phase notation. In each separated coset the new phase is a combination of the five older phases with all coefficients nonzero. After mixing orders back one must also exclude cancellations between cosets. We check that last requirement below.

Indeed the coefficient of phase $5-h$ in the phase-five recurrence is the signed elementary symmetric function of order $h$ on the five roots in a coset. Its rational trace is independent of coset by conjugacy. This trace is nonzero for $1\le h\le5$. Each term has trace $\sum_{t\in U}\zeta^{t b}$ for the sum $b$ of the $h$ selected exponents. By the Chinese remainder theorem the factor at three is a constant $2$ or $-1$ since all exponents of this coset have the same residue there. The factor at eleven is always $-1$ modulo eleven. The number of terms $\binom5h$ is nonzero modulo eleven. Taking traces after applying the inverse order matrix therefore gives that same nonzero trace times the corresponding entry expressing order four by the first four orders. Every entry is nonzero by the minors. The extra scalar has all twenty coordinates nonzero in the installed basis, so repairs any one loss. Twenty-one is necessary by dimension. The set of five readings at order one extends to this optimum, giving a nested purchase even though the law has changed.

## Integral prices after calibration

Now reinstate the rational law. Supply the inverse Walsh calibration for $m\ge1$ **before** quantizing. At each setting return the four integers $\operatorname{Tr}_{F/\mathbf Q}(aY_j)$ for $a$ in an integral basis of $\mathcal O_F$. The question is whether an integer-linear decoder can produce every integral coordinate of the input in the Pham marking. There is no charge here for an exact calibration, and no implication for a noisy measurement before calibration. The dual purchase is precisely the sum of the sublattices $\zeta^j\mathcal O_F$ of $\mathcal O_K$. Full rank gives rational decoding. Equality gives integral decoding.

Put $\xi=\zeta^3$ and $\eta=\sum_{s\in\{1,3,4,5,9\}}\xi^s$. Then $\eta+\bar\eta=-1$, $\eta\bar\eta=3$ by the two representations of each nonzero difference of distinct squares. Thus $1,\eta$ give an integral basis at discriminant $-11$. Tensor with $1,\zeta^{11}$ to get the quartic basis by coprime discriminants. We have $\zeta=\zeta_3^2\xi^4$ and $\mathcal O_K=\mathbf Z[\zeta_3]\otimes\mathbf Z[\xi]$. Up to doubling all Smith lists, one purchase at $j$ contributes the point vector and its five square displacements in $\mathbf Z^{11}/\langle\mathbf1\rangle$. The multiplier four permutes the square residues. Repeated settings modulo eleven provide identical lattices. Any affine permutation on eleven points preserves the test because replacing squares by nonsquares just subtracts the old pair of columns from the constant vector.

| Five positions represented | Number | Nonunit Smith entries before doubling |
|---|---:|---|
| 01234 | 55 | none |
| 01235 | 110 | 3 |
| 01236 | 110 | 5 |
| 01237 | 55 | 2, 2 |
| 01245 | 110 | none |
| 01247 | 22 | 3 |

The [six matrices](sixtyone/mellin.py) adjoin the all-ones vector to compute in a free group. Every six positions contain at least one successful and one failing five. Every four extend to a failing five. Thus the loss of one named position can require an extra purchase after the rational price of six has already been paid. If the loss can occur after installing the extra purchase, any seven distinct positions work.

Buy distinct phase settings from the 33 with losses of individual settings. With $n=11q+r$ purchases, $0\le r<11$, the smallest possible largest number of purchases lying in a failing set is
\[
  b_{\mathbf Q}(n)=4q+\min(r,4),\qquad
  b_{\mathbf Z}(n)=5q+\min(r,5)-[r=5].
\]
A receiver tolerates $e$ known erasures precisely when $n-b(n)>e$ is achievable at this size. Indeed an adversary can delete everything outside a failing set. The sequence $0,1,\ldots,32$ attains both formulas at every prefix. At $r=5$ its extra five form a successful set, hence only four extra copies can be concentrated on a bad one.

For the converse sort the eleven purchase multiplicities $a_1\ge\cdots\ge a_{11}$, each in $[0,3]$. Take the four largest in the rational case. For integers use the maximum of
\[
 \sum_{i=2}^{6}a_i,\qquad
 \sum_{i=1}^{4}a_i+a_{10},\qquad
 \lceil 5n/11\rceil .
\]
The first six contain a bad five. The top four have at most five good extensions, so within the next six there is a bad extension. The last bound is the average over the transitive collection of bad sets, rounded up. On the 364 sorted multiplicity lists these bounds imply the two displayed formulas, verified independently of any ordering of the addresses. For $e=0,1,2,6,12$ the rational prices are $5,6,7,11,21$, while the integral ones are $5,7,8,16,27$. At 18 erasures even the entire integral stock fails. Every optimal target size has an optimal continuation on this common list. Return that rule to the [noisy Pascal experiment](campaign61_diagonal_skip.md). There the consecutive purchase fails even for the third setting at noise $1/8$ with height nine allowed.

## Why the same two Steiner systems appear on the scrolls

There is a stronger return test than comparing sizes. Give an observer the marked phase positions only. Ask whether they can **repair either missing geometric family**, with the family disclosed after the purchase. At every subset and every erasure pattern the answer equals whether the calibrated Mellin readings recover all coordinates integrally at three. The two questions were obtained independently, one from the two actual [scroll families](campaign61_orbit_lattice.md), the other from the four Gamma channels. Their equality follows from the rotation action. Requiring integral decoding everywhere introduces additional obstructions at two and five.

Indeed $\mathbf F_3[x]/(\Phi_{11})$ splits into two fields of order 243. Three has order five modulo eleven. The two Frobenius orbits are the two square classes, exchanged by inversion. In these factors $\eta$ takes the values zero and minus one in some order, since the quadratic splits with those distinct roots. Thus our two purchases $x^j,\eta x^j$ give exactly the separate copies of $x^j$ in these two fields. Any common multiplication of the exponents by a unit just preserves or swaps the two tests.

On the geometric side take either index-$3^5$ quotient by one scroll family's cyclic integral stock. The other family's image spans, is killed by three, and has period eleven and rank five by the [two stock calculation](sixtyone/orbit_repairs.py). Rotation acts cyclically on these columns. Its minimal polynomial has degree five by cyclicity. Of the divisors of $x^{11}-1$ over $\mathbf F_3$ only the two irreducible quintics have that degree. The two quotients must use different ones since their five-column failure sets differ. Hence, after possibly swapping, these are exactly the two field tests. The marked action $T$ multiplies $u$ by $\zeta^{-19}$, and $-7$ converting the other way is a square modulo eleven. This checks the phase labels for the return. In particular **exactly** the 132 failing five-sets at three are the disjoint union of the two systems of 66 blocks, each covering all four-sets once. This holds for supplied rotations of the two verified classes, without postulating an equivalence of the entire measurement and cycle problems.

The [independent comparison](../test_composition61_mellin.py) checks more than full rank. On all $2^{11}$ address subsets it reconstructs the Paley rows and reduces both actual quotient matrices independently. The single-copy rank of the Paley observation after quotienting the constant is the **sum** of the two repair ranks on every subset. This also supplies a check on the convention for the shift.
