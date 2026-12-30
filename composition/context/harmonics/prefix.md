# Can the rotation scheme still start with seven ordinary products?

[Four exceptional directions](metrics.md) · [Rotation completion](rotations.md)

Given a fixed list of products, one may only select members of that list. Given its real span $M$, one can instead redesign the list, but every product must stay inside $M$. The following answers the latter question. Its obstruction applies to both.

**Criterion.** Let $M$ be the span of an optimal eleven-product real scheme for $AB,AJB$ on two-by-two matrices. In the $(D,E)$ coordinates, write
\[
 M=\{(D,E):D\in\mathbb C^{2\times2},\ E\in L\}.
\]
There are exactly four complex rank-one directions represented in $L$, and each has a real line of representatives. Write them $u_j w_j^T$ up to scale. Then $M$ admits a seven-product start computing $AB$ **if and only if** at least three of those four directions have *both* $[u_j]$ and $[w_j]$ real projective points in the original coordinates.

In particular, no optimal rotation scheme that gives a three-product extension to **two distinct positive metric rays** can have a seven-product ordinary start. This is a constraint on the geometry of the slots. Counting the dimensions of the two schemes alone misses it.

## Necessity

The [conic argument](metrics.md) proves three facts. The four $D$ directions $u_j\bar w_j^T$ are complex independent. Each nonzero product in $M$ uses one of those four directions. Any three of the $E$ directions are complex independent. The last assertion also follows immediately from the parametrization $(1,z,z^2)$ including the point at infinity.

Let $N$ be the span of seven products in $M$ supplying $AB$. Its pure $D$ part contains every real two-by-two matrix. Their complex span forces all four $D$ directions to occur among the seven. Thus the $E$ projection has real dimension three and the pure $D$ part has dimension exactly four. It consists precisely of the real matrices. All seven products must be independent.

Two products on the same direction have real-proportional $E$ projections. Subtract a multiple to get a nonzero pure $D$ in their common complex line. It must be real. A rank-one complex matrix is proportional to a real one exactly when its column and row lines are both defined over the reals. Three products on the same direction would give two real-independent pure $D$ matrices on one complex line, impossible in the real matrices. The group sizes are therefore $2,2,2,1$, proving necessity.

## Sufficiency

Use separate invertible **real** changes of the row and column coordinates to send the three pairs of real projective points to the following lines
\[
       e_2 e_1^T,\quad e_1 e_2^T,\quad (-1,1)^T(1,1).
\]
The three left lines and the three right lines are each distinct by the conic parametrization. The real changes exist because three distinct real projective points can be sent to any three in the prescribed order. These changes preserve the entire pure real $D$ subspace. The complex span of $L$ is now the trace-zero hyperplane. Each right factor specifies its left line uniquely there.

The fourth right line is nonreal, since the four points do not lie on a common generalized circle. Write it as $(1,z)^T$. Choose a real invertible $V$ whose row entries satisfy $V_{j1}-iV_{j2}=(1,z)_j$. The seven Strassen products on $A V^{-1},V B$ have exactly these four $E$ directions by [the computation of transformed slots](metrics.md). Their real span in $E$ must agree with $L$ up to one common complex scalar. Indeed the fourth vector has unique coordinates in the first three directions, all nonzero, fixing their relative phases. Only the phase of the common scalar matters. Multiplying both $u$ and $w$ in every product by the same unit complex number changes $E$ by its square and leaves $D$ fixed. This aligns the two real spans. The real combinations giving $AB$ still work, since their $E$ sums were zero.

Undo the real coordinate changes. These seven independent products in $M$ extend to a basis using four members of any original product basis of $M$. Thus a full eleven-product scheme with that start exists.

## A decision that cannot be made from matrix multiplication alone

The ordinary Strassen presentation extends to eleven and then takes three further products for the Euclidean adjoint. A second design can make the four directions $-i,-2i,1-i,2-i$ exceptional instead. Three points have imaginary part $-1$ and the remaining point lies off their line. All four are positive metric rays. Both designs have the identical rotation output space and optimal eleven-product price. Only the first can be organized around a seven-product start. The second can serve more individually specified adjoints cheaply. Each design wins in a different context.

This statement requires no classification theorem for optimal ordinary matrix multiplication. It does not impose any order on the linear combinations, charge for additions or certify a sequence of local gadget rewrites.
