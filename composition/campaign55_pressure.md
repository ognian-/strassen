# When the compass changes the first detectable order

[Pilot and analytic hypotheses](campaign55_bending.md) · [Periodic sections](campaign55_holonomy.md) · [Precommitment](fiftyfive/order_protocol.md) · [Quartic](fiftyfive/quartic.py) · [Higher orders](fiftyfive/pressure.py) · [Transfer](fiftyfive/_moments.py) · [Exact differences](../artifacts/campaign55/pressure.json) · [All counts](../artifacts/campaign55/quartic.json) · [Independent inverse trees](../test_composition55_orbits.py)

For periodic complex increments $w_j$ take the maps $z\mapsto z^2+t w_j$ in the moving charts of the pilot. Keep the labels fixed at zero frequency. A compass change replaces all $w_j$ by $e^{i\theta}w_j$. We average the **dimension** over uniform $\theta$ when the compass is hidden. Compare first minus second at small positive $t$. The table gives the first differing degree and its coefficient, rounded here. The underlying differences of log pressure are rational.

| Switch words | Common last chord | Fixed compass | Compass average |
| --- | --- | --- | --- |
| AB and BA | $-8$ | 4, $-11.33689$ | 4, $-3.22173$ |
| AB and BA | absent | equal by rotation | equal by rotation |
| AABB and ABAB | $-16$ | 4, $-0.33498$ | 4, $-0.33498$ |
| AABB and ABAB | absent | 4, $-0.01305$ | 4, $-0.01305$ |
| AAABBABB and AABAABBB | $-32$ | 5, $+0.27916$ | 6, $-7.50994$ |
| AAABBABB and AABAABBB | absent | 6, $+0.00009449$ | 6, $+0.00009449$ |

Omitting the chord means repeating just the indicated forcing word in relative coordinates. The original drawing then has a net displacement. Adding the chord singles out a seam. The last two rows compare actual power partners of the holonomy study. Their closed versions have equal cyclic powers of the velocities **and** of the squared speeds. Hiding the compass reverses the order. The statement concerns Taylor coefficients and sufficiently small parameters. No finite escape decision or numerical approximation of a Julia set enters the proof.

## Fourth order on the circle

Use length $n$, $g=n\log2$, $E_j=|w_j|^2$, $a=s/2$ at trial dimension $s$, and $b=a(a+1)/2$. Subscripts wrap at the seam. Beyond $g(1-s)$ the second coefficient of log pressure is $P_2(s)=a^2\sum E_j$ and the third is $P_3(s)=2ab\Re\sum w_j^2\overline{w_{j+1}}$. The fourth is
\[
\begin{aligned}
 P_4(s)={}&(b^2-a^4/2)\sum E_j^2\\
   &+\sum_{j}\sum_{\ell\ge1}
       (a^2 4^{-\ell}+2a^3 2^{-\ell}) E_j E_{j+\ell}\\
   &+2ab(1+a)\Re\sum_j w_j^2 w_{j+1}\overline{w_{j+2}} .
\end{aligned}
\]
The infinite sums are periodic geometric series. At $s=1$ the coefficients on these three lines are $7/64$, $(4^{-\ell}+2^{-\ell})/4$ and $9/16$. The dimension coefficient of degree four is $P_4(1)/g+(\sum E_j)^2/(8g^2)$. Only the last line of the formula depends on the compass. In particular for the closed AB, BA comparison the complex sums in that line are $26-122i$ and $116-50i$, whereas the first two lines give about $602.271$ and $622.369$.

Here are details of the calculation in the notation of the pilot. Write $K=(1-tw_j/h_{j+1}(u))^{-a}$ so the weight is $B=K\bar K$ after applying the averaging transfer $\mathcal L$ on the circle. In negative modes the first terms of $K$ are
\[
 k_1=a w_j u^{-1},\qquad
 k_2=b w_j^2u^{-2}+a w_j\sum_{\ell\ge1}2^{-\ell} w_{j+\ell} u^{-1-2^\ell}.
\]
The third has no first harmonic, and its only even modes are from $2b w_j^2\sum_{\ell\ge1}2^{-\ell} w_{j+\ell}u^{-2-2^\ell}$. Indeed the second correction to $\exp(-\eta_{j+1})$ has even modes and is multiplied by $u^{-1}$. The cubic binomial term has mode three. Hence the mean of $B_4$ is the squared norm of $k_2$.

Normalize the density at each phase to mean one. Its degree-one part dies under the next $\mathcal L$. After that averaging its degree-two part is $b w_{j-1}^2 u^{-1}$ plus conjugate. Pairing this with $B_2$ gives zero mean since $B_2$ lacks mode one. For the cubic density only frequencies $2^\ell$, $\ell\ge1$, can reach a later first harmonic. The new coefficient of $u^{-2^\ell}$ at step $j$ is
\[
 {\bf1}_{\ell=2} b w_j^2w_{j+1}
 +a^2 E_j 2^{-\ell} w_{j+\ell}
 +{\bf1}_{\ell=1}ab w_j w_{j-1}^2 .
\]
These terms come respectively from $k_3$, $k_2\bar k_1$ and the product of $B_1$ with the averaged degree-two density. Normalizing at this order only subtracts a constant and a first harmonic. After $\ell$ halvings pair this coefficient with $a\bar w_{j+\ell}$ and add the conjugate. Together with the mean of $B_4$ and the log correction $-a^4 E_j^2/2$ this gives the formula. The convergent sums include all traversals of a short period.

## Direct inverse branches and the fifth and sixth orders

There is a second derivation which also gives an exact finite recurrence at any fixed degree. On the moving curve conjugate the inverse transfer by multiplication by $|z|^{-s}$ and strip off $2^{1-s}$. At target $z$, average the density at the two square roots of $z-tw$ and multiply by $|1-tw/z|^{-s}$. Write $z^{-A}\bar z^{-B}$ for the mode with $m=A-B$ integral and $u=A+B$ real. It is $e^{-im\arg z-u\log|z|}$. Odd $m$ dies. On an even mode the term with $p$ powers of $tw$ and $q$ of its conjugate has multiplier
\[
 \frac{(a+(u+m)/4)_p(a+(u-m)/4)_q}{p!\,q!},
 \qquad(m',u')=(m/2+p-q,u/2+p+q).
\]
Here parentheses denote rising products.

At order four a single visit with $(p,q)=(2,2)$ gives $b^2 E_j^2$. Two visits of type $(1,1)$ at distance $\ell$ contribute $a^2(a+2^{-\ell})^2 E_j E_{j+\ell}$ before the disconnected product is subtracted in the log. A starting $(2,0)$ must continue with $(1,0)$ then $(0,1)$ at consecutive steps to reach the mean at degree four. These give $b(a+1)a$ and their conjugates. All other contributions are killed by an odd angular mode or cannot finish at zero. Taking the log cancels the independent two-visit term and subtracts half the squared single second-order term. For a finite run each pattern is counted wherever it fits. Dividing by the number of periods and passing to the limit gives the circle result, including the summable radial correction.

For an exact higher-order calculation keep, at degree $k$ through cutoff $K$, the moments of $u$ up to order $K-k$ for each harmonic $m$ and compass exponent. They are the radial Taylor coefficients in $\log|z|$ after multiplying by $(-1)^r/r!$ for moment $r$. The multiplier times $(u')^r$ has degree at most $p+q+r$ in $u$, which proves closure. The compass exponent increases by $p-q$. Normalize by setting the constant angular and radial term equal to one. The term supplying that normalization at each step is $\rho_j$.

Compute in order of degree. Subtract the known lower-order products in $\rho_j f_{j+1}$. The unknown degree propagates its $r$th moment to harmonic $m/2$ with factor $2^{-r}$. Nonzero even harmonics propagate only finitely before they become odd. At zero harmonic and $r>0$ the cyclic sum has ratio $2^{-nr}$. The missing constant was fixed by normalization. Thus the solve is rational for Gaussian integer inputs. Finally take the sum of formal logs by differentiating each series. The code stores only even harmonics, since odd ones cannot propagate.

This radial calculation gives actual pressure coefficients. Before comparing to the full transfer, restore the odd output modes. Write $G_j$ for the computed even polynomial, $P$ for the antipodal even projection and $T_j$ for the stripped transfer. Set $F_{j+1}=[\rho_j^{-1}T_jG_j]_{\le K}$, truncating in total degree. Then $PF_{j+1}=G_{j+1}$ by the computed equations. The inverse roots are opposite, so $T_j=T_jP$. This gives $T_jF_j=\rho_j F_{j+1}$ through the required degree. The incoming log radius is $O(|\log|z||+|t|)$ near the circle, justifying total degree truncation. The unrecorded terms have total degree at least $K+1$ in $t,\log |z|$. On the moving curve $\log |z|=O(t)$ by the pilot. The approximate densities are $1+O(t)$, real positive there, and bound the true growth by iterating the inequalities with factors $\rho_j\pm O(|t|^{K+1})$. Hence the pressure error is of that order. This avoids any assumption of an additional spectral gap for arbitrary radial functions. Independently, the tests integrate finite inverse trees backwards by interpolation at seven radial exponents. For closed AB versus BA and the closed holonomy pair, the fifth-lap increment differences agree numerically with the limiting fixed-compass coefficients through degrees four to six, with relative tolerance $10^{-7}$ and absolute tolerance $2\cdot10^{-5}$. The closed AB versus BA degree-four discrepancy is about $1.20\cdot10^{-10}$.

A separate [polar-coordinate calculation](../test_composition55_circle.py) checks all 14 fixed and averaged comparisons modulo $1,000,033$. It composes a full lap in the basis $e^{-im\theta}(\log|z|)^r$ before solving the perturbation equations. Averaging over the sixteen powers of a primitive sixteenth root selects the zero compass exponent exactly through degree six. This agrees with all the rational answers after reduction. One modulus is a check, with the rational calculation supplying the coefficients.

For fixed axes the first new log coefficient at $s=1$ gives the corresponding dimension difference after division by $g$ if lower terms agree as functions of $s$ through two degrees earlier. For the average of degree six the only extra terms involve derivatives of $P_2,P_3,P_4$ and lower dimension coefficients. Here $P_2$ is constant in compass, $P_3$ agrees as a whole function and the means of $P_4$ agree for all $s$ by equal energy lags. The extra terms cancel on averaging. Odd degrees have zero mean by changing compass through $\pi$. All expansions are uniform over this compact compass family for a fixed finite list. Of the eight actual closed power pairs representing the two necklaces, four split at degree four and four at degree five in the fixed compass. **Every one first splits at six in the mean.**

## A return test on the integer-preserving branches

Use the [LIV strips and guards](campaign54_dimension.md). Take concatenations of $a=0110111$ and $b=0111011$, with $bb$ forbidden. Both are concatenations of 011 and 0111, each of which keeps the backwards heights at most ten from any terminal height in $[1,10]$. Thus this same positive-entropy subsystem belongs to both guards. Use period $n$ in the single-bit phases, coprime to seven in the displayed comparisons. First take affine inverse branches into the two strips centred at 4.5 and 5.5, increasing then decreasing, with contraction ratios $r\exp(t^2 E_j)$ and $r$, say $r=1/10$.

At trial dimension $s$, remove the common $r^{7ns}$ and the factor for always choosing $a$. That latter factor is $\exp(2st^2\sum E_j)$. The chronological product has single-step matrices
\[
  \begin{pmatrix}1&\exp(st^2 V_j)\\1&0\end{pmatrix},
  \qquad V_j=E_{7j+4}-E_{7j+3}.
\]
Its determinant is $(-1)^n$ since $\sum V_j=0$. The trace sums $\exp(st^2\sum_{j\in I}V_j)$ over cyclic independent sets $I$. Its first nonconstant difference decides the pressure difference since the leading root strictly increases with trace here. The pressure decreases strictly with $s$ by contraction, and its common unperturbed zero is positive. Thus the first unequal moment of degree $k$ gives the sign and degree $2k$ of the dimension difference.

* Closed AB and BA give second moments 117,508 and 104,484 on 76 sets. The fourth-order sign is **opposite** to the quadratic Julia comparison.
* Closed AABB and ABAB give 92,191,458 and 95,839,138 on 3,571 sets. The fourth-order sign persists.
* The closed holonomy pair gives equal second moment 3,278,926,316,504 on 7,881,196 sets. The third moments are $-857372162592$ and $+857372162592$. This compass-free test agrees in degree and sign with the Julia angular average.

These three strict conclusions persist for an actual **common entire interpolation**. Here are the details ensuring that the vanishing lower orders survive approximation. Use a scalar strip parameter $x=t^2 E_j$. Approximate the two affine forward branches on disjoint thin closed complex neighborhoods of the strips, uniformly for small complex $x$. Start with the integer interpolation $F$ of LIV, optionally corrected at $1/2$ by a polynomial times $\sin^{m+1}(\pi z)$ to prescribe a common finite germ there. Subtract this base from the desired affine functions, divide by $\sin^{m+1}(\pi z)$ and any required power of $z-1/2$ preserving that germ. The divisors have no zeros on the two neighborhoods. Approximate the finitely many spatial coefficients of $1,e^{-x}$ by polynomials there, by polynomial approximation on a union of disjoint closed rectangles with connected complement. Symmetrize for real coefficients and restore the divisors and base. All integer jets through $m$ stay fixed. Translation to each centre is in the local charts of the pilot.

On slightly smaller neighborhoods the inverse functions and their derivatives converge holomorphically to the model ones by the strict margins and the simple inverse roots. They contract on a common thin complex neighborhood of $[4,6]$. Infinite coded points converge uniformly by geometric contraction. The potentials from log inverse derivatives converge as analytic families in a Hölder norm on the block shift. Indeed variations at depth $k$ have a common geometric majorant by contraction and the bounded logarithmic derivatives. Choose the shift metric with a slower geometric decay. One can group $n$ blocks to make the dynamics stationary. At the affine base its transfer has a simple isolated leading eigenvalue. After Perron normalization the predecessor kernel is a primitive finite Markov chain, so its pasts can be coupled with geometrically small tail for the first meeting, with geometric decay of the old tail's influence after the meeting. Hölder variations with matching initial symbol shrink under prefixing. This gives geometric convergence on the complement of the constants. The simple eigenvalue and pressure zero therefore vary analytically near the model, with coefficient convergence by Cauchy's formula. For these separated conformal contractions the cylinder distortion argument of LIV applies also to the finite-type transition rule, or equivalently use the positive transfer eigenfunction to normalize cylinder weights at the pressure zero.

Finally allow the $n$ small strip parameters to vary independently in this one family. Rotating them by seven phases leaves the dimension unchanged, by cycling a whole block in the pressure product. Coprimality gives full cyclic symmetry. Its linear coefficient is thus a multiple of the sum and its quadratic part a linear combination of cyclic correlations. These lower coefficients agree exactly on the required pairs even after approximation. The first strict differences persist for every sufficiently close common approximation. This transfers the test to a specified subsystem of the guarded sets, without identifying its dimension with either full guarded dimension. The strips use an energy response chosen for this control. The quadratic Julia map and the integer interpolation obey different derivative prescriptions.
