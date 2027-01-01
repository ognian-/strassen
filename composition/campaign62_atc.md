# The arithmetic tensor curve as a test of what the observer supplies

[Research note, with local links made relative](lxii_atc/note.md) · [Deletion and resource prices](campaign62_atc_loss.md) · [Historical and current transfers](campaign62_atc_context.md) · [Local checks](sixtytwo/atc.py) · [Results](../artifacts/campaign62/atc.json) · [Tests](../test_composition62_atc.py)

**Include this across the six investigations.** The most informative experiment starts with one fixed representation and varies which modifications the observer can actually make. Paying for an extra representation, identifying a missing position, identifying a common frame and changing the root of a recurrence are four different operations. We now have examples where each changes the answer.

This is a late LXII assessment and mathematical pilot. The extensions proposed below remain separate from the already completed experiments. I checked selected source statements in the [December 30 series](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/README.md), especially III, X, XVI.A and XXIX. Its global assertions are manuscript claims throughout, subject to the [repository notice](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/README.md). Local calculations below use the displayed representation model directly. Historical overlap is evidence for useful transfers, without an inference of influence or priority.

## 1. The inversion is correct, and it has a second interpretation

Use the note's conventions. At time $j$ set $r=q^{-j/2}$ and $x=\chi_1$. Write $\chi_m=U_m(x/2)$ and let $\mu_0$ be the Haar distribution of $x$ on $SU(2)$. The [local formula in the guide](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L504-L553) weights it by $(1-rx+r^2)^{-1}$. Tensoring with $S_m$ gives a scalar $C_m$ per mark. With a known bound $D$, the vector of visible traces $h_k=\operatorname{tr}(\Phi^j\mid E_k^I)$ is transformed to $C=Gh$, with
$$
 G_{mk}=\sum_{a=0}^{\min(m,k)} r^{m+k-2a},
 \qquad G=L L^t,\quad L_{ma}=\mathbf1_{a\le m}r^{m-a}.
$$
Thus $\det G=1$. Take successive differences $C_m-rC_{m-1}$, then the transpose operation. The inverse diagonal is $1+r^2$ except the final one, which is 1. Both neighboring entries are $-r$. Its exact maximum error multiplier in the uniform norm is $1$ at $D=0$, $1+r+r^2$ at $D=1$, and $(1+r)^2$ thereafter. This recovers traces, including possible zeros on nonzero spaces. It does not reconstruct inertia or a nonsplit extension. The factorization uses subtraction in the decoder. A signed virtual representation would be a different purchase.


### The hidden tree in the local law

There is a direct continuation of [Theory 152's polynomial bridge](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory152-poly-character-bridge.md), [radial boundary defect](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory152-radial-boundary-defect.md) and [Kesten moments](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory152-Kesten-moments.md). Let $d\nu_\pm=d\mu_0/(1\mp rx+r^2)$. Under the plus law the polynomials
$$
 P_0=1,\quad P_m=\chi_m-r\chi_{m-1}\quad(m>0)
$$
are orthonormal by the same triangular calculation. In this basis multiplication by $x$ is the adjacency of a half-line with **one loop of weight $r$ at its root**. Indeed $xP_0=P_1+rP_0$ and $xP_m=P_{m+1}+P_{m-1}$ for every $m\ge1$. Reflection negates the loop.

Average the two laws with equal weights. The result is the normalized tree vacuum for the $(q^j+1)$-regular tree, with adjacency divided by $\sqrt{q^j}$. Conversely one linear tilt of this vacuum gives the arithmetic law.
$$
 d\mu_K=\frac{1+r^2}{(1+r^2)^2-r^2x^2}\,d\mu_0,\qquad
 d\nu_+=\left(1+\frac{rx}{1+r^2}\right)d\mu_K .
$$
For a proof put $\Phi_0=1,\Phi_1=x,\Phi_m=\chi_m-r^2\chi_{m-2}$ for $m\ge2$. The moments of $\chi_m$ under the two laws are $(\pm r)^m$, so every positive $\Phi_m$ has average zero. The first downward coefficient of multiplication by $x$ in this monic basis is $1+r^2$, every later one is 1. Counting children per vertex from the root gives precisely these products of forward and backward weights. This proves equality of all moments on compact intervals.

**A failed interchange gives a measurable correction.** Keep depths $0,\ldots,h$. The first return walk lost by truncation, at length $2h+2$, climbs straight up and comes straight back. Its weight is 1 for either loop and $1+r^2$ for the tree. Hence averaging the truncated loop models overshoots the truncated tree by $r^2$. At $q=2,j=1,h=2$, [Theory 159's building calculation](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory159-building-moment-boundary.md) has full and truncated moments $87/8,75/8$. The loop prescription predicts a third value $79/8$. This is an exact reverse test of the proposed bridge on an old example.

### Availability of marks and the price of clearing denominators

The [isogeny change](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory152-PGL2-Satake-shadow.md) suggests allowing only even marks as for descent through $SU(2)\to SO(3)$. For unrestricted subjects the exact nullity with **all** even marks is $\lfloor D/2\rfloor$. Beyond the bound, $C_{D+s}=r^s C_D$. Thus the observed coordinates in the invertible finite transform are the even ones and the endpoint, counted once each. At $D=1$ the tail saves the missing coordinate. For $D\ge2$ add a small multiple of $(-r,1+r^2,-r,0,\ldots)$ to the input. Only $C_1$ changes. Restrict the subject itself to summands with even $k$ instead and a positive definite principal minor recovers everything. Averaging the measure, restricting the mark and projecting the subject have different consequences.

There is an integral analogue for the [Theory 150](campaign13.md) and [lattice](campaign61_scroll_lattice.md) investigations. Fix $r=1/b$ with $b>1$ integral and an integral input lattice. Clearing denominators by $b^{m+D}$ in row $m$ gives Smith list
$$
 (1,b^{D+2},b^{D+3},\ldots,b^{2D+1}).
$$
The entry in column $k$ becomes $b^{D-k}\sum_{a=0}^{\min(m,k)}b^{2a}$. Subtract preceding rows from the bottom up, then replace column $k$ by itself minus $b$ times the next in increasing order. The first $D$ columns now have their only entries $-b^{D+k+2}$ in rows $k+1$. The last starts with 1. Clear below that pivot.

Uniform clearing by $b^{2D}$ gives $(1,(b^{2D+2})^{[D]})$. Indeed $b^2 G^{-1}$ is integral with determinant $b^{2D+2}$ and leading order-$D$ minor $1+b^2+\cdots+b^{2D}$, coprime to this determinant. Invert its Smith form and multiply by $b^{2D+2}$. These two answers concern specified input and output lattices. The unrestricted complex trace problem has no such lattice charge by default.


## 2. Trading waits for one mark at every scale

The note's dimension 16 example checks. At $q=4$ the least common dimension for a first unmarked difference at any specified time $n\ge2$ is **exactly $n$**, even requiring separation with $S_1$ at time one. The weighted eigenvalues on the inertia-fixed ends give the unmarked power sums. Pad by zeros to the common dimension. Newton identities force all subsequent sums once that many initial values agree.

For sharpness let $\theta=\pi\lfloor n/2\rfloor/n$, $\rho=e^{i\theta}$, $\sigma=\bar\rho$, $d=\rho^n=\pm1$. Choose $|c|=1/2$ with $\Re c=\cos\theta$ and put
$$
 Q(z)=\frac{z^n-d}{(z-\rho)(z-\sigma)},\qquad B(z)=z(z-c)Q(z),\qquad A(z)=B(z)+d .
$$
Use the roots of $Q$ as $S_0$ phases and $2c$ as one $S_1$ phase for $B$. The zero is padding. Use all roots of $A$ as $S_0$ phases. They have unit modulus since
$$
 (z-\rho)(z-\sigma)A(z)=z^{n+1}(z-c)+d(1-\bar c z).
$$
Indeed $|z-c|^2-|1-\bar c z|^2=(|z|^2-1)(1-|c|^2)$ gives strict magnitude inequalities on either side of the circle. The first $n-1$ sums agree, the $n$th difference is $-nd$. At time one $C_1-r C_0=h_1$ for these two lengths and the gap has modulus 1. The proof works with $|c|=q^{-1/2}$ and phase $c/|c|$ whenever $q^{-1/2}\ge\cos\theta$, hence for every even delay at any place.

At delay three take $A$ phases $-1,(3\pm i\sqrt7)/4$ and $B$ phases $1$ on $S_0$, $-1$ on $S_1$. The first two unmarked answers are $1/2,5/4$. The third answers are $-17/8,7/8$. The first marked answers are $1/4,-3/4$.

## 3. What can be bought globally

**Conditional one-place realization.** [III, Theorem 1.1](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/III/paper.tex#L138-L171) identifies the finite stabilizer through $(\phi_v,V_p)$ with $W_{F_v}\times SU(V_p)$, using the plane marked by $y^2+xy=x^3+p$. In that model at $v\mid p$ the global restriction of $\operatorname{Sym}^m V_p$ supplies exactly $S_m$ with trivial Weil action. With the [time coordinate](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L504-L553) and [Frobenius convention](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L623-L647), the global character $t\mapsto e^{i\alpha t/\log q_v}$ supplies any desired phase $e^{i\alpha}$ at this place. Conjugate the phase if the clock is reversed. At $q=4$ use the inert prime 2 of $\mathbb Q(\sqrt5)$, as $x^2-x-1$ is irreducible modulo 2. Thus in the stated representation category this realizes both examples and the open trace neighborhoods used for [the price bounds](campaign62_atc_loss.md) with the dimensions unchanged. This says nothing about cuspidality or motivic realization of arbitrary phases.

With several places, one time character prescribes a tuple $(e^{is\log q_v})_v$ with **one** real $s$. For two equal norms these phases must coincide. For distinct rational primes a phase 1 at the first forces the phase at the second into a countable set. Test exact and approximate prescriptions separately. Additional compact characters and the effects of the same plane at the other places require new checks.

**Changing the prior.** The [LVII experiment](lvii_pilot/gln/monodromy.md) and [historical WD comparison](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory159-wd-satake-nonfaithful.md) allow different hypotheses. In the centered bounded-unitary class the full ordinary semisimple Weil representation already determines the strings. For each unitary irreducible $\tau$, if $f_\tau(a)$ counts occurrences twisted by exponent $a$, the number of strings of length $k+1$ is $f_\tau(k/2)-f_\tau(k/2+1)$. This follows by cancellation of the longer centered strings. Fixing those ordinary Weil data removes the delay example. Keeping only the bounded factor or allowing arbitrary noncentered Weil strings changes the problem. Keep arithmetic versus geometric Frobenius and dualization explicit in any Lean transfer.


## 4. Recommended inclusion

Keep the existing 59 questions. Use the curve as a shared experiment in **what the observer supplies**. The first three priorities have independent tests in both directions.

1. **Which marks are available?** Reconstruct the tree law from the arithmetic return, then predict the arithmetic boundary correction from a finite building. Repeat after changing the isogeny, residue degree or common time character. Price one permissible mark against waiting and against revealing a second place. A formalization can begin with the finite triangular inverse and power sums, independently of any global theorem.
2. **Can one identification serve every observation?** Test the [Hodge axes and reflected matrices](campaign62_atc_context.md) under a common frame. In reverse start from the physical multiplication or geometric projection and predict which joint reading must change. Compare position disclosure, orientation disclosure and a paid section. Apply the [multiple-loss theorem](campaign62_atc_loss.md) only to the scalar contract. A joint Pfaffian is a different purchase.
3. **Are the legal continuations preserved?** Test the nine guarded word completions, physical height moments and digit lifts in [the transfer studies](campaign62_atc_context.md). Vary the allowable insertion sites in a gadget or a braid. Ask whether a replacement remains legal at every occurrence and whether the witness can be transported back at the original price. Preserve the counterexamples from cyclic cotrace, the competing quartics and the full shift.

The tests above include deductions and finite checks. No global proof audit, new Lean certificate, new wave forecast or assertion that a particular local tariff extends to an admissible arithmetic price is included.
