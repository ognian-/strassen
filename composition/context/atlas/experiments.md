# Two experiments in the Geometry of Context

[Protocol](README.md) · [Interactive examples](atlas.html) · [Exact verifier](verify.py)

These are deductions in the stated models. They are intended to support the proposed study method. No claim of literature priority is made.

## 1. When an angle or a metric restores a hidden path

### What is given

Start with two labelled terminal vertices $P,Q$ and $N$ internal vertices. Every internal vertex $i$ gives one path $P,i,Q$. No other edges are present. On this fixed topology, choose positive weights $a_i,b_i$. They can, for example, be the reciprocals of lengths assigned to the two edges. In that case the lengths define a path metric. The choice of reciprocals is an extra constitutive law.

The two-edge path has phase $\eta_i e^{\mathrm i k_i\theta}$, where $|\eta_i|=1$, the winding tag $k_i$ is an integer and the knob $\theta$ is shared. Fix a phase reference at both terminals. In the Hermitian adjacency matrix take
\[
 A_{Pi}=a_i,\qquad A_{iQ}=b_i\eta_i e^{\mathrm i k_i\theta}
\]
and conjugates at reversed entries. Write $L=D-A$ with $D$ the sums of **absolute** weights. This positive semidefinite matrix generates the complex amplitudes $e^{-uL}$ at time $u\ge0$. Only the two-by-two terminal block $H(u,\theta)$ is visible. This experimental law permits interference. Ordinary nonnegative heat diffusion is the special case with phases one.

At angular resolution $m$ observe $\theta=2\pi l/m$, $0\le l<m$. A separate instrument or specified model may supply derivatives through order $h$ in $\theta$ there. Raw clock samples alone do not generally supply them. Hold $a,b,k$ fixed and known. The unknowns are the phases $\eta$. This is a question about exact complex amplitudes, including their signs and phases.

### A criterion for merging contexts

Let $\lambda_i=a_i+b_i$, $w_i=a_i b_i$ and $R$ be the number of distinct $\lambda_i$. For two phase assignments, the following records give exactly the same distinctions.

1. The terminal response at all times on the specified grid with the specified angular derivatives.
2. Just the derivatives at time zero through order $R+1$, with the same angular derivatives, including the mixed ones.
3. For each distinct rate $\lambda$, residue $v$ and $0\le j\le h$, the complex number
\[
 M_{\lambda,v,j}
   =\sum_{\lambda_i=\lambda,\ k_i\equiv v\bmod m}
                  w_i\eta_i k_i^j.
\]

Thus a continuous time law and a finite incidence table become interchangeable **for this question**. The calibrated weights and the choice of phase reference travel with the translation.

**Derivation.** For $z>0$ the Laplace transform $G$ of $H$ is the terminal block of $(zI+L)^{-1}$. Eliminate the interior vertices, whose own block is diagonal. This gives
\[
 G^{-1}=
 \begin{pmatrix}z+\sum a_i&0\\0&z+\sum b_i\end{pmatrix}
 -\sum_i\frac{1}{z+\lambda_i}
 \begin{pmatrix}
  a_i^2 &w_i\eta_i e^{\mathrm i k_i\theta}\\
  w_i\bar\eta_i e^{-\mathrm i k_i\theta}&b_i^2
 \end{pmatrix}.
\]
All dependence on unknown phases is in the off-diagonal entries. Inverting a nonsingular matrix preserves equality of derivatives through any given order by differentiating $GG^{-1}=I$. Read the coefficient at each pole $-\lambda$. Then take the discrete Fourier transform on the grid after differentiating $j$ times in angle. The result is the displayed table times known nonzero factors. In reverse it recovers the transform and the response. This uses the same elimination step as the project's [boundary response calculation](../../../poly_complex_atg.md#elimination-electrical-response-and-information).

For the finite time claim use the expansion
\[
 zG=I+\sum_{p\ge1}H^{(p)}(0,\theta)z^{-p},
\]
with superscript denoting a time derivative. Formal inversion through $z^{-(R+1)}$ determines $G^{-1}$ through $z^{-R}$. Negate its upper off-diagonal entry. The coefficients of $z^{-1},\ldots,z^{-R}$ are the first $R$ moments of the unknown groups in the distinct nodes $-\lambda$. Vandermonde inversion separates the rates. The argument works with every allowed angular derivative as well.

**Sharpness in the worst case.** Use one branch per distinct rate, with common tag. Put $D_i=\prod_{j\ne i}(\lambda_i-\lambda_j)$. Prescribe phase differences by $w_i(\eta_i'-\eta_i)=\epsilon/D_i$. For sufficiently small positive $\epsilon$ these are possible, because every complex vector of length at most two is a difference of two unit phases. Polynomial interpolation shows the differences of moments at degrees $0,\ldots,R-2$ vanish and the next is nonzero. The two heat responses first differ in time derivative $R+1$ even with every angular reading. A particular pair may separate earlier.

**How many derivatives of angle?** At a given rate and residue, suppose there are $q$ paths with distinct exact tags. Degrees $0,\ldots,q-1$ suffice by the same interpolation. Fewer fail for uniform recovery, since a nonzero vector in the remaining moment kernel can be scaled and realized as differences of phases. Repeated exact tags within one rate cannot be resolved uniformly even at infinite order by these observations. With no angular derivatives, individual phase recovery requires that no two paths of equal rate share a residue. At fixed tags, it is possible to **design** a clock by testing this condition. The smallest working clock need not be followed by working clocks of every larger size.

**Designing the context instead.** Freeze the topology and tags and allow a positive reweighting on a path that keeps $w_i$ fixed. The admissible $\lambda_i$ range over $[2\sqrt{w_i},\infty)$ by solving a quadratic. To recover every phase with a fixed clock and no angle derivatives, partition paths by their *current* $(\lambda,v)$ classes. If there are $b$ nonempty classes, exactly $N-b$ paths need to change weight pairs. At most one unchanged path per class can remain, and each other path can receive a new rate avoiding the finitely many already used. Even arbitrarily small nonzero changes suffice in exact arithmetic, including at a minimum rate. Near a collision the inverse can be badly conditioned.

### Two ways of making the same hidden difference visible

Take four paths and set
\[
 \eta^A=(1,-1,1,-1),\quad
 \eta^B=(1,\mathrm i,-1,-\mathrm i),\quad
 k=(2,2,0,0).
\]
All weights equal one apart from $a_2=r,\ b_2=1/r$ with $r>0$. Put $E=e^{2\mathrm i\theta}$, $\delta=r+1/r-2$ and let $\Delta$ be B minus A in the $(P,Q)$ entry.

* At $r=1$, both phase contexts agree at **every time** on the two-point clock $0,\pi$. Every rate is two and the weighted phases sum to zero. This also follows by eliminating the four vertices.
* The first time derivative vanishes. The second gives
  \[
    \Delta H''=(1+\mathrm i)(E-1).
  \]
  The first angle derivative of this reading at zero is $2\mathrm i(1+\mathrm i)$. Sampling at $\pi/2$ instead gives $-2(1+\mathrm i)$. Either change separates without touching an edge weight.
* Keep the original clock and change the weights on path two. The second derivatives still agree. At both angles,
  \[
       \Delta H'''=-(1+\mathrm i)\delta.
  \]
  Indeed a length-three term must spend one step on a diagonal entry. The endpoint holds contribute the sum of endpoint degrees times $-\Delta H''$. The interior hold multiplies the contribution of each path by $-\lambda_i$. Only path two has a changed rate.
* At $r=2$, the third difference is $-(1+\mathrm i)/2$. For $r=e^x$, the factor $\delta=2\cosh x-2=x^2+O(x^4)$. A first derivative in this metric parameter misses the change completely. Reversing the change by $r\mapsto 1/r$ leaves this particular difference fixed.

Only one branch needs to change to distinguish these two cases. At the original clock, recovering **arbitrary** four phases from all times instead requires changing three branches. At $r=1$ the first angle derivative separates the two named cases but cannot identify all four unknown phases because two exact tags repeat. Separating a pair, identifying a family and fitting an arbitrary smooth continuation have different answers.

### Distance and interchangeability on these two cases

Label the two trials A and B. The initial report has one value. Either the added angle reading or the changed-weight third derivative has two. Both directed costs from the initial report therefore equal one bit on this panel. That is a statement about recoverable distinctions. It does not equate the effort of reading a derivative with the effort of changing two edges.

For an explicit failed merger, change only the **first** pair of phases from $(1,-1)$ to $(-1,1)$, retaining the last two. At unit weights this leaves every angle response unchanged, because the first two tags coincide. At $r=2$ on the second path the third time derivative changes. For the converse exchange path one with path four in A, changing $(1,-1,1,-1)$ to $(-1,-1,1,1)$. The weighted groups at angles $0,\pi$ agree for every $r$ but the angle at $\pi/2$ distinguishes the pair. Thus the two proposed replacements for the original observer are incomparable on all cases, though each suffices on A and B.

The return to the [order-30 Niven experiment](../../../composition/lvii_pilot/niven_knots.md) is a question about sampling. The graph theorem used a full equally spaced clock. A primitive-root subset has different evaluation equations. The actual vanishing polynomial or the actual observation matrix must replace residue grouping there.

## 2. Moving the multiplication law and its encoding independently

### The subject axis

On pairs of real numbers set
\[
  F_t((a,b),(c,d))=(ac+tbd,\ ad+bc)
\]
by imposing $u^2=t$ on a formal symbol. Complex multiplication occurs at $-1$, dual numbers at zero and the split algebra at $1$. Real rescaling identifies all negative parameters with each other and all positive ones with each other. A fixed library need not allow that rescaling. The norm is $a^2-tb^2$.

Charge products of a linear form in each input. Free real linear input and output maps give price **three** for $t\le0$ and **two** for $t>0$. Three always suffice via $ac,bd,(a+b)(c+d)$. With two, the two-dimensional output row space must be spanned by two independent rank-one rows. Its combinations have determinant $t x^2-y^2$ for the matrix
\[
 \begin{pmatrix}x&y\\y&tx\end{pmatrix}.
\]
It has two distinct zero directions exactly when $t>0$. Over the rationals the corresponding condition for rational $t$ is that $t$ be a nonzero rational square. This separates the change of algebra from a change of ground field.

### The context axis

Independently choose an encoding parameter $s$. Feed the two matrices
\[
 \begin{pmatrix}a&s b\\ b&a\end{pmatrix},
 \qquad
 \begin{pmatrix}c&s d\\ d&c\end{pmatrix}
\]
to the seven input forms of [the original Strassen presentation](../../../hub_composition.py#L19-L27). Only their scalar products are available. Choose a subset, permit a new linear readout of that subset, and forbid other changes to the input forms. The products are
\[
\begin{array}{lll}
M_1=4ac,&M_2=(a+b)c,&M_3=a(sd-c),\\
M_4=a(d-c),&M_5=(a+sb)c,&M_6=(b-a)(c+sd),\\
M_7=(sb-a)(d+c).
\end{array}
\]

Here $t$ is the multiplication we need and $s$ is the equipment we chose. For $s=t$ their matrix product directly represents the chosen algebra. For $s\ne t$ the question is what else those same scalar products can realize.

**Exact price for a single known target.** Apply these rows in order.

| Condition | Fewest slots |
|---|---:|
| $s=0,\ t\ne0$ | Impossible |
| $(s,t)=(-1,1)$ | 2 |
| $t=0$ or $(s+1)((s+2)t+s)((2s+1)t+s^2)=0$ | 3 |
| Otherwise | 4 |

For the proof use rows on $(ac,ad,bc,bd)$. The requested plane is the span of $(1,0,0,t)$ and $(0,1,1,0)$. Project to the quotient by mapping $(A,B,C,D)$ to $(D-tA,B-C)$. The projected rows are
\[
 (-4t,0),\ (-t,-1),\ (t,s),\ (t,1),\ (-t,-s),\
 (s+t,-1-s),\ (s+t,-1-s).
\]
For $st\ne0$ one of the last two products is needed to reach $bd$. Two working products must both project to zero. This happens precisely at $(-1,1)$ where the last two rows span the target. For three products the projected rank must be at most one. The last two alone cannot supply three rows, so compare their common image with each of the first three directions. The three vanishing determinants give the displayed factors.

Conversely, on the three loci in order the subsets $167$, $246$, $356$ work. Indeed $M_6-M_7=(1-s)(ad+bc)$, $M_2+M_4=ad+bc$ and $M_3+M_5=s(ad+bc)$. In the first subset $s=-1$. In the other two the last slot supplies a nonzero $bd$ coordinate while the earlier two are independent. Off the loci $1246$ works by solving for $ac,bc,ad,bd$ in turn. At $s=0$ every $bd$ coefficient vanishes. At $t=0$ use $124$ and the unrestricted lower bound.

In particular, moving both settings together along $s=t$ permits three products just at $0,-1,-3,-1/3$. Moving only the target while holding $s=-1$ gives at most three everywhere. The least-cost route depends on which change the experiment permits.

### One derivative replaces a whole family of requests

Choose products before learning $t$. Disclose it at the output, with no return to the original inputs. Supporting any **two** distinct targets, or one target and its derivative with respect to $t$, or **every** target requires precisely the same row space
\[
              W=\operatorname{span}\{ac,bd,ad+bc\}.
\]
Subtract the first coordinates at two targets and divide by their difference, or differentiate the first coordinate once. Either operation gives $bd$. The converse follows by linear recombination. Differentiation here acts on the target with the encoding held fixed. This is a legitimate discrete-to-smooth crossing because the law is known to be affine. Without the affine hypothesis two values cannot determine a derivative.

This bridge has a sharp implementation test. With three retained products every one must be a symmetric row, meaning it gives the same coefficient for $ad$ and $bc$. For $s\ne0$, only $M_1$ is always symmetric. The last two become symmetric exactly at $s=-1$. No other row is symmetric. At that setting
\[
 ac=M_1/4,\qquad
 bd=-(M_6+M_7)/2-ac,\qquad ad+bc=(M_6-M_7)/2.
\]
Thus **$-1$ is the unique real encoding in this family admitting a common triple**, and the triple is unique. All other nonzero encodings require four. At zero the missing $bd$ is unrecoverable. The data used in the original rotation comparison involved *reversing one input*, which requests $bc-ad$ as well. That is different from varying $t$ here, where the second coordinate is held fixed.

**Returning from real to integral coefficients.** For $s=-1$ the unique triple needs multiplier four to read all three named coordinates integrally. The displayed unique expression for $ac$ forces it. Four slots $2456$ suffice for multiplier two, since
\[
  2ac=M_2+M_5,\qquad ad+bc=M_2+M_4,\qquad bd=ad+bc-ac-M_6 .
\]
No integer $s$ allows multiplier one for the full family with this library. If $s$ is even every coefficient of $bd$ is even. If $s$ is odd all seven products vanish modulo two at $a=b=c=d=1$, while $ac=1$. The unrestricted three-product formula is integral for integral targets. This comparison charges literal slot outputs and allows no rescaling of the input forms.

### What unifies the two experiments?

A sampling rule in the graph and an installed product in the compiler each select linear combinations of hidden coefficients. In one case the question is which differences vanish under all readings. In the other it is which required rows are generated by the installed readings. On a calibrated finite-dimensional linear model these are dual tests. The calibration is the work. On the graph it required a generator, known tags and elimination of hidden vertices. On the algebra it required an input encoding and a specific bilinear model.

A general transfer that can be tried elsewhere is the following. If a family of requested readings is known to be polynomial of degree at most $d$ in one control, over the reals the span of the whole family is generated by any $d+1$ distinct evaluations or by the value and the first $d$ derivatives at one point. This follows by interpolation. Over the integers the interpolation matrix can require a multiplier. For instance $f(0),f(2)$ determine the slope of an affine polynomial by division by two. With arbitrary smooth laws there is no corresponding finite statement without extra assumptions. These are three different contexts for precisely the same measurement proposal.

## Checks and boundaries

Run `python3 -B verify.py /path/to/strassen` with Python 3.10 or later. Omitting the path checks the embedded expressions only. With a path the script also reads the seven original formulas by syntax tree, without executing the repository file. For each tested encoding it considers every independent subset of the seven with two to four rows that could contain the common second coordinate, then checks the target or family by row rank. The graph checks use integer powers of the original six-by-six generators and their angular derivatives at quarter turns, with denominators cleared. Larger examples use several identical paths per rate or tag to check late first differences. See the [run record](checks.txt).

These checks are exact finite controls. General results above use the displayed arguments. They are separate from the earlier Lean work. The interactive display rounds complex values for viewing. Its discrete decisions use the exact criteria in this note.
