# Separating the exceptional characters with two equations

[The period marking](../campaign61_orbit_arithmetic.md#what-is-measured) · [The first variation](../campaign61_orbit.md#why-the-raw-coefficients-are-the-right-ones) · [The original exceptional support problem](../lxi_hodge/scope.md#51-one-rational-vector)

Let $X$ be the degree-33 Fermat fourfold, $R=\mathbb C[x_0,\ldots,x_5]/(x_0^{32},\ldots,x_5^{32})$, $\zeta=\exp(2\pi i/33)$, and $K=\mathbb Q(\zeta)$. Let $\beta$ be a **rational primitive Betti class of type $(2,2)$**, allowing every other rational Hodge summand alongside the specified one. In the raw residue convention write
\[
  \beta=\sum_w c_w\,\operatorname{Res}\frac{x^{w-\mathbf1}\Omega}{F^3},
  \qquad P=\sum_w(2\pi i)^2 c_w x^{w-\mathbf1}.
\]
The common scale has no effect on a kernel. Put $P_{\rm exc}$ equal to the sum over **all permutations** of all unit multiples of $a=(19,7,13,10,28,22)$ modulo 33. In particular $P_{\rm exc}$ can include more than the twenty terms of the designated summand.

**Two-factor lemma.** There is an automorphism $\sigma$ of $\mathbb C$, independent of $\beta$ and $f$, such that $\sigma(P)=P-2P_{\rm exc}$. It acts on coefficients only. For any homogeneous polynomial $f$ of arbitrary complex coefficients satisfying $Pf=0$ in $R$,
\[
                 P_{\rm exc}\, f\,\sigma(f)=0
                 \qquad\text{in }R.                                      \tag{1}
\]
The polynomial $f\sigma(f)$ in the ordinary polynomial ring has degree $2\deg f$ for nonzero $f$. This statement uses neither a rational equation nor a choice of algebraic point in a parameter space of equations.

## Why only four multisets need a different coefficient field

For every appearing character $w$ all entries belong to $1,\ldots,32$. Rationality makes the support a union of unit orbits of diagonal characters. Since the entire vector has the indicated Hodge type,
\[
                  \sum_i [t w_i]_{33}=99
            \quad\text{for all }t\in(\mathbb Z/33)^\times.
\]
Use formal signed symbols $[j]$ with $[33-j]=-[j]$, a free lattice of rank 16. The sum of the six symbols belongs to the kernel of the linear map sending $[j]$ to the function $h_j(t)=2[tj]_{33}-33$. The map has rank ten. Indeed the odd functions on the twenty units have dimension ten. For a small lower certificate the determinant with rows $t=(1,2,4,5,7,8,10,13,14,16)$ and columns $j=1,\ldots,10$ is $4\bmod 5$.

Let $S=(1,3,9,5,4)$ be the squares modulo eleven in order under multiplication by three. Use $E$ for the signed sum of the six entries of $a$ and put
\[
    Q_s=[s]+[s+11]+[s+22]-[3s],\qquad s\in S .
\]
These are six relations. For the five $Q_s$ use the three lifts of $ts\bmod11$. Their least positive representatives sum to $3[ts]_{11}+33$, proving the relation. For $E$ the unit products have the four sorted forms in the table below, each of sum 99.

Orient fifteen signed coordinates by the three lifts of each $s\in S$, and the last by 11. Of each triple of lifts, two are units. The signed vector $E$ has entry $-1$ on exactly one of the two, zero on the other, since the first five entries of $a$ reduce to the five distinct nonsquares modulo eleven. Its 11-coordinate is $-1$ and all the multiples-of-three coordinates vanish. The $Q_s$ each have both own unit entries one and the other unit entries zero. This proves independence. It also proves that the expansion $\lambda E+\sum_{s\in S}m_s Q_s$ of any integral relation has integral coefficients, by reading the 11-coordinate and the five unused unit coordinates.

The signed length left after opposite pairs cancel is therefore
\[
 |\lambda|+\sum_{s\in S}\big(
 |m_s|+|m_s-\lambda|+|m_s-m_{s/3}|
 \big)\ \le 6,                                                       \tag{2}
\]
where $s/3$ refers to the previous member of the cycle. Indeed the sole lift divisible by three in the $s$ triple is $3(s/3\bmod 11)$.

* If $\lambda\ne0$, the bound $6|\lambda|\le6$ is tight. All $m_s$ are equal and that constant is zero or $\lambda$. The four signed sums exhaust the four multisets in the table. No opposite pair can be added.
* If $\lambda=0$ and all $m_s=0$, there are three opposite pairs. Otherwise the cyclic variation is at least two since a nonzero constant would cost at least ten. Thus $\sum |m_s|\le2$. A single $\pm1$ gives one triplication quadruple and one opposite pair. For sum two, variation at most two forces two adjacent entries of equal sign and absolute value one. Their two quadruples cancel exactly one opposite pair.

Here the positive quadruple is $(s,s+11,s+22,33-3s)$, and the negative is obtained by complementing each entry, equivalently by using $11-s$. Thus the remaining families have respectively $\binom{18}3=816$, $10\cdot16=160$ and ten sorted types. This argument uses a rank check and the variation on a five-cycle, avoiding a census of ordered sextuples.

|First five entries as an unordered multiset|Remaining entry|Residues mod three|
|---|---:|---|
|$A=\{5,14,20,23,26\}$|11|All two|
|$B=\{2,8,17,29,32\}$|11|All two|
|$C=33-A$|22|All one|
|$D=33-B$|22|All one|

Every other type has the same number of entries congruent to one and two modulo three. Indeed each opposite pair and each quadruple has this property. The residue restriction alone does not determine the coefficient field. We next compute it.

## The common coefficient normalization

For an even multiset $W$ put
\[
  \mathcal D(W)=\frac{\prod_{j\in W}\Gamma(j/33)}{(2\pi i)^{|W|/2}}.
\]
Use the oriented simplex and signed translate $S_{\rm Ph}$ of the [period calculation](../campaign61_orbit_arithmetic.md#what-is-measured). Write $\Psi_w=\prod_{j<5}(1-\zeta^{-w_j})$ and $q=w_5/33$ with the actual last coordinate, whatever the permutation. Then the exact identity is
\[
 \begin{aligned}
 I_w&=\int_{S_{\rm Ph}}\operatorname{Res}\frac{x^{w-\mathbf1}\Omega}{F^3}
  =\frac{(-1)^{w_5-1}\Psi_w}{33^5}\,
                  (2\pi i)^2\,i\sin(\pi q)\,\mathcal D(w),\\
 (2\pi i)^2 c_w&=
    \frac{(-1)^{w_5-1}\,33^5\,u_w}{i\sin(\pi q)\,\mathcal D(w)},
       \qquad u_w=c_wI_w/\Psi_w\in K.                                \tag{3}
 \end{aligned}
\]
Indeed the radial integral contributes
$\binom{2-q}{2}/\Gamma(3-q)=1/(2\Gamma(1-q))=\Gamma(q)\sin(\pi q)/(2\pi)$,
with the remaining five Gamma factors from the simplex and the last-coordinate sign from the chart $x_5=-1$. Fourier inversion now uses **all** translates. With the diagonal group $G=(\mathbb Z/33)^6/\langle\mathbf1\rangle$,
\[
           c_w I_w=\frac1{|G|}\sum_{h\in G}
               \zeta^{-h\cdot w}\int_{h S_{\rm Ph}}\beta\in K .
\]
This holds because the integrals on the right are rational and the characters are distinct. One cyclic coordinate alone could mix the summands. Also $i\sin(\pi j/33)\in K$ since $\exp(\pi i/33)=-\zeta^{17}$. All factors in (3) outside the normalized Gamma product therefore belong to $K$.

An opposite pair contributes $1/(2i\sin(\pi s/33))\in K$. For a triplication quadruple, [Gauss multiplication](https://dlmf.nist.gov/5.5#E6) and [reflection](https://dlmf.nist.gov/5.5#E3) give
\[
 \mathcal D(s,s+11,s+22,33-3s)
       =-\frac{\sqrt3}{2\sin(\pi s/11)}\,3^{-s/11}
       \in K(\theta),\qquad \theta=3^{1/11}.
\]
Here $i\sqrt3=1+2\zeta^{11}$. Multiplication of normalized products and division by a cancelled opposite pair are exact. Consequently **every nonexceptional coefficient** of $P$ belongs to $K(\theta)$.

For the exceptional four multisets put $r_2=6-\sqrt{33}$, $r_1=6+\sqrt{33}$ and choose $b>0$ with
\[
      b^2=3r_2\sqrt[3]{11}/\sqrt{33}.
\]
The two triplications and the eleventh multiplication in [the marked arithmetic calculation](../campaign61_orbit_arithmetic.md#both-triplications-and-the-eleventh-multiplication) give, in the order of the table,
\[
 \mathcal D(A,11)=ib/\sqrt3,\quad
 \mathcal D(B,11)=ib/(\sqrt3 r_2),\quad
 \mathcal D(C,22)=i\sqrt3/(b r_1),\quad
 \mathcal D(D,22)=i\sqrt3/b .
\]
These expressions are symmetric in all six entries. The sine and sign in (3) need not be symmetric and already belong together to $K$. Write
\[
         P=M+P_++P_-,\qquad
   M\in K(\theta)[x],\quad P_+\in b K[x],\quad P_-\in b^{-1}K[x].
\]
Here $P_+$ uses the all-one types and $P_-$ uses the all-two types.

## The involution and the product

The extension $K(b)/K$ has degree six by [the same field argument](../campaign61_orbit_arithmetic.md#both-triplications-and-the-eleventh-multiplication). Briefly $K$ is abelian over $\mathbb Q$ and cannot contain the nonnormal cubic generated by $\sqrt[3]{11}$. The automorphism changing the sign of $\sqrt{33}$ can extend while fixing the real cube root, commutes with complex conjugation on the generators, and takes $b^2$ to a negative real. Hence $b$ does not belong to $K(\sqrt[3]{11})$. Since $b^6\in K$ and $K$ contains the sixth roots of unity, this is a cyclic extension. Similarly $K(\theta)/K$ is Galois of degree dividing eleven since $K$ contains the eleventh roots of unity. The two degrees are coprime. The automorphism fixing $K(\theta)$ and sending $b$ to $-b$ therefore exists on the compositum. It is the cube of a generator on the sextic factor. Extend it to an automorphism $\sigma$ of $\mathbb C$ by fixing a transcendence basis over the compositum and extending through the algebraic closure. Only its restriction to the coefficient field is required to have order two.

We have $\sigma(P)=M-P_{\rm exc}$ exactly. The monomial ideal defining $R$ is fixed. Multiplying $Pf=0$ by $\sigma(f)$, multiplying $\sigma(P)\sigma(f)=0$ by $f$, and subtracting gives (1) after division by two. Adding gives $M f\sigma(f)=0$ as well. This is purely a necessary first-order test. The argument does not assert that a field conjugate of the original divisor supports the same Betti vector.

## Returning the test to a single equation

In the ordinary polynomial ring put $g=f\sigma(f)$. For any real linear functional uniquely maximizing on an exponent $d$ of $f$, both factors have that same maximizer and $[x^{2d}]g=f_d\,\sigma(f_d)\ne0$. Thus the Newton polytope of $g$ is twice that of $f$. An interior term has no such guarantee.

Use the group
\[
        H=\{(\epsilon_i)\in(\mu_3)^6:\prod_i\epsilon_i=1\}.
\]
Its affine order is $3^5$, and its projective image has order $3^4$ since the scalar diagonal belongs to it. An exponent $d$ restricts to the character given by $(d_i-d_5\bmod 3)_{i<5}$. Zero means that all six residues coincide. A polynomial in this character can contain terms of all three common residues.

If an independent test forces **all** terms of $g$ into a single character of $H$, this group permutes its irreducible factors up to scalar. When $f$ is irreducible, there are at most two such factors up to scalar, since automorphisms preserve irreducibility. A group of order a power of three acts trivially on a set of size at most two. Thus $f$ is itself semi-invariant. If $g$ is in the zero character, so is $f$. Both $f$ and $\sigma(f)$ have the same support, so twice the character of $f$ vanishes. If only exposed exponents were controlled, this conclusion would require a further argument for interior terms.

For a **detector**, one may pass first to one irreducible component with nonzero reading using the pure homological image from resolutions of the components. Each component is cut out by a homogeneous equation on the smooth hypersurface by the hyperplane Picard theorem and surjectivity of restriction of homogeneous polynomials. A least-degree detector is consequently represented by an irreducible equation, since a polynomial factorization into positive degrees would give smaller sections containing its components. This geometric step is separate from the first-order algebra. For an arbitrary first-order annihilator irreducibility is not assumed or implied.
