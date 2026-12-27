# Campaign LV · Periodic transmission and geometric growth separate in both directions

[Paths and matrices](campaign55_holonomy.md) · [Admissible signs](campaign55_periodic.md) · [Domain commitment](fiftyfive/integral_protocol.md) · [Panel](fiftyfive/lapdomain.py) · [Evidence](../artifacts/campaign55/lapdomain.json) · [Tests](../test_composition55_lapdomain.py)

**The full polynomial counting legal signs on a periodic list, its power spectrum and arbitrarily long window counts together can miss a degree-zero periodic class. Conversely all repeated-lap ranks can agree while both metric dimensions differ.** The second failure even occurs with identical characteristic polynomials for the rank-two transport. Here an independently specified interval domain realizes the earlier finite calculation. A perturbation which does not split at the level of transported coefficients preserves the ranks.

## A domain independent of the word

Use any finite metric graph with oriented unit edges and no isolated vertices. An isolated vertex can be included by appending its own copy of the vertical complex separately. Each vertex and each open edge carries copies of $W^\bullet=\mathbb C^2\otimes V^\bullet$ where $V$ is the [three-term complex](campaign54_branchtransmission.md#an-actual-transmission-domain) with matrices $J,S$ and cohomology dimensions $(1,1,0)$. Every edge $e$ carries an invertible chain map $U_e$ from source to target, and we write its interior section in target coordinates. Use the same rule on every graph and in every degree. Take
$$
 D^j(a,b)=(d_ja,(-1)^j a'+d_{j-1}b),\qquad
 a_e\in H^1(W^j),\quad b_e\in L^2(W^{j-1}).
$$
Allow exactly the traces $a_e(0)=U_e v_s,\ a_e(1)=v_t$ for common vertex values. The union over all possible $v$ is a linear boundary condition. The graph norm controls $a'$ since $d$ is bounded. Traces are continuous, the condition is closed and interior smooth sections give density in the ambient space. Vertical differentiation preserves the condition. The signs cancel the mixed terms, giving a closed Hilbert complex.

There is an exact reduction. Take vertex values of $a$ and integrals of $b$. The derivative becomes $v_t-U_e v_s$. Lift back by affine interpolation of the endpoint values and constant representatives of the integrals. These two maps commute with the differentials. On an edge the homotopy from their composite to the identity uses
$$
      H^j(a,b)=\left((-1)^{j-1}
            \left(\int_0^x b-\ x\int_0^1 b\right),0\right).
$$
Both traces are zero. Direct differentiation gives $DH+HD=I-\mathrm{lift}\circ\mathrm{reduce}$. In particular the periodic boundary condition has a proof of realization, including repeated visits and arbitrary subdivisions with the same composite transports. Uniform Dirichlet conditions at the two ends of a cut loop instead give dimensions $(0,2,2,0)$ by integration. Free ends give $(2,2,0,0)$ by evaluation at one endpoint.

For a connected graph of cycle rank $k$ contract a spanning tree by vertex elimination. On vertical cohomology in degrees $j=0,1$ let $q_j$ be the dimension of the common fixed space of the $k$ returns. The stacked residual has cokernel dimension $q_j+2(k-1)$. The total dimensions are
$$
             (q_0,\ q_0+q_1+2(k-1),\ q_1+2(k-1),\ 0).
$$
Indeed the edge part alone is a subcomplex, a degree shift of $k$ copies of the vertical complex. Its quotient is the vertex complex. In the exact cohomology sequence the connecting map is precisely the stacked residual up to sign. This proof requires no invariant choice of representatives.

## An extension invisible to ranks

At each of the two physical cuts of the [33-step paths](campaign55_holonomy.md#exact-periodic-compatibility) use the row matrices
$$
 A=\begin{pmatrix}1&1\\0&1\end{pmatrix},\qquad
 B=\begin{pmatrix}0&-1\\1&0\end{pmatrix}
$$
on the first factor, transposed on columns. The unchanged endpoint rule already gives the pilot ranks. As a stronger test change the coefficient transport on $V^0$ at **every** positive crossing to $I+N$, $N=(0,1,1)^\top(1,0,0)$, using its inverse backwards. This is a chain map because $JN=0$. It induces the identity on cohomology. On $V^1$ optionally use the [pilot map](campaign55_holonomy.md#can-passage-to-a-total-dimension-lose-this-distinction) $I+(t-1)ef$ at the first cut only, with $e=(0,1,0,0)^\top$, $f=(3,1,2,0)$. It induces multiplication by $t$. All these choices respect the same endpoint law.

Write $2$ for the A block and $4$ for B. On $U=22244244$ the rank-two product is $M=I+4E_{12}$. On $V=22422444$ it is $L=\left(\begin{smallmatrix}-3&2\\-2&1\end{smallmatrix}\right)$. In degree zero on the first loop the square of $M^\top\otimes(I+8N)-I$ is nonzero and the cube zero. On the closed subspace and on its quotient the corresponding squares are zero. Thus no invariant complement of the closed subspace exists. Total ranks remain unchanged by the extension. A generalized endpoint test of length two on the full coefficient space sees the difference.

For $m$ laps, scalar phase $\chi$ per lap and $t^4=\tau$, the two degrees use fixed-space tests for $(\chi\tau^j T)^m$, $T=M,L$. For $\chi=\tau=1$ the first dimensions are $(1,2,1,0)$ always, the second vanish at odd laps and agree at even laps. With $\chi=1,\tau=-1$ they become $(1,1,0,0)$ and $(0,1,1,0)$ at odd laps. The physical eighth root on the [regular return](campaign55_holonomy.md) supplies $\chi=-1$, which exchanges the outcomes. On the critical return it supplies $+1$ after any positive iterate by the doubled winding. These calculations are for the prescribed shrinking loop and its specified branch, with the original integer cycle unchanged.

Now join the two loops at their start. At even laps both have a class but the lines are $\langle(0,1)\rangle$ and $\langle(1,-1)\rangle$. Their intersection vanishes, and at odd laps one of the classes already vanishes in each degree. The joined dimensions are always $(0,2,2,0)$ for the tested signs. Keeping the common trace subspace repairs this first failed join. Keeping just the separate ranks fails even for two classes of dimension one.

## Matching as many windows as requested

Use an outer word as *input to two observations*. Its letters are the prescribed cuts just described. Separately, read each outer letter as a ring 2 or 4 between consecutive visits to ring 3 in the [admissible sign experiment](campaign55_periodic.md). This second observation permits many legal sign choices at the same ring list. The chart identifying a letter with a cut is stipulated. No natural isomorphism between the two dynamical systems is assumed.

Repeat every letter consecutively $r\equiv1\bmod4$ times. Compare each of the following pairs after this dilation.

| First | Second | Rank-two traces | First versus second sign counts at $r=1$ |
| --- | --- | --- | --- |
| 22244244 | 22422444 | $2,\ 2-4r^2$ | 1478, 1478 |
| 222224242244 | 222242224244 | $2-7r^2,\ 2-15r^2$ | 59011, 59047 |
| 224424244444 | 224244424444 | $2-3r^2,\ 2-3r^2$ | 59011, 59047 |

Each pair has identical circular autocorrelation on its outer words before dilation, by direct summation. The longer word at lag $jr+s$, $0\le s<r$, has correlation $(r-s)C_j+sC_{j+1}$. Interleaving 3 preserves equality by equal counts. Each original pair also has equal adjacent pair counts. A dilated outer window through length $r+1$ sees at most two successive original positions. Splitting by offset within the repeated letter proves equality of all ring windows through length $2r+2$. Traces follow from $B^r=B$ and $A^r=I+rE_{12}$.

On the first pair the first product is still nonidentity unipotent. For $r>1$ the second is hyperbolic, so the first dimensions remain $(1,2,1,0)$ and the second zero for **all** laps without phase. On the second pair both products are hyperbolic. On the third pair both are hyperbolic for $r>1$. At $r=1$ they both have order three, giving dimensions $(2,4,2,0)$ every third lap and zero otherwise.

For the other observation let $z>0$ weight each plus sign. Starting at ring 3 the one-block count matrices are
$$
 X=\begin{pmatrix}1+z&z\\z^2&z^2\end{pmatrix},\quad
 Y=\begin{pmatrix}1&1\\z&z+z^2\end{pmatrix}.
$$
Put $x=\operatorname{tr}X^r=\operatorname{tr}Y^r$, $d=z^{2r}$ and $y=\operatorname{tr}(X^rY^r)$. The second minus first trace of the products of these blocks is zero on the first pair. On **each** of the other pairs it is
$$
                 d^2 x^2(y-2d)(x^2-2d-y)^2>0.
$$
To verify the polynomial identities replace consecutive equal blocks, rotating if needed, by $x$ times one block minus $d$ times identity. An alternating word has trace determined by $2,y$ and the recurrence with coefficients $y,-d^2$. The [short symbolic calculation](fiftyfive/lapdomain.py) implements this recursion on the six displayed words. For the sign, the positive product has determinant $d^2$, hence $y>2d$. Also $X^r-Y^r=c_r(X-Y)$ by the common characteristic polynomial, with $c_r>0$ by the distinct positive eigenvalues. Taking half the trace of the square gives $x^2-2d-y=c_r^2 z(z^2-z+1)>0$.

Thus in the first case every weighted periodic trace agrees, including every power by equal determinants. In the other two cases both [metric dimensions](campaign55_periodic.md#a-trace-with-two-metric-readings) are strictly larger on the right, by monotonicity of the positive leading eigenvalue in the trace at fixed determinant and the pressure root criterion in the binary metric. These are dimensions of the **closures** of the admissible periodic sets. One orbit and the countable set of all periodic orbits both have dimension zero. A finite trace is a weighted count. The dimension calculation requires the indicated limit.

## Ask for a continuation

At $r=1$ on pair two, append the same outer letters to both marked words and recompute untwisted one-lap ranks. No extension through length two distinguishes them. At length three exactly 424 and 444 do. On pair three a single 4 suffices even though the two original characteristic polynomials agree. These are exhaustive suffix tests on the declared alphabet with a marked start. They supply a decision that trace-only storage cannot update, in addition to the failed common-section test.

Replay with `python -B -m composition.campaign55 lapdomain` and `python -B -m unittest test_composition55_lapdomain`. The [checks](../test_composition55_lapdomain.py) impose the endpoint relation directly on polynomial forms and recompute pressure differences by direct products. The word dilation and altered extension are exploratory additions to the frozen interval test.
