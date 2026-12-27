# How far can four fixed derivative readings reach?

[Definition and the order tree](campaign54_jetspan.md) · [Radial verifier](fiftyfive/radialcap.py) · [Rational certificate](../artifacts/campaign55/radialcap.json) · [Independent check](../test_composition55_radialcap.py)

**The fourth-order panel optimum $N_4$ is at most 623.** Here four counts distinct additional Hasse orders at one, besides $F(0),F(1),F(-1)$ on arbitrary binary words with leading zeros allowed. The LIV upper bound was 627. At width 624 the new argument forces a collision even on the strongest remaining panel $(3,9,26,89)$ without locating an individual pair. Exact optimal width is still open.

## Why volume alone is insufficient

Fix digit zero and use the even and odd counts in place of the two evaluations at signs. Let $R$ be the six-row matrix of these counts and the chosen four binomial rows on positions $1,\ldots,n-1$. Use the [LIV collision tree](campaign54_jetspan.md#upper-certificates-and-attaining-panels) before testing any volume. Any useful panel at width 624 belongs to the resulting 6,490 choices. An existing collision on a shorter prefix survives every order above its last differing position. In particular there is no need to guess an order cutoff at the new width.

If an embedding is injective the $2^{n-1}$ unit cubes at its output vectors have disjoint interiors. Add independent uniform noise on the centred unit cube, centre the fair input and put
$$
     B=I+3RR^\top,\qquad Y=\sqrt{12}\,B^{-1/2}\big(R(x-\tfrac12)+\xi\big),
     \qquad X=\|Y\|^2.
$$
Now $Y$ has identity covariance and is uniform on a set of volume
$$
        V=2^{n-1}12^3/\sqrt{\det B}.
$$
Among sets of the same volume a centred ball minimizes the second moment. This follows by exchanging the sets outside and inside the equal-volume ball, bounding squared distance by the boundary value. In six dimensions $E X=6$ therefore implies
$$V\le(\pi^3/6)8^3.$$
Equivalently integrate the positive part of $8-X$ over all space. The verifier computes every determinant by integer elimination. At $n=624$ all choices except $(3,9,26,89)$ already violate this bound. With $\pi$ rounded up to $22/7$, the largest squared ratio of bound to required volume among these other choices is below 0.188.

## A sharper test using the occupied volume near the origin

Use the signed polynomial
$$
      f(x)=(5-x)(200-30x+x^2)^2.
$$
Its positive part is supported on $[0,5]$. For coefficients $f_i$ in ascending order, integration in squared radius gives
$$
        V E f(X)\le \frac{\pi^3}{6}\sum_{i=0}^5
                           \frac{3f_i 5^{3+i}}{3+i}.
$$
The alternating signs require lower bounds for the even moments and upper bounds for the odd ones. Here is a derivation avoiding high-dimensional integration.

Write $Y=\sum a_j u_j$ with independent standardized Rademacher variables on the binary inputs and independent uniform variables on $[-\sqrt3,\sqrt3]$ for the added noise. The columns $a_j$ are the columns of $B^{-1/2}[\sqrt3 R\mid I]$. Put $\lambda_j=\|a_j\|^2$. Their sum is six and each lies in $[0,1]$. They use only the rational matrix $B^{-1}$. In the formal logarithm of $E e^{t u_j}$ write the coefficient of $t^k/k!$ as $\kappa_{kj}$. Odd coefficients vanish. Differentiating the exponential identity gives the usual moment recursion and the values

| Input | $\kappa_4$ | $\kappa_6$ | $\kappa_8$ | $\kappa_{10}$ |
|---|---:|---:|---:|---:|
| Symmetric sign | −2 | 16 | −272 | 7,936 |
| Uniform | $-6/5$ | $48/7$ | $-432/5$ | $20736/11$ |

Set $(a,b,c,d)=(\sum_j\kappa_{2l,j}\lambda_j^l)_{l=2}^5$ and
$$
 L=9a^2+96\sum_j \kappa_{4j}^2\lambda_j^4,\qquad H=105a^2.
$$
For the squared radius of any such six-dimensional orthonormal projection,
$$
\begin{aligned}
 E X^2 &=48+a,\\
 E X^3 &=480+30a+b,\\
 E X^4 &\ge5760+720a+48b+c+L/3,\\
 E X^5 &\le80640+16800a+1680b+70c+d+70H/3 .
\end{aligned}
$$

To see the constants, introduce an independent standard six-dimensional Gaussian $g$. Set $T=\|g\|^2$ and $K_m=\sum_j\kappa_{mj}(a_j^\top g)^m$. Conditional on $g$, the cumulants of $g^\top Y$ are $T,K_4,K_6,\ldots$ by multiplying the moment series. Conditional on $Y$, its moment of order $2l$ is $(2l-1)!!X^l$. Expanding the conditional moments in the first order of conditioning gives
$$
\begin{aligned}
 3T^2+K_4,\qquad &15T^3+15TK_4+K_6,\\
 105T^4+210T^2K_4+35K_4^2&+28TK_6+K_8,\\
 945T^5+3150T^3K_4+1575TK_4^2&+630T^2K_6+210K_4K_6+45TK_8+K_{10}.
\end{aligned}
$$
Average. For homogeneous degree $m$, multiplying by $T$ multiplies the Gaussian expectation by $6+m$ by radial integration. Also $E K_{2l}=(2l-1)!!\sum\kappa_{2l,j}\lambda_j^l$. The term $K_4K_6$ is nonpositive. Finally $L\le E K_4^2\le H$. Two unit Gaussian linear forms of correlation $r$ have joint fourth-by-fourth moment $9+72r^2+24r^4$, by expanding one as $r$ times the other plus independent noise. Bound it between 9 and 105, keeping 105 on the diagonal. All products of the two fourth cumulants are positive. This proves the claimed inequalities including their directions.

At 624 the last choice gives $E X^2>47.3803,\ E X^3<462.477,\ E X^4>5363.27,\ E X^5<72630.90$. The calculation uses the unrounded rationals for the signed polynomial. Substitution gives a squared upper-to-required volume ratio **below 0.909**, still rounding $\pi$ upward. Thus no panel reaches 624. Monotonicity under extending a collision by common zeros finishes the bound.

The distinction from the [prior switch](campaign54_sender.md) is operational. A fifth-order contrast of a law may be payable on repeated samples. It does not imply that individual words are recoverable with that many bits or questions. Here even the finite image of a *putative* injective detector has very restricted radial moments. In reverse a projection with the correct covariance but the wrong fourth moment cannot be treated as a calibrated input to this exclusion. The next test is a higher signed radial polynomial with sharper mixed moments on only the surviving panels.

Run `python -B -m composition.campaign55 radialcap` and `python -B -m unittest test_composition55_radialcap`.
