# How to distinguish integral actions with the diagram and curve symmetries

[Comparison with functions](operators.md) · [Triality on the 24 parameters](fibres.md) · [Code](operators.py) · [Record](../../../artifacts/campaign57_pilot/gln_operators.json)

Keep the notation and hypotheses of the [multiplier test](operators.md#3-a-finite-test-for-the-whole-algebra). Take $k$ of characteristic two. Its size, when finite, is $q$. The example is at a place of the **coefficients** over two, on a curve in characteristic 17. The order $R=\mathcal O\mathbf1\oplus V$ has 23 nonconstant generators, counting the two independent row constants. Assume $B\supseteq R$ is stable under the joint diagram and curve action. For $B=B(L)$ it suffices to know that $L$ is stable under the symmetries. Permutations with nonzero scalar factors on the lines induce the same action on the diagonal algebra by conjugation.

## 1. Only two small rank tests

Set $W=V/\pi V$ as the subspace of $R/\pi R$ killed by reduction of the common constant coefficient. This is invariant, including under transport of the omitted third row constant, since $4E_2=4\mathbf1-4E_0-4E_1$. With the bit convention of [the spherical test](operators.md#2-what-can-be-tested-using-only-spherical-data), the triality generator $z$, pinned reflection $s$ and curve symmetry $\iota$ act on labels by
\[
  z(j,\epsilon,x,v)=(j+1,\epsilon,x,v),\quad
  s(j,\epsilon,x,v)=(-j,\epsilon+1,x+v,v),\quad
  \iota(j,\epsilon,x,v)=(j,\epsilon+1,x,v).
\]
Thus $\iota$ acts trivially on $W$. The reflection exchanges $\xi,\zeta$ as well as $\eta\xi,\eta\zeta$, with signs immaterial in $k$. The other four characters, including the row constant, are fixed on a fixed row. The cyclic permutation just moves rows.

Let $P=k^3$ be the row permutation representation, $U\subset P$ the plane of zero coordinate sum, and $T=k[C_2]$ the regular module with $s$ exchanging its two basis vectors and $z$ trivial. In particular $P=k\mathbf1\oplus U$ since 3 is a unit. The representation on $W$ is
\[
   \frac{P\otimes(k^4\oplus T^2)}{k\mathbf1}
        \ \simeq\ (k^3\oplus T^2)\ \oplus\ U^8 .
\]
The line removed on the left identifies the sum of the three row constants with zero. To check the second summand, $U\otimes T\simeq U\oplus U$ via the two embeddings $u\mapsto(u,u)$ and $u\mapsto(zu,z^2u)$. The images are independent because $z+z^2=1$ on $U$ in characteristic two. The plane $U$ is simple over any such $k$. Every nonzero submodule contains a nonzero $s$-fixed vector because $(s-1)^2=0$. The fixed line and its $z$-translate span $U$.

For an explicit test split $W$ with $P_0=1+z+z^2$ and $1-P_0$. This is an idempotent and its complement. The $s$-fixed parts have dimensions **5 and 8**, respectively. Every nonzero invariant kernel contains a nonzero vector in at least one of these two fixed parts. On a lattice, apply the 23 reductions of the operators to form the 13 combinations specified by bases of those parts and flatten the resulting matrices as vectors over $k$. Equality $B(L)=R$ is equivalent to ranks 5 and 8 on the two lists. This uses matrix entries modulo $\pi$. The eigenvalues alone reduce all 23 to zero in the split coordinate lattice. A change to a nonsplit lattice before reduction can be decisive.

## 2. What if only membership is observable?

Suppose a query asks whether a **specified** diagonal tuple preserves the lattice, with a yes or no answer. This is weaker than seeing the matrix on the reduction. One can give the exact worst number of such tests needed to certify $B=R$ among all invariant intermediate orders.

Any intermediate order has an associated invariant subspace
\[
                 D(B)=(R\cap\pi B)/\pi R\ \subseteq W.
\]
Conversely every invariant subspace $D\subseteq W$ occurs. Adjoin to $R$ all $v/\pi$ with $v\in V$ reducing to $D$. This gives an integral ring $B_D$ since $V\subseteq4A$ and $V^2\subseteq4R$. Its quotient by $R$ is precisely $D$ and is killed by $\pi$. This describes only this first layer of intermediate orders, which suffices for detecting **any** strict enlargement.

The minimal nonzero invariant subspaces in $P_0W$ are the lines in its fixed space. In $(1-P_0)W$ they are the copies of $U$. Each is obtained from a line in the $s$-fixed part by adjoining its $z$-translate. Indeed under the decomposition $U^8$ a fixed vector is a tuple of scalar multiples of the same fixed vector in $U$. The generated plane has exactly that one fixed line. Therefore the exact number of membership queries is
\[
             \frac{q^5-1}{q-1}+\frac{q^8-1}{q-1}.
\]
A nonzero representative divided by $\pi$ for each such line suffices. For the lower bound follow the transcript for $B=R$. Two different minimal enlargements intersect in $R$, so each test can exclude at most one. Adaptive choices give the same lower bound. These alternatives are realized even if one requires $A\subseteq L$ and an integral coordinate sum, by taking $L=B_D^\vee$. Over $\mathbf F_2$ this gives **286** tests. Without symmetry the same argument gives $2^{23}-1=8,388,607$. These numbers concern the rational model over the indicated residue field. An actual coefficient field containing all seventeenth roots of unity, for example, has residue degree divisible by eight, since 2 has order eight modulo 17.

**All the minimal invariant enlargements pass all 24 individual price tests.** In $R/\pi R$ the class of $64e_i$ depends just on the row $j$. Its coefficients are zero on the two cheaper characters there and one on each of the six expensive ones. This follows by the inverse Walsh transform with denominator eight. These three classes $w_j$ are independent and span a copy of $P$. If any point's exponent dropped even one step, $D(B)$ would contain one of the classes and therefore all three by symmetry. A minimal nonzero invariant subspace has dimension at most two.

A particularly strong counterexample is the fixed line spanned by $w_0+w_1+w_2$. In addition to preserving all point prices its order agrees with $R$ on every action supported on a proper union of diagram rows, and on every action constant on the nine spherical fibres. Indeed the class has a nonzero coefficient at each $8E_j\eta$. In the first case at least one such coefficient vanishes, and in the second all three vanish. Multiplying any new element by $\pi$ would otherwise yield a representative with the wrong coefficient. This is a joint obstruction surviving every one-row and two-row test. It concerns a change of **integral** structure despite fixed characteristic-zero parameters.

## 3. Counting every first-layer choice

For completeness the generating polynomial by relative length of the invariant intermediate orders killed by $\pi$ modulo $R$ is
\[
 F_{5,2}(t)\sum_{j=0}^8 {8\brack j}_q t^{2j},
 \qquad
 F_{h,b}(t)=
 \sum_{a=0}^b\sum_{c=a}^{h}
 {b\brack a}_q{h-a\brack c-a}_q q^{a(h-c)}t^{a+c}.
\]
The brackets are Gaussian binomial coefficients. On $P_0 W$, $s-1$ squares to zero, has rank $b=2$ and kernel dimension $h=5$. The image of an invariant subspace under $s-1$ has dimension $a$. Its intersection with the ambient kernel has dimension $c$ and contains this image. After these two choices one chooses the graph of a map into a space of dimension $h-c$. On $U^8$ all submodules are $U$ tensored with a subspace of $k^8$. For an elementary proof, the span of $1,z,s,zs$ on $U$ contains the four matrix units. In the basis given by a fixed vector and its $z$-translate these four matrices are independent. This permits recovering the same coefficient subspace from each component.

The orders that lower the point prices correspond to subspaces containing the three-dimensional span of the $w_j$. Their polynomial is
\[
                      t^3 F_{4,2}(t)\sum_{j=0}^7{7\brack j}_q t^{2j}.
\]
Indeed the quotient removes one natural plane and one trivial line. The trivial line is outside the image of $s-1$ on $P_0W$ because it has the nonzero orientation-character coefficient. This gives another way of quantifying the loss when only point prices are measured. The [larger index example](operators.md#4-how-much-the-24-individual-tests-can-miss) also uses higher layers beyond this count.

Over $\mathbf F_2$ the [computation](operators.py) gives **625,798,500** invariant orders in this first layer, including $R$ itself. Of these **618,524,712** keep every individual price. As checks it enumerates all 29,212 subspaces of the seven-dimensional cyclic fixed space, constructs all 286 minimal invariant alternatives, and computes the two ranks on three actual dual lattices in the model.

| Lattice | Colength of its multiplier ring in $\mathbb Z_2^{24}$ | Cost of each point | Two ranks |
|---|---:|---:|---:|
| $R^\vee$ | 100 | 64 | 5, 8 |
| Dual of the order for the line $w_0+w_1+w_2$ | 99 | 64 | 4, 8 |
| $B_*^\vee$ from [the extremal example](operators.md#4-how-much-the-24-individual-tests-can-miss) | 72 | 64 | 2, 2 |

## 4. A difference between two ways of asking about fewer rows

The fixed line in §2 escapes every test **supported** on a proper set of rows. Support means that the action must be zero elsewhere. What if we may choose arbitrary actions on the undisclosed rows, and observe just the **projection** of the whole multiplier ring onto the disclosed rows?

Write $R_j$ for the projection of $R$ to row $j$. It consists of a free constant, a $\chi_1$ coefficient in $4\mathcal O$, and the six other coefficients in $8\mathcal O$. In the product of these three rings, membership in $R$ imposes just one additional rule. The three constant coefficients must be congruent pairwise modulo four. Thus for $B\supseteq R$ it suffices to check equality of the projections onto two pairs of rows joining all three. Each projection checks its two row conditions and one congruence. With symmetry, one pair suffices.

There is an alternative using only individual projections and a spherical intersection. Suppose the three individual projections agree with $R_j$. Each element of $B$ can have all its nonconstant row characters subtracted using $R$. Its remaining row constants give a spherical action in $B$. Therefore $B=R$ if also $B\cap K^9=R\cap K^9$. With symmetry one individual projection suffices in this test. The fixed-line example is visible upon projecting even to one row, since its additional orientation coefficient there has been divided by $\pi$.

Caution is needed with eigenvectors. The projection of $B(L)$ to row $j$ is contained in the multiplier ring of the projected lattice $E_jL$. This inclusion need not be equality. For $L=R^\vee$ the projected lattice is dual to the lattice of **supported** row values in $R$. This follows by testing the dual against vectors supported on that row. The supported values have basis $4,4\chi_1$ and the six other characters times eight. Multiplication by $\chi_1$ preserves this basis up to permutation, so it preserves the projected dual, yet $\chi_1$ is absent from $R_j$. The same distinction between access to an extendable local decision and access to a decision on an isolated part is relevant to the [common-witness problem](boundary.md).
