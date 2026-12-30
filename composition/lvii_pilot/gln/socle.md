# The wire bound over a ring of truncated polynomials

[Measurement rule](menus.md) · [Failure with two primes](norms.md) · [Arithmetic checks](socle.py) · [Record](../../../artifacts/campaign57_pilot/gln_socle.json)

The [global disjointness argument](menus.md#the-global-argument) has a specific representation-theoretic requirement. Let $R=\mathbb F_q[t]/t^L$ with $q$ a power of $p$. We need a group homomorphism
\[
  \rho:G\longrightarrow GL_n(R),\qquad
  t^{L-1}R^n\subset (\rho(g)-I)R^n\quad(g\ne 1).
\]
Right multiplication by a unit then handles every difference of two group elements. A sufficient condition is that the first nonzero coefficient of each difference from $I$ be an invertible matrix. There is room for singular leading coefficients too.

When the requirement holds, any $S$ input entries in any number of slots admit **exactly $S+1$ choices** as the smallest menu for disjoint decoding after one unmarked observation. The proof uses the dimension of the kernel of multiplication by $t$. Reducing the matrices modulo $t$ can erase the entire argument. This is a concrete contribution of the [Theory 150 calculation](../../campaign14_wires.md) to the study of lost conjugation labels. In the other direction, the examples below supply tests for wire certificates in which some channels vanish to different orders. The hypotheses on the input class and on observing a cofinite split set matter throughout.

## Scalar, quaternionic and dihedral examples

**Abelian.** Let the $p$-primary part be a product of cyclic groups of orders $p^{b_i}$, with maximum $p^E$. Put $L=p^E$ and send the generators to
\[
                   1+\lambda_i t^{p^{E-b_i}}.
\]
Choose a finite extension large enough that the $\lambda_i^{p^{b_i}}$ are linearly independent over $\mathbb F_p$. Frobenius shows that the individual orders are correct. In a product of order $p^e>1$ before mapping, the factors of highest order contribute at degree $p^{E-e}$. Raising the coefficient to $p^e$ gives a nontrivial linear combination of the chosen independent scalars. No cancellation occurs. A cyclic component of order prime to $p$ can be sent faithfully into the same field of constants after enlargement. This proves the claim for every finite abelian group with at most one noncyclic Sylow subgroup. With no $p$-part take $L=1$.

**Quaternion group.** Over $\mathbb F_5$ take
\[
 i=\begin{pmatrix}2&0\\0&-2\end{pmatrix},\qquad
 j=\begin{pmatrix}0&1\\-1&0\end{pmatrix}.
\]
Both square to $-I$ and $ij=-ji$. The central element $-I$ has no nonzero fixed vector, and every element of order four squares to it.

**Dihedral group of order eight.** Take $R=\mathbb F_2[t]/t^3$, $M=E_{21}$, $D=E_{12}$, $A=I+M$. Put
\[
  g=I+tA,\qquad h=I+tD+t^2M.
\]
Then $g^2=(1+t^2)I$, $h^2=I$, $hgh^{-1}=g^{-1}$. These give eight distinct matrices. Nonidentity rotations have invertible first nonzero coefficient. For reflections consider $h-I$ and $gh-I$. They equal $tD+t^2M$ and $t(A+D)+t^2(M+AD)$ respectively. The two other possibilities add $t^2 I$ to these. After extracting $t$, each of the four determinants equals $t\bmod t^2$. Multiplication by the adjugate therefore puts every vector in $t^2 R^2$ in the image of the original difference. The leading matrices have rank one. This completes the cases of order eight.

## A class of Lie groups in positive characteristic

Start with a finite-dimensional nilpotent Lie algebra $\mathfrak g$ over $\mathbb F_p$ of class $c<p$. Give its underlying set the truncated Baker–Campbell–Hausdorff law. For context on this range see [Lazard correspondence, Theorem 3.1](https://people.math.wisc.edu/~norizuki/localextension.pdf#page=4). We only use the truncated law. Exponential and logarithm through degree $c$ have invertible denominators and are inverse in an associative ideal whose $(c+1)$st power vanishes.

Choose a basis $e_i$ adapted to the lower central filtration, with weights $d_i$ from $1$ to $c$. Write $E_i=t^{-d_i}e_i$ over Laurent polynomials. Because brackets land in weights at least the sum of the two weights, every new structure coefficient has nonnegative degree $d_k-d_i-d_j$. The polynomial span is a Lie algebra. Reduce its coefficients to $R=\mathbb F_q[t]/t^{c+1}$. The Jacobi identity and the class bound survive. The map $e_i\mapsto t^{d_i}E_i$ is injective over the prime field and respects brackets.

Use the enveloping algebra of the free $R$-module with basis $E_i$. The ordered monomials form a basis by [Poincaré–Birkhoff–Witt over a commutative base](https://www.cip.ifi.lmu.de/~grinberg/algebra/pbw.pdf#page=101). Concretely, sort an inverted adjacent pair by swapping it and adding its bracket. This terminates by length and then inversion number. Disjoint swaps commute. The two reductions of a decreasing triple differ, after the shorter reductions, by the Jacobi identity. Thus the sorted words are independent even over this ring.

Each $E_i^p$ is central since its commutator on generators is the iterated adjoint of order $p$, which vanishes. The ordered basis makes the algebra free over the polynomial algebra in these central powers with basis the words having all exponents below $p$. Specialize $E_i^p=\lambda_i^p$ for linearly independent $\lambda_i$ over $\mathbb F_p$ in a sufficiently large $\mathbb F_q$. This leaves a free $R$-module of rank $p^{\dim\mathfrak g}$.

For Lie elements $A,B$ the derivative with respect to a central variable $u$ satisfies
\[
   \frac{d}{du}(A+uB)^p
    =\sum_{j=0}^{p-1}(A+uB)^j B(A+uB)^{p-1-j}
    =\operatorname{ad}_{A+uB}^{p-1}(B)=0.
\]
The middle equality follows from the binomial coefficients modulo $p$, the last from the class bound. Only degrees zero and $p$ can remain. Thus a nonzero prime-field combination of the $E_i$ has nonzero scalar $p$th power and is a unit. For a nonzero element in the image of $\mathfrak g$, extract its lowest power of $t$. The remaining element reduces to such a unit, so is itself invertible. Exponentiating and acting by left multiplication now gives the requisite group representation. The first nonconstant coefficient survives exponentiation.

**A small matrix model.** For the Heisenberg group with $(a,b,w)(a',b',w')=(a+a',b+b',w+w'+(ab'-ba')/2)$ and $p$ odd, use $\mathbb F_{p^2}[x]/x^p$. Set $D=d/dx$, $M=x\cdot$, choose $\gamma\notin\mathbb F_p$, and put $A=aD+bM+(a+b\gamma)I$. Since $[D,M]=I$ and the triple commutators vanish, $(aD+bM)^p=0$ by the derivative argument. The matrix
\[
                  I+t A+t^2(A^2/2+wI)\pmod {t^3}
\]
has the desired multiplication law and unit leading differences. The two depths are detected separately. The check at $p=3$ uses all 729 products.

## Odd prime powers with central commutators

For a finite $p$-group of class at most two and $p$ odd, the same observation count holds **without a bound on the exponent**. Here is a construction over a longer ring. It allows cyclic summands of different lengths and commutators of high order.

Use $[g,h]=ghg^{-1}h^{-1}$. On the set of $G$ define an additive group $B$ by $g+h=gh[g,h]^{-1/2}$. The square root is unique in the odd cyclic commutator group generated by this element. All commutators are central. Bilinearity of the commutator in the product variables gives the same three correction factors in either association of a sum of three. Reversing the order of two factors cancels the change in the correction. This proves that $B$ is abelian, with integer multiples equal to powers. The natural map to $A=G/Z(G)$ is additive and the commutator factors as an alternating bilinear map from $A\times A$.

Let $p^E$ be at least the exponent. Set $N=4p^E$, $L=N+1$ and $c=5/4$. Choose multiplicative characters of additive groups
\[
           \lambda:B\longrightarrow 1+tR,\qquad
           \theta:A\longrightarrow 1+tR
\]
whose differences from one on elements of order $p^e>1$ have depths $pN/p^e$ and $cN/p^e$, respectively. Indeed send the cyclic generators of order $p^b$ to $1+\alpha t^{aN/p^b}$ with $a=p$ or $c$, using a separate coefficient for each generator. The exponents are integers, each generator has exactly its specified order since $aN>N$ and $aN/p\le N$, and the independence argument for the scalar case applies. The two sets of depths are disjoint.

Choose cyclic coordinates on $A$ with generators $e_i$. For each pair $i<j$ form $Q=\lambda([e_i,e_j])$ with any lifts. Omit a trivial $Q$. Otherwise let its order be $p^f$ and write $2m=pN/p^f$. On the free $R$-module $R[x]/x^{p^f}$ let
\[
 U\text{ multiply by }1+t^m x,\qquad
 V\text{ substitute } Qx+b,\qquad t^m b=Q-1.
\]
Choose $b$ of depth $m$. The substitution respects the relation since $mp^f=pN/2>N$. Both operators are identity modulo $t^m$ and have $p^f$th power identity, using the binomial theorem on their differences from identity. Direct substitution gives $VU=QUV$.

For $a\in A$ take the tensor product of the pair operators
\[
                 P_{ij}(a)=Q^{-a_i a_j/2}V^{a_i}U^{a_j}.
\]
Exponents are well-defined since $p^f$ divides both cyclic orders. Multiplying two such matrices yields the matrix for the sum times $Q^{(a_i b_j-a_j b_i)/2}$ where $b_i,b_j$ now denote coordinates of the second input. Therefore $P(a)=\bigotimes P_{ij}(a)$ has multiplier $\lambda([g,h])^{1/2}$ when $a=\bar g$ and the other input is $\bar h$. The formula
\[
                 \rho(g)=\lambda(g)\theta(\bar g)P(\bar g)
\]
is an ordinary group representation, since $gh$ equals $g+h+[g,h]^{1/2}$ in $B$.

If $\bar g$ has order $p^e>1$, its relevant coordinate exponents modulo $p^f$ are divisible by $p^{\max(f-e,0)}$. The first possible depth of any matrix correction, including the scalar half-power, is at least
\[
             mp^{\max(f-e,0)}\ \ge\ (p/2)N/p^e\ >\ cN/p^e.
\]
Consequently the first nonzero coefficient always comes from one of the two scalar characters. On a nonidentity central element only $\lambda$ remains. This proves the claimed representation. The [test](socle.py) also checks an order-$27$ example with elements of order nine and a nontrivial commutator.

## Closure and limits

For two groups with invertible first differences in the same characteristic and representations congruent to identity modulo $t$, substitute $t^N$ and $\alpha t^M$ in representations of lengths $M,N$ respectively, then tensor over length $MN$. A tie of leading positive degrees gives a matrix of the form $C\otimes I+\alpha^j I\otimes D$, whose determinant polynomial has nonzero constant term. After a finite extension avoid all forbidden values and zero. One can instead tensor a representation congruent to the identity with a constant fixed-point-free field representation in the same characteristic. A nonidentity element of the constant factor gives an invertible difference modulo $t$.

These constructions are sufficient for the stated count. The group structure can genuinely change it. The [two-prime calculation](norms.md) shows that in degree 36 the count can even depend on how the same six input entries are assigned to two slots. None of these matrix constructions asserts the existence of an extension of a given field with a prescribed group.
