# Campaign XI proposal · RDIC and Fox H on the same carry maps

**19 December 2026** · [Six existing experiments](campaign10.md#6-next-experiments) · [Pilot](rdic_fox_pilot.py) · [Exact results](../artifacts/campaign11/rdic_fox_pilot.json) · [Checks](../test_rdic_fox_pilot.py)

[Completed campaign](campaign11.md) · [Results for digits, RDIC and Fox H](campaign11_math.md)

**Keep all six lines and add two.** At 3,085,553 two ways of recording carries have identical values in OpenAI's arithmetic tensor geometry (ATG) at every prime and scale. Add decimal carries to each and only one acquires an order-four obstruction.

* **[XI-G · Real-dimensional incidence (RDIC)](#xi-g--rdic-and-compatible-lifts)** asks which loops admit several observations simultaneously. The marked loop coordinates explain the difference that the two initial values miss.
* **[XI-H · Fox H and Mellin transforms](#xi-h--fox-h-scale-dependence-and-reconstruction)** asks which arithmetic information survives averaging over random scales. We can recover a bounded valuation histogram from exact analytic coefficients even when a finite Fox H representation fails.

The [earlier comparison](../poly_complex_atg.md#7-rdic-metrics-and-spectra) had a three-vertex path illustrating the value of continuation and a [separate analytic obstruction](../poly_complex_atg.md#9-fox-h-functions-clocks-and-inverse-data). Campaign X now supplies integral maps with a common, labelled domain. The pilot below uses those maps. The arguments about projections, products and Mellin coefficients are deductions in this proposal. Section 5 lists the work still to do.

## 1. What to bring back

| Historical result in [the continuation][pc] | Use in XI |
|---|---|
| [Theories 177][t177] and [182][t182] distinguish chain degree, filtration, trace dimension and continuation. Equal spectra at every stage can hide different maps between stages. | Keep an integral loop basis and the maps on it. Change what is measured, then separately change the complex. |
| [Theory 192][t192] puts the weights $v_p(d)\log p$ of Pascal coefficients in one divisor vector. [Theory 197][t197] also tests a real dimension parameter in a curvature inequality. | Use the divisor weights of Smith factors. Keep the integer boundary degree. A curvature parameter needs its own generator and inequality. |
| [Theory 217][t217] uses a projection in a diffuse algebra to connect trace, heat and Mellin data. [Theory 315][t315] distinguishes a tensor product over the same base from independent copies. | Realize a local arithmetic measurement as a projection trace. Test explicitly which product reproduces it. |
| [Theories 213][t213], [218][t218], [219][t219] and [286][t286] separate finite exponential sums, continuous mixtures and pole calculations that need multiplicities and regular jets. | Use a finite sum as the positive control. After mixing scales, ask for a representation obstruction and a bounded inverse with known support. |
| [Theory 353][t353] constructs a random clock from a logarithmic determinant. [362][t362] applies its exponent to a sum of generators. [365][t365] finds unbounded pole orders for the clock law. | Evaluate the ATG mass at a random scale. Distinguish sharing the clock from taking independent copies. The variable being transformed matters. |

The later work matters for the stopping rules. [Theory 432][t432] separates finite entropy from finite entropy production, and [433][t433] gives a criterion within a particular family. We do not infer a diffusion geometry or entropy inequality from a finite trace. The practical limits of [the earlier Mellin approximations][t371] motivate exact bounded inversion first. Fox H here refers to Mellin–Barnes functions. Work2's Fox derivatives operate on words.

## 2. A continuation that arithmetic prices alone cannot predict

### Fixed loops, changing observations

[Campaign X](campaign10_digits.md#2-fix-signed-carry-totals) constructed a free integral first homology group at each of ten centres. Keep its basis, graph and **all** its faces fixed. For a subset $S$ of the six radices, stack just the corresponding 32-row blocks of the signed carry map to get $C_S$. A projection of the output changes no legal route.

The [pilot](rdic_fox_pilot.py) computed the nonzero integer Smith factors for all $10(2^6-1)=630$ observations. Exactly 17 had a factor greater than one.

| Centre | Observed radices | Number of subsets | Exceptional Smith factor |
|---|---|---:|---:|
| 3,085,553 | Contains both 2 and 10 | 16 | 4 |
| 1,524,181 | Exactly $\{12\}$ | 1 | 2 |
| All other cases | | 613 | None |

At the first centre the obstruction requires the pair. At the second, adding **any** other chart removes it. A search that keeps only exceptional subsets and grows them, or one that checks only the full observation, can miss the relevant event. These are torsion factors in the **cokernel of the observation**. The first homology groups remain free. The sample was selected in Campaign IX and supports no prevalence estimate.

### Same input size, same price, same extension, different result

At 3,085,553 use the same 46 loop columns throughout. Write $D=C_{\{10\}}$. It has six unit Smith factors. For each of the two starting maps, append $D$ vertically. The notation $1^m$ means $m$ unit factors.

| Starting radices | Initial Smith factors | $D$ restricted to the initial integral kernel | Stacked Smith factors |
|---|---|---|---|
| $A=\{2,4,8\}$ | $1^{15}$ | $1^4,4$ | $1^{19},4$ |
| $B=\{4,8,12\}$ | $1^{15}$ | $1^5$ | $1^{20}$ |

For a matrix $C$ at two sites one unit apart, the [OpenAI manuscript's rank and height calculation][atg] gives, for its nonzero Smith factors $d_i$,

$$
H(C)=\log r,\qquad
Z_C(t)=\exp P_{p,\lambda}(C)=\sum_{i=1}^{r}e^{-t e_i},
\qquad e_i=v_p(d_i),\quad t=\lambda\log p .
$$

Here $r$ is rational rank, $p$ is the arithmetic prime and $t>0$. A numeral radix such as 10 plays a different role from $p$. Both initial masses are 15 for every $p,t$. Both extended maps have rational rank 20. At $p=2$ their masses become $19+e^{-2t}$ and $20$. At $\lambda=1$ the price gap is $\log(80/77)$. Every odd prime still sees equality.

**Why the restriction works.** If the first map $C$ has only unit factors, use integral bases in which its nonzero block is an identity. Eliminate the entries of $D$ below those pivots by row operations. The remaining block is $D|_{\ker_{\mathbb Z} C}$. A nonunit pivot can prevent this elimination, as the base-12 example illustrates.

Each initial map admits its own unimodular normalization. Changing the common domain also changes the coordinates of $D$. This is precisely where a separate price for each map loses information. The [ATG direct-sum law][axioms] uses disjoint blocks at both sites. Stacking shares a domain.

### A short certificate in the original coordinates

Number loops from 1 as in the [X archive](../artifacts/campaign10/digits.json) and carry positions from 0. Write $R_{b,j}$ for a row of $C_{\{b\}}$. At 3,085,553 the following integral identity singles out loop 46.

$$
-3R_{2,16}-R_{2,18}+2R_{2,19}+R_{10,3}+R_{10,4}
=4\,\mathbf e_{46}^{\mathsf T}.
$$

With $\mathbf e_i$ the coordinate vectors, take
$$
x=\mathbf e_3+\mathbf e_4-\mathbf e_{44}+\mathbf e_{46}
-2\sum_{i\in\{1,2,5,6,13,15,16,41\}}\mathbf e_i .
$$

The stacked map for $A$ and decimal sends $x$ to zero modulo four. Any vector with its parity has odd coordinate 46, so the identity prevents a lift to zero modulo eight. This locates an obstruction in a marked direction. The choice of loop 46 depends on the basis. The Smith factor survives every unimodular basis change.

The [checks](../test_rdic_fox_pilot.py) reconstruct each row without the digit recurrence. For each loop, sum $-\operatorname{sgn}(\Delta)\lfloor|\Delta|/b^{j+1}\rfloor$ over its increments $\Delta$. The endpoint quotients telescope. Unit-pivot elimination modulo eight independently checks the three lowest valuation counts in all 630 maps. The integer Smith computation supplies the claim about all other primes.

## 3. RDIC gives the local mass a real dimension

**Derived on integral matrices.** In the common domain of rank $m$ retain the subspaces
$$
F_k(C)=\{\bar x\in\mathbb F_p^m:\ \exists x\equiv\bar x\bmod p,\ Cx\equiv0\bmod p^k\},\qquad k\ge1 .
$$
Smith coordinates give $\dim F_k=m-r+\#\{i:e_i\ge k\}$. Zero columns contribute to every $F_k$. They contribute nothing to $Z_C$. At $p=2$ the dimensions for the extended $A$ are $27,27,26$ at $k=1,2,3$. For the extended $B$ they are $26,26,26$.

For a stack, $F_k([C;D])\subseteq F_k(C)\cap F_k(D)$, with equality at $k=1$. Here both separate maps for $A$ and decimal have unit factors, so their subspaces stay constant for every $k$. Their intersection has dimension 27. At $k=3$ a dimension is lost because **both equations must use the same lift**. This gives a concrete link to [Campaign X's simultaneous transport question](campaign10.md#2-a-criterion-for-three-overlaps-and-a-test-on-larger-fibres). Transport itself has extra edge conditions.

Set $q=e^{-t}$. Give the integer cutoff $K\ge0$ the tail $\Pr(K\ge j)=q^j$. Then
$$
\mathbb E\big[\operatorname{codim} F_{K+1}(C)\big]
=\sum_i\Pr(K\ge e_i)=Z_C(t).
$$
Equivalently, on the unit interval take the diagonal projection with entries $\mathbf 1_{[0,q^{e_i}]}$. Its integrated **unnormalized** matrix trace is the same real number. This realizes fractional trace dimension on a specified measurable space. The labels of the Smith directions are choices. To compare observations keep the actual $F_k$ in the common domain.

For external tensor products the local exponents add pairwise. Independent interval coordinates reproduce $q^{a+b}$ for a pair of exponents $a,b$. Intersecting both projections over one coordinate gives $q^{\max(a,b)}$. Already at $a=b=1$ these differ. In fact a cutoff tail $w_j$ with $w_0=1$ that respects all external products must satisfy $w_{a+b}=w_aw_b$ by testing one-entry matrices. This forces $w_j=w_1^j$. This characterization concerns this family of cutoff measurements only.

## 4. Fox H gives a representation test and an inverse

### One choice of variable changes the answer

Use [the original positive clock][t353] $T_u$ for $u>0$, with
$$
L_u(v)=\mathbb E e^{-v T_u}=e^{-u\Psi(v)},\qquad
\Psi(v)=\tfrac12\int_0^\infty e^{-x}\log(1+3v/(4x^2))\,dx .
$$
Define a **new probe** by averaging the mass over a random scale. Subtract the $m_0$ unit modes at the chosen prime before taking a Mellin transform.
$$
G_C(t;u)=\mathbb E Z_C(t T_u)-m_0
=\sum_{e_i>0}L_u(t e_i).
$$
This is a finite application of the same scalar function as [the joint RDIC generator][t362]. No identification with its original infinite-dimensional operator is required. The averaging is our experiment, separate from the manuscript's simultaneous law over places and functionals.

| Quantity | Variable transformed | Result |
|---|---|---|
| $Z_C(t)-m_0$ | $t$ | Finite exponential sum with Mellin transform $\Gamma(s)\sum_{e_i>0}e_i^{-s}$ for $\Re s>0$ |
| $G_C(t;u)$ at fixed $t$ | $u$ | Finite exponential sum with rates $\Psi(t e_i)$ |
| $G_C(t;u)$ at fixed $u$ | $t$ | If any $e_i>0$, pole orders of its Mellin transform grow without bound |

**Derivation of the last row.** The [clock proof][t365] gives the literal moment strip $-u/2<\Re w<1/2$. Integrating each exponential first, with absolute convergence justified by the real moment at $-\Re s$, gives
$$
\mathcal M_t G_C(s)=
\Gamma(s)\,\mathbb E T_u^{-s}\sum_{e_i>0}e_i^{-s},
\qquad 0<\Re s<u/2.
$$
The continuation at $s=-n$ uses the small-argument expansion in that proof. For clarity, $\Psi(v)$ is analytic in $\sqrt v$ there apart from $H(v)\log v$ with $H(v)=3v/16+O(v^2)$. The highest log term at $t^n$ in $L_u(t e_i)$ therefore has coefficient $(-3u e_i/16)^n/n!$. The integral of $t^{s+n-1}(\log t)^n$ from zero to one is $(-1)^n n!/(s+n)^{n+1}$. Subtracting the expansion to any finite order continues the integral leftward. The tail on $[1,\infty)$ stays analytic for $\Re s<u/2$. Consequently for every integer $n\ge1$,

$$
\boxed{\displaystyle
\lim_{s\to-n}(s+n)^{n+1}\mathcal M_tG_C(s)
=(3u/16)^n\sum_i e_i^n .}
$$

Positivity prevents cancellation when any exponent is positive. The order is $n+1$ for the response, compared with $n$ for the continued clock moment. Values at these poles give no literal positive moments of $T_u$.

**Scope of the exclusion.** Each finite Gamma quotient with nonzero affine slopes has pole order bounded by its number of numerator factors. A finite sum has a uniform bound too. Thus the response with a positive exponent cannot be a finite sum of ordinary finite-parameter Fox H terms with the [specified common-strip Mellin formulas][t365], including their admitted scales, power prefactors and real power changes. The expectation itself provides a continuous mixture of exponentials. No circuit lower bound follows. At $p=2$ the entire reduced response for extended $A$ is $L_u(2t)$. For extended $B$ it vanishes. The analytic difficulty already occurs with a single positive mode.

### Recovery with a declared bound

Divide the boxed coefficients by $(3u/16)^n$ to get power sums $P_n$. Supply $P_0=r$ separately. If all $e_i$ lie in $\{0,\ldots,E\}$, the first $E$ sums and rank determine the histogram. For each $j$ sum the Lagrange polynomial $\prod_{k\ne j}(x-k)/(j-k)$ over the unknown exponents using these moments. This gives exactly the count at $j$.

| Map at $p=2$ | Rank | $P_1,\ldots,P_E$ | Recovered counts from 0 to $E$ |
|---|---:|---|---|
| Extended $A$ | 20 | 2, 4 | 19, 0, 1 |
| Extended $B$ | 20 | 0, 0 | 20, 0, 0 |
| Base 12 at 1,524,181 | 5 | 1, 1 | 4, 1, 0 |
| Unscaled 16-point Walsh matrix | 16 | 32, 80, 224, 680 | 1, 4, 6, 4, 1 |

The Walsh control follows independently by reducing the two-point matrix to $\operatorname{diag}(1,2)$ and taking its fourth tensor power. This concerns the full integer transform. [Campaign X](campaign10.md#4-a-replacement-experiment-for-walsh-circuits) counts operations on half-scaled outputs before final doublings.

The pilot generates the predicted exact coefficients **from the Smith data** and checks inversion. It does not estimate poles from numerical samples. Ordinary derivatives $(-1)^n Z_C^{(n)}(0)$ already give the same sums. The gain is a precise representation boundary and an inverse for data after mixing. Neither curve reconstructs the common input frame. Even with equal rank and unit count, the exponent lists $(0,1,4,4)$ and $(0,2,2,5)$ agree on $P_1,P_2$ and differ on $P_3$.

### A product test for both lines

Retain the unit modes for this test. For two positive exponents $a,b$ a shared clock produces $L_u(t(a+b))$ and independent clocks give $L_u(ta)L_u(tb)$. The first is strictly larger for $t,u>0$, since $\log(1+x+y)<\log(1+x)+\log(1+y)$ for positive $x,y$ inside the integral. The averaged mass therefore fails the external product law whenever both matrices have a positive mode. It is a diagnostic of sharing. The original ATG mass satisfies that law.

The difference has a useful trap for a search based on leading terms. The $t^n(\log t)^n$ coefficients cancel for every $n$ by the binomial theorem. But the [clock expansion][t365] starts with $(\pi\sqrt3/4)\sqrt v$ in $\Psi(v)$. Hence the shared result minus the independent one begins with
$$
\frac{\pi\sqrt3}{4}u\big(\sqrt a+\sqrt b-\sqrt{a+b}\big)\sqrt t .
$$
This supplies a positive example where even the entire sequence of highest integer log terms misses the coupling. Look at half-integer powers before declaring two implementations equivalent.

## 5. Campaign XI work and renewal criteria

Keep the [six experiments already proposed](campaign10.md#6-next-experiments). The pilot completes the observation-only radix deletion test. Allocate the remaining digit work to changes of routes, allowed increments and Work2 markings. Keep [IX's prediction stop rule](campaign9_digits_results.md) in force.

### XI-G · RDIC and compatible lifts

1. **Separate three changes.** Compare projecting rows, deleting a route and rebuilding the complex, and changing a generating set. Rebuild the legal faces before computing an induced map. Use the two exceptional centres and 294001 first. For true face attachments on the fixed graph, the carry map kills every attaching boundary, so its image is constant throughout that filtration. Check the kernel and the marked survivors there. A change of basis alone must preserve every Smith factor.
2. **Locate the loss.** Retain $F_k$ and the maps between them for $p=2$, $k=1,2,3$, extending the range if larger exponents occur. For each shared lift that fails, export a simultaneous congruence and a dual witness. Test whether the kernel restriction plus the first map's nonunit rows suffices for incremental updates. Compare against recomputing the full Smith form. Test two Work2 markings chosen from integer endpoints before using carry data. Check descent through each gluing and retain ordered loop witnesses separately.
3. **Transfer once outside digits.** On the seven [lifting components](campaign10.md#2-a-criterion-for-three-overlaps-and-a-test-on-larger-fibres), compare separate edge feasibility to a common solution after quotienting by overlap identities. Use their actual binary equations. Ask for the smallest set of overlaps forcing a discrepancy, or a proof that the common test is redundant in a stated family. Higher prime powers require a specified integral lift.

**Renew** if a marked subspace or compatibility condition predicts a new obstruction, certifies preservation under a family of moves, or reduces work at identical verified outputs. If the results only tabulate the original Smith histograms, retain the tests and fold them into the digit line.

### XI-H · Fox H, scale dependence and reconstruction

1. **Check the analytic transfer independently.** Derive the boxed formula again from the continued moment and the Gamma residue. Compare with the direct log expansion through order six, including signs, zero modes, a repeated factor and reciprocal Gamma cancellation. Use the unscaled Walsh matrices of sizes 2, 4, 8 and 16 and the two carry examples. Compare shared and independent clocks at both integer and half-integer orders.
2. **Test a useful inverse.** Freeze $E$ from an independent bound. Compare exact recovery from derivatives, the clock coefficients and $E+1$ ordinary mass evaluations at distinct rational $q$. On bounded integer histograms test noisy intervals and return a unique solution, two consistent histograms, or a certified exclusion. Account for the cost of obtaining coefficients. Use fresh Pascal rows with labelled positions withheld, then disclose the positions to test precisely what the histogram forgot.
3. **Connect to the compiler.** Compile repeated factors in the finite jet computations with and without sharing. Retain occurrence counts, signs and branch data. Compare exact coefficients against direct convolution, then count arithmetic and memory on the same outputs. Use the existing execution baseline for timing discipline. A repeated subexpression can share evaluation while its multiplicity in a product remains essential.

**Renew** if a new representation obstruction, certified recovery range, coupling detector or verified saving survives the simpler exponential and direct-convolution controls. If this reduces to recovery of already supplied Smith factors, keep the analytic result as a reference and stop the recurring computation.

**Joint deliverable.** For each line return a small replayable example, its control, the map or coefficients that explain the outcome, and a decision on renewal. Keep matrix multiplication and Walsh search budgets separate. Equal endpoint transforms cannot rank alternative implementations of that same transform.

## Reproduce the pilot

From the repository root with Python 3.11 or later, the following commands read the archived Campaign X loops. They require no external checkout.

~~~sh
python -B -m composition.rdic_fox_pilot | diff -u artifacts/campaign11/rdic_fox_pilot.json -
python -B -m unittest -v test_rdic_fox_pilot test_composition10.DigitTests
~~~

The rank for subset mask $m$ is at row $\lfloor m/16\rfloor$, column $m\bmod16$, both zero-based. The low-to-high bits select 2, 4, 8, 10, 12, 16. Mask zero is a padding control. The exception lists omit unit factors. The proofs above are written calculations. The code checks the finite statements and exact inversion under the stated support bound.

[atg]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L257-L265
[axioms]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L141-L185
[pc]: https://github.com/ognian-/poly_complex/tree/b0b5416e2567c51dce4047d60ee34fdc2055e96f
[t177]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory177-RDIC-contract.json
[t182]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory182.md
[t192]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory192.md
[t197]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory197-rdic-real-dimension-probe.json
[t213]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-213.md
[t217]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-217.md
[t218]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-218.md
[t219]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory219-direct-integral-Fox.md
[t286]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory286-mellin.md
[t315]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory315-rdic.md
[t353]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory353-levy.md
[t362]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory362-rdic-adjudication.md
[t365]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory365/clock-object/finite-foxh-pole-obstruction-proof-v1.md
[t371]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory368-371-synthesis-v1.md
[t432]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory432-synthesis-v2.md
[t433]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory433-synthesis-v1.md
