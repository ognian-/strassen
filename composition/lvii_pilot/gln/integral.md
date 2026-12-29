# Arbitrarily many legs give exactly the same order on the six parameters

[Cover](excursion.md) · [Triality table](triality.md) · [Integral verification](integral.py) · [Data](../../../artifacts/campaign57_pilot/gln_integral.json) · [Apartment duality](apartments.md)

**The factor 64 survives the whole integral regular-function experiment.** On the six pinned parameters use arbitrarily many common marked Galois elements, all words and all regular functions over $\mathbb Z$ invariant under simultaneous left and right translations. Use the split adjoint Chevalley model of type D₄ for the target. Then the ring of value tables is *exactly* the ring $\mathcal O$ in [the hexagon calculation](triality.md#2-a-lattice-theorem-for-two-partitions). In particular all these tables are integer-valued. In table order $(0,0),(0,1),(1,0),(1,1),(2,0),(2,1)$ they are precisely
\[
 \begin{split}
 v_i&\equiv v_j\pmod4\quad\text{for all }i,j,\\
 d_k&=v_{2k}-v_{2k+1}\equiv0\pmod {16}\quad(0\le k<3),\\
 d_0+d_1+d_2&\equiv0\pmod{64}.
 \end{split}                                                     \tag{1}
\]
This is a statement on that finite orbit. It does not impose an integral structure on the full automorphic space. It uses regular functions defined integrally on the group scheme. Rational interpolation that happens to have integral values at these six points would give all tables.

## 1. Why arbitrary markings still reduce to a pair of torus elements

Use a hyperbolic plane for each pair of opposite weights. Choose coordinates $\operatorname{diag}(z,z^{-1})$ in each plane. A generator of the inversion action interchanges the coordinates of each of the four planes. Call their simultaneous interchange $n$. This matrix is integral, of determinant one, and realizes $-1$ on the torus. It gives the same model over the algebraic closure as the rotations and reflections after a change of basis, choosing the orientation consistently. Every element of the tame quotient is represented by
\[
                        X^aY^b n^e .
\]
Diagram automorphisms preserve the torus and take $n$ to $r n$ for some torus element $r$, because $-1$ is central in the Weyl group. Conjugation by $t$ with $t^2=r^{-1}$ corrects this while leaving both torus inputs unchanged. This choice is required only over the algebraic closure in characteristic zero.

Pull a regular invariant back along the displayed words, treating $X,Y$ as variables in the torus. Its pullback is an **integral** Laurent polynomial with the two weights in
\[
                      \Lambda=\{u\in\mathbb Z^4:\ \textstyle\sum_i u_i\text{ even}\}.
\]
It is invariant under the simultaneous Weyl action. Indeed every Weyl element has a lift normalizing the torus, and the same square-root adjustment makes it commute with $n$. Invariance over the algebraic closure gives coefficient equality in the free integral Laurent basis. This argument also covers the larger permission of mere simultaneous conjugacy invariance. In particular a fourth marked input outside the torus cannot by itself evade the bound. There is no need for a general integral restriction theorem from group invariants to commuting tuples.

For the converse, the six functions already used in the triality table really do have integral models. Use the hyperbolic quadratic form $\sum x_i y_i$, with polarization matrix $J$ consisting of exchange blocks. On special orthogonal lifts take the squared trace and replace the old skew matrix by $Jg-g^\top J$. It is alternating, even in residue characteristic two. Its Pfaffian transforms by the determinant under congruence, which gives the required invariance. The same coefficient of bidegree $(2,2)$ and the same subtraction work. On the torus the off-diagonal entries are $z^{-1}-z$, giving the previous factors $2\sin\theta$ times $-i$ and leaving the degree-four expression unchanged. Even degree in each affected lift makes the functions invariant under the full scalar $\mu_2$ as a group scheme. They therefore descend along the faithfully flat central quotient. Pinned triality acts integrally. See [Conrad, Proposition C.3.8](https://math.stanford.edu/~conrad/papers/luminysga3.pdf#page=323) on the centre and [Theorem 6.1.17](https://math.stanford.edu/~conrad/papers/luminysga3.pdf#page=197) on pinned split groups. Evaluate on ratios to implement simultaneous left and right invariance.

## 2. A direct proof of the lattice bound

An integral Weyl-invariant Laurent polynomial is an integral sum of distinct-weight orbit sums. Consider one such sum with weights $(a,b)\in\Lambda^2$, written as four ordered columns $u_i=(a_i,b_i)$. A Weyl operation permutes the four columns and changes an even number of their signs. Write $s$ for last-coordinate reflection and $z=ts$ for the triality rotation as in the previous calculation, with $t$ the reflection normal to $(1,-1,-1,-1)$. Moving the diagram operation from torus inputs to weights uses its inverse.

On the base pair the four exponents, now in units of $\pi/2$, are
\[
                    L_1=a_1,\quad L_2=b_2,\quad L_3=a_3+b_3,\quad L_4=a_4-b_4
\]
after any assignment of columns. For a fixed assignment of nonzero columns up to sign, summing over the allowed signs gives half the sum or difference of
$\prod(i^{L_j}+i^{-L_j})$ and $\prod(i^{L_j}-i^{-L_j})$. Each product is divisible by 16. With a zero column all signs on nonzero columns are free. For two or more nonzero columns this gives a multiple of four. With only one, its entries are even and summing all four placements gives a multiple of four. These statements apply to every translated nonconstant orbit. The constant orbit contributes 1 everywhere. This proves the first line of (1).

In the difference across $s$ a zero column kills the result. Otherwise write $M$ for the product of factorials of multiplicities of the four columns up to sign. Then
\[
      d_0=\frac1M\sum_{\pi\in S_4}\prod_{j=1}^4
              \left(i^{L_j(u_{\pi(j)})}-i^{-L_j(u_{\pi(j)})}\right).       \tag{2}
\]
Assignments related by permuting equal columns up to sign have equal products. Each surviving product is $\pm16$, so the second line follows, also after rotation.

It remains to prove the extra factor four in the last line. We give details because this is where merely comparing the three pairs would lose information.

* Reduce columns modulo two. Each must be nonzero for a contribution. The counts of $A=10$, $B=01$, $C=11$ are all even by the two root-lattice conditions. To fill slots 3 and 4 one needs $A$ or $B$, and neither can fill both first slots. With two of each $A,B$ the assignments cancel on exchanging the last slots, since only $B$ changes sign there. Thus for $d_0\ne0$ the types must be $A,A,C,C$ or $B,B,C,C$.
* Interchange $a,b$ if needed. This swaps the first two slots and negates the fourth exponent, changing all differences by the same sign. Now $a$ is odd in every column. Slots 1,2 must both receive $C$ and slots 3,4 both $A$. In (2) exchanging the last two never changes the sign. Exchanging the first two preserves the sign exactly when $a_i b_i\bmod4$ is the same at the two $C$ slots. Hence a nonzero difference has magnitude $16\cdot4/M$, with $M=1,2,4$.
* Under $t$ all four parity columns are translated by a common vector $h$ modulo two. Under $ts$ they are translated by $h+u_4$. The rotations $z,z^{-1}$ give those two translations since $s$ itself preserves parity. Exactly one keeps the first coordinate odd. The other gives zero difference. In the retained case the new parity types are again two $A$ and two $C$. The sign consistency at $C$ is preserved. Indeed if $l$ counts the $A$ columns with $b_i=2\bmod4$, then $b\cdot b=2+4l\bmod8$. Also $a\cdot b=2l+\sum_C a_i b_i\bmod4$. Both inner products are preserved, so equality of the two odd residues is preserved. The stabilizer size $M$ is unchanged because the rotations normalize the Weyl group. Thus precisely two differences are nonzero and of equal magnitude whenever any is nonzero.
* For $M=1,2$ their sum is divisible by 64 regardless of signs. For $M=4$ the two repeated pairs up to sign let us choose $\epsilon_i=\pm1$ with $\sum\epsilon_i u_i=0$. Reflection normal to $(\epsilon_i)$ fixes both weights. This reflection belongs to a transposition coset of the extended Weyl group. Indeed it is conjugate to $t$ by diagonal signs, and diagonal signs are Weyl elements or Weyl elements times $s$. The alternating sum over the six diagram operations therefore vanishes by pairing with this transposition. It equals $\sum_k d_k$, as required.

In this argument one may start at any row with nonzero difference, by rotating the weights. This finishes (1). Its congruences have index $4^2\,16^3\,4=2^{18}$, by choosing the three first entries and then the three differences. The order generated by the previous six readings already has that index, proving equality.

## 3. Checks and consequences

As a separate finite proof one can reduce columns modulo 8, since all coordinates in the triality calculation have that period. Choose the 34 pairs up to sign. For each unordered multiset of four with both sums even take both sign orientations unless there is a zero column. This gives 31,494 cases. For completeness, an arbitrary integral tuple reduces to such a lift with the same residues after permutations and even sign changes. Equal or opposite integral columns can be reduced with consistent signs, even for residues equal to their own negatives. In particular the original stabilizer is contained in the stabilizer of the chosen lift after making these choices. Its orbit sum is an integer multiple of the corresponding lift evaluation. The independent replay finds 105 distinct six-entry rows.

There is a trap in the faster computation. Reducing the weights modulo $4\Lambda$ is sufficient to evaluate monomials, but can change the orbit size. The 781 orbits of reduced weight pairs even allow $(-1,-1,1,1,-1,-1)$ if one forgets multiplicities. The script restores the ratio of orbit sizes and checks each distinct resulting table by direct enumeration of unreduced weights.

It follows that the one-reading price $1{,}720{,}320$, the optimal two-reading price $64$, and the Smith factors $(1,4,4,16,16,64)$ of the full order in [the original calculation](triality.md) survive arbitrary integral regular readings on the common markings. Equation (1) also locates the last missing observation. Modulo 16 the members of each row coincide, and individual row splittings past that precision still satisfy a shared cycle relation. [Apartment duality](apartments.md) identifies the functional carrying that relation and generalizes it to larger buildings.
