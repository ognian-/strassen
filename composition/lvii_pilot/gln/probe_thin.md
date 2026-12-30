# One character against 15, 21, 25, 35 or 49

[Global Gaussian problem](conjugate.md) · [Lift](probe_lift.md) · [Independent local lists](thin.md) · [Finite checks](probe_cycles.py)

Three fixed readings suffice for these five ranks when conjugation of the lists and their global Hecke origins are imposed. The [two-reading obstruction](conjugate.md#reading-characters-and-choosing-the-probes) gives minimality. The three tests can have finite order. Our proof uses a cyclic sequence of layer costs. Reflection of this sequence by the actual involution is essential.

## A cyclic ambiguity

Use the [four independent formal directions](probe_lift.md). Let $A$ be the single character, $B$ of size $b$ and similarly with primes. Write $P=AB$, $U=A^\sigma/A$. The four products are
\[
                        P,\quad UP,\quad P^\sigma/U,\quad P^\sigma.
\]
Assume nonzero discrepancy. After forgetting torsion the four free equalities of the lift give agreement of $P,P'$ and of $UP,U'P'$. A nonempty finite multiset in a free group has no nontrivial translation symmetry. Thus $U'/U$ has finite order $d$. It is inverted by $\sigma$.

All four labels agree after quotienting by this cyclic subgroup. In that quotient $U=U'$. Evaluate each character of the remaining finite torsion, working over a Laurent domain in the free directions. Of the three factors $1+s_i U$ with $(s_0,s_1,s_2)=(1,X,Z)$ at most one vanishes because the $s_i$ are distinct freely. The other two rows determine $P,P^\sigma/U$ using distinct $t_i$ from $(1,Y,W)$. Apply finite Fourier inversion. Thus $d>1$.

Let $\Lambda=\langle X,Y,Z,W\rangle$ be the free probe lattice inside the whole lifted group. [The cofactor argument](probe_lift.md#the-common-multiplier-and-its-symmetry) applies separately on each $\Lambda$ coset, giving $\Delta=v f$ with integral $f$. Since all minors vanish at the identity, the counts in each label agree separately on every coset. For $P,UP$ this makes the coset counts of $P$ invariant under $U'/U$. Its order is still $d$ modulo the free lattice, so $d$ divides $b$ and is odd.

Choose the generator $h$ of this cyclic subgroup satisfying $h^2=U/U'$, and put $S=h/U$. Both invert under $\sigma$. Modulo $h=1$ the multiplier $f$ vanishes by injectivity of $v_0$ on each lattice coset. Thus
\[
 f=(h-h^{-1})\phi,\qquad
 \phi^\sigma=-XYZW\,\phi\pmod{h\text{-invariants}}.
\]
Indeed $h^2$ generates the group, so $h-h^{-1}$ generates the augmentation ideal and annihilates exactly the invariant part. The sign comes from reversing the labels and inverting $h$. Solving the first two equations gives
\[
 P=a+(Sv_1-h^{-1}v_0)\phi,\qquad
 P'=a+(Sv_1-hv_0)\phi ,
\]
where $a$ is a common signed $h$-invariant. Substitution verifies both differences, leaving an equal residual fixed by $h^2$.

## Horizontal lines and a vertical triangle

Use horizontal variables $X,Z$ and vertical variables $a_*=1/W,b_*=1/Y$. Write $E=\{0,\alpha,\beta\}$ for the vertical exponent triangle of $1,a_*,b_*$. Set $w=YW\phi$ and expand
\[
\begin{aligned}
 P_0=v_0/(YW)&=(Z-X)+a_* Z(X-1)+b_* X(1-Z),\\
 P_1=-v_1/(YW)&=(Z-X)+a_* (X-1)+b_* (1-Z).
\end{aligned}
\]
Denote the three horizontal binomials by $L_0,L_\alpha,L_\beta$ and the extra shifts in $P_0$ by $r_0=1,r_\alpha=Z,r_\beta=X$. Any two binomial directions form a lattice basis.

Choose representatives modulo $\Lambda\times\langle h\rangle$, and index layers of $w$ in each coset by $i\bmod d$. We may subtract a common layer polynomial, absorbing changes in the signed baseline. A position is active when its coefficient varies across layers. In an output coset the layers of $P,P'$ together are
\[
       a_{\rm loc}-S_* P_1 w_i^{\rm in}-P_0 w_j^{\rm out},
               \qquad j=i+\rho\pm1 .                                  \tag{1}
\]
Here the incoming coset is translated by $S$, the shift of representatives is $S_* h^\rho$ with $S_*\in\Lambda$, and the second contribution uses the output coset itself. These pairs form a connected bipartite cycle since steps of two generate the odd cyclic group.

At each vertical point the horizontal coefficient sum of (1) is constant across the cycle since both $P_\nu$ vanish at $X=Z=1$. It is a nonnegative integer, called the cost. The total cost is $c=b/d$. Any point at which one contribution varies costs at least one. Indeed if their sum were constant across edges, connectedness would make both constant separately. At cost one every edge gives a singleton, so any nonzero change is a difference of two monomials with coefficients $1,-1$. Where all varying terms have a common binomial direction, each horizontal line parallel to it has constant mass separately. These constraints use positivity of the actual lists even though the baseline is signed.

## Only one moving coset

Each varying $P_\nu w_i$ activates at least three vertical sites. Over the horizontal fraction field its polygon on any nonzero layer difference is the sum of a polygon and the triangle $E$. Hence $c\ge3$. For the five values of $b$, the possible $(d,c)$ are
\[
               (3,5),(5,3),(3,7),(7,3),(5,5),(5,7),(7,5),(7,7).
\]
In particular $c\le7$, so at most two output cosets can carry variation.

At cost three, each active input to the output coset varies at just one vertical site. Its product must use exactly three vertical vertices, a translate of $nE$ since it is a triangle with $E$ as summand. A trinomial on those corners divisible by a linear form with all three coefficients nonzero must have $n=1$. Substitute for one variable and expand its power in characteristic zero. The three occupied vertices are fixed, so the active vertical site is fixed. With two active inputs their triangles coincide and corresponding binomials are parallel. With one or two inputs each of the three positions costs one and all parallel lines have constant mass separately. Variation of a given input must therefore lie on just one horizontal line in each direction, since multiplication by that binomial is injective on finite Laurent lists and the cycle is connected. The intersection confines the variation to one horizontal monomial.

If two inputs vary, their horizontal monomial ratios at the three sites are $D/r_\nu$ for one monomial $D$, up to reversing all ratios. The differing binomial pairs must lie on the same line at each site. This forces $D$ a power of $Z/X$, $D/Z$ a power of $X$ and $D/X$ a power of $Z$. The last two give $D=XZ$, impossible. If there were two active input cosets their translates by $S$ would have to be those same two, so each output would have two active inputs and one would cost at most three. This excludes two active input cosets.

The unique active coset is stable under the reflected involution because $w^\sigma=-XZ a_*b_* w$ modulo invariants. It reflects exponents by $m\mapsto m_*-m$ and the clock by $i\mapsto i_*-i$. Use oddness to centre the clock and subtract the middle layer. Thus
\[
                         w_{-i}=-\mathrm{Ref}(w_i).                    \tag{2}
\]
If $S$ translates the coset off itself one output costs three. Its sole active input varies at one monomial by the preceding argument. Its integral coefficient sequence satisfies $u_i=-u_{-i}$ and, if nonconstant, has range at least two. This cannot yield singletons at the three sites. Hence $S=S_* h^\rho$ and both terms in (1) use the same $w$. Write $s$ for the vertical shift of $S_*$ and $R$ for its horizontal monomial.

**Changing the initial row.** We may permute the tests by $\tau$, putting row $k$ first. Divide the ratios by $s_k,t_k$ and absorb their base twists $\xi_k,\eta_k$ into both candidates as in [the lift](probe_lift.md#the-common-multiplier-and-its-symmetry). If necessary adjoin formal half shifts for those twists, so $\xi_k^\sigma/\xi_k=s_k$ and likewise on the other axis. With $D=\operatorname{diag}(1,s_k,t_k,s_kt_k)$ the new row matrix is the permuted old one times $D^{-1}$. Thus $v'=\operatorname{sgn}(\tau)(s_kt_k)^{-2}Dv$, the label difference is multiplied by $\xi_k\eta_kD$, and
\[
                w'=\operatorname{sgn}(\tau)\xi_k\eta_k s_k^2 w/t_k
                       \pmod{h\text{-invariants}}.
\]
The active set is translated up to sign, $h$ stays fixed, $S$ changes to $S/s_k$, and each ratio basis changes unimodularly. The vertical triangle translates by minus the corresponding corner. This justifies both normalizations used below.

## A single position with offset

At a vertical vertex where both terms in (1) use the same horizontal array $f_i$ and binomial $L$, we have
\[
           C-L(D f_i+D' f_j),\qquad j=i+\rho\pm1                      \tag{3}
\]
for horizontal monomials $D,D'$. The following lower bounds include the effect of $\rho$.

* If the displacement $D/D'$ is transverse to $L$, then $k$ active horizontal lines parallel to $L$ cost at least $k+1$, by taking their union with a nonzero translate.
* For zero displacement each active line costs at least one.
* For a nonzero parallel displacement each active line costs at least two.

For the last assertion work on a hypothetical cost-one line in a primitive coordinate $t$ with $L=1-t$ and $D/D'=t^n$, $n\ne0$, absorbing fixed monomials and a common sign. Put $u_i=f_i(1)$ on that line. The first exponent moment of a singleton equals its exponent, here a constant plus or minus $u_i+u_j$ with the same sign on both. A nonzero change of $f_{k-1}$ to $f_{k+1}$ requires $\Delta_k=u_{k+1}-u_{k-1}\ne0$ since the resulting singletons differ. Some such change occurs by connectedness. Make it once in the first slot and once in the second, holding the other slot fixed at $k+\rho$ and $k-\rho$ respectively. The two differences of singletons are translates by $n$. The signs determine the two endpoints individually, so
\[
      u_{k+\rho}-u_{k-\rho}=D_0\quad\text{on the support of }\Delta
\]
for a fixed nonzero signed $D_0$. Yet $\sum\Delta_k=0$.

Up to sign $\rho=0,1,2$ or $3$. Zero is impossible and one would give every nonzero $\Delta_k$ the same value. For two, $\Delta_{k-1}+\Delta_{k+1}=D_0$ on the support. Every proper path of support has length two or three and sum $2D_0$. The endpoint forces its neighbor to be $D_0$, and a fourth entry would be zero. For three use the step-two cycle and $\Delta_{k-2}+\Delta_k+\Delta_{k+2}=D_0$. Each proper path has length at most two and sum $D_0$ by subtracting its first two equations. Full support contradicts summation in either case, and so does a union of proper paths.

## Reducing the vertical shape

Let $Q$ be the hull of all active vertical sites of $w$, centrally symmetric by (2). Every vertex of $H=Q+E$ occurs actively in $P_0 w$ by unique exposed decomposition and binomial injectivity. Likewise the vertices of $H+s$ occur in the other term. A site with one decomposition as an active point plus a corner survives in both products before translating. A site with just two decompositions cannot vanish in both, since the determinant on the two varying arrays is $L_i L_j(r_i-r_j)\ne0$.

Write $n$ for the vertex count of $H$. If $s\ne0$, at most two vertices of $H$ coincide with vertices of $H+s$. Each coincidence spans a full chord between vertices with fixed direction and length. Chord length is concave as a function of transverse level. Three such levels of equal length would force a constant interval with both boundary graphs affine there, excluding a middle vertex. Thus $2n-2\le7$ and $n\le4$.

If $s=0$, a vertex contributed by corner $\nu$ costs at least two by (3) unless $R=r_\nu$. At most one corner is exceptional. In that case normalize it to corner zero, giving $R=1$. For $n\ge5$ at least three vertices must come from the two nonexceptional corners combined. Indeed the outward edge normals of the sum are the union of those of the summands, counting a segment by its two opposite normals. If both nonexceptional corners stayed unsplit, every new normal would lie strictly inside the negative quadrant at corner zero. Its opposite must then be an existing triangle normal in the positive quadrant. Only one such direction exists. Thus $n\ge5$ would cost at least eight here too.

The only possibilities for $Q$ are a point or a segment parallel to an edge of $E$. A two-dimensional centrally symmetric polygon has at least two opposite pairs of normals, each contributing at least one new normal beyond those of the triangle. A segment parallel to no edge contributes two.

### A point and $s=0$

There is a single horizontal array $f_i$. A nonexceptional site costing two confines the variation to a single line parallel to its binomial by (3). If two nonexceptional sites cost two, the variation is thus at one monomial. This happens in particular when all three sites are nonexceptional since the total is at most seven. A single varying monomial has integral range at least two by (2). Any transverse position then costs at least four on its two separate lines. There is at least one such position by the incompatible three line conditions above, so this cannot work when all are nonexceptional. When $R=1$ the two nonexceptional sites are both transverse and a single monomial also fails.

Take $R=1$. If a nonexceptional site costs two, say $\alpha$, all active monomials lie on one line parallel to $X-1$. If their number is $l\ge2$, the unshifted site costs at least $l$ by projection onto lines of $Z-X$, and $\beta$ costs at least $l+1$. Thus $l=2$ and the costs must be $2,2,3$. The monomials must differ by $X$ for the two sets of lines at $\beta$ to have union of size three. Up to translation and a common layer subtraction, (2) gives $f_i=u_i-Xu_{-i}$. On the shared middle line at $\beta$, a fixed binomial has varying coefficient $u_j-u_{-i}$ up to sign and shift. The edge map $(i,j)\mapsto(-j,-i)$ negates this coefficient and preserves the edge rule even with offset $\rho$. The coefficient is nonconstant by connectedness. Its integral range is at least two, so this site costs at least four.

The last possibility has costs $1,3,3$. The unshifted site confines the array to a line parallel to $Z/X$. Each transverse site costs at least the number of active monomials plus one. Thus there are two monomials differing by $r=Z/X$ up to inversion, or there would be four lines at a transverse site. Write $f_i=u_i-r u_{-i}$. An exclusive line at a transverse site costs one, so $u_i$ has range one and can be made binary by subtracting a constant. Set $t=u_i+u_j$, $t^*=u_{-i}+u_{-j}$. At the unshifted position (1) varies by
\[
                           X(1-r)(t-r t^*).
\]
Its minimum cost is $\max(t+t^*)-2\min t$ by covering each negative coefficient separately. The two middle lines at $\alpha,\beta$ vary by translates of
\[
             (1-X)(u_j-X^{-1}u_{-i}),\qquad
             (Z-1)(u_i-Zu_{-j}).
\]
Each costs one. Expanding the first gives coefficients $u_j+u_{-i},-u_j,-u_{-i}$, hence $u_j,u_{-i}$ cannot both vanish on an edge. Likewise for $u_i,u_{-j}$.

Averaging and odd $d$ force strictly more than half the bits to be one. Some $t=2$. For the unshifted cost to be one requires $\min t=1$ and $\max(t+t^*)=3$. The zero set and its reflection are each independent in the undirected graph of edges $j=i+\rho\pm1$. The two middle-line exclusions make their union independent, while $\max(t+t^*)=3$ makes it a vertex cover. This would bipartition a graph containing an odd cycle, since one step is nonzero and has odd order.

### A point and $s\ne0$

A triangle and its nonzero translate share at most one vertex. With no overlap there are two contributions per direction. A single varying monomial costs at least two at each position by (2). For two distinct monomials at least two directions require two separate lines, also exceeding seven.

With one overlap the four exclusive positions count the three directions with multiplicities $1,1,2$. A single monomial again fails by (2). Two distinct monomials must differ along the repeated direction or the exclusive positions alone cost at least seven. The two other directions then count each monomial separately, so only two remain and the overlap must cost exactly one. Write $f_i=u_i-r u_{-i}$ with $r$ along the repeated direction. The two transverse exclusive positions each cost two, giving binary $u_i$ as above.

In the overlap the binomial directions are independent, say $L$ on $f_j$ and $L'$ on $f_i$. Project modulo $L$ so only $L'f_i$ varies. Up to a unit $L'$ becomes $1-t$ and $r$ becomes $t^k$ for $k\ne0$. Both states $(u_i,u_{-i})=00,11$ cannot occur since their difference gives $(1-t)(1-t^k)$ of coefficient norm four. The states $10,01$ must occur together by reflection and nonconstancy. Their difference $(1-t)(1+t^k)$ forces $|k|=1$. Complement all bits if needed to exclude $11$. This changes only a common sign of the variable part. The nonempty sets $E_+=\{i:u_i=1\}$ and $E_-=-E_+$ are disjoint.

In the step-two cycle a transition directly between $10,01$ is impossible. Holding $i$ fixed and varying $j$ by two would give the difference $L(1+r)$ of norm four before projection, because $r$ is transverse. Hence at least two gaps separate $E_+,E_-$ around the cycle and $|E_+|\le(d-2)/2$. Let $D=\{k:u_{k+1}\ne u_{k-1}\}$. Each transition in $D$ is between $00,10$. For $j=k\pm1$ hold $i=k-\rho$ fixed. The two singletons must occupy the endpoints of the same $L$ segment for every $k\in D$, since just the first bit of $f_j$ changes. Their common projected position modulo $L$ forces $a_{k-\rho}$ constant for $k\in D$, where $a_i=u_i-u_{-i}$, by taking the first exponent moment of the projected singleton.

The reflected transition at $-k$ uses that segment translated by $r$. So $a_{-k-\rho}=-a_{k+\rho}$ is also constant and the two constants differ in absolute distance by one. One of $D-\rho,D+\rho$ thus lies entirely in $E_+$ or $E_-$. Since $|D|$ is positive even and $d\le7$, this requires $d=7$ and $|D|=|E_+|=2$. Then $E_+$ consists of two consecutive indices of the step-two cycle. Its boundary midpoints $D$ differ by four whereas the two indices in $E_+$ or $E_-$ differ by two, impossible modulo seven.

### A segment and $s=0$

There are four vertices. With no exceptional corner they cost eight. Normalize the exceptional corner to zero. If the segment is parallel to an edge meeting zero, just one vertex is contributed by zero. The vertices cost at least seven. The segment endpoints along the parallel edge give at least one further nonvertex site with one or two decompositions. It is active in one term by the determinant observation.

Thus the segment is parallel to $\alpha-\beta$. Place its active vertical sites in $0,\ldots,k$ along that direction, with both endpoints occupied. Say $l\ge2$ sites are active. The bottom row, contributed by corner zero, costs at least $l$. The top row, contributed by $\alpha,\beta$, has at least $l+1$ sites since it includes a finite set and its unit translate. Each has at most two contributing corners. Every site is active, and the endpoints cost at least two by (3). Thus $c\ge2l+3$. To avoid eight we need $l=2,k=1$ and equality. The bottom sites and interior top site are singletons and the top endpoints cost two.

The two endpoint horizontal arrays then vary at only one monomial each. A bottom singleton confines each to a line parallel to $Z/X$ and a top endpoint of cost two confines it to the independent direction of its binomial. After translation write them as $u_i,-r u_{-i}$ for a horizontal monomial $r$. Each exclusive line at an endpoint forces binary $u_i$ up to a common constant. The bottom singleton forces $u_i+u_j$ to have range one. Complement bits if necessary so the set $E_+$ of ones is independent in the undirected graph with steps $\pm(\rho\pm1)$. The interior top singleton is
\[
 a_{\rm mid}+\epsilon\big((1-X)(u_i+Z u_j)+r(1-Z)(u_{-i}+X u_{-j})\big),
 \qquad \epsilon\in\{1,-1\}.                                     \tag{4}
\]

A loop precludes nonempty independence. At $\rho=0$, a change of $u$ from $k-1$ to $k+1$ with $u_{-k+1}=u_{-k-1}$ would produce a difference of two singletons along $1-X$ when $i$ changes, and along its translate $Z(1-X)$ when $j$ changes. Both transitions use the same fixed neighbor $k$. Their transverse positions must coincide since the first exponent moment in the $Z$ direction depends only on $u_{-i}+u_{-j}$. Translation by $Z$ contradicts this. Hence every change also changes the reflected bit. The exclusive-or of $u_i,u_{-i}$ is constant along the step-two cycle and equals zero at zero. Thus both bits always change in the same direction. Two singleton transitions, once changing $i$ and once $j$, would then require both $(1-X)+r(1-Z)$ and $Z(1-X)+rX(1-Z)$ to have norm two. Cancellation in the first requires $r=Z^{-1}$ or $X$, and in the second $r=X^{-1}$ or $Z$. These sets are disjoint.

In the remaining offsets the graph has four distinct neighbors per vertex. For $d=5$ it is complete and for $d=7$ its complement is a seven-cycle. Thus $|E_+|\le2$ and the complement of $E_+\cup(-E_+)$ has at least three vertices, including two adjacent vertices. Therefore $a_{\rm mid}$ is itself a singleton. If some vertex lies in $E_+\cap(-E_+)$, all its neighbors are outside both sets. Using it in both slot positions in turn gives the same two impossible norm-two conditions. Hence $E_+$ and $-E_+$ are disjoint. There is an edge with $i\in E_+$ and $j$ outside both. Otherwise both translates $E_++\rho\pm1$ would equal $-E_+$ by their cardinalities, contradicting invariance under translation by two. Likewise there is an edge with $j\in E_+$ and $i$ outside both. The two singletons in (4) then require the same baseline singleton to absorb the negative endpoint of $\epsilon(1-X)$ and also its translate by $Z$, impossible.

### A segment and $s\ne0$

Permute the tests to put the segment parallel to $\alpha-\beta$ again. The four extreme positions are at $0,k$ on the bottom and $0,k+1$ on the top, $k\ge1$. The two polygons now share at most one vertex. A shift to the other row can match at most one endpoint because their lengths differ, and a shift within the rows must have magnitude $k$ or $k+1$ to match a vertex. Thus exactly seven distinct vertices are needed and every one costs one.

At an extreme site hold the other slot fixed, cancelling any extra contribution. Each nonzero step-two difference of the input array times its endpoint binomial must be a difference of two singletons. Therefore that input difference lies on a single line parallel to the binomial. The same input site also contributes a bottom extreme with a different binomial. Applying this to the **same difference** fixes it to a single monomial of coefficient $\pm1$. In particular no top term from that endpoint can be cancelled by its neighbor at the next position. Such cancellation would make the opposite binomial divide this monomial times the first binomial. This is impossible for independent directions. The argument applies to either polynomial before or after translation.

If $s$ is transverse, one top row lies wholly outside the other polygon, supplying an eighth site. For a shift within the rows orient the shift positively by interchanging $\alpha,\beta$ if necessary. The extra position $1$ in the first top row must now be one of $0,k+1,|s|,|s|+k+1$, so $|s|=k=1$. Both input sites have unshared exterior vertices where there is no opposite contribution, on the outside bottom row ends. Thus on each site the entire varying array is confined to a single line parallel to $Z/X$. At the corresponding outside top end it is confined to the other direction. After translation the arrays are $u_i$ and $-r u_{-i}$, and $u_i$ is binary by the exterior singleton. Write $S_*=R\,a_*/b_*$.

At the shared bottom position the variable part is $(Z-X)(r u_{-j}-R u_i)$. At top position $1$ it is
\[
          -Z(X-1)u_j+X(1-Z)r u_{-j}-R(1-Z)u_i.
\]
At $X=1$ the two variable parts are exact negatives of one another. Each projected list has one entry and their sum is constant, so each can assume at most two values. But $(u_i,u_{-j})$ takes the states $10,01$ by reversal of the edge and connectedness, and at least one of $00,11$ by connectedness as well. The three polynomials $r u_{-j}-R u_i$ remain distinct after $X=1$ even if the positive monomials $r,R$ coincide. This gives three distinct projected lists and the last contradiction.

All possibilities of cost at most seven for these five ranks have been excluded. The [finite checks](probe_cycles.py) test the short-cycle reductions independently. The argument uses the full cofinite observation model in [the main calculation](conjugate.md).
