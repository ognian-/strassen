# LIX · The fourth probe and a cup square

[Law and costs](campaign59_multiply.md) · [Prediction](fiftynine/triality.md) · [Implementations](fiftynine/multiply.py) · [Archive](../artifacts/campaign59/multiply.json)

With one fixed orthogonal transport, no orientation mark and no feedback, the sharp price of all future products is **four**. Use
$$
 (e_1,e_2),\quad(e_3,e_4),\quad(e_5,e_6),\quad
 (e_1+e_3+e_5,\ e_2+2e_4+3e_6+e_7).
$$
Normalize each vector for the proof. Only the first input must be normalized for the instrument. A spanning set of inputs is necessary but does not suffice. The unequal relative lengths in the fourth projection also matter.

## An eight-dimensional linear test for each orientation

Keep the standard old left operators $L_x$ on $\mathbb O$. For imaginary inputs alternativity gives the Clifford relation $L_xL_y+L_yL_x=-2\langle x,y\rangle I$. For a real unit vector $s\in\mathbb O$, identify $V$ isometrically with $s^\perp$ by $x\mapsto L_xs$. This defines the cross product $c_s(a,b)$ through
$$
 L_aL_b s=-\langle a,b\rangle s+ L_{c_s(a,b)}s.
$$
For $s=1$ it is the ordinary one. Conjugation of the $L_x$ by $L_n$ for imaginary unit $n$ gives reflection of $x$ **in the line** through $n$. Thus replacing $s$ by $L_ns$ transports the table by that rotation. Every $s$ arises already by two such operations. Choose an imaginary unit $a$ perpendicular to $\operatorname{Im}s$ and set $b=-a s$. Then $b$ is imaginary unit and $L_a L_b1=s$. Conversely the line reflections generate $SO(7)$, since products of two are also products of two hyperplane reflections. The remaining transported laws have cross products $-c_s$, using $-I$ on $V$. Real and parallel parts are always known.

For an orthonormal query $(a,b)$ with answer $c$, solve the **linear** equation
$$
 (L_aL_b-\sigma L_c)s=0,\qquad\sigma\in\{1,-1\}.
$$
Intersect across the observations before choosing a sign. With the positive convention, $D=-L_cL_aL_b$ is a symmetric involution fixing the true $s$. It commutes with the three operators from $B=\langle a,b,c\rangle$, and anticommutes with all those from $B^\perp$. Its two eigenspaces are therefore
$$
 \langle s\rangle\oplus L_Bs,\qquad L_{B^\perp}s.
$$
In particular a second line of solutions with the same sign exists exactly when the three-planes $B$ have a common nonzero vector. Opposite signs are possible exactly when they have a common normal. For an initially negative law negate all cross answers. The three-planes stay the same. A nontrivial second line changes some future product, since over all possible pairs the intersection and the common normal are both zero. For example choose inputs perpendicular to a proposed common direction and with product perpendicular to it, by avoiding the second vector parallel to its complex partner.

## Why three predetermined probes cannot work

Reduce each useful query to its imaginary two-plane and orthonormalize. Choose a common unit normal $n$ to all three planes, possible since they span at most six dimensions. Regard $\mathbb O$ as $\mathbb C^4$ using $L_n$ as $i$. The three real symmetric matrices
$$
 A_j=-L_n L_{a_j}L_{b_j}
$$
commute with this complex structure and are Hermitian. Their traces are zero by anticommuting with a fourth perpendicular operator. Their expectations on a unit $s$ are precisely $\langle n,c_s(a_j,b_j)\rangle$.

The [three-matrix convexity theorem of Au-Yeung and Poon, recalled on page 3 here](https://arxiv.org/pdf/2611.14543#page=3) puts the common zero of the expectations on a single complex line. The following proof of this instance makes the topology visible.

Start with the trace-one positive matrix $I/4$ satisfying the three constraints. Choose a feasible matrix of least rank. On a support of complex dimension $d$ the Hermitian perturbations form a real space of dimension $d^2$. If the four linear tests including trace leave a nonzero direction, move along it until positivity first becomes singular. The trace condition makes this direction indefinite. Thus $d\le2$. At rank two the trace-one positive matrices on the support form a closed three-ball (write the two diagonal entries as $1/2\pm x$ and the off-diagonal as $y+iz$). The three expectations map this ball invertibly onto an ellipsoid with zero strictly inside. Its boundary consists of the pure lines of a $\mathbb{CP}^1$.

If no pure line gave zero, normalizing the three expectations would give a map to $S^2$ on any $\mathbb{CP}^2$ extending this line. Its restriction to the line has degree $\pm1$ by the ellipsoid description. The pullback of a generator of $H^2(S^2;\mathbb Z)$ would then generate $H^2(\mathbb{CP}^2;\mathbb Z)$, whose square is nonzero (two distinct projective lines meet in one point). This contradicts the zero square on $S^2$. Rank one must suffice.

In this table $n$ is now a common normal to all answers as well as inputs. Reflect $n$. Both laws give the complete transcript, and a later product changes. The proof holds for **arbitrary predetermined real queries**, including unknown transports with no preferred coordinate axes. It uses a normal chosen before the answers. In the [three-call strategy](campaign59_multiply.md) the second and third questions depend on the earlier answers.

## Why the displayed four work

The inputs span $V$, so no common normal exists. Suppose there is a shared direction $n$ of unit length. The operator $Jx=n\times x$ is orthogonal and complex on $n^\perp$. Each associative three-plane through $n$ is invariant under it.

Write $P_i=\langle e_{2i-1},e_{2i}\rangle$ and $a_i=\|\operatorname{proj}_{P_i}n\|$ for the first three queries. In $P_i$ choose $u_i$ along the projection (arbitrary if zero) and $v_i$ perpendicular. For $a_i<1$, $Jv_i$ is parallel to $u_i-a_i n$. Since the $Jv_i$ are orthogonal this forces $a_i a_j=0$ for distinct $i,j$. If one $a_i=1$ this conclusion is immediate. Therefore at least two of the $P_i$ lie in $n^\perp$ and are $J$-invariant, with $J$ acting by a signed quarter turn there.

In the fourth plane the projections of the second vector onto those two $P_i$ must be the same real linear combination of the first projections and their $J$-images. Indeed in an associative three-plane through $n$ the first vector together with its $J$-image and $n$ span the plane, unless the first is parallel to $n$, excluded by its two nonzero projections. The displayed length ratios on the two $P_i$ are distinct. Contradiction. The correct stacked linear system thus has exactly one solution line and the opposite one has none.

## Noise under the fixed experiment

There is even a conservative uniform inverse estimate. Give a law the metric of worst Euclidean cross-product difference over orthonormal pairs and a record the largest such difference on the four normalized probes. For the same orientation write $t=\cos\theta\,s+\sin\theta\,L_n s$. Since $\langle c_s,c_t\rangle=\langle t,Dt\rangle$, each observed distance is
$$
 2|\sin\theta|\,\operatorname{dist}(n,B).
$$
For opposite orientations it is $2\sqrt{\cos^2\theta+\sin^2\theta\,\|\operatorname{proj}_B n\|^2}$. These identities also prove directly that the two ambiguity tests are exact.

Here are explicit loose constants. If every common-normal error were at most $1/10$, then $|n_7|\ge\sqrt{0.97}$ from the first three input planes. The inner product with the normalized last second input would exceed $(\sqrt{0.97}-0.6)/\sqrt{15}$ in magnitude, greater than $1/10$.

For a common-direction error $d=\max_i\operatorname{dist}(n,B_i)$ suppose $d\le10^{-5}$. Write $n=a_i u_i+b_i(u_i\times v_i)+e_i$, $\|e_i\|\le d$. Expanding $Jv_i$ gives
$$
 \|u_i-a_i n+b_iJv_i\|\le3d .
$$
Each approximation $a_i n-b_iJv_i$ has norm at most one. Taking pairwise inner products shows $|a_i a_j|\le6d$, so two planes have $a_i\le\eta=\sqrt{6d}<0.008$. Let $a,b$ now denote the normalized fourth pair, $x=n\cdot a,y=n\cdot b,z=n\cdot(a\times b)$. Then $|x|\le(1+2\eta)/\sqrt3$. Directly $zJa=-y(n-xa)+z^2 b+y e+z(e\times a)$, where $n=xa+yb+z(a\times b)+e$. Thus $(1-x^2)b=zJa+y n-xy a+O(3d)$ with error norm at most $3d$. On each of the two small planes $J e_{2i}$ lies within $2\eta+d+\eta^2+d^2$ of a signed $e_{2i-1}$, by expanding the same cross product in the original axes. Hence
$$
 \left|(1-x^2)i/\sqrt{15}-|z|/\sqrt3\right|
 \le3d+\eta+2\eta+d+\eta^2+d^2 .
$$
The two left targets are separated by at least $(1-(1+2\eta)^2/3)/\sqrt{15}>0.16$, while twice the error is below $0.05$. This excludes that $d$.

It follows that the law distance is at most $10^5$ times the record distance. A closest feasible record exists by compactness, so measured errors at most $\epsilon$ in the four normalized products suffice for worst future product error at most $2\cdot10^5\epsilon$. Multiply by at most 15 for absolute errors in calibrated normalized Pascal actions. The constants are upper bounds. The adaptive count theorem assumes exact access and does not inherit these constants.
