# LXVI · A second conic on a triangle of transpositions

[Prediction](campaign66_calibrations.md) · [Triangle equations](campaign65_ruler.md) · [Gain controls and any five](campaign64_ruler.md) · [Pencil check](sixtysix/ruler.py) · [Exact tests](../artifacts/campaign66/ruler.json)

Use the same labelled monic quartic and transported moment. Each run restarts, swapping a pair of labels. Now a single purchase may fail and **permanently** remove that address. The buyer knows the failure when it occurs. With common gain the price stays four even for all quartics with distinct finite roots, by the no-repetition rule of LXIV. With independent unknown gains continue to exclude even quartics. The known general bounds are five and six, from losing the first purchase and from the fixed panel. Five with a paid retry does not imply five without one. Here are two improvements for the latter question.

## A generic three-reading inverse under permanent loss

Use the notation of [(1) and (2)](campaign65_ruler.md#the-triangle-and-its-exceptional-collapse). For a triangle of labels the three absolute swaps have the form
$$
 Z_j=a o+c\omega^{-j} x+b\omega^j y,\qquad M=a o+b x+c y=(0,1,0),
$$
where $\omega$ is a primitive cube root of unity. Only the rays of the $Z_j$ are observed. Suppose they are independent and none is the ray of $M$. Write $M=\sum m_j Z_j$. The vectors $D_j=m_j Z_j$ are known from this expansion in **any** representatives of the rays, since rescaling cancels. LXV gives $\sum m_j=1,\ \sum 1/m_j=0$ with every $m_j$ nonzero.

Use $Q(v)=v_y^2-v_xv_z$. Put $r_j=1/m_j$. On the line $\sum r_j=0$ two homogeneous binary quadratics must vanish:
$$
       F=Q\left(\sum r_jD_j\right),\qquad G=\sum Q(r_jD_j).
$$
The first is the previous conic condition $Q(o)=0$. For the second, sum the Fourier expansions of $Q(Z_j)$. All nonconstant characters cancel. The result is $3a^2Q(o)+6bc\,B(x,y)=0$ by the conic of the other three vertices. This is an extra constraint on *how the individual readings scale*, invisible in their sum.

If $F,G$ are linearly independent the true projective root is unique. Two distinct roots would force both forms into the line spanned by the product of those two linear factors. Normalize using $\sum m_j=1$ and recover by [Fourier inversion](campaign65_ruler.md#three-independent-replies). This gives a checkable success condition even without an advance genericity promise. The archive uses $r=(1,t,-1-t)$ in the order of the three purchased pairs. Tags zero and one record dependent replies and vanishing coefficients respectively. Two marks dependent quadratics and three marks independence. The tests use exact rational roots and rational arithmetic.

This open set is nonempty. Every triangle passes at roots $(1,2,4,8)$, $(0,1,2,3)$ and $(2,-5,-3,1)$, while both earlier exceptional tuples give two triangles each with tags one and zero. The nonvanishing conditions thus hold on a dense open set. On the set where every triangle passes, buy 01,02,12. If 01 fails buy 02,03,23 instead. If 02 fails buy 03,13, retaining 01. If 12 fails, buy 03,13 as well. This costs at most **five** attempts even in the last case, four if either of the first two is lost, and three without damage. The open set need not be known to the buyer. Without the promise one can always continue to five successful distinct answers, for at most six attempts.

## When a plane hides four possible answers

Suppose a whole triangle of exchanges has been read. When at most two ordered candidates remain, at least two remaining edges separate them by the any-five theorem. Thus losing one of these permanently still leaves an available purchase. The [four-candidate case](campaign65_ruler.md#two-dimensional-span) also has **at least two safe edges**, even though the earlier count paid for just one.

Use the nondegenerate plane and the two signs $\sigma=\pm1$ in the earlier formula for $i3$. Different signs separate on every such edge. At the first sign put $h_i=c_i/b_i,\ r_i=Q(y_i)/Q(x_i)$. For candidates of equal sign the measured vectors differ only in a nonzero perpendicular component of opposite sign, after rescaling. They therefore coincide projectively only if
$$
 1+\sigma h_i=0,\quad\text{or}\quad
 \frac3{1+\sigma h_i}=1-2r_i,\qquad
 \frac{3\sigma h_i}{1+\sigma h_i}=1-\frac2{r_i}.
$$
The first possibility is the vanishing coefficient of the perpendicular before rescaling. Adding the last two equations gives $2r_i^2+r_i+2=0$, then $\sigma h_i=r_i$. Both $h_i,r_i$ rotate by $\omega^{2i}$ relative to their initial values. So the first possibility occurs at most once across **both signs**. For the other, the two roots have product one and sum $-1/2$. Neither is a sixth root of unity, since the sums with their inverses would be $\pm1$ or $\pm2$. Their ratio cannot be a cube root either. Hence this possibility also occurs at most once, and when it occurs every $h_i$ fails the first test. This proves the claim.

The two improvements use opposite properties of the calibration. Recover the relative amplitudes by a second conic when they are determined. When several amplitudes really survive, the character action places their remaining address conflicts on a *single* edge. Treating the two signs as unrelated decision sets would have missed that gain. The corresponding [pentagon calculation](campaign66_calibrationsgold.md) also distinguishes fixed projections from the simultaneous losses allowed by their incidence. Neither improvement supplies a general strategy after a broken triangle outside the open set. In particular the independent exceptional triangle returning $M$ can require a specific complementary edge in the earlier proof. The full permanent-loss optimum with drift remains open.
