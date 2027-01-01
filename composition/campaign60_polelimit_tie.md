# LX · The angular information left in a diagonal tie

[Real gain test](campaign60_polelimit.md) · [Prediction and correction](sixty/polelimit.md) · [Exact intervals](../artifacts/campaign60/polelimit_tie.json) · [Code](sixty/polelimit_tie.py)

The coefficient test left some pairs of undamaged outputs tied through the first order of the scaled price. There is an **exact double-angle signal** in the sum of those columns, and the next nonzero correction resolves every one of these comparisons.

## A quotient identity at all regular points of the chart

With the original $D$, index the two diagonal columns by $4,8$ starting at zero. Write $a=\varepsilon\eta$, $\delta=1/4$. Componentwise on the moving sites,
\[
 \boxed{\quad\Gamma_4+\Gamma_8
        =2+2\bar a\bar x-\frac{2a}{\delta}\frac{\bar x}{x}.\quad}
\]
Quotient by the span of $1,x,\bar x$. Only the phase $\bar x/x=e^{-2i\arg x}$ remains. This vector lies outside the span. Multiply by $x^2$ and use $\bar x=1/x-\delta x^2+a$. The phase now has constant coefficient one and all three comparison polynomials have constant coefficient zero. Their degrees are below nine. Thus if the points are known, any complex linear contrast killing the three comparison rows but retaining this phase reads the signed parameter directly after division by the known response. This calculation permits arbitrary drift in the three comparison rows. The coordinates and the diagonal readout are assumed available.

**Proof.** Put $z=1/x$, $F(Z)=Z^3-\delta+aZ^2$. Then $\bar x=F(z)/z^2$ and $\bar z=z^2/F(z)$. Substituting into the conjugate equation gives the monic degree-nine polynomial
\[
 \Phi(Z)=F(Z)^3-\frac{Z^6+(\bar a Z^4-Z^3)F(Z)}{\delta}.
\]
It has the nine distinct $z_i$ as its roots. Define $H_{jb}=\sum_i z_i^{j+2}\bar z_i^b/\Phi'(z_i)$. For $b=0$ these vanish for $0\le j\le 3$ by interpolation. For $b=1,2$ compute residues of $Z^{j+2+2b}/(F^b\Phi)$, whose residue at infinity vanishes for these indices. At the zeros of $F$ use
\[
 \frac1\Phi\equiv-\frac{\delta}{Z^6}
    \left(1+(Z^{-3}-\bar a Z^{-2})F\right)\pmod {F^2}.
\]
For $b=1$, $H_{j1}$ is the sum at the zeros of $F$ of residues of $\delta Z^{j-2}/F$. For $b=2$ take residues there of
\[
 \delta Z^j/F^2 + \delta Z^{j-3}(1-\bar a Z)/F .
\]
The first term contributes zero. The remaining sums follow by taking the negative residues at zero, using $F^{-1}=-1/\delta-aZ^2/\delta^2+O(Z^3)$. Therefore
\[
 (H_{01},H_{11},H_{21},H_{31})=(0,1,0,0),\qquad
 (H_{02},H_{12},H_{22})=(a/\delta,-\bar a,1).
\]
In each of the nine moments insert the multiplier $1+(\bar a-a z/\delta)\bar x$. For $b=0$ the additional terms vanish by polynomial degree. For $b>0$ the correction is $\bar a H_{j,b-1}-(a/\delta)H_{j+1,b-1}$. This cancels both unwanted entries above. The resulting moments are exactly the two desired units. Invertibility of $D$ proves the identity including the factor two.

## Why the first lost coefficient is purely angular

Let $\psi_L(v)=\Re(Lv)+\Im(Lv)$ with $L=1$ for columns $4,8$ or $L=-i$ for columns $13,17$. Set $q_j=\psi_L(-8\eta\bar x_j/x_j)$. Let $\mathcal I_T$ interpolate three real samples on a forced line by the plane rows $P$, evaluated at an outside recipient $h$ at nonzero displacement. A three-phase recipient's raw third weight is $5(s-X-Y)/4$. In the sum of the two weights, plane interpolation removes the constant and the $\bar x$ term exactly. For an axial triple $T$, $q_j(0)=q_T$ is independent of $j$ on the triple. With the notation of the [real chart](campaign60_polelimit.md#uniform-control-at-equality),
\[
 (\mathcal I_T q)_h-q_h
  =q_T-q_h(\varepsilon)
     +\frac{\sum_{j\in T} A_{hj}(\varepsilon)\Delta q_j}
                 {d+\varepsilon d_2}.
\]
The two leading third weights have opposite signs. Their **difference of absolute scaled prices**, left column minus right, is exactly this expression times $\tfrac54\varepsilon^2\operatorname{sgn} R_{h,\mathrm{left}}$. The sign of $\varepsilon$ has already been accounted for by normalizing the coefficients.

Even the last fraction vanishes at zero. Write $x=U/t$ on the unperturbed line with $U=\omega^k$. Its angular velocity from [LVIII](campaign58_turns.md#moving-all-nine-sites-at-once) is
\[
 \frac{t\Im(\eta U)}{3(t^2-1)}
    =\frac{\Im(\eta U)}{3\delta}\left(1+\frac{\delta}{t}\right).
\]
It is affine in $1/t$. Thus $q'_j(0)$ is affine along the line and the cofactor relation kills it. **The second-order price difference for one error depends on the two original angles and a sign.** For a pair of mirrored recipients the opposite signs also remove $q_T$, leaving just their angular difference. When the two errors must be at one site, the remaining ties all have $L=1$. The local sum $C-V$ changes the multiplier $5/4$ to $9/4$ and subtracts the signed imaginary part of $2(\bar\eta-4\eta/x_h)\bar x_h$ inside the coefficient of $\varepsilon^2$. This extra term can see the radius.

The [check](sixty/polelimit_tie.py) bounds the displayed fraction in magnitude by $10^{-7}$ throughout $0<|\varepsilon|\le2^{-42}$ and certifies the sign of all 15 residual comparisons. For example, on $def$ at negative displacement the one-error winner at $c$ is column 13, exceeding column 17 by about $10.980762\varepsilon^2$ in scaled units. Allow a second error at $i$ and column **17** wins by $40.980762\varepsilon^2$ instead. For positive displacement on the same triple the one-error winner is 8, the two-error winner 4. The [direct checks](../test_composition60_polelimit.py) invert $D$ and interpolate the plane at both signs using 80 decimal places. These ties occur inside a single placement, so resolving the output address leaves the price calendar unchanged.
