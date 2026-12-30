# Six projections and a derivative for the Gaussian character tests

[Fixed test problem](conjugate.md) · [Lift and notation](probe_lift.md) · [Cofactor geometry](probe_geometry.md) · [Combining different primes](probe_mixed.md)

Consider two candidates in the [four-direction lift](probe_lift.md). A **primary evaluation** sends every tag to roots of unity of one common prime-power order $p^h$, with the exponents left formal. It includes the trivial evaluation. A **detecting evaluation** has nonzero labelled discrepancy.

Here is the useful intermediate conclusion. For ranks
\[
  (a,b)\in\{(4,3),(3,5),(3,7),(4,5),(4,7),(2,9),(2,11)\},
\]
all four labelled differences vanish at every primary evaluation. This also follows for $(2,b)$ with $b\le7$ from [the stronger geometric result](probe_geometry.md). We will need a separate argument to deduce joint agreement. For instance the multisets $(0,1)$ and $(3,4)$ modulo six agree separately modulo two and three.

## What one detecting evaluation would require

Let $(s_0,s_1,s_2)=(1,X,Z)$ and $(t_0,t_1,t_2)=(1,Y,W)$. Use additive notation for differences of exponent vectors in the first plane $\langle X,Z\rangle$ and the second plane $\langle Y,W\rangle$. Write $A,C=A^\sigma,B,E=B^\sigma$ and the primed letters as in the lift. Apply the involution **before** evaluation. Use the signed maximal minors $v$ and eliminate one of the first inputs from $\Delta=fv$. For example
\[
              (Cv_0-Av_1)E'=(Cv_2-Av_3)B'.
\]
Here cancellation of the specialization of $f$ uses detection. Now project the identity in the torsion-free rational quotient along each indicated line, with $\{i,j,k\}=\{0,1,2\}$.

| Line killed | Product that must vanish |
|---|---|
| $s_i-s_j$ | $(A+s_i C)(B'+t_k E')$ |
| $t_i-t_j$ | $(A+s_k C)(B'+t_i E')$ |

Indeed identifying two $s$ values makes the cofactor vector a multiple of $(s_i t_k,-t_k,-s_i,1)$. Identifying two $t$ values gives $(s_k t_i,-t_i,-s_k,1)$. The proportionality factors are products of surviving differences, nonzero also after reduction modulo any prime. The projected Laurent rings are domains. The same identities hold interchanging primed and unprimed entries.

## At the prime two

Suppose $a\le4$ and $b$ is odd, even beyond the displayed cases. In a 2-primary evaluation each of $B,E,B',E'$ at the exponent identity is a sum of an odd number of roots of 2-power order. It is nonzero by reduction modulo the prime over two. With logarithmic coordinates at that identity put
\[
                    g=\nabla\log(B'/E').
\]
If $B'+t E'$ vanishes after one projection, the identity $B'/E'=-t$ there gives $g\equiv t$ modulo the kernel direction. The derivative of a monomial in these coordinates is its exponent.

In particular the second-plane part of $g$ can equal at most one $t_k$. If an $s$-edge allows the second factor to vanish, it must be opposite that $k$. The only possible $t$-edges then have to be incident to $k$, since their affine lines must contain the same point. With no such $s$-edge, at most two $t$-lines meet and we can still choose a common incident vertex for all allowed $t$-edges. The argument works in the complexified planes as well.

[Rebase](probe_lift.md#the-common-multiplier-and-its-symmetry) at this vertex and name it zero. Thus $A+C$ vanishes after projection along each of $X,Z,Y-W$. It either vanishes identically or has precisely eight terms, alternating on the corners of a box along these three directions. To see the bound, take these axes as part of a basis and fix the fourth coordinate. Each occupied line parallel to one of the axes needs two positions. Each occupied first-coordinate slice therefore needs at least four positions, and there are at least two such slices. At equality the two slices must match pointwise with opposite signs. Iterate inside a slice. This consumes every slot of $A,C$ separately. Apply the same reasoning to $A',C'$ with its own possible base vertex.

### Excluding a box

The box is centred at zero by free reflection. The support of $A$ selects one corner of each antipodal pair. These four corners are either a face or a tetrahedron. To check this, reflect one selected vertex to $000$. The other three choices select one of each weight-one vertex and its complement. Coplanarity through $000$ occurs just for two weight-one vertices and their sum.

We will use the following irreducibility test several times. A Laurent polynomial with nonzero complex coefficients on an affinely independent triangle or tetrahedron is irreducible on every rational grid containing its exponents. Enlarge the grid by independent difference coordinates, remove a monomial and scale the variables. For a triangle apply Eisenstein in $y$ to $1+x^m+y^m$ at a simple linear divisor of $1+x^m$. For a tetrahedron apply it in $z$ to $1+x^m+y^m+z^m$ at the preceding irreducible trinomial. Extra independent directions do not change this. Nonmonomial factors stay nonmonomial under enlargement of the grid. A reflected simplex in these dimensions is no translate, hence the two polynomials are nonassociate.

**Tetrahedron.** Work first with free multiplicities, forgetting tags. From $AB=A'B'$ and $CB=C'B'$ get $AC'=A'C$. Irreducibility and nonassociation give $A\mid A'$. Thus $A'$ spans at least three dimensions, is itself a tetrahedron and agrees with $A$ by irreducibility and the common mean. At the numerical evaluation $A'+s_j C'$ cannot vanish at any test, since its distinct positions cannot coincide with their reflection. Its box must have the same base vertex. Indeed the three possible direction spaces are the first plane plus one of the three different second edge lines, and the tetrahedron spans the full three-space. Both boxes have identical support and alternating coefficients, hence are proportional. The two disjoint halves are known. This makes $(A,C)$ and $(A',C')$ proportional, contradicting [the nonzero determinant](probe_lift.md#the-common-multiplier-and-its-symmetry).

**Face.** Let $m$ be the free centre of $A$ in the rebased coordinates and write $e^u$ for a monomial with exponent $u$. Freely $C=e^{-2m}A$, and the two free label equalities force the same relation for the primed pair. All four positions of $A'$ are distinct. Indeed project the free equality modulo two along each face edge. The projection of $A$ vanishes and $B'$ stays nonzero by odd mass. Therefore $A'$ projects to zero on each edge. Before projection it is nonzero modulo two, since $A,B$ are. The two-axis bound requires all four positions.

Numerically $C/A=-e^{-2m}$ since crossing the normal edge changes sign. If the primed pair has a box, free central symmetry forces it to be a face giving the same signed ratio after undoing its base change. Otherwise $A'+s_jC'=0$. Comparison of distinct supports gives $s_j=e^{2m}$ in our coordinates and the ratio is again the same. Both conclusions contradict independence.

### The two zero rows

Each pair must now have an identically zero first factor at some vertex. Both cannot use the same vertex by independence. Write $A+s_i C=A'+s_j C'=0$ with $i\ne j$. Each remaining first factor at the other's vertex is nonzero, so $B'+t_i E'=B+t_j E=0$. At the remaining vertex $k$,
\[
 (1-s_k/s_i)(1-t_k/t_j)AB
       =(1-s_k/s_j)(1-t_k/t_i)A'B'.
\]
Project along $s_k-s_j$, then separately along $t_k-t_i$. All factors on the left except possibly $A$ survive since $B$ has nonzero augmentation. Thus $A$ vanishes in both projections and, being nonzero, must occupy a rectangle of four distinct slots. Likewise $A'$ occupies a rectangle along $s_k-s_i,t_k-t_j$. The two planes meet trivially. Project the free equality modulo two along the first plane. It kills $A$ and leaves four distinct $A'$ positions and a nonzero $B'$. This is impossible.

We have thus proved the 2-primary conclusion for every $a\le4$ and odd $b$.

## Odd primes

Reduce the six projected identities modulo the prime over $p$, sending each tag to one. In a projected first factor the mass is $2a$, so if $p\nmid a$ the second factor vanishes in every projection and $p\mid b$. Interchange the two inputs when $p\mid a$, since the displayed ranks are coprime. The only necessary interchange at an odd prime is when $a=3$ and $p=3$. The smaller first rank then plays the role of $b$ below.

**Prime second rank.** Now $p=b$. Each projected free $B'+t E'$ of mass $2p$ has at most two locations before reduction, since every positive coefficient is divisible by $p$. There are at most two distinct free $B'$ positions even before projection. A span of dimension at least two would have to be a plane containing all six projection lines. For a line there is an injective projection. A single position is impossible by dimension four of the free product when the other input has rank at most four. In the interchanged case a single position of the original first input is excluded directly by [the collinear argument](probe_geometry.md#the-first-slot-projects-to-one-point).

For two positions $y,z$ the masses are $k,p-k$. Any projection separating them must interchange the two projected positions under reflection about $t/2$, by the complementary nonzero residues and odd $p$. It requires $y+z\equiv t$ modulo the kernel line. At least two of the three $s$-edge projections separate the positions. They impose different second-plane components on $y+z$, impossible.

**Rank nine with first rank two.** Only $p=3$ needs attention. Reduce the free multiplicities of $B'$ to representatives $0,1,2$ and reflect them for $E'$. The combined mass is at most eighteen. At a fixed first-plane position the combined mass is divisible by three, using the projections along $Y$ and $W$ of $B'+E'$. It cannot be three. Those two projections would force all three terms to coincide in both second coordinates. Projecting $B'+Y E'$ along $Y-W$ would then separate the two types, forcing three copies from one side, impossible.

Thus there are at most three occupied first-plane positions, each costing at least six. They are symmetric under negation and therefore collinear through zero. At least two of the three first-plane edge projections separate them. Along those directions no other first-plane positions can cancel, and second-plane coordinates are unchanged. Hence two of $B'+E',B'+Y E',B'+W E'$ vanish already before projection over the field of three elements. Subtraction forces $B'=0$ there. Each original multiplicity is divisible by three, leaving at most three distinct free positions. Their span together with a two-term first factor cannot have dimension four.

This completes primary agreement. [The next step](probe_mixed.md) concerns the pairing of the primary coordinates of an entry. It cannot be replaced by checking one prime at a time.
