# LXI · One split on both itineraries

[Inverse problem](campaign61_aperture.md) · [Earlier finite motion](campaign60_measured_motion.md) · [Historical heat comparison](campaign60_measured_heat.md) · [Implementation](sixtyone/aperture_transport.py) · [Matrices and slots](../artifacts/campaign61/aperture_transport.json) · [Physical Niven clock](campaign61_aperture_calendar.md)

Two histories can have the same individual traces at every date, the same metric dimensions and identical unmarked heat functions. Whether a common idempotent exists still depends on their **relative position**. Even with the idempotent fixed, which multiplication travels with it depends on an ordered attachment.

## A discrete positioning constraint in the measured theory

Use the four extra generators and three permanent generators of the [real observer](campaign60_pencil.md#which-law-is-being-observed). Take angular motion by one third on a circle with Haar start. Cut the circle into twelve half-open cells. At each date the first pair uses the current position and the second uses the next. The reference has active aperture $[0,w/12)$, $w=1$ or $2$. Compare a second history with this aperture translated by $\theta/12$, where $\theta$ is an integer. The placements are marked relative to each other. Motion cycles through the three cells in a sector
\[
 Q_j=\{x:\lfloor12x\rfloor\equiv j\pmod4\},\qquad j=0,1,2,3.
\]
Each sector has trace $1/4$. We ask for a real idempotent supported on one **whole** such sector, proper on every fibre there and commuting with the controls of both histories, transported by the same rotation. Elsewhere it is zero.

Write $H=\langle 1,e_1,e_2,e_3\rangle$ in the [historical convention](lvi_pilot/transport.py). With $F_i=E_{3+i}$, $P_H=(1+F_1F_2F_3F_4)/2$ projects onto $H$. It commutes with the three permanent left multiplications. Its image is a quaternion algebra. The projector itself fails to preserve products since $P_H(e_4^2)=-1$ while $P_H(e_4)^2=0$.

Any orbit meeting an active cell encounters **all four** extra generators in the three-date list, leaving only scalars in its commutant. On a free orbit the permanent commutant is $\mathbb H\oplus\mathbb H$, with two proper idempotents. Thus $1_{Q_j}P_H$ works exactly when both histories leave $Q_j$ free. The first-failure statement is also necessary for any nonzero measured set of proper fibres. Here are all choices, keeping $P_H$ for its unital image.

| $\theta\bmod 4$ | $w=1$ | $w=2$ |
|---:|:---|:---|
| 0 | 1, 2, 3 | 2, 3 |
| 1 | 2, 3 | 3 |
| 2 | 1, 3 | none |
| 3 | 1, 2 | 2 |

Each history in isolation is a translate of the reference. For example at $w=2$ it has $(L_0,L_1,L_2,L_3,\ldots)=(10,8,6,6,\ldots)/12$, so its successive trace dimensions are $6,29/6,9/2,\ldots$. The common splitting mass at this width can be $1/2,1/4$ or zero. Even the **joint** mass misses which of the two opposite single-sector decisions is due. A change of width can take a feasible earlier sector away.

For a heat measurement of this placement put $y=3x\bmod1$ and let $K_\theta$ denote the forever-free set of the shifted wide aperture. It is the half $[1/2,1)$ translated by $\theta/4$ in $y$. For the usual circle Laplacian in $x$,
\[
 \langle1_{K_0},e^{t\partial_x^2}1_{K_\theta}\rangle
 =\tfrac14+\frac{2}{\pi^2}\sum_{n\ge1,\ n\text{ odd}}
 \frac{e^{-36\pi^2 n^2t}}{n^2}\cos(\pi n\theta/2).
\]
At any $t>0$ this mixed reading detects the three overlap masses, but still identifies $1$ with $3$. The single anchored test against $\cos(2\pi y)+2\sin(2\pi y)$ gives
\[
 e^{-36\pi^2 t}\big[\sin(\pi\theta/2)-2\cos(\pi\theta/2)\big]/\pi .
\]
It separates all four positions. Both formulas follow by integrating the Fourier modes on a half circle. The common anchor and the handedness in the second are extra measurements.

## Can one smooth idempotent do the job?

A continuous family of real matrix idempotents on the connected angular circle has constant integer rank. Thus a nontrivial localized pointwise split is impossible even with smooth active functions flat at the same boundaries. A different contract permits the [finite shift matrices](campaign60_measured_motion.md#return-to-the-actual-historical-finite-action) of the real crossed product on the circle. Require one trace-preserving unital embedding of the sharp **coefficient algebra**, with transported projections and products. Its image may couple cells in narrow strips. This does not allow arbitrary mixing of the octonion fibres.

For shifts by $1/n$ including the native third, $3\mid n$. The regular matrix of a continuous projection has constant rank and normalized trace equal to that rank divided by $n$, by integrating its diagonal. The coefficient $1_{Q_j}$ therefore requires $4\mid n$. The original order three alone cannot work. **Order twelve is necessary and sufficient**, including the prescribed cyclic boundary attachments. This lower bound charges preservation of the scalar sector projection itself.

At twelve strip centres $i/12$ keep the same displacement $t$ in each strip. A scalar step function has a diagonal of left limits $D$. Let $\Pi$ move column $i$ to row $i-1$, with indices cyclic. The right limits are $\Pi D\Pi^*$. Put
\[
 W=\Pi\operatorname{diag}\big((-1)^{[i\equiv0\ (4)]}\big).
\]
It commutes with the native permutation $T=\Pi^4$ and $W^{12}=-I$. Thus $W$ has no eigenvalue $-1$. Rotate its conjugate eigenpairs through their principal arguments to get a real orthogonal interpolation $K(s)$ from $I$ to $W$, commuting with $T$ throughout. Use a smooth increasing strip step $s=s(t)$ flat at both ends. Substitute $KDK^*$ in each strip and keep the original functions outside. Each matrix entry uses only a permitted shift. The prescribed endpoint condition holds because the signs commute with the scalar diagonal.

The trace, all products and the translated finite family are preserved by the same conjugation. In particular $K1_{Q_j}K^*\otimes P_H$, writing the left diagonal for each coefficient, gives **one smooth transported split for both histories** on every listed sector. A zero common product stays zero by the same homomorphism. The commutant may contain other operators if one discards the original sharp-algebra requirement. For a fixed interpolation profile the integrated derivative energy of the transported cell projections is of order $1/\epsilon$ at strip radius $\epsilon$. Rescale $t$ for the upper bound. Distinct attached endpoint values and Cauchy–Schwarz give the lower bound. It is not a uniform zero-cost smoothing.

**A parity test of the actuator.** More generally set $n=md$ with native permutation $\Pi^m$ of order $d$. Require the real rank-one projections for every individual cell, initially diagonal and finally cyclically advanced. For odd $d$ and odd $m$ the unsigned $n$-cycle already avoids $-1$. For odd $d$ and even $m$ sign one residue class modulo $m$ as above. For even $d$ a real one-sheet path is impossible. Indeed choose a continuous unit vector on each moving line, starting at its coordinate vector. Covariance forces the native translation law throughout because the signs of these vectors relative to their translates are continuous and initially positive. The final change of basis is a cyclic permutation with signs constant on each orbit of length $d$. The product of signs is positive, leaving determinant $-1$. The initial determinant was $+1$.

Two real sheets per cell suffice. Replace the exceptional-class signs by the planar rotation of angle $\pi/d$. Over a full cyclic traversal the product is $-I_2$. With $n$ even, this eliminates $-1$ from the spectrum of the new endpoint. Use the same real interpolation, normalizing the trace over the two sheets. Complex phases would remove the one-sheet real restriction. The obstruction uses the full cell algebra and prescribed attachments, not merely a rank test on an unmarked subalgebra.

## Equal heat at every scale and different attainable products

Prescribe one further boundary condition. Transport across each of the three orbit edges acts on the octonions by a fixed involution $F$. For angular translation $T$ set $U_F=T\otimes F$, so that $U_F^3=I\otimes F$. This is a bundle with a three-edge return, not an order-three action on the fibres. Use
\[
 F_0=\operatorname{diag}(1,1,1,1,-1,-1,-1,-1),\qquad
 F_1=\operatorname{diag}(1,1,-1,-1,1,1,-1,-1).
\]
Both preserve multiplication. The [old frame B](lvi_pilot/transport.py) conjugates the first into the second. Both preserve the labelled generator lines up to sign, commute with $P_H$, and act on the same permitted orbit sectors. Thus one sharp or smoothed idempotent above works with either attachment. The extension to the strips uses only coefficient matrices, so it remains covariant under $U_F$.

A section parallel around the three edges must lie in $\operatorname{Fix}(F)$. Inside the prescribed image $H$, this leaves $H$ for $F_0$ and exactly $\langle1,e_1\rangle\simeq\mathbb C$ for $F_1$. Both attain these algebras by constant sections along the free orbit. The latter cannot support two anticommuting imaginary units. A free change of the marked quaternion plane would remove this obstruction.

Here is an explicit family in which **trace, Hausdorff dimension, spectral exponent and the whole unmarked heat trace agree**. Give the angular coordinate mass $t_0>0$ times Haar and tensor by fair binary sequences with distance $\rho^k$ at common prefix $k$, $0<\rho<1$. Use the maximum metric. The full module has trace $8t_0$ and the sector image trace $t_0$. Either can be nonintegral. Balls in the base have mass comparable to radius to the power $1+\log2/(-\log\rho)$, giving that Hausdorff dimension by the mass bound and cylinder covers. The same holds for any occupied sector. Independently let the constant Haar mode have energy zero and the $2^k$ Haar differences at depth $k$ energy $b^{2k}$, $b>1$. Add this operator to the full angular and edge operator
\[
 -\partial_x^2+\gamma(2I-U_F-U_F^*),\qquad\gamma>0.
\]
For each angular mode $n$ its two eigenvalues before adding the binary energy are
\[
 (2\pi n)^2+2\gamma(1\mp\cos(2\pi n/3)),
\]
each with multiplicity four counting coincidences. This proves equality of full spectra under both attachments. Counting binary and angular energies separately below one half of a large cutoff gives the lower bound matching the product upper bound. The counting exponent in frequency is $1+\log 2/\log b$. Neither this exponent nor the full trace detects which marked quaternion multiplication is parallel. The ambient differential operator is measured before imposing $P_H$. A localized projector need not commute with the angular derivative.

The three-edge Laplacian alone has levels $0,1,3,4$ with multiplicities $4,8,8,4$. A constant marked $e_2$ instead gives heat response $1$ versus $e^{-4\gamma t}$. Thus one calibrated reading distinguishes the attachments. When only scalar heat is available an extra bit is necessary and sufficient on this pair. This returns a decision to the [actual Niven schedule](campaign61_aperture_calendar.md).

Run `python -B -m composition.sixtyone.aperture_transport --out /tmp/aperture_transport.json`. The finite checks reconstruct left products, verify the automorphisms and the sector conditions, and test the three-edge eigenspaces. They sample five parameter values on the real paths with tolerance $10^{-10}$, including the 96-dimensional split. The all-time statements follow from covariance, the endpoint arguments and the explicit spectrum.
