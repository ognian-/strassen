# Connections beyond the arithmetic tensor curve note

[Assessment](campaign62_atc.md) · [Loss theorem](campaign62_atc_loss.md) · [Source note](lxii_atc/note.md) · [LXII studies](campaign62_index.md)

The strongest experiments below change a single external choice and make a prediction back on old data. The local deductions use specified models. Any use of an arithmetic tensor curve theorem is conditional on the cited manuscript.

## 1. Orientation can cost one anonymous reading

[Paper X, the reflected pair](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/X/paper.tex#L2625-L2738) supplies a particularly useful test of [LVII excursions](lvii_pilot/gln/excursion.md), [triality](lvii_pilot/gln/triality.md), [moving planes](campaign62_turns.md) and [calibration](campaign62_pivotjet.md). Take its vector matrices for $\mathbb F_3^2$ with four rotation weights $a,b,a+b,a-b$ in thirds of a turn, and the conjugate representation under one reflection. Individual matrices are rotation-conjugate across the models. Each nonzero input fixes a plane so a further reflection there repairs the determinant.

Choose from the three specified lift images $X=(1,0),Y=(0,1),Z=(2,2)$ and retain the ordered matrices up to **one** simultaneous $SO(8)$ basis. Denote the vector matrix by the same letter. For $B(M)=M-M^\top$, multiplying the four skew blocks gives, in the chosen orientation,
$$
 \operatorname{Pf}(xB(X)+yB(Y))=9xy(x^2-y^2).
$$
The mixed $x^2y^2$ coefficient used in the older experiment vanishes. The $x^3y$ coefficient works. At $(1,2)$ the pairs $XY,YZ,ZX$ give $-54$, with the reverse signs on reversal or reflection. This sign completely distinguishes the two possible simultaneous pair types for distinct letters. Changing an ordered basis over $\mathbb F_3$ permutes the four weight lines with possible sign reversals. Thus there is an orthogonal conjugator, and the Pfaffian ratio fixes its determinant.

Erase a matrix before computing measurements. With a named deletion, $XYZ$ suffices and two cannot. Without a name, any length three containing a repetition can leave only repeated copies. Three different letters leave pair types of both signs, hence a genuine ambiguity across the reflected models. The list $XXYY$ always leaves first and last of types $X,Y$. So the anonymous price is four. Each model here is a local representation, with no inference of two globally realized curves. Distinguish loss of a matrix from loss of one scalar after computing a joint invariant.

**Return to the [octonion atlas](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory317-psrdic-sector.md).** Each nonzero action separately admits a frame with a fixed complex line and the scalar cube root in $SU(3)$ on $\mathbb C^3$, hence preserves a transported octonion product. The common fixed space is zero since every weight is nontrivial. No single unital multiplication law is preserved by all the matrices. Test whether the [intersecting marked jets](campaign62_pivotjet.md) can certify this obstruction with fewer observations than full matrices. The vector action and the Spin lift must be tracked separately.

## 2. A Hodge detector for local identifications which do not glue

Use the actual [scroll classes](campaign61_scroll_lattice.md) on the degree-33 fourfold over the [common defining field](campaign61_scroll_descent_geometry.md). With rational coefficients take $A=T_+-891H^2$, $B=(\tau^2)^*A$. The displacement-two Gram entry is zero and their intersection matrix is $DI_2$, $D=4\cdot33^4$. Thus intersection with $A/D,B/D$ gives geometric projections. In the Tate part they generate in $H^4(3)$, compare
$$
 e=A\kappa(5)+B\kappa(7),\qquad f=A\kappa(35).
$$
Here $\kappa$ is the rational $\ell$-adic Kummer map and we use the cycles as maps from $\mathbb Q_\ell(1)$. Their coefficient supports have ranks **two and one**. Valuations above 5 and 7 give independent functionals on the two Kummer inputs. Equivalently no global basis change can equate these tensors.

Yet every unmarked finite-place restriction away from $\ell$ agrees up to a local choice of basis. Rational local Kummer there only sees valuation, since the finite torsion and pro-residue-characteristic unit groups contribute zero after rational $\ell$-adic completion. Over 5 the classes agree, over 7 swap the axes, and elsewhere both vanish. A single shared $A/D$ measurement above 7 separates for $\ell\ne7$, while $(A+B)/D$ fails. In the two-model axis-permutation experiment only one relative bit matters. The omitted places over $\ell$ are essential to the statement.

The [historic octic experiment](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory321-hodge.md) gives a geometric route. Form the higher Chow products $A\cdot\{5\}+B\cdot\{7\}$ and $A\cdot\{35\}$ and test their regulator maps with these projections. Repeat with a free parameter and recover the original cycles by boundary residues. Use the actual degree-seven graph in the [pencil experiment](campaign62_pencils.md) as a second test with identity and real multiplication contractions. Track the smallest **coefficient** subobject in [XVI.A](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/XVI.A/paper.tex#L1295-L1335), the closed carrier, the class of cycles allowed and the ability to reuse one cycle separately. This calculation neither lowers the [section-degree interval](campaign62_scroll.md) nor proves a new general case of the Hodge conjecture.

## 3. From scalar returns to a height that resolves angles

The identities of §5 follow from the [LVI resultant](campaign56_returnlayers.md) and the two Euler logarithms. A useful finite-board inverse uses Dirichlet convolution. If $H_n/4=\varphi(n)$, then
$$
 ((\varphi\log)*\varphi^{-1})(n)=(n-1)\Lambda(n).
$$
This follows by logarithmic differentiation, or by comparing each prime power, and only needs the divisor table through $n$. On [Theory 168's Hilbert space](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory168_bost_connes.py) with $M_d e_i=e_{di}$, the exact-order projector for $e_k\mapsto e^{2\pi i k/m}e_k$ is $\sum_{d\mid m}\mu(d)M_dM_d^*$. Restricted to the first $m$ indices it has trace $\varphi(m)$. The same basis has energy $\log k$ on $e_k$. This realizes the count and clock together and leaves sheet permutations undetermined.

The chosen circle matters. Parameterize the projective square shell by integer perimeter index $j\bmod 4n$ from a corner. Primitivity means $(j,n)=1$. Fourier coefficient $m$ is zero unless $4\mid m$, in which case it is $4c_n(m/4)$ by grouping four translates. Thus side frequency one gives $4\mu(n)$. For the actual [angular observer](lvii_pilot/gln/square.md) $T=(z/\bar z)^4$ the normalized primitive sum is instead
$$
 A(n)=\sum_{\substack{1\le t\le n\\(t,n)=1}}
 \left(2\left(\frac{n^4-6n^2t^2+t^4}{(n^2+t^2)^2}\right)^2-1\right).
$$
Reflection gives the displayed real part. Already $A(2)A(3)\ne A(6)$. Thus the Euler-product success of a perimeter observer need not transfer to a physical angle. This also supplies a [Jones](campaign62_jones.md) control for the [height proposal in the note](lxii_atc/note.md). Preserve the points, alter the embedding or height and demand an actual decoder on a held-out coefficient, with auxiliary variables and costs recorded.


**An exact prediction on archived data.** On one side $R+it$, $-R<t\le R$, attach the height $h=R/\gcd(R,t)$. Coincidence of $T$ means a rotation through a multiple of $\pi/4$. Besides the axial pair $0,R$ of height one, compare a reduced positive slope $u/a$ and its mate $-(a-u)/(a+u)$. The reducing divisor of the latter is 1 or 2. Thus their heights are coprime and distinct, the larger is odd and less than twice the smaller. Conversely the sorted heights $a<b$ give the pair $((b-a)/a,-(2a-b)/b)$ and its mirror. Both fit exactly when $ab\mid R$. Hence full angular moments have raw one-side nullity
$$
 1+2\,\#\{2\le a<b<2a:\ b\text{ odd},\ (a,b)=1,\ ab\mid R\}.
$$
At 180 the pairs $(2,3),(3,5),(4,5),(5,9)$ predict nine raw collisions. The [centered experiment](campaign60_instruments_angles.md) has two cycles after additional constraints. A second sequence of moments weighted by $h$ resolves every nonaxial pair by a two-by-two system. A single primitive shell of height above one has no such pair. The inherited [wave masks](campaign61_waves_field.md) on $180k$ use sites with $30\mid t$, all imprimitive. Zero-extending only primitive data **before** the same linear mask should kill this contribution. Re-centering or refitting after removing sites requires a separate control. Keep the failed [14,940](campaign61_waves_field.md) and [15,660](campaign62_waves.md) comparisons.

**Which digit needs a section?** In [the Ramanujan model](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory148-Ramanujan-orbit-kernel.md), translate units modulo $p^a$ by a compatible $B$. Each translated set omits exactly the class $B\bmod p$. Even all Fourier coefficients with the reduction arrows lose every higher digit. Supply the zero-high-digit section on the old representatives *before* translating. Given $c=B\bmod p^a$, a carry occurs at $u\ge p^a-c$, on $C=c-\lfloor c/p\rfloor$ of the $N=\varphi(p^a)$ units. The new digit average is
$$
 \zeta_p^{B_a}(1+C(\zeta_p-1)/N).
$$
Its magnitude is at least $\cos(\pi/p)$ for odd $p$. At $p=2$, $a\ge2$ the ordinary and upper-half-signed averages have magnitudes $|1-2C/N|$ and $2\min(C/N,1-C/N)$ by counting in the two halves. Choosing with the known lower digits guarantees at least $1/2$. For $a=1$ the unique unit suffices. Reverse the [carry](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191-kummer-carry-formula.md) experiment by averaging all sections. This removes the mark.

## 4. A cost-preserving replacement, and nine tests that forbid it

Take [Theory 133's reduced words](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory133_mixing_dynamics.py), with capital letters denoting inverses of
$$
 g=\begin{pmatrix}34&21\\21&13\end{pmatrix},\qquad h=\begin{pmatrix}97&-231\\21&-50\end{pmatrix}.
$$
The [period-five example](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory135-period-five-roof-witness.md) compares `ggghh` and `gghgh`. Endpoints and the three additive readings agree. Signed traces are $-183060817$ and $146001035$. For the additive observer either replacement remains legal in every surrounding reduced word. Geometric length already separates them.

For any equivalence respecting length, endpoints and substitution on both sides, a distinct equivalent pair of length $L$ lets us reduce the lexicographically larger word wherever it occurs. Termination suffices to produce an avoiding representative. Of the $3^{L+1}$ extensions at each state at least two use a legal connector followed by the forbidden word. Thus growth of the quotient is bounded by $\log(3^{L+1}-2)/(L+1)$, giving $\log(727)/6<\log 3$ here. The cost and substitution hypotheses do real work. The [XXIX manuscript](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L2585-L2629) has its own arithmetic price conditions.

Conversely, fix the endpoint type and buy nine absolute closure traces using these cores.

~~~text
ggggh  ggghh  gghgh  gghGh  gghhh  ggHgh  ggHGh  ghggh  ghghh
~~~

For a matrix with rows $(a,b),(c,d)$ flatten its symmetric square as $(a^2,ab,b^2,2ac,ad+bc,2bd,c^2,cd,d^2)$. The nine rows have determinant 1 modulo 29. All start with `g` and end with `h`. Two common guard letters, one on each side chosen for the endpoint type, make all the closures cyclically reduced. The additional length is seven. Multiplication on both sides preserves spanning. Squared trace minus one gives the symmetric-square trace. The trace pairing therefore recovers the subject's symmetric square, determining it up to sign and the based word by the historical projective ping-pong argument. This requires powers among the allowed returns and individual labels. Transfer this test to the [braid panel](campaign26.md) and [moving gadget problem](campaign62_displaced.md) by pricing the guards and testing whether fixed continuations remain legal without feedback.

A counterexample for weaker growth observations is the full bilateral $b$-shift under $y_i=x_{i+1}-x_i\bmod b$. Both sides have identical periodic counts and entropy. Each finite output block has $b$ lifts with one more input letter. A primitive period-$n$ output lifts to period $n\,\mathrm{ord}(\sum y_i)$ in the additive group. The constant 1 costs period $b$. One initial letter restores the whole trajectory. This isolates what growth forgets for the digit, RDIC and return-time studies.

## 5. The missing base point of a cotrace

The determinant cancellation of §6 is correct in the common convergence domain. A refinement from [Theory 139](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory139-cyclic-cotrace-descent-firewall.md) matters for interpreting the commutator. For upper triangular affine transports $(\alpha,\beta)$ the value $\beta(p)$ at $\alpha(p)=1$ survives a change of splitting but becomes $\alpha(u)\beta(p)$ on $upu^{-1}$. The reported $-1/2$ needs a base point and fixed graded frames, or a compensating dual section. For two nonresonant words with affine fixed points $x_u,x_v$,
$$
 \beta([u,v])=(1-\alpha(u))(1-\alpha(v))(x_u-x_v).
$$
This follows by comparing translations of $uv$ and $vu$. Two individually split cyclic restrictions can jointly require a nonzero extension when the fixed points differ. Compare a true equivariant contraction with the [derived cotrace](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory139-derived-cotrace-theorem.md) before attributing a scalar to an unbased orbit. Feed the obstruction back into the Hodge experiment by testing one common trivialization across the two places.


## 6. A common half can preserve a lost torsion measurement

There is a direct arithmetic control in [the guide's account of XVI, Example 47.2](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L1595-L1613). On $y^2=x^3-25x$, $R=(-10+5i,25+25i)$ doubles to $Q=(-4,6)$. The conjugate difference is $(-5,0)$. The indicated discrete Kummer class disappears after restriction to $\mathbb Q(i)$. At 13, reducing the two choices $i=\pm5$ gives $(2,7)$ and $(4,4)$. Both double to $(9,6)$, and their difference is $(8,0)$ of order two. Subtracting the same chosen local half from both images cancels in the difference. Choosing each image as its own origin erases it.

This tests the [old torsion measurement](campaign54_cohomology.md), [quotient stabilization](campaign56_quotients.md) and [integral period choice](campaign61_collapse_kummer.md) on an actual finite fiber. In reverse conceal the common choice and charge a relative two-torsion label, then make the analogous change to the scroll projections. The latter experiment used rational coefficients and detects rank, so its successful projection cannot by itself recover finite torsion. The local calculation verifies the fiber arithmetic only. Counting two observation axes also leaves the dimension of each allowed observation unspecified.

## 7. A price test on the original seven products

In [Theory 147](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory147_interaction_strassen.py#L423-L448) the seven-product rule pays 18 additions against four in the naive block. Fix a common child cost $M$ and block-addition cost $A$. The local saving is $M-14A$. A tie at one level can already break at the next because the child now costs a whole routine. The [sharing rules](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory157-sharing-cost-algebra.md) add a separate storage decision.

Use the [actual seven](fiftynine/gocstep.py) to test whether equality survives insertion into both larger contexts. Keep child tariffs equal first, then expose one stored value to failure. The [six new purchases](campaign62_calibrations49.md) and [gain test](campaign62_displaced49.md) supply a reverse experiment. Buy another outer row before the loss and ask whether it removes the obstruction with the same late budget. Equality of tensor outputs or a single tariff cannot establish the hypothesis of substitution at every position.
