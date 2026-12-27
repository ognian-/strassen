# Campaign LIV · When a joint reading first appears

[Memory and disclosure](campaign54_insertions.md) · [Full evaluation and chain matrices](fiftyfour/branchdecision.py) · [Exact data](../artifacts/campaign54/branchdecision.json) · [Protecting the missing directions](campaign54_branchmenus.md)

**Five continuation classes can look identical under every single permitted insertion.** There is an example where deleting *any* of the five branches hides the discrepancy. In the regular RDIC complex it moves one boundary plane by a computable angle, and changes the allowed closed sections.

## The first hidden digit

Use $K[t]/(t^4)$ with $K=\mathbb F_5$. Keep three ordered points
$$
                  0,\ t,\ 2t+c t^3,\qquad c\in K.
$$
The fourth can be any of the 50 choices $at+bt^2+dt^3$ with $a=3,4$. For each of these choices **all five old histories give the same enlarged evaluation image**. Now append both $3t$ and $4t$. For $c=0$ the top coefficients of every joint value tuple are evaluations of a cubic at $0,1,\ldots,4$. Hence they pair to zero with
$$
                    w=(1,-4,6,-4,1).
$$
For the identity polynomial at the modified points the pairing is $6c$. If $c$ varies, the image really varies. To get this tuple for parameter $c'$ the first coefficients force the coefficient of $X$ at $t=0$ to be one. The top pairing would then be $6c'$. The full image has dimension ten throughout.

The distinction between two quantifiers is visible on the larger panel where the third point is $2t+b t^2+c t^3$. Among 25 histories the current image has **one** class. A prescribed single insertion fixes $b$ and leaves **five** classes of five. Even knowing all answers to the separate questions leaves these classes. One pair of insertions gives **25** singleton classes. The [state prices for the larger seven-symbol example](campaign54_insertions.md#several-positions-and-repeated-leading-residues-in-the-menu) change even before the joint question.

## Arbitrary delay and its exact quotient

Let $m$ slopes $a_i$ be distinct over a field. Give the branches common public lower coefficients, meaning that the two histories being compared share the same $b_{ij}$ at each label. Use
$$
 x_i(t)=a_i t+\sum_{j=2}^{k-1}b_{ij}t^j+c_i t^k
              \pmod {t^{k+1}},\qquad k\ge2.
$$
Write $P_r$ for the space of evaluations at the $a_i$ of polynomials of degree at most $r$. A change from $c$ to $c'$ preserves the ordered evaluation image if and only if $c-c'\in P_k$. Hence over $q$ symbols the last coefficients retain **exactly $q^{(m-k-1)_+}$ images**.

Indeed at order $j$ the vectors supplied by $t^{j-r}X^r$ for $0\le r\le\min(j,m-1)$ have leading columns $1,a,\ldots,a^{\min(j,m-1)}$. They are independent at that order. Together they span by division by the monic product of the linear branch factors. Thus a change supported entirely in degree $k$ lies in every such image precisely for an element of $P_k$. Only $X$ itself changes among these generating columns. If it is reproduced on the second history its first-order coefficient forces the same unit coefficient on $X$ for $m\ge2$. The conclusion follows by subtraction. For one branch constant polynomials suffice.

For a prescribed horizon $h\ge1$ fix at least three old branches and choose $k+2$ equal to the old count plus $h$. Vary just the top coefficient of one old branch other than two anchors. Every shorter insertion list of distinct new slopes is blind to it. At length $h$ the difference is a nonzero multiple of one coordinate vector. A degree-$k$ polynomial cannot have $k+1$ distinct roots and also take that nonzero value. This proves an arbitrarily delayed separation even with every shorter address and tail available. Beyond this first split, projecting away $l$ source labels costs exactly $\min(l,m-k-1)$ directions when $m>k+1$. Losing readings **after** installation has a different remedy, studied in the [support calculation](campaign54_branchmenus.md).

## An actual transmission domain

Pass to real coefficients with the first five slopes, distinct as ordinary integers, and $b=0$. Let $E_c\subset\mathbb R^{20}$ be the evaluation image using the four coefficients at each label in order. Use the regular complex of [Theory 318](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory318_rdic.py#L18-L20),
$$
 V^0\xrightarrow{J}V^1\xrightarrow{S}V^2,\qquad
 J=\begin{pmatrix}-1&1&-1\\-1&-3&3\\2&0&0\\-1&1&-1\end{pmatrix},
 \quad S=(-1,0,0,1),\quad v=(0,1,1)^T.
$$
Here $SJ=0$ and $Jv=0$. If $A_c$ is the $20$ by $20$ evaluation map, take the boundary transmission $T^j=A_c\otimes I_{V^j}$ on coefficient and value copies of this complex. The actual identities are
$$
          (I_{20}\otimes d_j) T^j=T^{j+1}(I_{20}\otimes d_j),\qquad d_0=J,\ d_1=S.
$$
They give a two-sided closed domain as in [Theory 320](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory320-rdic.md#L42-L87). Forgetting the coefficient-side witness leaves the following exact condition on the value side. An arbitrary admissible endpoint has a constant lift on the coefficient side.

On 20 intervals $[0,1]$ use the trivial connection. In degree $j$ let
$$
 D^j(a,b)=(d_j a,(-1)^j a'+d_{j-1} b),\qquad
 a\in H^1(V^j)^{20},\quad b\in L^2(V^{j-1})^{20},\quad
 a(0)\in E_c\otimes V^j .
$$
No condition is imposed at the other ends. This is a densely defined closed Hilbert complex. The graph norm controls $a'$ because the vertical maps are bounded. The trace is continuous in that norm, the trace subspace is closed, and compactly supported smooth sections are dense in the ambient space. Vertical differentiation preserves the condition. The signs cancel the two mixed derivatives.

Write $y_c$ for the coordinate vector of the identity polynomial at these points and $W$ for $w$ in just the top slots. At $c=0$ the four degrees are orthogonal with spaces $P_0,P_1,P_2,P_3$. Thus the projection of $y_c$ off $E_0$ is $(6c/70)W$. For $y_c\otimes v$ the **squared boundary distance** and the **squared distance between the corresponding constant and the closest closed section** are both
$$
                     (6c)^2\,\frac{2}{70}=\frac{36c^2}{35}.
$$
Closed degree-zero sections are constant with values in $E_c\otimes\ker J$. To compare domains in the ambient maximal graph norm allow every section with admissible endpoint. The squared distance then drops to
$$
                       \tanh(1)\,\frac{36c^2}{35}.
$$
Indeed in the discrepant direction the minimum of $\int_0^1(|f|^2+|f'|^2)$ at $f(0)=1$ is attained by $\cosh(1-x)/\cosh(1)$. Integration by parts gives $\tanh(1)$. Projecting to this direction gives a lower bound, attained since $Jv=0$.

Exactly one principal angle between $E_c$ and $E_0$ can be positive. The shared columns include the constant vector at order one. After projecting off the shared space the old slope vector is $(-2,-1,0,1,2)$ of squared norm ten and the added perpendicular component has squared norm $36c^2/70$. Thus $\tan^2\theta=9c^2/175$. All four-branch deletions give identical planes over both rationals and five symbols. The [replay](fiftyfour/branchdecision.py) constructs every evaluation, checks the deletions and the chain identities and measures the projections in rational arithmetic. The norm and angle formulas use the stated real inner products. These are imposed boundary conditions on regular copies. A change to a physical patch in the [edit problem](campaign54_rdic.md) has its own feasibility and cost rules.
