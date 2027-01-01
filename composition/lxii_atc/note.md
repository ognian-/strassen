# The arithmetic tensor curve through Geometry of Context

1 January 2027 · Research note for the main thread · Read-only comparison and proposed extensions

**Which part of an arithmetic observation belongs to the object, and which part did the observer supply?** The December 30 series gives us three unusually concrete ways to ask this. Change the tensor price that constructs the space. Change the representation carried around a closed orbit. Finally, keep all values but remove the name of a lost measurement. Each change has a different mathematical effect.

I recommend starting with the local return experiment in §§2–4. It has a short independent proof, a pair of honest local representations, and a sharp difference between losing a value and losing its position. Then test the limits of the same approach on extensions, geometric supports and changes of price. This fits both questions in the [LXII plan](../../composition/campaign62_plan.md) and can be added to the existing investigations without removing any recurring assignment.

## 1. What is founded in earlier work?

[OpenAI, The arithmetic tensor curve, December 30 edition, guide to the 39 manuscripts][guide] · [Repository verification notice][notice] · [Our earlier ATG comparison](../../atg_comparison.md)

I read the guide and selected statements and constructions, and searched the sources of all 39 papers for direct references to Milanov, the project names, repository and RDIC. I found no evidence of direct attribution to either of our projects. The [stated construction][prices] starts from Euclidean tensor prices, Volker Strassen's asymptotic spectrum, adelic comparison and an admissibility test attributed to Rodgers. The mention of Strassen there refers to the mathematician. Our own [LIV arithmetic cohomology work](../../composition/campaign54_cohomology.md) explicitly builds on earlier OpenAI manuscripts.

There is genuine earlier mathematical work on our side. The [October 22 archive][pc] contains the primitive orbit, vector transport and extension calculations below. LVI and LVII predate the edition and already ask about return weights and the cost of recovering monodromy. LXI is a later comparison. Chronology establishes what was available in our work. It cannot settle influence, priority or independent invention.

The large global results below are **claims of the manuscripts**. I have not audited their proofs. The elementary deductions in §§2–5 and the finite language examples in §7 can be checked without assuming their global theorems. They carry no literature-priority claim.

## 2. One time, many marks, an exact inverse

[Guide on local parameters and returns][local] · [Paper III][iii] · [LVII monodromy and probe prices](../../composition/lvii_pilot/gln/monodromy.md) · [Lean kernel calculation](../../composition/lvii_pilot/gln/Chain.lean) · [Conventions](../../composition/lvii_pilot/gln/normalization.md)

LVII fixes the semisimple Weil action and buys entire inverse local polynomials of tensor products. Projection onto a chain endpoint recovers a twist of $\ker N^k$. Paper III suggests a second experiment in which we buy **one averaged trace at one positive time** per representation. The observation and the prior knowledge both change. In particular use arithmetic Frobenius here. LVII uses geometric Frobenius in the displayed chain model. Track duals and twists before transferring any formula.

At a finite place of residue size $q$, work locally with a unitary representation of $W_{F_v}\times SU(2)$ and write
$$
 V=\bigoplus_{k=0}^{D} E_k\otimes S_k,\qquad S_k=\operatorname{Sym}^k\mathbb C^2 .
$$
Here $S_k$ has dimension and monodromy length $k+1$. The LVII chain subscript instead denotes length. Fix $j\ge1$, let $r=q^{-j/2}$ and set
$$
 h_k=\operatorname{tr}(\Phi^j\mid E_k^{I_v}),\qquad
 f(u)=\sum_k h_k\chi_k(u),\qquad \chi_k=\operatorname{tr}_{S_k}.
$$
The probe $S_m$ has trivial Weil part. With normalized Haar measure the reading on $V\otimes S_m$ is
$$
 C_m=\int_{SU(2)}\frac{f(u)\chi_m(u)}{1-r\chi_1(u)+r^2}\,du
     =\sum_k h_k\sum_{a=0}^{\min(m,k)}r^{m+k-2a}.
$$
The second equality follows from the character series for the reciprocal denominator and Clebsch–Gordan. In particular $C_0=\sum r^k h_k$.

**Local inversion.** With $C_{-1}=0$,
$$
 \boxed{h_m=(1+r^2)C_m-r(C_{m-1}+C_{m+1}).}
$$
Indeed $\chi_1\chi_m=\chi_{m-1}+\chi_{m+1}$ with $\chi_{-1}=0$. The linear combination cancels the density inside the integral. The characters are real and orthonormal, leaving exactly $h_m$. Equivalently the averaging kernel is the Green matrix of this tridiagonal difference operator on the half-line.

If $D$ is known, $C_{D+s}=r^s C_D$ for $s\ge0$. Use $C_{D+1}=rC_D$ to close the last row. Thus $C_0,\ldots,C_D$ suffice, including $D=0$. Uniform additive error $\epsilon$ on those individual readings gives maximum recovered error at most $(1+r)^2\epsilon$ with exact $r$. A missing reading reconstructed by adding several noisy readings incurs its own cost.

**Scope.** We recover one inertia-fixed Frobenius trace per block length. A trace can vanish on a nonzero space. These data do not determine the inertia representation, an arbitrary mixed extension or a global coefficient. For a unitary local parameter the *entire* Euler polynomial already separates the visible lengths by the moduli $q^{-k/2}$ of the weighted Frobenius eigenvalues. The gain here is trading elapsed time for additional marks. Whether these local probes occur as restrictions of permitted global coefficients is a separate realization problem.

## 3. A pair that trades two waits for one mark

Take $q=4$, trivial inertia, and the same total dimension 16. Define two local unitary parameters by giving the eigenvalues of arithmetic Frobenius on the multiplicity spaces.

* $A$ has only $k=0$. Take four copies of $1$, the pair $i,-i$, and two complete copies of the fifth roots of unity.
* $B$ has only $k=1$. Take eight copies of $1$ on $E_1$. Each carries the two-dimensional $S_1$.

| Return $j$ | Unmarked $A$ | Unmarked $B$ | Mark $S_1$ on $A$ | Mark $S_1$ on $B$ |
|---:|---:|---:|---:|---:|
| 1 | 4 | 4 | 2 | 10 |
| 2 | 2 | 2 | $1/2$ | $17/2$ |
| 3 | 4 | 1 | $1/2$ | $65/8$ |

For $A$ the unmarked value is $4+i^j+(-i)^j+10\mathbf1_{5\mid j}$. Its marked value is $r$ times this. For $B$ they are $8r$ and $8(1+r^2)$ with $r=2^{-j}$. The first two unmarked positive returns agree. Waiting until the third or paying dimension two at the first separates the pair. The example deliberately varies the Weil data and does not compete with LVII's fixed-Weil lower bounds.

**Prospective test.** Fix total dimension, allowed probe dimensions and the cost of waiting. Find the smallest pair exhibiting each delay, first with freely varying unramified data, then with LVII's prior restored. Charge an entire polynomial differently from one coefficient. Compare with the [two genuine geometric loops](../../composition/campaign61_collapse_cycles.md#returning-the-marked-measurement-to-a-braid), where the shortest successful continuation also costs two letters.

## 4. How much does the name of a lost reading cost?

This is a second deduction from the local model. It connects [LXI on unnamed pilots](../../composition/campaign61_renewal_references.md), the Green inverse, set incidence, RDIC and LVII probe prices.

**Contract.** Put $t=D+1$. At a fixed $j,q$, a fixed ordered panel may use arbitrary direct sums of the $S_m$, with trivial Weil part. One probe gives one exact scalar, regardless of its dimension. Charge the sum of the probe dimensions, and separately the largest dimension and the number of readings. Recover all $h_k$ for arbitrary local unitary data with the stated bound. With a single deletion the remaining readings stay in order. A named loss discloses the deleted position. An unnamed loss hides only that position. There is no feedback or additive offset.

| Required guarantee | Least readings | Least total dimension | Least peak dimension at the least reading count |
|---|---:|---:|---:|
| No loss | $t$ | $t(t+1)/2$ | $t$ |
| One named loss | $t+1$ | $t(t+1)$ | $t+1$ for $t\ge2$ |
| One unnamed loss | $2t$ | $t(t+1)$ | $t$ |

For $t=1$ the peak is one throughout. All three minima in each row can be attained together.

**Why dimension arguments are legal here.** Use real traces in a neighbourhood of zero. Two unramified Frobenius phases $e^{\pm i\theta_k}$ on each $E_k$ give $2\cos(j\theta_k)$ independently. The invertible map of §2 makes $C=(C_0,\ldots,C_D)$ range over a real neighbourhood of zero too. Thus a rank defect produces actual local collisions even with these multiplicities fixed. This is a lower bound for the stated local class, without an assertion of global realizability.

**Total cost.** Each summand $S_m$ touches only coordinate $C_m$ if $m\le D$ and only $C_D$ with a known scalar if $m>D$. Touching coordinate $C_{w-1}$ costs at least $w$. Every coordinate must occur in at least two distinct rows to tolerate one deletion. Summing gives $2\sum_{w=1}^t w=t(t+1)$. Without loss one copy of each is optimal.

**Named deletion.** At least $t+1$ rows are necessary by rank. Take a path of $t$ edges carrying weights in order $t,1,t-1,2,\ldots$, stopping when all weights have occurred once. Edge $w$ carries $S_{w-1}$. Each vertex buys the sum of its incident representations. Delete any vertex reading. Root at that vertex and peel the other vertices from the leaves, subtracting known edge values. Every surviving square incidence matrix has determinant $\pm1$. The path pays each edge twice, and the largest adjacent sum is $t+1$ for $t\ge2$. A peak of $t$ would force two pure copies of the most expensive coordinate. Deleting a different row would leave two identical rows among the $t$ survivors. This proves the peak bound at minimum length.

For $t=4$ the edge order $4,1,3,2$ gives the five readings
$$
 C_3,\quad C_3+C_0,\quad C_0+C_2,\quad C_2+C_1,\quad C_1.
$$
This uses the actual direct sum operation on local representations.

**Unnamed deletion.** Let $L$ be the panel length and $M$ its real matrix on $C$. Deleting the first or the last row gives two maps of rank $t$ into $\mathbb R^{L-1}$. Their images intersect in dimension at least $2t-(L-1)$. On a common output the two inputs must coincide, since both may be scaled into the realizable neighbourhood. Equality of the two shifted lists for one input forces all its original readings to be constant. The intersection therefore has dimension at most one, giving $L\ge2t$. Conversely transmit each $C_m$ twice consecutively. After one deletion, the odd positions of the surviving list, counted from one, recover every $C_m$. This also attains the lowest possible peak and total cost.

**Consequence for Geometry of Context.** Supplying the lost position saves exactly $t-1$ readings at the same minimum total representation dimension. At that shorter length the largest representation must grow by one for $t\ge2$. A claim that knowing more makes the experiment cheaper depends on the resource being measured.

**Checks and next tests.** Exact rational checks in the side conversation verified 3,276 entries of the finite inverse for $D=0,\ldots,12$ and $r=1/2,1/3,3/5,9/10$, including the last row. All 230 single-row deletions of the paths for $t=1,\ldots,20$ had determinant of absolute value one. The values $3/5$ and $9/10$ test the kernel outside the prime-power model. These checks ran in memory. The formulas above specify the checks. For review, test an adversarial unknown gain, one wrong value, and two unnamed deletions separately. Compare the path's accumulation of noise with the star's peak dimension. Require any global implementation to exhibit its coefficient objects and their actual costs.

## 5. The same circle gives their arithmetic clock and their first height count

[LVI all-pairs return geometry](../../composition/campaign56_returnlayers.md) · [Guide on periods][local] · [Guide on point counts][quartic]

For $E_m$ the points of exact order $m$ on the circle, $|E_m|=\varphi(m)$. Put $P(m,n)=\prod_{x\in E_m,y\in E_n}|x-y|$ in complex coordinates. The classical cyclotomic resultant used in LVI gives, for any observer $m\ge1$ and $n>1$,
$$
 A_m(n)=\frac{\log P(m,mn)}{|E_m|}=\Lambda(n).
$$
A prime-power interaction before taking logs has $P(m,mp^a)^{1/|E_m|}=p$. Direct mean log weight is $\log p$ and the path of $a$ covers has total weight $a\log p$. These are exactly the primitive weight and elapsed return time over $\mathbb Q$. Over a finite place of residue degree $f$ the proposed period is $f\log p$. An observer must supply the sheet permutation to recover $f$.

Summing interactions gives the logarithmic derivative, while summing layer sizes gives a height count.
$$
 \sum_{n\ge2} A_m(n)n^{-s}=-\zeta'(s)/\zeta(s)\quad(\Re s>1),
 \qquad H(s)=4\sum_{n\ge1}|E_n|n^{-s}=4\zeta(s-1)/\zeta(s)\quad(\Re s>2).
$$
The second is exactly the naive height zeta function of $\mathbb P^1(\mathbb Q)$ used to motivate Paper XX. Primitive integer pairs on the boundary of the square of radius $n$, modulo simultaneous sign, number $4\varphi(n)$, including four at $n=1$. The first counts interactions, the second counts states. They determine one another coefficientwise via
$$
 \boxed{\log(H(s)/4)=\sum_{n\ge2}\frac{n-1}{\log n}\, A_m(n)n^{-s}}\qquad (\Re s>2).
$$
Expand the two Euler logarithms or compare the coefficient at $p^a$, which is $(p^a-1)/a$. These are classical identities viewed together through our return experiment. They do not construct the global curve or establish a zero theorem.

**New test.** On a finite board recover one table from the other by formal Dirichlet series, using only coefficients through the tested size. Then change the observer by retaining signs, a marked chord, or a sheet permutation. Find a pair with identical two scalar tables and different first ordered return. On the marked model demand composition of successive returns, including both routes around a diamond. On the unmarked model changing $m$ alone cannot help. Preserve the [failed matched wave forecast at 14,940](../../composition/campaign61_waves_field.md). The coefficient identity makes no prediction about the performance of a truncated zero sum on an Ulam spiral.

## 6. Which information survives an Euler product?

[Theory 136.78][p136] gives a vector transfer determinant over primitive symbolic words $p$, with factors $\det(I-z^{|p|} q_p^{s+j}\rho(p))$ for $j\ge0$. In the convergence region the ratio of the determinants at $s$ and $s+1$ cancels the positive shifts. At $z=1$ the remaining factors have the local inverse Euler form. Here $q_p$ is a contraction and $p$ a symbolic orbit. Identification with arithmetic primes would require a separate construction.

[Theory 138][p138] and [Theory 139.53][p139] give a crucial negative control. On the commutator the matrices
$$
 \begin{pmatrix}1&-1/2\\0&1\end{pmatrix}
 \quad\text{and}\quad I_2
$$
agree on every ordinary power trace and determinant. The filtered cotrace gives $-1/2$ and zero. The commutator kills the relevant coboundary in that model. A raw off-diagonal entry on an arbitrary word need not be invariant. The nonsplit example is nonunitary, outside §2's unitary category. Even tensoring by arbitrary ordinary representations and taking the trace at that word multiplies two traces, so it cannot help.

The [mixed construction in XI–XIV][mixed] uses cocycles and differences of fixed points. [The height calibration][metric] gives an especially pointed comparison. The guide describes a rescaling of weight $-1$ extension maps that preserves the finite operators and quadruples a squared norm. One nonzero height supplies a normalization there. Our [LIV gluing obstruction](../../composition/campaign54_pinch.md) gives a separate case where the determinant glues and the prescribed sheaves can fail to glue.

**New test.** Run the same histories through the scalar, character, filtered cocycle and calibrated metric observations. For each transition exhibit a collision, an invariant distinguishing functional, or a proof that the proposed distinction is a choice of frame. Track whether the appropriate correction is an additive coboundary, a scale, or a genuine change of extension. Use the actual braid block as an ordered control. Its group and the arithmetic Selmer conditions need separate verification.

## 7. A test for a common context that can fail

[Paper XXIX][xxix] and the [guide's growth criterion][growth] are the closest match to [Geometry of Context](../../composition/context/README.md). In a chosen exhaustion, the series claims preservation of whole period matrices and Galois actions for systems contributing an asymptotically overwhelming share of independent coordinates. It then changes to a suitable fixed cost on Lie generators. Equality of exponential growth of the period transcendence degrees detects full agreement in that setup. The guide leaves open whether every pure system is common and whether all iterated extensions of common simple systems are common.

**Do missing distinctions recur inside arbitrary larger constructions?** This is the hypothesis to hunt for in our own lines. Two elementary controls explain why.

* With $b\ge2$ freely composable letters, forbid one word of length $L$ everywhere. Splitting into disjoint windows bounds the exponential rate by $\log(b^L-1)/L<\log b$. One forbidden internal pattern affects every long scale.
* Forget only the first letter. At length $n$ there are still $b^{n-1}$ records, with rate $\log b$. A later request for the first letter fails. The lost distinction cannot be inserted at every internal position under this observation.

**New test.** For a gadget substitution, a braid continuation and an RDIC fold, specify which replacements can be performed inside every larger legal expression, with the original budget and boundary data. Estimate growth only after reducing equivalent histories and recording the witness that each reduction remains legal. Check for unreachable or lower-growth components. Equal rates alone cannot certify equivalence in an arbitrary search. Demand actual transfers of future witnesses in both directions. The elementary counting argument illustrates a mechanism and does not prove XXIX.

## 8. Where to carry these tests next

| Study | What the manuscripts suggest | First discriminating experiment |
|---|---|---|
| Rational Hodge and supports | [XVI][xvi] studies support of Selmer classes. [XVI.A][xvia] gives least higher Chow degree $d-1$ for pushout from a smallest support of lowest weight $-d$, distinguishes embedding and reuse of one cycle, and proposes one smooth rational affine cubic for simultaneous attainment in finite-dimensional families. | On the [LXI fourfold](../../composition/campaign61_algebraic.md), separate one class, one support for a space, independently chosen cycles on a fixed carrier, and one prescribed cycle. Keep the 34–51 interval for some class, the 359 upper bound for a simultaneous integral support and the 396 translate requirement separate. Keep higher Chow degree and section degree as distinct costs. Test the [rival quartics](../../composition/campaign61_rulerinverse.md) before conjecturing that moments alone predict either. |
| Moving frames, harmonics, Niven and octonions | [XVIII][axis] rotates a stationary axis with eigenvalues fixed. At rank three the height shares become $\cos^2\varphi,\frac12\sin^2\varphi,\frac12\sin^2\varphi$. The deformed functions leave the cuspidal class. | Fix the spectrum and vary the marked projection. Determine which angle ambiguities survive a second transported axis, then a ternary product under an allowed multiplication-preserving frame. Price the orientation and the clock separately as in the [LXI plane experiment](../../composition/campaign61_spinorsplit.md). |
| Jones, gadgets, variables and degree | [XX][xx] claims that for each rank bound one smooth quartic with a specified embedding and positive integral height count encodes zero multiplicities for the indicated cuspidal family over $\mathbb Q$. The [guide][quartic] explicitly notes a collision of ordinates before further recovery. | First use §5 as an exactly checkable small model. Change the embedding or height while preserving the underlying space. Count variables, degrees, auxiliary coordinates, boundary convention and the recovery rule. Require a decoder for a held-out coefficient. An abstract isomorphism of varieties does not preserve the height count automatically. |
| Arithmetic geometry, folds and tensor prices | [I][prices] obtains compatible evaluations from a tensor price under additional hypotheses. [XXIX][growth] varies that price. | Hold the tensor and sites fixed. Change just one permissible resource or calibration. Separate invariance of the final scalar, the entire future response, and the transported witnesses. Check the admissibility hypotheses before transferring a local cost to the arithmetic construction. |

## 9. Recommended order of work

1. **Review and try to break §§2–4 first.** Independently derive both inverses, generate the two dimension-16 examples from eigenvalues, and test the three sharp price rows. If formalizing, isolate character orthogonality, the finite tridiagonal matrix, and the two deletion bounds. The existing Lean kernel lemma proves a different step.
2. **Ask where a mark must come from.** Compare buying one mark now against waiting on the same input. Attempt a local-to-global realization of one permitted probe, recording any obstruction. In parallel use §5 to identify what the scalar interaction tables already force before adding orientation.
3. **Attack the first failure of transfer.** Put the determinant-blind extension, the rival quartics and the first-letter example beside every proposed universal criterion. For each positive transfer supply the legal map, the preserved measurements, the cost, and a reverse check. Record a failed transfer as a result.
4. **Only then generalize the context.** The most promising common question is whether a missing local distinction can be repeated throughout legal larger objects. The path experiment shows exactly how much it can cost to supply one piece of context, even when the underlying object and total purchased dimension stay fixed.

The main research opportunity is to decide which changes of observer can be generated internally by the subject. Every successful internal reconstruction should be paired with a case where calibration, orientation, a label, or a realization still has to be supplied from outside.

[guide]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/README.md
[notice]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/README.md
[pc]: https://github.com/ognian-/poly_complex/commit/b0b5416e2567c51dce4047d60ee34fdc2055e96f
[p136]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory136-vector-primitive-Euler-product.md
[p138]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory138-twisted-primitive-Euler-product.md
[p139]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory139-commutator-cotrace-witness.md
[prices]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L213-L243
[local]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L504-L554
[mixed]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L1129-L1175
[metric]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L1264-L1294
[axis]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L1327-L1360
[quartic]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L1750-L1785
[growth]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/guide/guide.tex#L2585-L2629
[iii]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/III/README.md
[xvi]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/XVI/README.md
[xvia]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/XVI.A/README.md
[xx]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/XX/README.md
[xxix]: https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/XXIX/README.md
