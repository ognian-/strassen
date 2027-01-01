# The dyadic inverse with a positive terminal

[Observation, notation and initial reduction](campaign61_horizons_cyclic.md) · [Negative-terminal calculation](campaign61_horizons_dyadic.md) · [Finite starting cases](campaign60_horizons_cyclic.md)

**The full signed mixed lag menu at even lengths, together with the terminal, determines every binary sign word of dyadic length up to translation and a simultaneous change of sign.** This includes zero frequencies. The negative-terminal proof exploits antiperiodicity. In the positive case we need two extra facts. The primitive part can now be sparse in space. Also, even a successful recovery of the primitive orbit could leave another phase on the remaining frequencies.

Use the [finite starting cases](campaign60_horizons_cyclic.md) at lengths 2,4,8,16 and the trivial length one. At larger positive dyadic length $N$ use the prefix $a$ and Fourier sums as before. Write $N=2d=4D$, so $D\ge8$. A prefix supported on only one frequency parity reduces to a shorter (possibly negative-terminal) case by the [initial reduction](campaign61_horizons_cyclic.md#a-dyadic-inverse-including-spectral-zeros). Otherwise all odd frequencies are present by conjugacy, and at least one even frequency is present. We keep this setting throughout.

## What reflection would have to preserve

Put $\zeta=\exp(2\pi\mathrm i/N)$, $\xi=\zeta^2$. For this chapter denote the Fourier sums by $P_i$. An index is active if $P_i,P_{i+d}$ are not both zero. Orient the half-swap of the powers consistently between competitors. As before all $P_{i+d}\bar P_i$ agree or are all conjugated, after allowing an odd translation. Write
\[
 A_i=\frac{2\Im(P_{i+d}\bar P_i)}{Q_i},\quad
 B_i=\frac{2\Re(P_{i+d}\bar P_i)}{Q_i},\quad
 C_i=\frac{|P_{i+d}|^2-|P_i|^2}{Q_i},\qquad
 Q_i=|P_i|^2+|P_{i+d}|^2.
\]
These are the starred coordinates of the earlier argument. They have unit Euclidean norm. At $-i$ negate $A_i$ alone and at $i+d$ negate $A_i,C_i$. If reflection is possible the following vectors for all active pairs $j=i+h$ are collinear for each lag $h$, **even or odd**.
\[
                     (C_j+C_i,\ A_j B_i-B_j A_i).
 \tag{P}
\]
Indeed the two rank-one Grams of $S,D$ are known separately, so $S_i\bar D_i$ can only change by a common phase at fixed lag. Computing this quantity directly from $P_j\bar P_i$ and $P_{j+d}\bar P_{i+d}$ gives the two coordinates above up to fixed component signs and a positive common scale for that pair. Reflection conjugates their phase. The argument includes a zero in one half of a pair.

On odd indices the vanishing of any single coordinate $A,B$ or $C$ propagates to all such indices, by conjugacy (use $\mathrm iA$ in place of $A$). Let $E$ be the set of active even indices. Two simple facts about $E$ will be useful.

* If $k\in E$ and $k\ne0,d$ then both Fourier entries are present, since their indices have equal order in the cyclic group.
* If $E$ is contained in $\{0,d\}$ or in $\{D,3D\}$, the even-frequency spatial part $(a_t+a_{t+d})/2$ has constant magnitude on each parity. Since its values are $0,\pm1$ and both sectors are present, the even sector occupies one parity and the odd sector occupies the other. The odd half-ratios $z_i=P_{i+d}/P_i$ are then a common sign.

We first exclude (P) when all three coordinates are nonzero on the odd orbit. We then handle each missing coordinate and integrate the remaining phases.

## A sparse primitive part

With $e_j=(a_{2j}-a_{2j+d})/2$ and $g_j=(a_{2j+1}-a_{2j+1+d})/2$, set
\[
 F=\sum_{j=0}^{D-1} e_j\xi^j,\qquad G=\sum_{j=0}^{D-1}g_j\xi^j,\qquad H=G/F.
\]
Both $F,G$ are nonzero in this case, since otherwise the odd half-ratios are a common sign. Then
\[
 B_1=\frac{1-H\bar H}{1+H\bar H},\qquad
 V_1=C_1+\mathrm i A_1=\frac{-2\zeta H}{1+H\bar H}.
\]
At odd $i$ substitute $\zeta^i$ for $\zeta$ to get $B_i,V_i$. In particular all $V_i$ are distinct. A nontrivial stabilizer in the dyadic Galois group would contain an involution. The only three possibilities are $-1,1+d,-1+d$, which respectively give $\bar V_1,-V_1,-\bar V_1$, all different from $V_1$. For example, the list follows by solving $(l-1)(l+1)=0\bmod N$, with one of the even factors of exact order one at two.

**Constant $B$ is impossible.** Otherwise all $V_i$ have the same radius. At any even lag with some $C_{i+h}+C_i\ne0$, condition (P) makes the ratio
\[
                        (A_{i+h}-A_i)/(C_{i+h}+C_i)
\]
constant wherever defined, and thus $V_{i+h}/V_i$ constant there by the half-angle identity. At the other pairs $V_{i+h}=-\bar V_i=V_{d-i}$. For lags two and four the denominator cannot vanish identically, since an even multiple of either lag is $d$ and $C_{i+d}=-C_i$. By distinctness the exceptional equation requires $2i=d-h\bmod N$. At four there is no odd solution. At two just one odd residue modulo $d$ can be exceptional. The common ratio at four is a product of two adjacent ratios at two, so the isolated exceptions at two must also agree. Therefore $V_i=c\zeta^{li}$ on the odd orbit. In fact the step ratio is a $d$th root of unity and $l$ is odd because the half-shift negates $V$. Galois substitution gives $c$ rational and also $B_1$ rational. Thus $H$ is a rational multiple of a power of $\xi$. In the power basis $1,\xi,\ldots,\xi^{D-1}$ the two polynomials $F,G$ have nonzero coefficients only $\pm1$. Multiplication by $\xi$ just shifts with boundary negation. The rational multiple must have magnitude one. This would give $B_1=0$.

### Extending the coefficient argument

All equations here numbered without a P refer to the [negative-terminal proof](campaign61_horizons_dyadic.md), with its $n$ replaced by $d$ and its $D$ unchanged. Equations (1) and (2) there use only the symmetries of $A,B,C$ on odd indices, $C$ nonzero and the assumed collinearity. They apply verbatim, including the exception at $h=d$. The quarter lag gives
\[
                    A_{i+D}B_i=K_D C_i
\]
with $K_D$ nonzero rational by the same substitutions $l=1\bmod4$ and complex conjugation. Denote the odd-orbit Fourier coefficients of $A,B,C$ by $a_l,b_t,c_l$ as there, distinct from the original prefix. Again $\mathrm i a_l,b_t,c_l$ are rational by expansion in the power basis for $\zeta$.

We justify the coefficient input needed in (3)–(8). Use valuation $v(1-\xi)=1$, so $v(2)=D$. After a spatial translation by one if necessary take $v(H)\ge0$, since the translation exchanges $F,G$ up to a power of $\xi$. It suffices to show
\[
 b_0\ne0,\qquad x_l=\lambda c_l,\quad z_l'=\mu\mathrm i a_l
 \text{ integral at two, congruent modulo two, and including a unit},
 \tag{Q}
\]
for nonzero rational scales $\lambda,\mu$. Here $z_l'$ denotes the scaled coefficient, called $z_l$ in (3)–(8), and is unrelated to the half-ratio. Those equations permit different scales, since $x$ and $z'$ enter their unscaled proportionality relations homogeneously.

* For $v(H)=0$ repeat the [quarter-period valuation](campaign61_horizons_cyclic.md#an-arithmetic-veto-on-reflection-for-negative-terminal) with $f=1,g=H$. This is valid for local integral coefficients. Indeed the powers of $1-\xi$ through exponent $D-1$ have distinct valuations modulo $D$, so $H$ has rational coefficients integral at two also in the $\xi$ basis. Its reduction at $1-\xi$ is one. Hence $J=H+\xi^{-1}\bar H$ and $J_*=H'+\xi^{-1}\bar H'$ have valuation one, $v(J-J_*)\ge D$ and, with $p=1+H\bar H$, $q=1-H\bar H$, $v(q-p')=D$. Here prime substitutes $-\xi$ for $\xi$. In the last assertion the sum $H\bar H+H'\bar H'$ divided by two retains only even powers in the symmetric Laurent expansion and its constant coefficient is odd. Rationality of $qJ_*/(p'J)$ again excludes $v(q)<D$ and forces $v(p),v(q)$ multiples of $D$. As in the negative-terminal proof $b_0\ne0$ by normalizing $B_1$ to a unit and using symmetry. Taking $\lambda=\mu=2^{v(p)/D}$ gives (Q). The number of unit $x_l$ at odd $1\le l<D$ is odd, since $v(J)=1$.
* For $v(H)>0$, $B_1$ is one modulo two in the local ring since $1-B_1=2H\bar H/(1+H\bar H)$ has valuation greater than $D$. In the $\zeta$ power basis $b_0$ is odd and all other $b_t$ are even. Take $\lambda$ a rational power of two normalizing the least valuation among the $c_l$ to zero. Since $A_{1+D}/K_D=C_1/B_1$, its expansion after the same scaling is congruent coefficient by coefficient to that of $\lambda C_1$. But the coefficients of $A_{1+D}$ are $\mathrm i^l a_l$ for odd $l$. Thus $\mu=\lambda/K_D$ proves (Q).

With (Q) and nonconstant $B$, the [opposite-coefficient argument](campaign61_horizons_dyadic.md#a-constraint-on-opposite-fourier-coefficients) through (7) applies, including its exclusion when every opposite product vanishes. In particular with $y_l=x_{l+D}$ the product $z_l' y_l$ is a common nonzero rational and $P_l=x_ly_l$ in that argument. Write $k=v_2(z_l'y_l)$. If $k=0$ all coefficients are units, contrary to the odd count in the first case. In the second case formula (6) on two odd units gives an odd $R_{D-2l}=b_{D-2l}/b_0$, whereas every nonconstant $b_t$ is even. So $k>0$.

Equations (7)–(8) and the renumbering therefore apply, giving $r_l=v_2(x_l)$ between zero and $k$, $r_l+r_{l+D}=k$ and $0<m\le k$ with $m=v_2(R_2)-1$. We give a replacement for the remaining parity argument, since in the second case the previous odd count is unavailable.

If $m=k$, every $r_l$ is zero or $k$ by (8). For each even shift $t$ other than $0,D$ modulo $d$, some $r_l,r_{l+t}$ differ since otherwise an iterate shifting by $D$ would preserve $r$. Thus both $m_t,m_{t+D}\ge k$. For any two indices $l,s=l+t$ at such a shift, exactly one of $P_l+P_s,P_l-P_s$ has valuation $k+1$. If $r_l\ne r_s$ the cross sum in (7) at $s+D$ has valuation at least $k+1$, so it is $P_l+P_s$ that has valuation $k+1$. Thus $P_l/2^k,P_s/2^k$ agree modulo four. If $r_l=r_s$ the same reasoning at $s$ forces them to disagree. Pick any three different odd positions between 1 and $D-1$. Color each by $r_l=0$ or $k$. Agreement of the odd parts modulo four is required exactly on unlike colors. A triangle has an even number of unlike edges, but among three odd residues modulo four the number of agreeing pairs is one or three.

This gives $0<m<k$. The rest of the [valuation sequence and four-step argument](campaign61_horizons_dyadic.md#the-valuation-sequence-is-forced) from (8) through (11) and the square-area descent needs no further assumptions on $F,G$. It gives the same contradiction. Thus (P) cannot hold with all three odd coordinates nonvanishing.

## If an odd coordinate is missing

The case of a common odd half-ratio $\epsilon=\pm1$ will be integrated directly at the end. On the odd orbit $A,B$ cannot both vanish, since both Fourier entries are present. If both $C$ and one other coordinate vanish then the odd half-ratios are fourth roots of unity. The automorphism $1+d$ fixes these but inverts the half-ratio, so the common-sign case applies. It remains to examine just one vanishing coordinate. Assume collinearity (P).

**$A$ vanishes.** If it also vanishes on $E$, reflection has no effect. Otherwise every $k\in E$ has $A_k\ne0$. Indeed at every odd lag some pair now has nonzero second component, while an even index with $A_k=0$ would demand $C_j+C_k=0$ for every odd $j$, contradicting sign reversal at $j+d$. Thus $0,d$ are absent. Compare (P) at the even starts $k,-k$ for the same odd lag $h$, putting $l=h-k$. Then
\[
                 (C_{l+2k}+C_k)/B_{l+2k}=-(C_l+C_k)/B_l .
\]
Unless $2k=d\bmod N$, an even multiple of $2k$ equals $d$ modulo $N$. Iteration would give $C_l=0$. Thus $E$ is confined to $D,3D$, already excluded by the parity observation.

**$B$ vanishes.** If it vanishes on $E$ as well, all the products at the half-lag are purely imaginary or zero, so an odd translation removes reflection. Otherwise $B_k\ne0$ for every $k\in E$, exactly as above. Comparing the same two starts gives
\[
                  (C_{l+2k}+C_k)/A_{l+2k}=(C_l+C_k)/A_l .
\]
For $2k\ne0\bmod N$, iterate to a shift by $d$ to get $C_k=0$. Then $V_{l+2k}=\pm V_l$ since the two real coordinates $A,C$ lie on a circle. The substitution multiplier $(l+2k)/l$ is one modulo four and sends $V_l$ to $\pm V_l$. If its order were at least four the half-order power would be $1+d$ and fix $V_l$, impossible. The only order-two possibility equal to one modulo four is $1+d$. Hence $2k=d$ in this case. This confines $E$ to $0,d,D,3D$. Both pairs must occur, by the parity observation. At $0,D$ condition (P) gives
\[
             B_0 A_h C_{h+D}=B_D A_{h+D}(C_h+C_0).
\]
Substitute $h+d$ to obtain $C_0=0$. Iterating the resulting ratio twice and using the signs at $h+d$ yields $(B_D/B_0)^2=1$. Then $V_{h+D}=\pm V_h$, impossible by the same order argument for the multiplier $(h+D)/h$ of order four.

**$C$ vanishes.** If it also vanishes on $E$ then the half-swap preserves every power and conjugates the products at the half-lag, removing reflection. Otherwise $C_k\ne0$ for every even active $k$. A zero there would require $A_j B_k=B_j A_k$ for all odd $j$, impossible at $j,j+d$. Comparing $k,-k$ now gives
\[
             B_k(A_{l+2k}-A_l)=A_k(B_{l+2k}+B_l).
\]
Replacing $l$ by $l+d$ negates just the left side, so both sides are zero. The sequence $B_l$ cannot be negated by a shift of $2k$, since a nonzero such shift either equals $d$ or has an even multiple equal to $d$. Thus $A_k=0$. Likewise $B_k$ must vanish if $2k\ne0$, since $A_l$ cannot be fixed by such a shift. But $A_k=B_k=0$ would mean just one entry of the Fourier pair is present. This is impossible outside $0,d$, again leaving only the common-sign case.

## Returning to the even sector

Except possibly for the common-sign case the half-ratios can now be taken identical on all active pairs with both entries nonzero. On the odd orbit this is also true in that exception. By [integration at lag two](campaign61_horizons_cyclic.md#a-dyadic-inverse-including-spectral-zeros), translate and choose a global prefix sign to align every odd entry. This last translation is even. Denote ratios of competitor to original Fourier entries by $r_k$ on the support.

First suppose the odd half-ratios are **not** a common sign. At lag one the two rank-one vectors $S,D$ have common support somewhere. Otherwise every even $k\in E$ has both entries present and
\[
                z_k\bar z_{k-1},\quad z_{k+1}\bar z_k\ \in\{1,-1\}.
\]
In particular $z_{k-1}^2=z_{k+1}^2$. If $k\notin\{0,d,D,3D\}$, the odd substitution $(k+1)/(k-1)$ fixes this square. Its negative is one modulo four and differs from one by an element of exact order $v_2(k)+1$ at two. Successive squaring raises this order by one each time. Since $v_2(k)<v_2(D)$, some even power of the substitution is $1+d$, which inverts $z_{k-1}$. Thus $z_{k-1}^4=1$ and the odd half-ratios are a common sign after all. If $0,d$ are present, $z_0$ is rational and nonzero so $z_1$ is rational too, again a common sign by inversion. If only $D,3D$ are present we have the parity case. Hence there is an overlap. There the two common phase multipliers of $S,D$ are equal by agreement on half-ratios. Thus each present even frequency receives the same multiplier, using the lag from its odd predecessor. By reality it is a sign, removed by the half-period shift together with a global prefix sign if needed.

Finally let $z_i=\epsilon$ on the odd orbit for $\epsilon=\pm1$. Write $a+b,a-b$ for the common phase multipliers of $S,D$ at lag one. Inverting their sum and difference, at an even $k$ use its odd predecessor and odd successor separately to obtain
\[
           P'_k=aP_k+b\epsilon P_{k+d}
                =\bar a P_k+\bar b\epsilon P_{k+d},
\]
where $P'$ is the aligned competitor. If the rows $(P_k,P_{k+d})$ have rank two then $a,b$ are real. Both phases are signs. Thus the even entries are multiplied by a common sign or are all half-swapped up to a common sign. The odd entries already satisfy $P_i=\epsilon P_{i+d}$, so either case follows from allowed operations. At rank one all present even entries simply have a common ratio by the displayed equation and pair interchange. Reality makes it a sign. This completes the proof.

The qualification about the terminal remains important. The proof uses all lags at even lengths and does not price a sparse installation. A useful next test is to delete all but selected lag classes while retaining the two primitive-orbit sums, and to return any resulting phase ambiguity to actual binary words before pricing extra observations.
