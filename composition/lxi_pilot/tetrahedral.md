# Tetrahedral series, quarter turns and the price of retaining orientation

**Research handoff to the main thread · 30 December 2026**

I recommend including this in [Campaign LIX](../../composition/campaign59_plan.md) as a joint experiment across the existing Pascal, angular, harmonic, Gamma, RDIC, return, arithmetic-cohomology and gadget assignments. Preserve the individual deliverables. The best entry point is the campaign's question about the first useful paid observation and the precision it needs.

**Lead question.** A single sequence of integrated Pascal masses gives both an angle and a logarithmic length when the height advances by a quarter turn. Which parts of the geometry, the clock and the arithmetic implementation can be recovered from that response? What does it cost to distinguish their histories after a change of context?

Three results make this test unusually concrete.

1. The tetrahedral version of the Nilakantha series uses exactly the single-site masses already derived in the project. Its even-height companion recovers \(\log 2\). The two are components of one matrix.
2. The same masses are moments of the ordinary Gamma control. For the five-state counterexample from LVIII, a mixed moment survives every fixed-radius obstruction. For two consecutive binary observations the exact minimax success probability is \(271/540\), even allowing adaptive choice of the second radius. Section 6 includes an independently replayable finite certificate.
3. Coupling copies of the integral quarter-turn block in a chain gives the actual finite matrices of the shift comparison by integral elimination. Closing the chain instead changes what the measurement reveals. This supplies a test beyond the numerical coincidence of two logarithms.

## 1. Provenance and status

The user supplied the tetrahedral series and asked whether it had already been studied. A text search across the available `strassen` and both local `poly_complex` trees found no explicit treatment under the series name, the displayed denominator pattern or the reciprocal tetrahedral wording. This cannot exclude equivalent work under another expression or in missing archives.

* [Pi in Pascal's Triangle](https://www.cut-the-knot.org/arithmetic/algebra/PiInPascal.shtml) records the known binomial form. [The triangular-number companion](https://www.cut-the-knot.org/arithmetic/algebra/TriPiInPascal.shtml) gives a related adjacent-diagonal identity.
* [Pascal height, angles, Gamma and the Work2 loops, §3](../../composition/pascal_routes.md#3-raising-the-dimension-and-raising-the-height) supplies the count, Euclidean normalization, beta integral and Gamma realization. The [earlier simplex note](../../composition/pascal.md) distinguishes labelled occurrences from aggregated coefficients.
* [Geometry of Context](../../composition/context/README.md) supplies the protocol. Preserve the subject, observer, actions, timing, budget and reference law separately.

The identities and comparisons below are deductions for this handoff. No priority claim is intended. The numerical and finite checks in §10 were run in memory. This document contains no repository changes, campaign receipts, formal proofs or new benchmarks.

## 2. Exactly which Pascal geometry gives the series?

Let \(d=k-1\) be the affine dimension for positive heights with \(k\) letters. At height \(h\ge0\), the number of weak compositions and the common integrated mass of one Bernstein site on the **unit probability simplex** with Euclidean surface measure are
\[
 N_d(h)=\binom{h+d}{d},\qquad
 A_d(h)=\sqrt{d+1}\frac{\Gamma(h+1)}{\Gamma(h+d+1)}.
\]
At height zero use the constant polynomial on the same simplex. These masses are integrals of overlapping basis functions. They do not refer to a disjoint subdivision or to the simplex dilated by \(h\).

It pays to distinguish three normalizations. Put
\[
 b_d(h)=B(h+1,d)=\int_0^1 x^h(1-x)^{d-1}\,dx .
\]
Then the uniform probability mass per site is \(1/N_d(h)=d\,b_d(h)\), while \(A_d(h)=\sqrt{d+1}\,b_d(h)/\Gamma(d)\). At \(d=3\) the latter prefactor is exactly one. Thus
\[
 A_3(h)=b_3(h)=\frac{2}{(h+1)(h+2)(h+3)}=\frac1{3\binom{h+3}3}.
\]
That equality fixes the factor \(2/3\) in the user's series.

| Height \(h\) | Tetrahedral count | Euclidean site mass | Contribution to \(\pi-3\) |
|---:|---:|---:|---:|
| 1 | 4 | \(1/12\) | \(1/6\) |
| 3 | 20 | \(1/60\) | \(-1/30\) |
| 5 | 56 | \(1/168\) | \(1/84\) |
| 7 | 120 | \(1/360\) | \(-1/180\) |
| 9 | 220 | \(1/660\) | \(1/330\) |

Indeed for \(n\ge1\),
\[
 \frac{2}{3\binom{2n+2}3}
 =\frac4{(2n)(2n+1)(2n+2)}.
\]
Hence the alternating reciprocal series is Nilakantha's formula term by term,
\[
 \boxed{\pi=3+2\sum_{j\ge0}(-1)^j A_3(2j+1)}.
\]
Here the index on the usual tetrahedral sequence is \(h+1\). Odd Pascal heights therefore select even tetrahedral indices. This explains a possible off-by-one error in code.

## 3. A single observation carrying angle and length

Mark the height by \(z^h\). For \(d>0\) and \(|z|<1\) put
\[
 F_d(z)=\sum_{h\ge0}b_d(h)z^h
       =\int_0^1\frac{(1-x)^{d-1}}{1-zx}\,dx.
\]
At unit phases other than one, the coefficients decrease to zero and the boundary value follows by Abel convergence. At \(z=1\) the value is \(1/(d-1)\) for \(d>1\), divergent otherwise. At \(d=3\) convergence is absolute on the closed disk.

For the quarter turn, rationalizing the integrand gives
\[
 \begin{aligned}
 \Re F_3(i)&=\int_0^1\left(1-\frac{2x}{1+x^2}\right)dx=1-\log2,\\
 \Im F_3(i)&=\int_0^1\left(x-2+\frac2{1+x^2}\right)dx=\frac{\pi-3}{2}.
 \end{aligned}
\]
Thus
\[
 \boxed{F_3(i)=1-\log2+i(\pi-3)/2}.
\]
The real channel is the alternating even-height series including height zero. The imaginary channel is the alternating odd-height series. The common external rule is the ordered cycle \(1,i,-1,-i\).

For
\[
 J=\begin{pmatrix}0&-1\\1&0\end{pmatrix}
\quad\text{one obtains}\quad
 \sum_{h\ge0} A_3(h)J^h=(1-\log2)I+\frac{\pi-3}{2}J .
\]
Under \(J\mapsto-J\) the trace, determinant, singular values and unordered eigenvalues agree. A marked off-diagonal entry distinguishes the two. Averaging the orientations removes the entire skew component. With an unknown phase origin, multiplication by \(i^s\) rotates both channels, so the observer must declare its zero as well as its orientation.

**Return prediction.** In an oriented common frame the first positive height already separates \(J\) and \(-J\). For every cutoff \(H\ge1\) the skew coefficient lies between \(1/15\) and \(1/12\), by pairing the decreasing alternating terms beginning with \(1/12-1/60\). A signed scalar error strictly below \(1/15\) therefore suffices uniformly, with no angular limit computation. At \(H=3\) the two closed error intervals first touch at error \(1/15\). No precision on the trace alone repairs the orientation loss. Specify the permitted measurement before calling this a one-bit result.

## 4. A dimension change is an actual finite difference

Use \(\Delta f(h)=f(h)-f(h+1)\). Directly under the beta integral,
\[
 \Delta b_d(h)=b_{d+1}(h),\qquad
 \Delta^r b_d(h)=b_{d+r}(h)\quad(r\ge0\text{ integral}).
\]
For uniform probability masses the multiplier is \(d/(d+1)\) on the new mass. Compare this with the earlier Euclidean mass formula before changing dimensions. For example
\[
 \frac1{\binom{h+2}2}-\frac1{\binom{h+3}2}
   =\frac{2}{3\binom{h+3}3}.
\]
Thus Nilakantha's individual term is also the loss in normalized triangular mass in one height step. The ordinary Pascal recursion combines neighbouring counts by addition. The reciprocal construction increases dimension by differencing adjacent masses.

The generating functions obey
\[
 F_1(z)=-\frac{\operatorname{Log}(1-z)}z,\qquad
 F_{d+1}(z)=(1-z^{-1})F_d(z)+\frac1{dz}
\]
for \(z\ne0\) in the convergence domain. At zero use \(F_d(0)=1/d\). Use the branch continued from the disk. In particular
\[
 F_3(z)=-\frac{(z-1)^2}{z^3}\operatorname{Log}(1-z)
                  +\frac{3}{2z}-\frac1{z^2}.
\]
For \(z=e^{i\theta}\), \(0<\theta<2\pi\),
\[
 \operatorname{Log}(1-z)=
 \log(2\sin(\theta/2))+i(\theta-\pi)/2.
\]
Every positive integer dimension therefore reads the same logarithmic chord and oriented angle with different coefficients and an elementary correction. At algebraic unit phases the coefficients are algebraic. The formula does not imply independence of the constants.

**Continuous RDIC experiment.** On finite mixtures of the sequences \(b_d\), or more generally \(f(h)=\int_0^1 x^h\,d\mu(x)\) for finite positive measures, define a dimension increment \(s>0\) by weighting the measure by \((1-x)^s\). The moment sequence determines its measure because polynomials are dense on \([0,1]\). This gives a well-defined semigroup on these sequences and carries \(b_d\) to \(b_{d+s}\). Its sequence formula is
\[
 \Delta^s f(h)=\sum_{j\ge0}(-1)^j\binom{s}{j}f(h+j).
\]
For positive noninteger \(s\) the coefficients are absolutely summable by their \(O(j^{-1-s})\) decay. Set \(\Delta^0=I\). A mass at \(x=1\) disappears for every positive increment. On the beta family differentiation in \(d\) inserts \(\log(1-x)\) and the corresponding integral is finite at \(z=i\) for every \(d>0\).

This gives a concrete test of information loss. Adding an endpoint atom changes every original height by the same amount, yet all positive shifted sequences coincide. Without endpoint atoms the full shifted sequence determines the original measure, but inverse weighting is unstable near one. The unit mass at \(1-\epsilon\) becomes a measure of total mass \(\epsilon^s\). Its original height-zero mass stays one. Ask for the best precision budget under a stated upper-tail bound, and compare it with a paid independent height-zero reading. This defines a continuous parameter on moment laws. A noninteger site count, a new Hausdorff dimension, a spectral dimension or an octonionic module still needs a separate realization.

## 5. From a rotation to all first-return polygons

[Return layers](../../composition/campaign56_returnlayers.md), [calendar symmetries](../../composition/campaign57_calendar.md), [translated Niven clock](../../composition/campaign57_nivenclock.md) and [paid angular aggregation](../../composition/campaign58_weighted.md) give the appropriate comparisons.

### An inverse that does not require the phase as an input

There is a subtle circularity in solving the displayed formula for the logarithm when the observer already knows \(z\). The following direct inverse avoids it. Write \(c=\cos\theta\). Then
\[
 \frac{\partial}{\partial c}\Re F_3(e^{i\theta})
 =\int_0^1\frac{x(1-x)^2(1-x^2)}{(1-2cx+x^2)^2}\,dx
 \ge \int_0^1\frac{x(1-x)^3}{8}\,dx=\frac1{160}
\]
on \(-1<c<1\). Continuity extends the difference inequality to the endpoints. Also
\[
 \Im F_3(e^{i\theta})=\sin\theta\int_0^1\frac{x(1-x)^2}{1-2cx+x^2}\,dx
\]
has the sign of \(\sin\theta\) and magnitude at least \(|\sin\theta|/48\). Thus the exact real reading recovers the angle up to reflection, and a sign resolves reflection except at the self-conjugate phases. The complex response is injective on the circle. The experiment assumes a receiver can interrogate an unknown rotation repeatedly in one frame.

At cutoff \(H\) the absolute omission is bounded uniformly by
\[
 \sum_{h>H}b_3(h)=\frac{1}{(H+2)(H+3)}.
\]
At the quarter turn each component has the sharper alternating-series bound given by its first omitted term. For a finite polygon let \(g\) be the smallest gap between distinct allowed cosines, and \(s\) the smallest nonzero absolute sine. A sufficient uniform error per channel, including truncation and readout, is strictly below \(\min(g/320,s/48)\), omitting an irrelevant threshold for a singleton class. These are sufficient bounds. The true finite-cutoff optimum is a separate problem. For example at \(H=2\) the real response has derivative \(1/12+4c/30\), negative near \(-1\), even though the infinite response is increasing.

**Essential control.** If the receiver can choose height one on its own, \(b_3(0)+b_3(1)z\) already gives the phase exactly, and with direct angle probes the problem is cheaper still. A genuine use of the harmonic sum must specify an installed averaging rule, unknown height weights, an erasure, a common installation for several tasks, or a requested integrated quantity. Charge for the powers, memory and calibrated frame.

### Keep the data before taking logs

For a polygon of size \(m\), let \(\zeta=e^{2\pi i/m}\). The complete indexed response list is the discrete Fourier transform of the height masses grouped by residue. In particular
\[
 \frac1m\sum_{j=0}^{m-1}\zeta^{-jr}F_3(\zeta^j)
 =\sum_{h\equiv r\bmod m}b_3(h).
\]
An unknown origin, conjugation, forgetting the indices and restricting to primitive roots are four different interventions. Ask which ones preserve enough information for future translation. Compare joint measurements along every pair of return layers with the sum of their individual logs.

For an exact control use \(\prod_{j=1}^{m-1}(1-\zeta^j)=m\), obtained by evaluating \((x^m-1)/(x-1)\) at one. Thus all nonidentity chord logs sum to \(\log m\). The primitive subset contributes \(\log|\Phi_m(1)|\) for \(m>1\), where \(\Phi_m\) is the cyclotomic polynomial. The sum over all nontrivial divisors recovers the full sum by partition into exact orders. Distinct configurations can have equal aggregates. At orders 4 and 8 the primitive products are both 2, while their labelled spectra already differ in cardinality. A stronger control is orders 15 and 30, each with eight primitive phases and primitive product one. Each order-30 primitive phase is the negative of an order-15 primitive phase. The cosine sum is \(+1\) at order 15 and \(-1\) at order 30 by ordinary inclusion–exclusion, so the multisets of real responses differ by strict injectivity in cosine. Require the physical route, origin, allowed unit strides and charges of the old Niven receiver when testing the transfer.

## 6. The Gamma clock supplies the same moments and a two-query test

Use the [LVIII radial law](../../composition/campaign58_radial.md) and [acquisition experiment](../../composition/campaign58_acquisition.md). Keep the original infinite-mean law and the ordinary Gamma control separate.

### From the ordinary clock to the whole diagonal

Let \(X\) have ordinary Gamma shape \(d\), rate one, and use an independent unit exponential \(E\). Then \(T^2=X/(X+E)\) has distribution function \(s^d\) at \(0\le s\le1\), by conditioning on \(X\). Therefore \(Y=1-T^2\) has density \(d(1-y)^{d-1}\), and
\[
 \mathbb E Y^h=d\,b_d(h),\qquad
 \mathbb E(1-zY)^{-1}=dF_d(z).
\]
For \(d=3\) the tetrahedral reciprocal is exactly a moment of the complementary squared scale. This is the ordinary shape-three control, corresponding to radial exponent six. The original clock at time three is a different law.

At the quarter turn this also identifies \(d\) within this ordinary family. In the coupling \(Y=1-U^{1/d}\) with a uniform \(U\), \(Y\) strictly decreases as \(d\) increases. The real part of \((1-iY)^{-1}\) strictly increases and the imaginary part strictly decreases. This requires the normalization \(dF_d\). For general hidden laws one complex response cannot be expected to determine the law. On four distinct interior points, the mass and the two response coordinates impose only three linear conditions, allowing a nonzero signed perturbation of a strictly positive distribution.

### An implementation with one random ball membership per sample

Suppose \(V=\|TU_m\|^2\), with fresh independent uniform unit-ball draws in known real dimension \(m\). Conditional on \(T^2=s\), \(V/s\) has density \((m/2)y^{m/2-1}\) for \(0<y<1\). Integration by parts gives, for continuously differentiable \(f\),
\[
 \mathbb E[f(V)+(2/m)Vf'(V)\mid T^2=s]=f(s).
\]
For \(f(s)=(1-s)^h\) this relates two successive observed moments to the latent Pascal moment. For \(f(s)=(1-i(1-s))^{-1}\) define \(g(v)=f(v)+(2/m)vf'(v)\). Draw \(W\) uniformly on \([0,1]\) independently. One query of Euclidean radius \(\sqrt W\) at the known centre gives an unbiased report
\[
            g(1)-g'(W)\mathbf1_{\{V\le W\}}.
\]
Integrating over \(W\) gives \(g(V)\), so the estimated mean is \(dF_d(i)\) under the ordinary clock. Because \(|f'|\le1\) and \(|f''|\le2\), \(|g'|\le C_m=1+6/m\). For independent restarts, \(N\ge2C_m^2\log(4/\delta)/\epsilon^2\) suffices for both coordinates to accuracy \(\epsilon\) with confidence at least \(1-\delta\) by Hoeffding and a union bound. This bound counts membership calls. Random-threshold precision, numerical evaluation of \(g'\) and independent resets need their own prices.

If \(m\) is hidden, the ordinary radial law is invariant under exchanging \(m\) and \(2d\). For example \((m,d)=(2,3)\) and \((6,1)\) give the same entire membership curve but different latent first moments \(1/4\) and \(1/2\). This is a compulsory negative control. Test a direct latent-scale reading, a known frame dimension and an external calibration separately. With a single shared hidden radius even independent unit-ball vectors do not give independent restarts of the latent clock.

### A mixed Pascal moment on the two isospectral chains

Take the LVIII five-state pair, uniform initial state, and
\[
 a=(1,-1,0,0,0)^T,\quad b=(0,0,1,-2,1)^T,\qquad
 P_\pm=\mathbf1\mathbf1^T/5\pm(ab^T+ba^T)/20.
\]
Here \(m=4\), \(T_j^4=1/(6-j)\) for state \(j=1,\ldots,5\). Set \(y_j=1-T_j^2\). Direct multiplication gives
\[
 \mathbb E_+[Y_1Y_2]-\mathbb E_-[Y_1Y_2]
 =\frac{(a^Ty)(b^Ty)}{25}
 =\frac{(1/2-1/\sqrt5)(\sqrt2-1-1/\sqrt3)}{25}\ne0.
\]
A product of the preceding unbiased single-bit reports with \(f(s)=1-s\) estimates this difference across independently restarted pairs. Use independent random thresholds at the two times. With a common fixed threshold, even if it is randomly chosen once for the pair, the fixed-radius obstruction applies conditionally and survives averaging. The useful information is in the relation between the two times. There is no gain in claiming that individual bits determine a hidden path.

### Exact two-query price for the LIX pilot

Use only the two consecutive centred memberships, fresh unit-ball vectors, no direct scale mark, no reinitialization between the two times and a uniformly initialized chain. The receiver chooses the second radius after seeing the first bit and may randomize. It has to guess the transition law \(+\) or \(-\). Measure the lesser of the two success probabilities. The observation variable \(x\) below is the **fourth power** of the radius.

Let \(q_j(x)=\min(1,(6-j)x)\). Write \(p_x=\sum_jq_j(x)/5\). For fixed \(x,y\), the joint hit probability is
\[
 K_\pm(x,y)=p_xp_y\pm
 \frac{(a^Tq(x))(b^Tq(y))+(b^Tq(x))(a^Tq(y))}{100}.
\]
The two contrasts have disjoint open supports. Their maximum absolute values are \(1/5\) and \(1/2\), attained at \(x=1/5\) and \(y=1/2\) respectively. Thus \(|K_+-K_-|\le1/500\). The first-bit marginals coincide. Each of the two first-bit branches contributes at most \(1/500\) to total variation, even with separate choices of the second threshold. The optimal success under equal model priors is therefore \(251/500\), attained by guessing \(+\) on unequal bits for those fixed thresholds.

**The minimax value is \(271/540\).** At the same radii, guess \(+\) on unequal bits, \(-\) on two misses, and \(+\) with probability \(4/27\) on two hits. The all-hit probabilities are \(539/1000\) and \(541/1000\). The equalized success is
\[
 \frac{422+539(4/27)}{1000}
 =\frac{582-541(4/27)}{1000}=\frac{271}{540}.
\]
For a converse put prior \(541/1080\) on \(+\). Fixing the receiver seed leaves three threshold choices \(x,y_0,y_1\) and four binary decision outputs. With these outputs fixed, expected success is affine in each threshold separately between adjacent knots \(0,1/5,1/4,1/3,1/2,1\). Thus the maximum is attained at a knot in every coordinate. The exact enumeration below bounds prior-weighted success by \(271/540\), hence bounds worst-case success as well. This establishes that adaptive radius choice cannot improve either two-query value. It leaves longer trajectories and sample complexity open.

## 7. A return to the installed matrix multiplication gadgets

Use the [49-product task](../../composition/context/driver/recursive.md) and [exterior-direction calculation](../../composition/campaign58_exterior.md). Keep the original scalar products, arbitrary real input matrices \(A,B\), linear readout, and the same quarter-turn convention.

At finite height put \(C_H=\sum_{h=0}^H b_3(h)J^h=a_H I+b_H J\), where \(b_H\) here denotes the scalar skew coefficient. Request
\[
             D_H=A(I_2\otimes C_H)B
                 =a_H AB+b_H A(I_2\otimes J)B .
\]
For \(H\ge1\) every coefficient is rational and \(b_H\ge1/15\). With \(AB\) already available and arbitrary exact real linear readout, a completion for one such \(D_H\) gives the inserted quarter turn by subtraction and division. The converse is immediate. The exact demand span is thus unchanged for one or all such heights. The existing rank increment of sixteen, separated 28-product construction and the LVIII participation obstruction carry over. No stricter product bound follows just from changing the coefficients.

**Change one resource at a time.**

1. At height zero and under orientation averaging the skew demand disappears. If the receiver must retain both orientations before knowing the sign, the old product space alone cannot suffice.
2. With exact coefficients but noisy answers, errors \(e_D,e_0\) in the two readouts amplify at most to \((e_D+|a_H|e_0)/b_H\) in the recovered insertion in a common norm. Separate this scalar bound from noise amplification inside the bilinear installation. Charge division and coefficient denominators explicitly in a rational or integral model.
3. For rotations \(R_\theta\) the skew coefficient tends to zero as \(\theta\to0\) or \(\pi\). Compare the first stable deadline against [the perturbation of real products](../../composition/campaign58_turns.md), holding the exact span fixed away from the endpoints. Use a hidden sign and a paid orientation mark. Return the smallest incompatible early purchase to the priority and nestohedron experiments.
4. Predict the first change of equivalence when readout is restricted to integers or to a fixed denominator budget. Specify the common scale multiplying each target before comparing costs. Compare naive multiplication and the same installed non-naive gadget on actual input forms. A trigonometric identity by itself cannot certify a cheaper implementation.

## 8. Why \(\log2\) is worth following into arithmetic cohomology

[Campaign LVI's comparison](../../composition/campaign56_cohomology.md#what-is-locally-zero) distinguishes two separate cohomological appearances of \(\log2\). The shift example has a globally measured cokernel invisible in its local realizations. A finite integral block of determinant two has a visible defect at two. The following construction gives an exact relation at the finite stages and states the extra operation that creates it.

### The same local block and two incompatible ways to assemble it

For \(s=\pm1\), let
\[
 D_s=I-sJ=\begin{pmatrix}1&s\\-s&1\end{pmatrix}.
\]
It is the endpoint at \(x=1\) of the real resolvent denominator \(I-xsJ\) underlying the beta integral. Its log determinant is \(\log2=1-\Re F_3(i)\), independent of orientation. Its Smith factors are \(1,2\). The denominator is available from the oriented quarter-turn law. Taking the integral, recovering its skew sign and then selecting an integral frame are distinct steps.

Let \(N_n\) have ones immediately above the diagonal, and \(S=\operatorname{diag}(s_1,\ldots,s_n)\). Link the second coordinate of site \(j+1\) into the second coordinate of site \(j\) with coefficient \(-1\). Ordering all first coordinates before all second coordinates gives
\[
 M_{\rm chain}=
 \begin{pmatrix}I&S\\-S&I-N_n\end{pmatrix}
 \ \sim_{\mathbb Z}\ I_n\oplus(2I_n-N_n).
\]
Add \(S\) times the first block row to the second, then subtract the first block column times \(S\) from the second. Both operations are unimodular and \(S^2=I\). Every sign history gives the same resulting block. Without those links the same elimination gives \(I_n\oplus2I_n\).

| Installation on \(n\) sites | Absolute determinant | Nonunit Smith factors | Log cokernel size mod \(2^k\), divided by \(n\) |
|---|---:|---|---|
| Separate sites | \(2^n\) | \(n\) copies of 2 | \(\log2\) for \(k\ge1\) |
| Open chain | \(2^n\) | one \(2^n\) | \(\min(k,n)\log2/n\) |
| Close the link into a cycle | \(2^n-1\) | one \(2^n-1\) if greater than one | zero |

For the chain the shifted \((n-1)\)-minor is a unit. The cyclic version has the same minor and determinant \(2^n-1\). Thus the open chain reproduces the *exact finite shift calculation*. The normalized real log determinants of all three tend to \(\log2\). At fixed precision the separate sites and the chain disagree, and the order of limits matters on the chain. For \(n=1\) the closed link is a self-link.

The link and the choice of which coordinate it uses are supplied by the context. No conclusion about a rank-completed object, the paper's category, a global length theorem, Selmer groups or the unrelated real-place correction follows from this block elimination. A valid transfer to the earlier comparison would need compatible embeddings, normalized traces, boundary control, and the exact local and global hypotheses. The finite comparison already explains why equality of \(\log2\) cannot suffice.

### A marked connection can read an orientation that the chain forgets

Order the variables by sites and replace the link by \(-uv^\top\). The equations along the cycle are \(D_{s_j}w_j-uv^\top w_{j+1}\) with cyclic indices. Factoring out the diagonal blocks and applying \(\det(I-AB)=\det(I-BA)\) reduces the determinant to one scalar cycle with transfer factors \(v^\top D_{s_j}^{-1}u\). Hence
\[
 \det M_{\rm cycle}=2^n-\prod_j v^\top\operatorname{adj}(D_{s_j})u.
\]
At \(u=e_1,\ v=(1,2)^\top\) each factor is \(1+2s_j\), either \(3\) or \(-1\). At two sites the absolute determinants for \(++,+-,--\) are \(5,7,3\). Relative order is still invisible. Contrast equal-count histories that are not cyclic rotations, for example \(++--\) and \(+-+-\). Test the first higher-rank transported connection that distinguishes them while keeping every local block unchanged. For any proposed distinguishing invariant, verify its behavior under changes of frame that also transport the link.

## 9. Two further bridges worth testing

**Moving centres and the wave clock.** The [sixth-order walk study](../../composition/campaign56_sixthjet.md) uses \(\pi/\log2\). The oriented tetrahedral response gives the ratio
\[
 \omega=\frac{3+2\Im F_3(i)}{1-\Re F_3(i)} .
\]
For measured components with errors at most \(e<\log2\), the corresponding error in the ratio is at most \((2+\omega)e/(\log2-e)\). At logarithmic position \(\log r\), the phase error is at most this bound times \(|\log r|\). Use the archived gains and the same permitted origins. Predict the first height at which an actual decision is certified, allowing interval propagation and near-ties. Keep a direct supplied-frequency control and a nearby unrelated frequency. Synthesizing the existing value does not independently validate a wave model or a relation to zeta zeros.

**Octonions.** For a unit imaginary octonion \(u\), left multiplication \(L_u\) satisfies \(L_u^2=-I\) by alternativity. A single such direction necessarily gives the same two-component response. A stronger measurement compares three independently marked directions. Define
\[
 K_u=(F_3(L_u)-(1-\log2)I)/((\pi-3)/2)=L_u .
\]
Replace the two scalars by their finite-height values if preferred. Then
\[
                 K_{uv}w-K_uK_vw=[u,v,w]
\]
for orthogonal unit imaginary \(u,v\), with \(K_{uv}\) requiring the independently supplied product direction. In [the historical convention](../../composition/campaign56_octonions.md), compare \((e_1,e_2,e_3)\) with \((e_1,e_2,e_4)\). The expected residuals are zero and \(2e_7\). The product direction can also be formed from \(K_u(v)\) if that marked action is available. Multiplication of real matrices remains associative throughout. The test compares representing an octonionic product with composing two actions. Preserve the Gram, frame, price of supplying the marks and the earlier distinction between an associator-driven complex iteration and genuine octonionic dynamics.

## 10. Replayable checks and recommended campaign sequence

The following Python 3.10+ check needs only the standard library. The six knots include radius zero and the full ball. A deterministic decision is a four-entry vector of guesses for observations \(00,01,10,11\). Including redundant decisions and threshold choices keeps the converse simple. The finite enumeration is exhaustive because of the interpolation argument in §6.

~~~python
from fractions import Fraction as Q
from itertools import product
from math import comb

for d in range(1, 10):
    for h in range(91):
        assert Q(1, d*comb(h+d, d)) - Q(1, d*comb(h+d+1, d)) == Q(
            1, (d+1)*comb(h+d+1, d+1)
        )

knots = [Q(0)] + [Q(1, j) for j in (5, 4, 3, 2, 1)]
a, b = [1, -1, 0, 0, 0], [0, 0, 1, -2, 1]
q = {x: [min(Q(1), j*x) for j in (5, 4, 3, 2, 1)] for x in knots}

def dot(x, y):
    return sum(u*v for u, v in zip(x, y, strict=True))

def leaf_law(x, y, sign):
    p, r = sum(q[x])/5, sum(q[y])/5
    k = p*r + sign*(dot(a,q[x])*dot(b,q[y]) + dot(b,q[x])*dot(a,q[y]))/100
    return (1-p-r+k, r-k, p-k, k)  # 00, 01, 10, 11

laws = {(x,y,s): leaf_law(x,y,s) for x,y,s in product(knots,knots,(1,-1))}
assert [laws[Q(1,5),Q(1,2),s][3] for s in (1,-1)] == [Q(539,1000),Q(541,1000)]
prior = Q(541,1080)
for adaptive in (False, True):
    best_equal = best_prior = Q(0)
    count = 0
    for x,y0,y1 in product(knots,repeat=3):
        if not adaptive and y0 != y1:
            continue
        plus, minus = (laws[x,y0,s][:2] + laws[x,y1,s][2:] for s in (1,-1))
        assert sum(plus) == sum(minus) == 1
        for guess_plus in product((0,1), repeat=4):
            u, v = dot(guess_plus,plus), 1-dot(guess_plus,minus)
            best_equal = max(best_equal,(u+v)/2)
            best_prior = max(best_prior,prior*u+(1-prior)*v)
            count += 1
    assert (best_equal,best_prior) == (Q(251,500),Q(271,540))
    print(adaptive,count,best_equal,best_prior)

rule = (0,1,1,Q(4,27))
assert dot(rule,laws[Q(1,5),Q(1,2),1]) == Q(271,540)
assert 1-dot(rule,laws[Q(1,5),Q(1,2),-1]) == Q(271,540)
~~~

Expected output, with adaptivity flag, policy count and the two prior-weighted optima,

~~~text
False 576 251/500 271/540
True 3456 251/500 271/540
~~~

**Checks completed for the handoff.** The exact script above passed. The mass recurrence held for dimensions 1 through 9 and heights 0 through 90. Independent rational Gaussian elimination verified the determinant predictions for the four block installations on every sign word of lengths 1 through 6, 504 comparisons. The Smith claims use the elimination and minor argument in §8. Floating checks at heights 8, 64, 512 and 4,096 agreed with the quarter-turn identity within the uniform tail bound. At 4,096 the observed absolute difference was about \(2.05\times10^{-11}\). Sampled polygon checks at orders 3, 4, 5, 6, 8, 12, 30 and 60 agreed with the monotonicity and primitive-log formulas. These are exploratory checks. Retain the analytic and exact arguments as the basis of the claims.

### Proposed order of work

| Priority | What to implement | Prediction or decisive control |
|---|---|---|
| 1. Acquisition and precision | Reproduce the two-query result with an independent decision-tree enumeration. Continue to three and four queries on one trajectory, then separately with restarts. | Fixed-radius streams remain equal. Two adaptive queries tie two fixed ones. Look for the first strict gain and its smallest threshold alphabet. |
| 2. Pascal and Gamma | Build one exact rational generator for the three mass conventions. Compare direct site integration, finite differences and a one-bit random-threshold estimator. | The ordinary shape-three identity survives the known-dimensional control. Swapping the shape and ball dimension defeats unmarked identification. Test the original law, selected law and a reused exponential separately. |
| 3. Clock and return | Compare integrated and height-one readings on the paired 15 and 30 polygons. Include a withheld pair, tied origin, reflection, unit stride, loss and a real travel budget. | Equal primitive products fail to determine even the unordered real responses. Predict the first legal separation before opening the held pair. Record what index information survived. |
| 4. Gadget and arithmetic implementation | Use the actual 49 installed products, then the open and closed integral chains. Vary only the allowed coefficient budget, projection and date of an orientation mark. | The full real linear span agrees at every positive quarter-turn cutoff. The local integral profiles of three assemblies diverge. A marked rank-one cyclic link sees counts but loses order. |
| 5. Continuous and moving contexts | Test real increments, endpoint atoms, unknown radial dimension, finite-height frequency and the three-direction octonion comparison. | The shift erases the endpoint atom. A single octonion action remains a complex two-component response. A separately marked product direction gives a ternary distinction. |

For the first experiment, any finite controlled history with one query per fresh time and this fixed hidden transition law has a useful reduction. Against a fixed model prior and deterministic decision tree, the weighted success is separately affine between knots in every node's threshold. A node is visited at most once on each path. Its interior threshold can be replaced by a randomized choice between its neighbouring knots that preserves both model laws on every transcript. The same holds for a fixed schedule with a separate variable per date, including coincident numerical choices. Enforcing the *same* threshold between dates is a different constraint and does not permit independent endpoint randomization. Thus convex hulls of finite policies suffice for the unrestricted finite-horizon minimax question. A backward calculation on the two unnormalized hidden-state vectors is a natural alternative to enumerating every tree.

**Return to the lead question.** A useful negative result would show that cheap unmarked measurements remain sufficient after a genuine change of implementation. A useful positive result would exhibit the first paid distinction that preserves the required future action, together with a cheaper family that provably fails. In either case report the observation law, timing, precision, permitted frame, number of physical queries, primitive operations and decision separately. Preserve the existing 57 assignments and carry open cases into the end-of-campaign disclosure.

### Limits for the main thread

* The historical search is lexical and confined to the available copies. A missing match is not a priority result.
* This handoff proves identities and several prices under specified observers. The proposed longer searches, noisy gadget comparisons, new wave experiments and trajectory tests have not been run.
* Finite-series checks do not certify interval arithmetic, numerical stability at singular phases or complexity of evaluating exact constants. Keep exact values and paid approximations separate.
* The integral block calculation realizes finite stages only. It grants no automatic transfer of the arithmetic-cohomology comparison, a continuous geometric dimension or a theorem about the original Gamma law.
* No other workspace file was requested for this handoff. If adopted, the main thread can archive the proof, checker and forecasts under its normal campaign protocol.
