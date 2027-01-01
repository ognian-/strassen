# LXV · Four drifting transpositions suffice

[Predictions](campaign65_calibrations.md) · [Motion rule](campaign63_ruler.md) · [Five-swap theorem, controls and lower bounds](campaign64_ruler.md) · [Exact examples](sixtyfive/ruler.py) · [Receipts](../artifacts/campaign65/ruler.json)

Use the same hidden monic quartic, ordered distinct finite complex roots, transported mark and restarted loops within each fixed-sum hyperplane. Each returned triple has its own unknown nonzero multiplier. We know the unperturbed ray of $M=(0,1,0)$. Exclude even quartics, since on those even all permutations need not suffice. The buyer knows neither coefficients nor paths.

**The minimum adaptive price is four transpositions. With one erased attempt it is five.** For the latter the purchaser can buy the same transposition again after a missing answer, paying both attempts. The loss is one attempt, not permanent destruction of a named device. The four successful measurements are always distinct. By [the lower examples](campaign64_ruler.md#necessity-and-adaptive-control), three are impossible. Lose the first attempt for the other lower bound. On a fixed panel the corresponding prices remain five and six.

The improvement comes from reconstructing a representation of a **triangle of permutations**. It has a fixed component and two characters, interchanged by reflection. The conic restricts the allowed relative scales of those components. The same geometry distinguishes three very different reasons for a small span of measured rays.

## The triangle and its exceptional collapse

Buy 01 and 02. If their rays agree, infer the ray of 12 as the same, then buy any two other edges. Otherwise buy 12. The claims below justify the inferred ray and give the last purchase. Write
$$
 v_j=(1,r_j,r_j^2)/P'(r_j),\qquad A_j=r_j(r_j-\sum r_k),\qquad
 X_{ij}=M+(A_j-A_i)(v_i-v_j).
$$
Keep $Q(X)=X_y^2-X_xX_z$ and $B$ its symmetric polar form with $B(X,X)=Q(X)$. The $v_j$ have sum zero and any three are independent. Put $\omega^3=1,\ \omega\ne1$, and use $j\in\mathbb Z/3$ for the three triangle labels. Define the Fourier coordinates by
$$
 3v_j=o+\omega^j x+\omega^{-j}y,\quad v_3=-o,\qquad
 A_j-A_3=a+b\omega^{-j}+c\omega^j.
$$
Thus $o,x,y$ are independent. Writing $Z_j$ for the **absolute** transposition of the other two labels of the triangle, reflection sends $k$ to $2j-k$ and gives
$$
 M=a o+b x+c y,\qquad
 Z_j=a o+c\omega^{-j}x+b\omega^j y.                                  \tag{1}
$$
In particular the rank of the three known rays counts nonzero coefficients among $a,b,c$. Two equal rays imply rank one since each pair of distinct character rows gives independent evaluations on any two labels. Then all three agree. The [any-five result](campaign64_ruler.md#projective-geometry-from-the-two-exterior-coordinates) finishes this case with four paid answers. No ray is the zero vector since the permutation acts invertibly on the three-dimensional space.

All four conic conditions are equivalent to
$$
 Q(o)=B(x,y)=0,\qquad 2B(o,x)=-Q(y),\qquad 2B(o,y)=-Q(x).             \tag{2}
$$
At most one of $Q(x),Q(y)$ is zero, since two independent mutually perpendicular null vectors are impossible in this three-space. At any stage discard spurious solutions by taking root ratios and checking the original equations for distinct finite roots and the required rays.

If only two ordered quartics remain, at least two of the three unbought edges distinguish them. Otherwise five would agree. Thus it suffices to find at most two solutions, or to exhibit one remaining edge injective on the candidates.

## Three independent replies

First suppose none equals the ray of $M$. Write $M=\sum m_j Z_j$ in the true scales. Equation (1) gives
$$
 \sum m_j=1,\qquad
 (\sum m_j\omega^j)(\sum m_j\omega^{-j})=1,\qquad
 \sum_{i<j}m_im_j=0.
$$
A zero $m_j$ would therefore give one coefficient one and two zeros, excluded. The three vectors $D_j=m_j Z_j$ are **known** by expanding $M$ in the observed rays. Now
$$
                \sum D_j/m_j=3a o,\qquad \sum 1/m_j=0.
$$
Intersect that projective line of reciprocal coefficients with the nonsingular conic $Q(\sum D_j/m_j)=0$. This gives at most two points. Scale each reciprocally to $\sum m_j=1$, discarding zero coordinates or impossible normalization.

Each such absolute triangle determines the quartic uniquely. Fourier inversion gives $a o,c x,b y$ and expansion of $M-a o$ determines $b/c$. Normalize $b=1$ by the common rescaling of the vertices and inverse rescaling of the coefficients. Then $x,y$ are known. Either nonzero quadratic value in (2) fixes the scale of $o$. Root ratios finish the job.

### One independent reply equals the original ray

After relabelling suppose the ray is 01. Then $A_0=A_1$ and the ray is the actual $M$. Indeed the other way a projection could disappear would have the two projected vertices coincident, forcing the other two centered weights zero by [the affine criterion](campaign64_ruler.md#projective-geometry-from-the-two-exterior-coordinates). In particular $a=0$, contrary to independence. Write the roots as $(u,v,b,-b)$, $b\ne0$, reusing $b$ locally, and write $R(z)=(1,z,z^2)$. Then
$$
 X_{02}=\frac{v-b}{(u-v)(u+b)}R(u)-\frac1{2b}R(-b),                 \tag{3}
$$
and $X_{12}$ interchanges $u,v$. These are genuine secants with both terms nonzero. Put
$$
 D=(u-b)(v-b),\qquad E=(u+b)(v+b).
$$
We have $M=Dv_2+Ev_3,\ X_{23}=Ev_2+Dv_3$. Thus unless 23 is the ray of $M$, it gives $b^2$ by the last to first coordinate ratio. In fact $D,E$ are nonzero and $D=E$ would give an even quartic. The case $D=-E$ is treated below.

For $b$ given, intersect the rays (3) and its companion with the conic by taking the second point through $R(-b)$. This determines $u,v$. **Both signs cannot work.** For this check scale all roots by the same nonzero number to set the first $b=1$ (the induced diagonal change of readings preserves agreement). If $U,V$ at the other sign also work, apply the linear form cutting the chord through $1,U$ to (3). It gives
$$
 U=(u^2v-2u^2+v)/(u^2-2v+1),\qquad V=U(v,u).
$$
The denominator must be nonzero since the other point is finite and the observed ray is off the conic. Conversely apply the form cutting the chord through $u,-1$ to the rival:
$$
 (V+1)(U-u)(U+1)+(1-u)(U-V)(U-1)=0 .
$$
Substitution and clearing the displayed denominators leave, up to a nonzero constant,
$$
 (u-1)^2(u-v)(u+v)(u^2-v)(v-1)=0.
$$
The companion interchanges $u,v$. Distinctness and the noneven hypothesis leave $u^2=v,\ v^2=u$. Then $u,v$ are distinct nontrivial cube roots and $U=-v,\ V=-u$. Both candidates have $D=3,E=1$. But the observed middle to first ratio of $X_{23}$ equals $b(E^2+D^2)/(E^2-D^2)=-5b/4$. The two opposite choices of $b$ cannot give the same reading. The last measurement is essential in this argument.

### When 23 would be the ray of the original moment

The remaining possibility is $uv=-b^2$. The two incident rays now have representatives
$$
 (u^2+3b^2,-b(u-b)^2,b^2(3u^2+b^2)),\quad
 (3u^2+b^2,-b(u+b)^2,b^2(u^2+3b^2)).
$$
Suppose their first and last coordinates are nonzero. Divide through by the first in each to get $(1,s,t),(1,S,T)$. Then $b^4=tT$. For $q=t/b^2$,
$$
 s+qS=-(1+q)b/2,\quad
 s-qS=4b^2u/(u^2+3b^2),\quad q=(3u^2+b^2)/(u^2+3b^2).
$$
Here $q\ne-1$ since $u^2=-b^2$ would give $u=v$. Each $b^2$ therefore fixes $b$ and then $u$. If the other square also worked, substitute $b'=\pm i b,\ q'=-q$ in the first equation. Comparing with the second gives $(u/b)^4+14(u/b)^2+1=0$. Hence $q+1/q=4$. Reversing the argument gives $q'+1/q'=4$, impossible. Thus in the finite nonzero slope case the purchase of 23 settles every outcome.

If the incident rays instead have opposite zero exterior coordinates, exchange 0 and 1 as needed so the first coordinate of 02 and last of 12 vanish. **Do not buy 23.** These conditions alone give at most two possibilities. To see it normalize $x=u/b,\ y=v/b$. The two vanishings in (3) give
$$
 (x+3)y=x^2+x+2,\qquad 2(x-1)y^2=(y-x)(y+1).
$$
The second after substitution gives $(x-1)(x^2+3)(x^2+2x+3)=0$. In the two quadratic cases the product of the observed ratios $(X_{02,y}/X_{02,z})(X_{12,y}/X_{12,x})$ equals $y/((x-1)(1-y))$. It equals $1/4$ exactly on $x^2+3=0$. Hence the observations select at most two values of $x$. Each fixes $b$ by $X_{02,y}/X_{02,z}=1/(u-b)$, and then both other roots. Choose a separating edge as above. If just one exterior coordinate vanishes without the opposite vanishing, the balanced case is impossible and the earlier rule to buy 23 applies.


## Two-dimensional span

If $M$ is outside the plane, $a\ne0$ and exactly one of $b,c$ vanishes. Suppose $c=0$ and normalize $b=1$. The unique dependence of the three known rays and the equation $\sum \omega^j Z_j=0$ fix their scales up to one multiplier $s$. Thus $a o=sO,\ y=sY$ for known $O,Y$ and $x=M-sO$. Perpendicularity to $Y$ determines $s$ unless $B(O,Y)=0$. Then $Q(x)=0$ by (2), and $Q(M-sO)=0$ has at most one solution since $Q(O)=0,\ Q(M)=1$. Recover the scale of $o$ as before. Interchanging the characters for $b=0$ gives at most one more candidate.

Otherwise $a=0$ and $bc\ne0$. Then $\sum Z_j=0$. Use the following calculation, which requires **no** knowledge of the sign or location of an original ray.

The unique relation fixes all three $Z_j$ up to a common multiplier, hence fixes the pair $c x,b y$ up to that multiplier. Expand $M$ in this pair. The product of its two coefficients must equal one by (1), so there are at most two common multipliers, opposite in sign. Normalize $b=1$. The two choices give the same $x$, opposite $y$, and opposite $c$. Indeed $c$ is the coefficient of $b y$ in $M$. For either choice the two linear equations and conic for $o$ in (2) give at most two solutions. If the plane of $x,y$ is degenerate, its perpendicular is in the plane. The line of solutions cannot be on the conic because $o$ is outside the plane. In that case the quadratic reduces to a linear equation, giving just one solution for each sign. The at-most-two rule suffices.

In a nondegenerate plane we may have four candidates. **Some single remaining edge still distinguishes them all.** Write $x_i=\omega^i x,\ y_i=\omega^{-i}y$ in the first sign choice and let $\sigma=\pm1$ index the two choices of sign on $y_i$. Write $b_i=b\omega^{-i},\ c_i=c\omega^i$ at the first sign. Thus $M=b_i x_i+c_i y_i$. Put $h=c_i/b_i,\ r=Q(y_i)/Q(x_i)$. Both are nonzero. The orthogonal projection of $o$ to the plane is
$$
           o_\parallel=-r x_i/2-\sigma y_i/(2r)
$$
by (2). The perpendicular component is nonzero and has the same square at both signs, hence is the same up to sign.

The remaining edge $i3$ reads
$$
 X_{i3}=M-b_i(1+\sigma h)(4o+x_i+\sigma y_i)/3.
$$
No two candidates from **different signs** agree there. If $1+\sigma h=0$ the other sign has nonzero perpendicular component. Otherwise multiply the displayed answer by $3/(b_i(1+\sigma h))$. The resulting perpendicular part fixes its relative scale up to sign, and the planar coefficients are
$$
 P_\sigma=\frac3{1+\sigma h}-1+2r,\qquad
 Q_\sigma=\sigma\left(\frac{3\sigma h}{1+\sigma h}-1+\frac2r\right).
$$
But $P_+\ne P_-$ and $Q_+\ne-Q_-$ since $h\ne0$. Thus neither scale works. Within one sign there are at most two candidates, hence at most one bad edge by the any-five theorem. Dropping one bad edge for each sign still leaves a good one of the three.

## What was transferred

The triangle test uses the same distinction between order, common value and measured scale as the [signed pentagons](campaign65_calibrationsgold.md). A lost amplitude is first recovered projectively by expanding a known vector, then an independent quadratic relation tests the scale. In the rank-two case the global ambiguity is a sign on one character together with a reflection off the plane. Different signs cannot be confused by **any** of the remaining addresses, but there can be address conflicts inside a sign. This is the reverse of requiring one address that works for an entire unresolved decision set. Testing only the cardinality of that set would leave the four-candidate case unpaid.

The checks evaluate the character identities and exceptional secant factors, including balanced infinite slopes and zero or dependent replies. They supplement the argument over complex numbers. The proof does not identify physical paths from the measurements, supply a finite-precision stability guarantee, or resolve the stronger problem in which a failed transposition is permanently forbidden.
