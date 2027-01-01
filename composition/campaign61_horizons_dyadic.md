# The negative-terminal inverse at every dyadic length

[The observation and inverse](campaign61_horizons_cyclic.md#a-dyadic-inverse-including-spectral-zeros) · [Quarter-period calculation](campaign61_horizons_cyclic.md#an-arithmetic-veto-on-reflection-for-negative-terminal) · [Small populations](../artifacts/campaign61/horizons_spiral.json)

**Theorem.** For every power of two $n\ge8$ and every sign word of length $n$ with negative terminal product, all signed mixed lag sums at even lengths recover it up to cyclic shift and simultaneous sign. The result uses all the indicated lags and requires no population search.

The issue in the [primitive-orbit argument](campaign61_horizons_cyclic.md) is whether a common phase reflection can survive. The only possible outstanding case has $q\ne0$, with $v(q)\ge D$ for $D=n/2$ and $v(1-\xi)=1$. We will show that collinearity at **every** even lag in this case would produce a rational right triangle of square area.

At $n=8$ write $x=\xi+\xi^{-1}$, so $x^2=2$. The four-sign sequences split into the antiperiodic shifts of $++++$ and $+-++$. Each orbit has eight elements since the fourth shift negates every entry. They are distinct since the number of sign changes, counting the reversed boundary, is one and three respectively. Thus $f$ and $g$ each equal a power of $\xi$ times either $1$ or $x-1$ since $1-\xi+\xi^2=\xi(x-1)$. Like types give $q=0$. Otherwise $q=\pm2(x-1)$, $p'=4+2x$ and $g\bar f=\xi^u(x-1)$ for some $u$. This gives
\[
        J_*/J=(-1)^u(-x-1)/(x-1),\qquad qJ_*/(p'J)=\pm x/2,
\]
contradicting rationality at the quarter period. In the rest take $n\ge16$.

## Keeping the exceptional lag

Write $A_i,B_i,C_i$ for the **three starred real coordinates** of the earlier argument, at odd indices modulo $2n$. Thus $A$ is odd under $i\mapsto-i$ and $B,C$ even. Under $i\mapsto i+n$ the signs are $-,+,-$. Take $\zeta=\exp(\pi\mathrm i/n)$ and $\xi=\zeta^2$. The expressions at $i=1$ are
\[
 p=f\bar f+g\bar g,\qquad
 A_1=-2\Im(\zeta g\bar f)/p,\quad
 B_1=q/p,\quad C_1=-2\Re(\zeta g\bar f)/p .
\]
At any odd $i$ substitute $\zeta^i,\xi^i$ before taking real or imaginary parts. All $C_i$ are nonzero by the negative-terminal autocorrelation calculation.

Suppose every even lag $h$ gives collinearity. Unless $h=n\bmod 2n$, the sums $C_i+C_{i+h}$ cannot vanish for every $i$. Otherwise shifting repeatedly by $h$ alternates the signs. For nonzero $h\ne n$, an even multiple of $h$ equals $n$ modulo $2n$, where these signs must change. The lag zero is immediate. Consequently for every even $h$ we have
\[
 A_{i+h} B_i-B_{i+h} A_i=K_h(C_{i+h}+C_i)
               -2[\,h=n\,]A_i B_i.
 \tag{1}
\]
Use $K_n=0$. Reversing the lag shows $K_{-h}=-K_h$. The separate term at the exceptional lag is indispensable.

Expand these four functions in their own index, using coefficients $a_r,b_r,c_r$ on $\zeta^{ir}$ and $d_t$ on $\zeta^{ht}$. Take $n$ consecutive frequencies. Extend $a,b,c$ **antiperiodically** by $n$ because $i$ is odd, and $d$ periodically by $n$ because $h$ is even. The first and third functions use only odd frequencies, the second only even. Also $a_{-r}=-a_r$, $b_{-r}=b_r$, $c_{-r}=c_r$, $d_{-t}=-d_t$. In particular $b_D=d_D=d_0=0$.

At odd $l$, even $t$, put $s=l+t$. Read (1) at frequency $s$ in $i$ and $l$ in $h$. The first term on the left contributes $a_l b_t$ and the second zero by parity. On the right we get $c_s(d_l-d_t)$ plus a term depending only on $s$, since every odd $l$ has the same sign at $h=n$. Evaluating at $t=D$ eliminates this common term. Thus
\[
               a_l b_t=c_s(d_l-d_t-d_{s-D}).
 \tag{2}
\]

**Coefficient arithmetic.** The coefficients $c_l,\mathrm i a_l,b_t$ are rational. Indeed the values of $C_i,\mathrm i A_i,B_i$ are exactly the substitutions at $\zeta^i$ of three rational functions at $\zeta$. Expand in the power basis of the primitive $2n$th root. The quarter-period identity $qJ_*=K_D p'J$ has $K_D$ nonzero rational, $v(J_*)=v(J)=1$ and $v(p')=v(p)$. Hence $v(q)-v(p)$ is a multiple of $D$. Since $v(q-p')=D$ and $v(q)\ge D$, both $v(q),v(p)$ are multiples of $D$ with one equal to $D$. Put $h_0=v(p)/D$.

It follows that $b_0\ne0$. Indeed after normalizing $B_1$ by a rational power of two to a unit, its coefficients are integral at two and its constant coefficient is a unit. Every other term pairs with its opposite and vanishes modulo $1-\zeta$, including the middle pair whose coefficient is zero. Integrality of the coefficients here and below follows from the basis $1,(1-\zeta),\ldots,(1-\zeta)^{n-1}$, whose valuations represent distinct classes modulo $n$ when the valuation of $1-\zeta$ is one. Changing back to powers of $\zeta$ is integral in both directions.

Use this last valuation for a moment. Both $2^{h_0}C_1$ and $2^{h_0}\mathrm i A_1$ have valuation **two**, by $v(J)=1$ in the smaller field and the factor of two in their difference. They agree modulo the integer 2. Thus the rational coefficients
\[
                       x_l=2^{h_0}c_l,\qquad z_l=2^{h_0}\mathrm i a_l
\]
are integral at two, agree modulo two and include a unit. Moreover the number of units among $x_l$ for $1\le l<D$ odd is **odd**. In the symmetric expansion of $2^{h_0}C_1$ each $\zeta^l+\zeta^{-l}$ has valuation exactly two. After dividing by $(1-\zeta)^2$ all these factors are one in the residue field.

## A constraint on opposite Fourier coefficients

Put $f_l=d_l-d_{l-D}$, $R_t=b_t/b_0$. Now $a_l b_0=c_l f_l$ and $f_{l+D}=-f_l$. Applying (2) also at $(s-D,-t)$ negates the parenthesis. Thus whenever $b_t\ne0$,
\[
                 a_l c_{l-D}=-a_{s-D}c_s=a_s c_{s-D}.
 \tag{3}
\]
We first exclude the case where every product in (3) vanishes.

Write $U=\{l:a_l\ne0\}$, $S=\{l:c_l\ne0\}$ on odd residues modulo $n$. Here $U$ is nonempty, $U\subseteq S$, and $U+D$ misses $S$. Also $U+t\subseteq S$ whenever $b_t\ne0$, by (2). There must be a nonconstant term in $B$. Otherwise $|f|^2$ and $|g|^2$ are proportional on the primitive orbit. Remove their common factor $|1-\xi|^2/4$. The even and odd sign sequences of length $D$ have equal total energy on the $D$ roots of $X^D+1$, so the constant ratio is one and $q=0$. Therefore $V=S\setminus U$ is nonempty. Otherwise $U$ is invariant under a nonzero even shift and hence under $D$.

For $s,r\in S$, apply (2) with first index $r-D$ and second index $s-r+D$. The left side is zero since $a_{r-D}=0$. This gives $d_{s-r+D}=d_{r-D}-d_{s-D}$. Thus for $r,s\in S$ and $t=s-r$,
\[
                     f_r c_r R_t=c_s(f_r-g_t),\qquad
                     g_t=d_t-d_{t+D}.
 \tag{4}
\]
If $r\in V$ then $f_r=0$ and $g_t=0$. The same vanishing holds for reversed differences.

Choose $u\in U$ with $x_u$ a unit and $w\in V$. Then $t=w-u$ has $g_t=0$, so $R_t=c_w/c_u$ is nonzero and even at two. For every $j\in U$, $j+t\in S$ and $c_{j+t}=R_t c_j$. If $j+t\in U$, applying the same equation backwards gives $R_t^2=1$, impossible. Thus $U+t\subseteq V$. Every difference of two members of $U$ is now a difference in $V$, so $g$ vanishes on **all** differences in $S$. It follows that $c_{u+t}=R_t c_u$ for every even $t$, including absent coefficients since $b_t\ne0$ would force membership in $S$. The same argument applies to $-u$. Hence the antiperiodic coefficients $c$ have period $2u$, contradicting sign reversal at $n$.

## The valuation sequence is forced

There is now some nonzero product in (3). Write $y_l=x_{l+D}$ and $P_l=x_l y_l$. For the chosen $l$, the coefficients $x_l,y_l,f_l$ are nonzero. Adding (2) divided by $c_s$ and its reversed equation divided by $c_l$ gives
\[
         R_t(f_l c_l/c_s+f_s c_s/c_l)=f_l+f_s.
 \tag{5}
\]
For $s=D-l$ this yields
\[
           R_{D-2l}=-\frac{2x_l y_l}{x_l^2+y_l^2}.
 \tag{6}
\]
Indeed $c_s=-c_{l+D}$ and $f_s=f_l$. The shift $D-2l$ generates all even residues modulo $n$, so (3) gives a single nonzero constant $z_l y_l$ on all odd indices. Consequently (6) holds at each one. The $f_l$ are a common nonzero multiple of $1/P_l$. Equation (5) becomes
\[
                P_l+P_s=R_{s-l}(x_l y_s+x_s y_l).
 \tag{7}
\]
We have $y_{l+D}=-x_l$ and $P_{l+D}=-P_l$. Thus $R_t\ne0$ for every even $0<t<n$ except $D$. Otherwise $P$ would change sign on each shift by $t$ but be fixed by its even multiple $D$.

Use ordinary rational valuation $v_2$. Put $k=v_2(z_l y_l)$. All coefficients in this product are integral at two. We have $k>0$ since otherwise all $D/2$ positive coefficients in the preceding unit count would be units. Renumber by an odd multiplier to put a unit at $x_1$. This keeps (7), with the corresponding relabeling of $R$ and at most one global sign on $y$, and (6) follows again by taking $s=D-l$. We have $v_2(x_1)=v_2(z_1)=0$, so $v_2(P_1)=k$ and $v_2(R_{D-2})=k+1$. Iterating (7) at that generating shift gives $v_2(P_l)=k$ everywhere.

Set $r_l=v_2(x_l)$, $q_l=2r_l-k$. Then $q_1=-k$, $q_{-l}=q_l$, $q_{l+D}=-q_l$. For even $t\not\equiv0,D\bmod n$, write $m_t=v_2(R_t)-1$. For $s=l+t$ one has
\[
 \left|q_l-q_s\right|\le 2m_t,\qquad
 \left|q_l+q_s\right|\le 2m_{t+D},
 \qquad\text{with at least one equality.}
 \tag{8}
\]
In fact the valuations of $P_l+P_s$ and $P_l-P_s$ are at least $k+1$ and exactly one equals $k+1$. For the first equation the cross sum on the right of (7) has valuation $k-|r_l-r_s|$ if $r_l\ne r_s$, and at least $k+1$ if equal. Some $l$ does have $r_l\ne r_s$, since otherwise a shift by $D$ fixes all $r_l$. Thus $m_t\ge1$. Apply (7) also at $s+D$ to get the second inequality and the corresponding equality rule.

In particular no $q_l$ vanishes, by (6) and $m_{D-2l}\ge1$. We have $m_{D+2}=k$ and $m=m_2=|q_{D/2-1}|\le k$. If $m=k$, (8) at step two forces every $q_l$ to be $\pm k$. The number of unit coefficients among $1\le l<D$ odd would be $D/4$, even, since $l\leftrightarrow D-l$ exchanges the two extremes. Hence $0<m<k$.

Read $q_l$ at successive odd positions. Each move changes it by $\pm2m$ or holds it fixed at one extreme by (8). It reaches the opposite extreme and also a value of absolute magnitude $m$, so $L=k/m$ is an odd integer at least three. In units of $m$ the values belong to $-L,-L+2,\ldots,L$. The following check determines their entire order.

* Two consecutive rising moves occur somewhere on a passage from $-L$ to $L$. Thus the bound on the two-move difference in (8) is at least four in these units. There is a hold at indices $-1,1$, both at value $-L$ in these units. Take the last hold before moving off that extreme. The two-move difference there is two, so the bound on the absolute sum over two moves is exactly $2L-2$.
* Three successive equal values at an extreme would violate the sum bound. A reversal without a hold would give identical endpoints with sum of magnitude at most $2L-4$ or exactly $2L$. Neither meets (8). Thus the sequence moves without reversal between extremes and holds exactly once at each.

The primitive period in steps is $2(L+1)$, dividing the number $D$ of odd positions. Since the shift by $D/2$ steps negates the sequence, there are an odd number of these periods. As $D$ is dyadic there is only one. We have proved
\[
                r_l=(l-1)m/2\qquad(1\le l<D,\ l\text{ odd}).
 \tag{9}
\]
At neighboring positive indices (7) gives $v_2(P_l+P_{l+2})=k+1$. Hence all these positive $P_l/2^k$ agree modulo four. Applying (7) at $l=1$ gives $v_2(R_t)=1+tm/2$ for every even $0<t\le D/2$.

## Four steps and a forbidden square area

Take $h=D/4$, $B=R_h$, $C=R_{2h}$. Then $B,C$ are nonzero rationals of different positive valuations. Furthermore $1-B^2$ is a rational square. For $h\equiv2\bmod4$, use (6) at $l=(D-h)/2$. For $4\mid h$, put $s=1+h$. Formula (7) gives
\[
 \frac{1+R_h}{1-R_h}
       =-\frac{x_1+x_s}{x_1-x_s}\frac{y_1+y_s}{y_1-y_s}.
\]
Replacing $1$ by $-1$ keeps the first factor and inverts the second, since $x_{-1}=x_1$ and $y_{-1}=-y_1$. All denominators are nonzero by (9). The new lag $h+2$ is two modulo four, so its left side is a square by (6). The product of both right sides is a square. Thus $(1+B)/(1-B)$, and hence $1-B^2$, is a rational square.

For $i=-1,0,1,2$ compare the coefficient positions $j=1+(i-1)h$ and $j+h$. Set
\[
    u_i=x_{j+h}/x_j,\qquad v_i=y_j/y_{j+h}.
\]
Over any one, two or four successive steps, the two products $u,v$ satisfy
\[
                     u+v=R_{\rm lag}(1+uv)
 \tag{10}
\]
by (7), with the corresponding lag $h,2h,4h$. In particular $v_i=(B-u_i)/(1-Bu_i)$ since $B^2\ne1$. Put
\[
 a=\frac{C-B^2}{B(1-C)}, \qquad
 b=\frac{2(1-CB^2)}{B(1-C)}.
\]
Eliminate $v_i,v_{i+1}$ from the two-step relation in (10). For each neighboring $p=u_i,r=u_{i+1}$ this gives
\[
           a(1+p^2 r^2)+(p+r)(1+pr)-bpr=0 .
 \tag{11}
\]
The same equation holds for neighboring $v$'s by symmetry. It is quadratic in the neighbor. For centers $i=0,1$ the previous and following neighbors are distinct. Their valuations follow from (9), giving the list $-mh/2,m(1-h/2),mh/2,mh/2$ for either sequence. We have $a^2\ne1$ since $C^2\ne B^2$. Thus the leading and constant coefficients of that quadratic cannot vanish together. Multiplying its two distinct roots yields
\[
                     u_{i-1}u_i u_{i+1}=\frac{a+u_i}{1+a u_i}.
\]

Put $w=u_0u_1$, $W=\prod_{-1\le i\le2}u_i$ and write $z,Z$ for the analogous products of $v$. Both $w,z$ have valuation $m>0$. Multiplying the two triple identities and using (11) to remove $u_0+u_1$ gives
\[
 W=\frac{H+w}{1+Hw},\qquad Z=\frac{H+z}{1+Hz},\qquad
 H=\frac{1+a^2+ab}{1-a^2}=-1+\frac{2C(1-B^2)}{B^2-C^2}.
\]
For example the expression before eliminating the sum is $(a^2+a(u_0+u_1)+w)/(w(1+a(u_0+u_1)+a^2 w))$. The division in (11) uses only $1+w\ne0$, and similarly for $z$.

But $R_{4h}=R_D=0$. Hence $W+Z=0$, whereas $w+z=C(1+wz)$ with $1+wz\ne0$. Combining gives $2H+C(1+H^2)=0$, or equivalently
\[
      C^2(1-B^2)^2=(1-C^2)(B^2-C)^2 .
\]
Thus $r=(B^2-C)/(1-B^2)$ satisfies $r^2=C^2/(1-C^2)$. There is a rational $s\ne0,\pm1$ with $C=2s/(1+s^2)$ and $r=2s/(1-s^2)$, explicitly $s=Cr/(C+r)$. Solving for $B^2$ gives
\[
                  \frac{1-B^2}{B^2}=\frac{(1-s)^3(1+s)}{4s}.
\]
The left side is a rational square. Therefore $s(1-s^2)$ is a nonzero rational square. The rational triangle with legs $|1-s^2|,2|s|$ and hypotenuse $1+s^2$ has square area.

For completeness, clearing denominators and dividing out common factors would give a primitive integer right triangle of square area. Minimize its hypotenuse. In the primitive parametrization $u^2-v^2,2uv,u^2+v^2$, the four pairwise coprime factors $u,v,u+v,u-v$ of the area must all be squares. Write them as $A^2,B^2,C^2,D^2$. The odd $C,D$ give $2B^2=C^2-D^2$ divisible by eight. The smaller right triangle with legs $(C+D)/2,(C-D)/2$ and hypotenuse $A$ has area $(B/2)^2$, a contradiction by descent.

This excludes collinearity of all lags in the outstanding case. It supplies the missing phase discrimination for the negative terminal. The antiperiodic indexing, the exceptional lag and the odd count of unit coefficients are all used here. The [positive-terminal argument](campaign61_horizons_positive.md) replaces the antiperiodic input by an analysis of the sparse primitive part. A next experiment is to restrict the lags to the half and quarter subdivisions and determine which Fourier coefficient equalities still follow.
