# Step 13 — Origin-rooted moment formulation for the U₂ goal coset

Status: **formulation complete; finite structural checks [Comp]; numerical
bound [Open]**. This is a Boolean Lasserre formulation, not an
application of the ordinary translation-invariant Schrijver code SDP.

`terry_form_check.py` verifies the finite claims below with exact integer
arithmetic. No SDP solver is available in this environment.

## 1. Why the origin must be part of the formulation

Let $H$ be the $64\times1000$ U₂ gadget-expansion matrix over $\mathbb F_2$
and let $\Phi\ne0$ be the goal. We need

$$
R_C=\min\left\{\sum_{g=1}^{1000}x_g:
  x\in\{0,1\}^{1000},\ Hx=\Phi\pmod2\right\}.
$$

Pairwise distances internal to an affine coset do not determine $R_C$:
translating the coset preserves all internal distances but changes its distance
from the external origin. The objective $\sum_gx_g$ and the target-specific
equations below keep that origin distinguished.

## 2. A linear Boolean lift of the parity equations

For tensor coordinate $c$, let
$J_c=\{g:H_{c,g}=1\}$. Every U₂ row has $|J_c|=64$ **[Comp]**. Introduce six
Boolean carry bits $b_{c,0},\ldots,b_{c,5}$ and put

$$
\kappa_c=\sum_{j=0}^{5}2^j b_{c,j},\qquad
h_c(x,b)=\sum_{g\in J_c}x_g-\Phi_c-2\kappa_c.
$$

The lifted feasible set is

$$
\mathcal F=\left\{(x,b)\in\{0,1\}^{1000+64\cdot6}:
  h_c(x,b)=0\quad(c=1,\ldots,64)\right\}.
$$

**Lift lemma.** Projection $(x,b)\mapsto x$ is a bijection from $\mathcal F$
onto $\{x:Hx=\Phi\pmod2\}$.

**Proof.** Write $s_c=\sum_{g\in J_c}x_g\in\{0,\ldots,64\}$. If the parity
equation holds, $(s_c-\Phi_c)/2$ is the unique integer in $\{0,\ldots,32\}$
whose six-bit expansion supplies $b_{c,*}$. Conversely, $h_c=0$ makes
$s_c-\Phi_c$ even, hence gives the parity equation. The checker exhausts both
values of $\Phi_c$ and all 65 possible $s_c$. ∎

This lift replaces a degree-64 spin equation by linear real equations at the
cost of 384 auxiliary Boolean variables. There are

$$
q=1000+64\cdot6=1384
$$

Boolean variables in total.

## 3. The level-t Boolean moment relaxation

Let $V$ be the set of all $q$ lifted variables. Work in the Boolean quotient
$v_i^2=v_i$, so squarefree monomials are indexed by subsets $A\subseteq V$.
At level $t\ge1$, introduce moments $y_A$ for $|A|\le2t$ and set $y_\varnothing=1$.

The moment matrix is indexed by subsets of size at most t:

$$
M_t(y)_{A,B}=y_{A\cup B},\qquad |A|,|B|\le t.
$$

For every tensor check c and every squarefree monomial $v^A$ of degree at most
$2t-1$, impose the truncated ideal equality

$$
L_y(v^A h_c)=
\sum_{g\in J_c}y_{A\cup\{x_g\}}
-\Phi_c y_A
-2\sum_{j=0}^{5}2^j y_{A\cup\{b_{c,j}\}}=0.
$$

The origin-rooted relaxation is

$$
\begin{aligned}
\operatorname{SDP}_t=\minquad &\sum_{g=1}^{1000}y_{\{x_g\}}\\
\text{subject to}\quad&M_t(y)\succeq0,\quad y_\varnothing=1,\\
&L_y(v^A h_c)=0
  &&(c=1,\ldots,64,\ |A|\le2t-1).
\end{aligned}
$$

No separate equations for $v_i^2-v_i$ are needed because the squarefree
quotient is built into $A\cup B$.

### PSD and lower-bound proof

For an actual lifted solution v, let $z_t(v)=(v^A)_{|A|\le t}$ and
$y_A=v^A$. Then

$$
M_t(y)=z_t(v)z_t(v)^\mathsf T\succeq0,
$$

and every localizing equality is $v^Ah_c(v)=0$. Thus every actual coset word
maps to an SDP-feasible moment sequence with the same weight. Convex mixtures
do as well. The SDP feasible region is an outer relaxation, so

$$
\operatorname{SDP}_t\le R_C.
$$

Consequently, an exactly certified value $\operatorname{SDP}_t\ge r$ would
prove $R_C\ge r$. A floating-point value alone would not earn **[Comp]**; an
exact dual sum-of-squares certificate, including exact verification of its
rational PSD matrices and linear identities, would be required.

## 4. The 16-element stabilizer reduction

Let $G$ be the verified goal isotropy from `gadget_isotropy.py`. For
$\gamma\in G$, write $p_\gamma$ for its permutation of the 1000 gadgets and
$\tau_\gamma$ for its permutation of the 64 tensor coordinates. Extend it to V
by

$$
\gamma:x_g\mapsto x_{p_\gamma(g)},\qquad
b_{c,j}\mapsto b_{\tau_\gamma(c),j}.
$$

The expansion equivariance and $\tau_\gamma(\Phi)=\Phi$ imply
$h_c\mapsto h_{\tau_\gamma(c)}$; the objective is invariant. Therefore

$$
\bar y_A=\frac1{|G|}\sum_{\gamma\in G}y_{\gamma A}
$$

preserves normalization, the linear constraints, and the objective. It also
preserves PSD because

$$
M_t(\bar y)=\frac1{|G|}\sum_{\gamma\in G}
P_\gamma M_t(y)P_\gamma^\mathsf T\succeq0.
$$

Hence one may restrict y to be constant on G-orbits of squarefree monomials.
This is the justified symmetry reduction. It is not yet an irreducible block
diagonalization of the PSD cone.

## 5. Exact level-1 size data

At t=1, $M_1$ is a $1385\times1385$ matrix indexed by the empty monomial and
the 1384 variables. Its entries use moments through degree two. Before
symmetry there are

$$
1+1384+\binom{1384}{2}=958{,}421
$$

squarefree moment coordinates through degree two.

The extended 16-element action has the following cycle profiles **[Comp]**:

| group elements | cycles on the 1384 variables |
|---:|---|
| 1 | $1^{1384}$ |
| 4 | $1^8 2^{688}$ |
| 3 | $1^{40}2^{672}$ |
| 4 | $1^{88}2^{648}$ |
| 4 | $2^4 4^{344}$ |

For a permutation with f fixed points and $c_2$ two-cycles, the fixed
two-subsets number $\binom f2+c_2$. Burnside's lemma therefore gives:

| monomial degree | G-orbits |
|---:|---:|
| 0 | 1 |
| 1 | 118 |
| 2 | 61,386 |
| **total through degree 2** | **61,505** |

These are orbit-variable counts before eliminating the lifted linear
equalities, not PSD block sizes. They avoid any $1000^3$ enumeration, but the
61,386 pair orbits also show that a 16-element group is a modest reduction at
this scale.

## 6. Honest formulation boundary

- **Delivered:** an origin-rooted Boolean hierarchy, a proof that its optimum
  is a lower bound, an exact target-preserving symmetry action, and verified
  level-1 orbit counts.
- **Not delivered:** irreducible representation/block sizes, an SDP numerical
  optimum, or a U₂/U₃ rank certificate.
- **Precise remaining blocker:** block diagonalization requires decomposing the
  extended 1384-point permutation representation and its induced action on
  moment monomials, then reducing the localizing constraints in the same
  basis. Even level 1 retains 61,505 invariant moment coordinates. No solver or
  exact PSD-certificate pipeline is installed here.
- **No Schrijver overclaim:** internal pairwise coset distances were never used
  as a proxy for distance from zero; the external origin is present in the
  objective and in the target-specific lifted equations.

Run `python terry_form_check.py` (and with `python -O`) to reproduce all
finite **[Comp]** claims in this document.
