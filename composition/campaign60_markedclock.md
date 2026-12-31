# Can an unrelated product read the height?

[The walk and precision contract](campaign60_marked.md) · [LIX product law](campaign59_multiply.md) · [Readouts](sixty/markedclock.py) · [Certificates](../artifacts/campaign60/markedclock.json) · [Transport controls](sixty/markedgauge.py)

With a hidden height one cubic report alone cannot guarantee a separation of order $M^{-3}$ between the two words. A single additional Pascal product gives that order back, even through a hidden multiplication frame. The price is sensitive to **which part of the product is kept**. A normalized direction almost fails on two equally detuned alternatives.

## Contract and sharp gaps

Use $L,d_j,\lambda_M,X_H$ from [the phase experiment](campaign60_marked.md#the-measured-walk). On an arbitrary orthogonal transport of the historical octonion table fixing the unit, use a known unit imaginary input $u$ and known unit vector $y$. One application at the same hidden height gives
\[
  Z_H=a_H y+b_H L_u y.
\]
The two scalar components, parallel projection and perpendicular norm, are exactly $a_H,b_H$ since $L_u$ is skew orthogonal and $b_H>0$. The smallest distance between two such vector replies, varying the hidden tables, is the distance of these scalar pairs. Projection and perpendicular norm cannot increase the distance, and a common table attains equality. This argument also applies if replies are normalized to unit length.

Measure errors in the maximum of absolute cubic error and a second absolute or Euclidean error **in the stated output coordinates**. The second instrument is chosen before the word and height. In the mirror column either hypothesis can use either detuning convention, with the same $a_H,b_H$ at its height. Giving the mirror convention instead of the original one with the choice known has no effect on the gap. This experiment distinguishes the words, allowing every actual origin.

| Second report | Given convention | Convention hidden | Limiting pair with convention hidden |
|---|---:|---:|---|
| Projection $a_H$ | .027887242 | .027887242 | W26,V34 |
| Best unit linear combination of $a_H,b_H$ | .027887364 | .027887364 | W26,V34 |
| Whole vector | .039438282 | .039438282 | W26,V34 |
| Unit direction $Z_H/\|Z_H\|$ | .066380161 | .001145814 | W31,V24 |
| Same-walk log multiplier from LIX | .097897335 | .097897335 | W26,V34 |

Each decimal is rounded down in units $\lambda_M$, with error below $10^{-9}$ in the limiting coefficient. Half the actual gap is the sharp error threshold. Unit direction as a report permits unknown positive gain **before** normalization. These numbers do not compare physical errors incurred at different points of a normalization circuit. With arbitrary positive gain and additive error in the original unnormalized coordinates, two gains may be made arbitrarily small. Then there is no such uniform recovery from adding that measurement.

## The two rays and the first variation

The exact tail bounds give
\[
 (a_H,b_H)=(a,b)+\lambda_M X_H(1,\sigma_j)+O(M^{-4}),
 \quad (a,b)=(1-L,(\pi-3)/2),\quad
 \sigma_0=-1,\quad\sigma_1=1 .
\]
In particular a height calibrator has two possible limiting directions. With a linear report $\alpha a_H+\beta b_H$ the two coefficients are $k_j=\alpha+\sigma_j\beta$. The unit direction report has first variation equivalent to the angular coefficients
\[
 k_0=-\frac{a+b}{a^2+b^2},\qquad k_1=\frac{a-b}{a^2+b^2}.
\]
Chord length and angular difference agree to first order. For the full reply, different parities give orthogonal variations of length at least $\sqrt2$, hence separation at least 2 in the units of the table. On a common parity use $k_j=\sqrt2$. For the same-walk multiplier the common origin of every cubic tie has derivative $-2$, so use $2d_j$ up to an overall sign. That multiplier changes convention with the cubic.

For every one of the 46 ties, let $u,v$ now be the two scalar slopes of $R$ at zero. At parity choices $i,j$ the two competing vectors in the scalar calculation are
\[
             (A,C)=(d_i u,k_i),\qquad (B,F)=(d_j v,k_j).
\]
Their signed radial factors have magnitudes one through eight. The area argument in the [motion proof](campaign60_marked.md#spend-a-movement-instead) gives the lower coefficient $|AF-BC|/\min(|A|+|C|,|B|+|F|)$. For the unknown convention, allow reversing the first coordinate without reversing the second. Taking absolute values then gives the smaller area. This extra choice does not apply to the last row, where the whole vector reverses. For every reported optimum the [interval checker](sixty/markedclock.py) verifies the attaining radial ratio is in range. The troublesome unit-direction comparison uses odd height for W31 and even for V24. Its required ratio is between 1.600306660 and 1.600306661. The two angular slopes with an additional sign choice almost compensate the difference of the two cubic slopes. If the receiver is also told the height parity this particular obstruction disappears.

In contrast, an independent height for the auxiliary product can be the same on both competing histories. The same small cubic gap as with no height information survives, even if the whole multiplication table is public.

## Designing one scalar

A nonzero scalar pair $(k_0,k_1)$ loses the entire leading order **exactly** when an admissible pair of rays coincides up to a radial factor in the allowed range. One coefficient zero is already fatal using a same-parity comparison. Otherwise the bad ratios $k_0/k_1$ with given convention are
\[
      \frac{d_0}{d_1}\frac{u}{v},
      \qquad\frac{d_0}{d_1}\frac{v}{u},
\]
restricted to absolute magnitudes $[1/8,8]$. With unknown convention allow both signs. The archive verifies 81 distinct absolute values and records each pair and branch. Necessity follows by compactness when the rays miss. At a hit, rounding the two ideal radii on the actual residue classes gives a gap of at most order $M^{-4}$. It need not give an exact coincidence of finite-height readings.

For a **unit** linear probe $\alpha^2+\beta^2=1$ the optimum has a closed form. Take the positive magnitudes $p<q$ of the W26,V34 slopes. On either same parity this pair alone gives the upper bound
\[
              \frac{|k_j|(q-p)}{p+|k_j|/d_j}.
\]
Indeed the matching radial ratio is between one and $q/p<8$. With $k_0^2+k_1^2=2$ both expressions increase in their own magnitudes. Equalizing them is necessary to maximize their minimum. Taking positive coefficients gives
\[
     1/k_1-1/k_0=(1/d_0-1/d_1)/p.
\]
If the right side is $t$, put $z=2t/(1+\sqrt{1+2t^2})$. Then $k_0,k_1=(\sqrt{4-z^2}\pm z)/2$. The full check shows no other comparison beats this bound, even with either convention allowed. Numerically the coefficients are approximately 1.000004388 and .999995612. Simply retaining the parallel projection is already very close to this optimum.

## Return to reassociation

The gain and height that matter to the clock are unnecessary for a different question about the **same paid reply**. For unit $y$ subtract its projection, then normalize the remaining vector. This gives $L_u y$ exactly at every $H\ge1$ with arbitrary positive gain. For a normalized noisy reply, its exact perpendicular length is at least
\[
        c=(1/15)/\sqrt{(1/3)^2+(1/12)^2}>.19
\]
by the separate alternating tails. An error below $c$ changes the recovered product by at most $2\epsilon/c$ under error cap $\epsilon$, by the triangle inequality for normalization.

For three unit imaginary inputs $u,v,w$, two calls give $Q=u(vw)$ even if each uses a **different** height and gain. The [signed identity](campaign59_multiply.md#one-parenthesization-suffices) gives
\[
 (uv)w-u(vw)=2\big(\langle u,w\rangle v-\langle u,v\rangle w
                        -\langle v,w\rangle u-\operatorname{Im}Q\big).
\]
The two product errors accumulate by at most $4\epsilon/c$, so the signed residual error is at most $8\epsilon/c$. The one-query impossibility for a specified orthonormal triple from LIX applies even on the subclass of fixed height and gain. Supplying the actual $uv$ in the external frame buys the other bracketing in one further query for orthogonal u,v. Computing that product direction first costs an application. The [integer witnesses](../artifacts/campaign60/markedgauge.json) retain the historical residuals zero and $2e_7$ on $123,124$ and move both through the actual two frames used in the [loop](campaign60_markedgauge.md), with heights 1, 3 and 7. These are measurements of a multiplication law. Composition of the representing real matrices remains associative.

The [bounded drift experiment](campaign60_markeddrift.md) tests how much calibration two adjacent reports really require. Even arbitrary $o(M)$ changes of height preserve the precision order, despite allowing the sign to flip. A return question is how much more drift the product direction at just one selected address can buy.
