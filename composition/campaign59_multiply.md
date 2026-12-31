# LIX · Asking about an octonion product before or after the question is known

[First forecast](fiftynine/detune.md) · [Second forecast](fiftynine/triality.md) · [Quarter turn](campaign59_detune.md) · [Four fixed probes](campaign59_fourprobes.md) · [Full tables](fiftynine/multiply.py) · [Evidence](../artifacts/campaign59/multiply.json)

**Three adaptive evaluations or four fixed ones suffice to recover an unknown orthogonal transport of the entire multiplication table. Both counts are sharp.** But if the question is only to reassociate one named product, the other parenthesization already buys the answer. We first made an incorrect forecast of the extra work needed for the latter task.

## What is paid

The subject is a real eight-space with its unit and metric. Identify the orthogonal complement of the unit with $V=\mathbb R^7$. Transport the [historical multiplication](lvi_pilot/transport.py) by an arbitrary element of $O(V)$, fixing the unit. This law stays fixed throughout the experiment. Inputs and outputs are in the same **external** orthonormal coordinates. Scalar arithmetic, inner products, vector combinations and choosing directions are free. The local table is hidden. Counting applications of a known matrix whose entries are already available would be a different experiment.

One paid query gives $\mathcal P_H(u)y$ for one unit imaginary $u$ and one vector $y$, with
$$
 \mathcal P_H(u)=\sum_{j=0}^H b_3(j)L_u^j=a_H I+b_H L_u .
$$
Here $b_3(j)=2/((j+1)(j+2)(j+3))$. Alternativity gives $L_u^2=-I$. By the alternating tails $a_H\ge3/10$ and $1/15\le b_H\le1/12$ for all $H\ge1$. With disclosed height a single query is equivalent to one product $uy$, subtracting the first term and dividing by $b_H$. An additive vector error $\epsilon$ grows by exactly $1/b_H$, between 12 and 15. Height zero observes no product. An unknown pair of coefficients need not be sent separately with a noiseless reply on nonzero $y$. The projection onto $y$ divided by its squared norm gives $a_H$. The perpendicular norm divided by $\|y\|$ gives the positive $b_H$, because $L_u$ is skew and orthogonal. A negative sign convention would require an orientation convention. There is no conditioning singularity as $H$ grows, unlike the [walk at resonance](campaign59_detune.md).

## One parenthesization suffices

For imaginary $u,v,w$ write $P=(uv)w$, $Q=u(vw)$ and $\varphi=\langle uv,w\rangle$. Then
$$
 \operatorname{Re}P=\operatorname{Re}Q=-\varphi,\qquad
 P+Q=-2\varphi+2(\langle u,w\rangle v-\langle u,v\rangle w-\langle v,w\rangle u).
$$
For orthogonal inputs $P,Q$ are conjugate. For general imaginary inputs subtract off real parts of the products, or use trilinearity. The checker verifies the identity on **all 343 basis triples**, including repetitions, in the untransported table. Equivariance proves it in every transported one. Real components can be expanded out separately. This establishes the signed residual $P-Q$, including its direction, from either bracketing. The historical $123,124$ controls give $0,2e_7$. An automorphism moves the second answer to $2g e_7$ if the inputs move. For a general change of coordinates the table must also move.

This accounts for a difference between observing a vector and a price for a program that explicitly uses that vector.

* Supplied $uv$ in the external frame buys $P$ with one further application, using skew symmetry and scaling if necessary. To **derive** $uv$, apply the $u$ instrument once to $v$. With freely selectable axes, asking for $uv$ and both bracketings together takes two calls.
* If only the $u$ and $v$ instruments are available, two calls already give $Q$ and hence both bracketings, without ever naming $uv$. Evaluating this program does not supply $uv$ in general. With $w$ in the quaternionic complement, the output of $Q$ fixes a direction orthogonal to $u,v,w,uv$. Rotate $uv$ in its residual space while fixing $u,v,w,Q$ and transport the table as well. This leaves even the two bracketings unchanged. To preserve the intermediate $vw$ too, fix it in the rotation. The residual space still has dimension at least two. One more $u$ application suffices for the missing direction in that program.
* When all input directions lie in a known associative summand, the signed residual is free. Conversely the following lower bound holds on arbitrary hidden tables already for a **specified orthonormal triple**.

One paid product cannot always determine the signed associator. Reduce a nontrivial query to its imaginary two-plane $D$ by removing real and parallel components. Let $U$ be the three-plane of the requested triple. If $D\subset U$, choose a table with the query product direction perpendicular to $U$. Then the associator is nonzero and perpendicular to the span of $U$ and that direction. Reflect in its orthogonal hyperplane, fixing every queried and requested input and the query output. The signed answer reverses.

Otherwise choose a table making $U$ associative. Let $B$ be the associative imaginary three-plane of the query. It differs from $U$. Rotate the law by $SO(B^\perp)$, fixing that query. The mean of its three-form on a positively oriented orthonormal basis of $U$ is the signed determinant of projection to $B$, of magnitude strictly below one. Indeed all components with one, two or three complementary arguments have zero mean, by sign flips in four dimensions. If every transported $U$ were associative the value would remain one by connectedness and the [Gram identity](campaign56_octonions.md). Thus some transport changes the answer. A vacuous query also fails. This gives the matching lower bound of two.

## Pay before receiving the arguments

Now the user may request **any** later product, with no more table access. A first product on an orthonormal pair $u,v$ gives $r=uv$. Thus $\mathbb H=\langle 1,u,v,r\rangle$ and its multiplication are known. On $C=\mathbb H^\perp$ write $J_h=L_h|_C$ for imaginary $h$ in this quaternion copy. In the [Cayley–Dickson coordinates for a basic triple](https://math.ucr.edu/home/baez/octonions/node14.html) these are right quaternion multiplications. In particular $J_r=-J_uJ_v$.

For the second call take any unit $w\in C$ and find $m=uw$. Complete $w,m$ to an orthonormal basis $w,m,p,q$ of $C$. Then $J_u p=\pm q$ but the sign may still be hidden. For the third call use
$$
 x=(4u+3w)/5,\qquad y=v+p,\qquad
 T=5\operatorname{proj}_{C}(xy)=4J_u p-3J_v w .
$$
The two cross terms are the only complementary contributions. The sign of $\langle T,q\rangle$ fixes $J_up$, with margin at least one, since $\|J_vw\|=1$. Now $J_u$ is known from its two complex planes, $n=J_vw=(4J_up-T)/3$ and $rw=-J_u n$. The ordered basis
$$
 1,u,v,r,w,m,n,-J_u n
$$
exposes the entire Cayley–Dickson table. This is a calculation with vector coordinates. Composition of the real operators remains associative. A first implementation took $p=m$ instead of the next unused axis. The basis check caught it. The retained replay uses exact rational Householder transformations and checks all 64 entries on each of 22 transported examples, across both orientations.

Two adaptive calls never suffice. Their imaginary inputs and outputs span at most six dimensions even if the second choice depends on the first. Reflect a normal direction. This keeps both replies and hence both choices fixed. It changes the product of that normal direction and any perpendicular unit, since their product lies in the reflection hyperplane. This also proves a lower bound for deterministic exact recovery from the Pascal actions.

In the other direction, a recovered table supplies **all** unary pencils, signed reassociations, overlapping calibrated triples and any finite future program on the same law. It does not disclose the element of $O(7)$ used to transport it. The ambiguity is precisely the automorphism group. A transported input-output list and a charge for the actual frame are different disclosures. [The fixed-measurement comparison](campaign59_fourprobes.md) explains the role of topology in the extra call.
