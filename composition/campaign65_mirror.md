# Same 41 positions, opposite answers about the period map

[Prediction](campaign65_forecasts.md) · [Initial coordinates and reduction](campaign64_motion.md) · [Support test](campaign65_conormal.md) · [Implementation](sixtyfive/mirror.py) · [Labels, jets and kernel](../artifacts/campaign65/mirror.json)

Either a true polarized identification or vanishing cross-Hom very generally is possible at 41. At 45 one set even forces an identification locally. And **all** the supported projections here vanish, including for a dependent set of 41 contacts.

## Locking the planes together

Use the [78 labelled points](campaign63_nodes.md) and the place over 457 of LXIV. Choose $d^6=-1/4$ reducing to 64 and put $C=\operatorname{diag}(1,1,d)$. Restrict the moving coefficients to $G(y)=F(Cy)$. The involution $(x,y)\mapsto(Cy,C^{-1}x)$ of incidence lifts with the same cover coordinates interchanged. It fixes labels 7 and 70 and exchanges 38 pairs. Impose one critical-value equation for each chosen pair, plus that for fixed label 7. Uniqueness of the continued critical zero locally ensures both members of a pair persist. At a fixed label use the full point equations only once.

Use the archived independent sets labelled `regular`, and free coefficient speeds as in [LXIV](campaign64_motion.md#selecting-actual-equations). Take pivot columns of the restricted 28-column differential, with the second sextic determined throughout. For `broken` keep the **same 41 labels**, release the second sextic and pivot on all 56. This gives genuine analytic germs by the identical invertible-Jacobian argument. Nonzero first variation at every discarded label proves exactness on a punctured disk.

| Labels | Unrestricted tangent rank | Restricted rank | First 21 coefficient ranks on each side | Two normalized $J$ residues |
|---|---:|---:|---:|---|
| 41 together | 41 | 21 | 21 | 141, 141 |
| Same 41 released | 41 | 21 on restriction | 21 | 41, 436 |
| 45 together | 45 | 23 | 21 | 189, 189 |

The positive result uses the geometric isomorphism $y\mapsto Cy$, including its action on the square root. It transports the Gauss–Manin local systems, their pairings, the holomorphic lines and corresponding genus-two pencils. In the initial period basis, normalized at the constant monomial, the factors on monomials with last exponent $r$ are $d^r$ in the comparison used by the code. All coefficients through 21 also pass that check. Thus this supplies the full flat map, to all orders. In the released case the unequal invariants obstruct **any** nonzero flat rational Hodge map, by the [LXIV argument](campaign64_motion.md#a-reverse-obstruction-to-carrying-a-correspondence). Full span implies Picard one and scalar endomorphisms very generally on each of the three arcs. On a paired arc the cross-Hom very generally has dimension one.

At the regular 45, the unrestricted germ has dimension nine in the projectivized sextic spaces. The symmetric germ has dimension four. Act simultaneously by projectivities on the first plane and contragrediently on the second. Its orbit directions have dimension eight since a smooth plane sextic has no infinitesimal automorphisms. Their intersection with the symmetric tangent has dimension three. Indeed equality of the induced branch velocities after identification by $C$ forces equality of the two infinitesimal projectivities by the same stabilizer argument. They therefore preserve the nondegenerate symmetric form up to scale, giving the projective orthogonal Lie algebra. Conversely every such direction stays symmetric and preserves all marked contacts locally. Since $4+8-3=9$, submersion gives a neighbourhood in the full germ. This forces the moving identification there. At 41 the analogous dimension is $6+8-3=11<13$ and the released arc actually breaks it.

## Dependent sets before jets

Use the 20 pair representatives

`17 18 23 24 1 6 28 31 16 19 27 32 8 13 22 25 33 38 3 4`

and the same fixed label. The restricted differential still has full rank 21. The antisymmetric block on the twenty representatives has rank **19**, so the 41-row differential has rank 40. The first-order implicit solve in the symmetric locus smooths every omitted label. This proves an exact dependent 41-label choice at the central point, with an actual moving 41-node family. No claim about its generic Picard group is needed. Adjoining pairs 2 and 9 gives a dependent 45-row choice of rank 44, restricted rank 23. Eight more labels have zero first derivative in the tested symmetric direction. That is a failed first-order isolation test, leaving existence of an exact 45 on this dependent choice open.

A rank loss needs an upper certificate in characteristic zero. All these twenty representatives are on the torus. Choose $b$ equal to the first representative's $x_2$ with residue 227. Both $x_1$ and $x_2/b$ are 24th roots of unity, as are $y_1$ and $d y_2/b$. These statements follow by the sixth and twenty-fourth powers in the original equations, with $(d b^4)^6=1$. Divide each column indexed by $(i,j,k)$ by $b^k$. Each entry of the antisymmetric block is a difference of powers of one primitive 24th root. Its exponents are identified by reduction since those roots remain distinct. Every 20-row minor has modulus at most $(2\sqrt{20})^{20}=80^{10}$ at every complex embedding. At each of nine primes in the certificate the rank is 19 at **all eight** primitive roots. The reduced polynomial of degree below eight for any such minor therefore has all its coefficients divisible by their product. That product exceeds the displayed bound. Dividing by the product would give an algebraic integer with all conjugates strictly inside the unit disk, so the minor vanishes. The lower ranks use nonzero minors modulo 457. The same relation on the subset gives the upper bound after adjoining two pairs.

A common moving period is possible with independent rows. Conversely the known dependency disappears after multiplying variations by the nine incidence coordinates. The geometric support question is strictly stronger in these examples.
