# Two prescribed endomorphisms before the incidence experiment

[Detection test](campaign66_inverse.md) · [Action and contact bounds](campaign66_action.md) · [Period arithmetic](sixtysix/inverse.py) · [Matrices](../artifacts/campaign66/inverse.json)

## Choosing the target over the rationals

Use the degree-seven subfield $E$ of the 29th cyclotomic field, then the real cubic subfield at seven. Write $p=29,7$ respectively and $d=7,3$. Take the orbit sums $\eta_i$ on the multiplicative cosets of the subgroup of order $(p-1)/d$. In each case $b=\eta_0$ is the proposed operator. The orbits are real and their sums are independent by the cyclotomic polynomial, so $b$ generates $E$. Count the sums of two orbit elements to compute each multiplication matrix, using $1=-\sum\eta_i$. Their trace Gram matrix is $C=pI-((p-1)/d)\mathbf 1\mathbf 1^t$. It is rationally isometric to $I_d$. With $K_{ij}$ the quadratic character of $j-i$ modulo $d$, the archive checks $PP^t=C$ for $P=I+2K$ at seven and $P=2I+K-\mathbf 1\mathbf 1^t$ at three.

Put $m=21/d$. At the largest real embedding prescribe two positive directions. Explicitly put $u=b-2$ at seven and $u=b-1$ at three, and $a=N_{E/\mathbb Q}(u)u$. Exact isolating intervals in the archive give one positive and $d-1$ negative conjugates of $u$. Its norm is positive. Take the cup form to be
\[
  \operatorname{Tr}_{E/\mathbb Q}\langle a,a,
             \underbrace{-1,\ldots,-1}_{m-3},-2\rangle
\]
on $E^m$. Multiplication by $b$ is self-adjoint. The distinguished signature is $(2,m-2)$ and all others are negative definite.

Here is the rational lattice check. The form $A=\operatorname{Tr}\langle a\rangle$ has square determinant since $N(a)=N(u)^{d+1}$. Its double is isometric over $\mathbb Q$ to two copies of $\langle1,-1,\ldots,-1\rangle$. Both sides have the same signature and determinant, with trivial finite Hasse invariants because the paired blocks have square determinant. Apply Hasse–Minkowski. The last negative trace block $-2I_d$ reduces in pairs to $-I_{d-1}$ and one $-2$. In total this is the rational perpendicular of $e+f$ in the K3 lattice. Indeed each $E_8$ becomes $I_8$ over $\mathbb Q$ by its usual coordinate realization, and a hyperbolic plane diagonalizes to $1,-1$ rationally. Pull the fixed integral perpendicular back by any rational isometry. The action need only be rational, and one can clear denominators for an integral multiple.

Choose the positive isotropic line inside the distinguished eigenspace. The period domain has dimension $m-2$. A rational vector perpendicular to all such lines vanishes, by spanning the eigenspace then conjugating. A rational endomorphism preserving every such line is scalar on that entire eigenspace by irreducibility of the quadric and hence a conjugate scalar on each of the others. Over the splitting field the resulting Galois-equivariant scalars are just $E$. Countably many proper Hodge loci can be avoided. The period theorem then realizes the marked surface very generally with the given primitive polarization and Picard rank one, hence as a smooth double plane. This is a choice of marking and family, without specifying a branch sextic for a particular transcendental period. Compare the general [Bayer-Fluckiger–van Geemen–Schütt existence theorem, A′](https://arxiv.org/abs/2401.04072).

| Field degree | Polynomial of $b$ | Period dimension | Required $\mathcal R$ for $b$ | Rank of the contact pairing |
|---:|---|---:|---:|---:|
| 7 | $x^7+x^6-12x^5-7x^4+28x^3+14x^2-9x+1$ | 1 | 1,566 | 37 |
| 3 | $x^3+x^2-2x-1$ | 5 | 686 | 33 |

Here $\mathcal R=21m\operatorname{Tr}_E(b^2)-m^2\operatorname{Tr}_E(b)^2$. These are target readings. No algebraic witness is presumed. To request direct detection pick $b+1/d$, which is trace-free and pairs with $b$ by $\mathcal R/21$.

## Two attempts to realize the action

**Marked incidence.** Require $b\omega_1\wedge\omega_2=0$ and $b^\dagger\omega_2\wedge\omega_1=0$ over the whole equisingular germ. These equations already force the first line into the specified eigenspace near the mark since $b^\dagger b=b^2$ generates $E$. There the two lines must agree. On any nodal candidate the mixed block in (1) must give the prescribed operator up to the cup pairing, and both same-side blocks must be nonzero. Even allowing *any* generator, the [new count](campaign66_action.md#a-new-lower-bound-on-the-number-of-nodes) excludes 41 and 45 globally. The [54-node and central cases](campaign66_fiftyfour.md) fail the same-side test. Changing the mark cannot fix their vanishing. This leaves 53–90 and 49–90 respectively for rank-three nodal incidence, using the [dual curve bound](campaign62_incidence.md#return-to-a-constructive-question). The determinant conditions do not supply a viable component at either lower endpoint.

**A route through a higher power.** A different target is a single alternating volume, inspired by the quite different quadratic-field construction in [Long, §1](https://hexagonmath.org/pdf/2612.13262v2#page=1). Here is an explicit test of what such a construction would have to retain. In the $E$ basis used above take the ordinary alternating tensor in each embedding block, with no factorial divisor. Multiply its $\tau$-component by $\tau(c)$ for $c\in E$, and sum over embeddings. This tensor $Z_c$ on $S^m$ is rational by descent and has type $(m,m)$. There is one holomorphic and one conjugate direction in the distinguished top wedge, and the other blocks have type $(1,1)$ throughout.

If the tensor is realized by a cycle, compose it with its transpose over the last $m-1$ factors, pulling back to $S\times S^{m-1}\times S$ and integrating out the common factors. Different blocks annihilate one another. In a diagonal basis, fixing one free index leaves $(m-1)!$ permutations and the product of the other diagonal entries. Raising the last index by the cup pairing gives the action
\[
           (m-1)!\,c^2\det_E(q)= -2(m-1)!(ca)^2 .
\]
Here $q$ is the diagonal $E$-form above, with $m-2$ negative entries at the distinguished place. The unweighted tensor $c=1$ would yield a generator, since $a$ generates the odd prime degree field. The equally nonzero rational Hodge choice $c=1/a$ would yield only a scalar. Cross-composing two distinct volumes replaces $c^2$ by $cc'$. Thus even a successful volume construction needs an amplitude test.

Here is a control with actual algebraic maps. On the [order-three surface](campaign66_inverse.md#a-complete-pair-of-connecting-maps), let $K=\Gamma_\sigma-\Gamma_{\sigma^{-1}}$ projected to $T\otimes T$ by subtracting the divisor and point terms. This is algebraic and alternating. Take $Z=K\boxtimes h$. Composing through $S^2$ with its transpose gives $2(\sigma-\sigma^{-1})^\dagger(\sigma-\sigma^{-1})=6I$ on $T$. Replace the second occurrence by $\Delta_T\boxtimes h$. The mixed composition gives $\pm2(\sigma-\sigma^{-1})$ and residual $48$ since trace is zero and the square norm is 24. This example tests the same push, pull and contraction operations. It does not construct an alternating volume on the prescribed real multiplication family. No non-scalar algebraic action on the two intended marked families was found.
