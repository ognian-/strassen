# Triality gives a hexagon and an integral cost for retaining a parameter

[The tame cover and two classes](excursion.md) · [Code](triality.py) · [Numerical certificate](../../../artifacts/campaign57_pilot/gln_triality.json) · [Function-field comparison](langlands.md)

The local system of classes in the split $\mathrm{Spin}_8$ example has three translates under the pinned diagram action. Each has exactly two global parameters. We can make **both** the six-to-three collapse and a transverse six-to-three collapse explicit. Together they give a cycle of length six. A common arithmetic cost problem is then exactly solvable on that cycle.

Everything through §4 is about parameters and specified integral observations. Section 5 uses the forward correspondence of V. Lafforgue. It distinguishes a dimension constraint from the additional input that makes a space nonzero.

## 1. Six parameters and three local systems of classes

Keep the inner-conjugacy convention of [the D₄ example](excursion.md). Denote its first parameter by $\rho$, now understood in the adjoint group. In the split root datum choose simple roots
\[
 e_1-e_2,\quad e_2-e_3,\quad e_3-e_4,\quad e_3+e_4 .
\]
Let $s$ change the sign of the fourth coordinate. On the dual group it is the outer transposition realized by a determinant-minus-one operation on the vector space, up to inner conjugacy. Thus $s\rho$ is the second parameter. Put $t=I-uu^\top/2$, $u=(1,-1,-1,-1)^\top$. This exchanges the first and fourth simple roots. Write $z=ts$. It has order three. The diagram automorphisms preserving a pinning extend these root operations to the group. Use $(k,e)$ as shorthand for the six candidates $z^k s^e \rho$, $0\le k<3$, $0\le e<2$.

Let $X,Y$ be the two based elements in §5 of the example above, from geometric Frobenii at $T=8,16$ respectively. An equivalent experiment uses the two ratios of three marked inert Frobenii at $6,3,7$. Taking representatives as there, their torus coordinates in units of $\pi/4$ are
\[
             x=(2,0,2,2),\qquad y=(0,2,2,-2).
\]
The dual torus of the adjoint group identifies additions of $8\mathbb Z^4$ and the simultaneous addition of $(4,4,4,4)$. On torus elements $z,s$ act by the matrices just given. The operations are well-defined since the periods divided by eight are the weight lattice of D₄. We can compute the detector on rotations in the vector representation of the special orthogonal lift. All detector values descend through the central signs.

Define $c_i(X)=\mathrm{tr}(\mathrm{lift}(z^i X))^2$ and let $E_i(X,Y)=E(z^i X,z^i Y)$ for the mixed Pfaffian coefficient in [§2](excursion.md#keeping-the-arithmetic-of-the-detector). These are regular functions over the characteristic-zero coefficient field. For the excursion convention take $X=g_1g_0^{-1}$ and $Y=g_2g_0^{-1}$, so simultaneous right and left translations are allowed. A $c_i$ alone needs just two legs. The integral structures below are **value lattices of these functions on the six states**, with no assumed integral model of every excursion operator.

| $k,e$ | $(c_0,c_1,c_2)$ | $(E_0,E_1,E_2)/16$ | Column |
|---|---|---|---|
| 0,0 | 4,8,8 | 1,0,−1 | A |
| 0,1 | 4,8,8 | −1,1,0 | B |
| 1,0 | 8,8,4 | 0,−1,1 | C |
| 1,1 | 8,8,4 | 1,0,−1 | A |
| 2,0 | 8,4,8 | −1,1,0 | B |
| 2,1 | 8,4,8 | 0,−1,1 | C |

For a direct verification, $z x=(1,1,3,-1)$, $z y=(3,-1,-1,-1)$. For any two torus vectors $v,w$, put $B_j(v)=2\sin(\pi v_j/4)$. The mixed Pfaffian is
\[
 \sum_{|I|=2}\prod_{j\in I} B_j(v)\prod_{j\notin I} B_j(w).
\]
Subtract the same expression with $(w,v+w)$. Use $2\cos(\pi v_j/4)$ for each trace summand. All evaluations take place in $\mathbb Z[\sqrt2]$. This proves the table with the two unknown signs of the lifts immaterial. The 64 simultaneous choices of representatives of the inert triple give two versions of the table, one obtained by swapping both members within **each** row at once. Each occurs 32 times. Markings must agree across the parameters being compared.

For each $k$ the two candidates are conjugate on **every decomposition group**, by applying $z^k$ to the conjugators of the original example. The $c_i$ already distinguish the three rows at a single good place. The earlier two-class theorem applies to each row by undoing $z^k$, so exactly six global classes occur in these three fibres. The entire vector of $E_i$ alone takes just three values. Its failure is complementary. The six intersections give the cycle
\[
        0\ -\ A\ -\ 1\ -\ C\ -\ 2\ -\ B\ -\ 0 .
\]
Each state is an edge. A pair of observations of different types identifies it. Even allowing **all** places in the individual local experiment cannot replace the marked joint reading.

## 2. A lattice theorem for two partitions

Let $\mathcal O$ be the unital ring of integer-valued tables on the six states **generated** by the six raw readings under integral polynomial operations. Put $A_k=8-c_{-k\bmod3}$. Thus $A_k$ is four times the indicator of row $k$. Each $E_i$ is 16 times a column difference. The lattice generated as a module by $1,A_i,E_j,A_iE_j$ contains $64$ times every edge indicator. Indeed at each row there is an $E_j$ giving zero on one end and $\pm16$ on the other. The claim follows by subtraction and sign. In particular it contains $64$ times every column indicator. Two of the column differences generate the sum-zero plane, and adding $16\cdot1$ gives index three in the scaled column lattice. Since three and four are coprime the extra $64$ multiples give **every** $16$ times a column indicator.

Here is the general calculation. On the edges of a finite connected simple bipartite graph, take the ring generated by $1$, $a$ times left-vertex indicators and $b$ times right-vertex indicators, with $a,b$ positive integers. Multiplication keeps the linear span of these and $ab$ times all edge indicators. Conversely each such edge term is a product. Omit one vertex on each side and take the constant function and all remaining **unscaled** vertex indicators. These extend to a unimodular basis with one additional unit vector per edge outside a spanning tree. To prove this, replace the constant by the omitted left indicator using the others on the left. The restriction to the tree is a reduced incidence matrix, up to signs, of determinant $\pm1$ by leaf elimination. Thus for $l,r$ vertices on the two sides and cycle rank $\beta$ the inclusion has diagonal entries
\[
              1,\qquad a^{[l-1]},\qquad b^{[r-1]},\qquad (ab)^{[\beta]}.
\]
At each prime sort the valuations to obtain Smith factors. For a graph with a cycle the minimum positive universal multiplier for integral table recovery is $ab$. The alternating sum around any simple cycle proves the lower bound directly. A parallel pair of edges would defeat exact recovery outright.

In our example
\[
       \mathrm{Smith}(\mathcal O\hookrightarrow \mathbb Z^6)
           =(1,4,4,16,16,64).
\]
This quantifies the interaction invisible to the two partitions separately. The alternating class is the first integral cycle in this graph. The computation is valid over the displayed observation ring. [All integral regular functions on any number of common markings](integral.md) give the same order. Divided measurements can change it.

## 3. Two readings can attain the same multiplier

Fix polynomial decoding with integral coefficients. For a list of readings define its price as the smallest $m>0$ such that every integer table times $m$ is a polynomial in that list. Infinite price means that two states remain inseparable. This problem asks for arithmetic interpolation on *all six states*. Merely assigning distinct real labels is easier.

Already $4k=A_1+2A_2$ and $E_0$ separate the six states, including after reduction modulo every odd prime. But their polynomial ring has Smith factors $(1,4,16,32,64,512)$. Both variables take three values, so it suffices to use exponents $0,1,2$ in each by their monic cubic equations.

Instead use the two mixed observations
\[
       P=A_1+E_0,\qquad Q=A_2+E_2 .
\]
Their values are $(16,-16,4,20,-16,0)$ and $(-16,0,16,-16,4,20)$ in table order. The six columns $1,Q,P,Q^2,PQ,P^2$ have determinant of magnitude $439\cdot2^{22}$. A cubic matters. Adjoining $Q^3$ gives Smith factors
\[
                  1,4,4,64,64,64.
\]
The [replay](triality.py) checks all determinantal divisors over $\mathbb Z$. The cycle bound from §2 proves that the price of this pair is optimal even among arbitrary lists from $\mathcal O$. The index of the generated module need not be optimal to attain the optimal multiplier.

## 4. One reading costs exactly 1,720,320

For a single integer reading $w$ with distinct values, interpolation of all six individual indicators requires precisely
\[
        m(w)=\operatorname{lcm}_i\,\prod_{j\ne i}|w_i-w_j|.
\]
Reduce any proposed decoder by the monic product of the six linear factors. The leading coefficient of each degree-five Lagrange polynomial requires the displayed divisibility. Those same polynomials attain it.

Every element of $\mathcal O$ is constant modulo four. Translate and divide by four, calling the resulting integers $u_i$. Within each row of the hexagon, the two values are congruent modulo four. Moreover
\[
    \sum_{k=0}^2 (u_{k,1}-u_{k,0})=0\pmod{16}
\]
by the alternating cycle. We need only necessity for the lower bound. If $D=\max u-\min u$, the larger endpoint product is at least $2D(D-1)(D-2)$. Multiply the two endpoint products and use the smallest four values of $x(D-x)$ at distinct integers between the endpoints. For $D\ge11$ this exceeds 1,680. For $5\le D\le10$ there are $\binom{10}{5}=252$ translated sets with minimum zero, six distinct elements and maximum at most ten. Check their 15 pairings and both orientations within each pair. The smallest admissible lcm is 1,680. Dropping the cycle test gives a spurious 240. The normalized values $(0,4,-2,2,-1,3)$ pass the three within-row congruences, but no choice of their pair orientations passes the cycle test.

The reading $2A_1+A_2+E_1$ has values $4(0,4,-2,2,5,-3)$ and normalized endpoint and interior products $240,336,336,240,840,840$. It attains
\[
                     4^5\cdot1{,}680=1{,}720{,}320 .
\]
This establishes an exact one-versus-two reading tradeoff. Over $\mathbb F_3$ and $\mathbb F_5$ at least two recorded scalars are required by cardinality, and the above pair suffices. For each prime at least seven, $64$ times a numbering $0,\ldots,5$ belongs to $\mathcal O$ and suffices. All raw readings are constant modulo two. These finite reductions concern tables. They make no assertion about modular geometric Satake.

## 5. What can be said on the automorphic side

Fix a compact open level hyperspecial on $U$ and stable under the pinned diagram group. One may intersect translates at the four remaining places. Consider the space of cuspidal functions at this level with the first system of spherical classes on $U$. By [V. Lafforgue, Theorem 12.3 and Remark 12.4, pp. 151–152](https://arxiv.org/pdf/1209.5352#page=151), the space splits into generalized excursion summands, with the indicated Satake compatibility. Work over an algebraically closed characteristic-zero coefficient field as in that correspondence. For split simply connected $\mathrm{Spin}_8$ the inner-form index in this construction is trivial and the center is finite. See also [Liu, Set-up 2.1(8–9)](https://jihaoliu.org/pdf/2612.0205.pdf#page=10). The two-class proof bounds the possible summands exactly by the two parameters of row zero. An automorphism is a map with normal image. [Lafforgue, Proposition 12.5, p. 153](https://arxiv.org/pdf/1209.5352#page=153) therefore identifies the two summands by pullback under the pinned transposition, using the inverse pullback as well. Diagram stability keeps the level fixed. Every other row works by the same argument. In particular

* the dimension for **one** spherical system is $2d$ for some integer $d\ge0$,
* the direct sum for all three has dimension $6d$,
* at positive dimension, each of the six summands has an ordinary simultaneous eigenvector by commutativity and finite dimension.

In fact the pinned group permutes the six summands freely and transitively. Its action on the sum is $d$ copies of the regular representation, by transporting a basis from one summand. This counts dimensions of spaces of functions at the stated level. It does not assert six inequivalent automorphic representations. An additional operation on the eigenvectors sees the table above. On generalized eigenvectors nilpotent errors can remain.

**Nonvanishing is separate.** A single cusp occurrence with the first spherical system, together with the forward theorem and the pinned symmetry, suffices to force all six at a suitable common level. This is a stronger use of the symmetry than reading off the eigenvalues from [Liu v2, Theorem 1.3](https://jihaoliu.org/pdf/2612.0205.pdf#page=4), which by itself only specifies Satake. If that manuscript's existence assertion holds, finite centralizer gives this cusp occurrence. For a more direct route in the same manuscript see [Theorem 6.4 and its Steps 5–6](https://jihaoliu.org/pdf/2612.0205.pdf#page=56). They treat the even orthogonal ambiguity by an exchange of the outer nodes, and supply a vector with a nonzero Whittaker coefficient in the specified **generalized** space. On our explicit quotient the standard orthogonal lift already has four inequivalent irreducible two-planes, so that a lift with multiplier one is visible before the analytic descent. The simultaneous eigenvector argument need not preserve the Whittaker value. A single Jordan block with a functional killing its eigenline demonstrates that logical gap.

The mechanism extends. Whenever a pinned automorphism group acts freely and transitively on an entire finite fibre of spherical data, the corresponding fixed-level cuspidal space at stable level is a multiple of that group's regular representation, possibly zero. The statement extends to an orbit of fibres under the same hypothesis on their union. The geometric challenge is proving occurrence. The finite observation problem is determining the fibre, its action and the extra measurements needed to separate it.
