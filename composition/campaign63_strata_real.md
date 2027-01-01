# One common return over the complex numbers, two copies over the reals

[Study](campaign63_strata.md) · [Prediction](campaign63_strata_forecast.md) · [Lattice and full trace](campaign62_strata_gluing.md) · [Eight complex graphs](campaign62_strata_graphs.md)

**For both moving sixfolds of even power, the exact least positive multiplier over the rational constant field is two, allowing arbitrary integral signed algebraic correspondences.** The same is true over real constants. The eight-graph cost in LXII concerned one menu. Here the obstruction applies even on a single positive real fiber, allowing all supports, degrees, auxiliary varieties and cancellations. Over $\mathbf Q(i)$ a single copy is already supplied by the earlier construction. The result is about integral cycles with the specified Betti class. With rational cycle coefficients one can divide the rational answer by two.

## Statement, including more than two slots

Let $s\ge1$, let $m$ be positive and even and take
$$
 X_{s,m,t}:\quad t x_0^{2m}+\sum_{j=1}^{2s+1}x_j^{2m}=0,\qquad
                  t\in\mathbf G_m .
$$
The complex dimension is $d=2s$. Fix a local square root of $t$. Use the morphism
$$
 f:X_{s,m,t}\longrightarrow Q^d,\qquad
 (\sqrt t\,x_0^m,x_1^m,\ldots,x_{2s+1}^m),\qquad Q:\sum y_j^2=0 .
$$
Put $h=c_1(\mathcal O_X(1))$. Let $A$ be the class on $Q$ of the maximal linear space cut by the paired equations $y_{2j}+i y_{2j+1}=0$. Define
$$
                     u=f^*A-\frac{m^s}{2}h^s.
$$
This is integral and primitive in the Lefschetz sense. The two ruling classes sum to the hyperplane to power $s$, and changing one sign exchanges them. Thus a common loop in $t$ negates each $u$. At positive $t$ complex conjugation on *cycles* acts on this signed class by $(-1)^{s+1}$ because it reverses all $s+1$ pairs. These elementary ruling rules follow by pairing all but one equation, where the residual split quadric section gives the two choices, and using the parity of the intersection dimension for maximal isotropic spaces. The conjugation convention on cohomology uses the Tate twist for cycle classes. In the obstruction below we work modulo two.

Take $k\ge1$ independent factors with indices $s_j,m_j$ and one common parameter. Use their external product $U=\boxtimes u_j$ with the common square root. Then the following hold.

* At positive real $t$, **no odd multiple of $U$ is the class of an integral real algebraic cycle**. If the total sign $(-1)^{\sum(s_j+1)}$ is negative then no nonzero multiple is a real cycle class.
* Over the whole punctured parameter line, odd $k$ excludes every nonzero continuing multiple already over the complex numbers. For even $k$, one copy is realized by a signed integral family over $\mathbf Q(i)$. If also the total sign is positive, exactly two copies are needed over $\mathbf Q$ or $\mathbf R$.
* For $t=1$ the same arithmetic multiplier two holds for every $k$ of positive total sign, using the individual ruling pullbacks and the conjugate of their signed product. For an arbitrary fixed positive real $t$ use the same construction over $\mathbf C$ and its conjugate over $\mathbf R$. In particular no restriction to a favorable nonempty Zariski open of the real parameter line avoids the obstruction.

For LXII take $k=2$, $s_1=s_2=3$. Taking both $s_j=1,m_j=2$ applies directly to the intermediate K3 graphs. The proof gives a common test in ranks where the geometry of the graph list itself changes.

## The transfer of a single ruling

All groups in this argument use $\mathbf F_2$ coefficients. Let $G$ have order two, acting by complex conjugation. At $t>0$ the actions on $X$ and $Q$ are free. Write $w$ for the degree-one class of the double cover of each quotient. For a double cover $p$ use the transfer $\mathrm{tr}$ which sums the two lifts of a simplex.

The key identity is
$$
                   \mathrm{tr}_X(u)=w^d\quad\text{in }H^d(X(\mathbf C)/G).
                   \tag{1}
$$
In this formula $u$ denotes the reduction of the integral class. To compute it first take the quadric. The real and imaginary parts of a nonzero complex null vector are an orthogonal equal-length pair. They identify $Q(\mathbf C)$ with the oriented real two-plane Grassmannian, and $Q(\mathbf C)/G$ with $G_2(\mathbf R^{d+2})$ forgetting orientation. The tautological two-plane $\gamma$ on this quotient has Stiefel–Whitney classes $w,b$ in degrees one and two. Its pullback is the underlying plane of the tautological complex line up to duality, so $b$ pulls back to the hyperplane class. Explicitly one can take the real part from the underlying real plane of each complex null line. This is equivariant for conjugation with values in the unoriented real plane.

Use the [real Grassmannian presentation, equation (A.4)](https://link.springer.com/content/pdf/10.1007/JHEP04%282020%29079.pdf#page=30). In degrees through $d$ the ring is polynomial in $w,b$. The first relation is
$$
  P_{d+1}(w,b)=0,\qquad P_0=1,\quad P_1=w,\quad
  P_j=wP_{j-1}+bP_{j-2},
$$
coming from the inverse Stiefel–Whitney class of the complementary $d$-plane. The odd polynomial $P_{d+1}$ is divisible by $w$ and has leading term $w^{d+1}$. In particular $P_{d+1}/w$ is nonzero and killed by $w$.

The image of pullback in the middle degree is exactly the line of the hyperplane power. The middle cohomology of the complex quadric has basis $A,h_Q^s$ modulo two. For instance the usual split quadric cells follow by successively taking an affine chart and its complement, a cone on the quadric two dimensions smaller. This gives rank two in the middle. The pairings $h_Q^{2s}=2$ in degree and $A h_Q^s=1$ show independence modulo two. In the double-cover Gysin sequence transfer therefore has rank one, with image exactly the kernel of multiplication by $w$. Consequently
$$
                           \mathrm{tr}_Q(A)=P_{d+1}(w,b)/w .
$$

Since $\sqrt t$ is real, the cover square induced by $f$ is Cartesian. On the quotient of $X$, $f^*b=0$ for even $m$. To see this with the equivariant structure included, the pulled-back complex line is the $m$-th tensor power of the tautological line with its real conjugation. In a unitary frame, its descending real two-plane is obtained by the map of $O(2)$ raising rotations to power $m$ and fixing a reflection. This takes $w_2$ to $m w_2$ modulo two. Indeed the only possible universal terms in degree two are $w_2$ and $w_1^2$. Restriction to rotations gives the mod-two Euler coefficient $m$, and restriction to the reflection subgroup gives zero, excluding $w_1^2$. Equivalently use the [universal Stiefel–Whitney calculation, Milnor–Stasheff §7](https://www.sas.rochester.edu/mth/sites/doug-ravenel/otherpapers/milnor-stasheff2.pdf#page=93). The hyperplane power on $X$ itself comes from the quotient by the same real plane construction and has zero transfer. Pulling back the preceding identity gives (1).

## Why an external product does not cancel the obstruction

We give details since testing only the conjugation sign of the answer would pass every synchronized pair considered in LXII.

Use the cohomology spectral sequence for the homotopy quotient by $G$, with
$$
 E_2^{p,q}=H^p(G,H^q(X(\mathbf C))),\qquad
              H^*(G,\mathbf F_2)=\mathbf F_2[z],\quad |z|=1.
$$
For a free action the homotopy quotient maps by a homotopy equivalence to the ordinary quotient. The class $z$ gives $w$. Every class on the quotient restricts to a permanent cycle. In particular every integral algebraic cycle defined over the reals gives such a class modulo two. Indeed on a free smooth compact manifold an invariant algebraic cycle descends as a mod-two cycle of the quotient. One can take its fundamental chain using a triangulation respecting its singular strata, whose real codimensions are at least two on each complex component. Pulling back the dual class gives the original mod-two cycle class. This needs no assumption of a smooth representative.

Equation (1) implies
$$
                  d_{d+1}(u)=z^{d+1}.
                  \tag{2}
$$
For an explicit verification use normalized group cochains for $G$ with values in singular cochains upstairs. There is one nonidentity group tuple in each normalized degree. The total cochain differential is the ordinary coboundary plus $z(1+g)$, where $g$ is the involution and the symbol $z$ shifts one column. Choose a representative $c$ of $u$ with transfer *equal as cochains* to $a^d$, for $a$ a one-cocycle representing $w$ downstairs. This is possible by adding a coboundary, since transfer is onto on cochains by choosing one lift per simplex. Choose a zero-cochain $y$ on the cover with $(1+g)y=1$ and $dy=p^*a$, using a choice of one sheet at each point and the resulting covering cocycle. Put $B=p^*a$. Then
$$
              (1+g)c=B^d,\qquad
              c+z yB^{d-1}+z^2 yB^{d-2}+\cdots+z^d y
$$
has total differential $z^{d+1}$ by cancellation of consecutive terms. Products in the formula are ordinary cup products on the cover. The target cannot have been killed earlier. Below degree $d$ the fiber cohomology consists only of ambient powers by weak Lefschetz. All those powers lift, and their products with the base generator have zero outgoing differential whenever present. They exhaust the possible earlier sources into row zero. The same proof applies to every multiple of the target by a power of $z$. This proves (2) and shows that both the source and target remain nonzero on this page even after inverting $z$.

In the spectral sequence for a product use the **same involution** on every slot. On each page after inverting $z$ the external product is an isomorphism from the tensor product of the individual pages over $\mathbf F_2[z,z^{-1}]$. Here is a proof that avoids any assumption that the fiber cohomology action is trivial.

1. At $E_2$ each finite-dimensional module is a sum of trivial modules and two-dimensional free modules, by the square-zero operator $1+g$. Free summands vanish after localization. A tensor with a free factor is free for the diagonal action by changing $g^i\otimes v$ to $g^i\otimes g^i v$ on that factor. On trivial summands external product is the ordinary base product. This proves the isomorphism by the cohomological Künneth formula over the ground field.
2. On each localized page, multiplication by $z$ identifies consecutive columns. Use column zero and shift the differential back by $z^{-r}$ on page $r$. These are complexes of vector spaces in the remaining degree. The ordinary product rule for the spectral-sequence differential and the field Künneth formula give the same assertion on the next page. Localization is exact. This argument uses finite pages only.

Let $d_0=\min_j d_j$. On page $d_0+1$ the image of the external product has differential
$$
            z^{d_0+1}
              \sum_{j:d_j=d_0}u_1\otimes\cdots\otimes 1_j
                                \otimes\cdots\otimes u_k .
$$
Every summand is nonzero and their separate fiber degrees differ. There is no cancellation, even for two identical sixfolds. Thus $U$ cannot be the restriction of a quotient class. This proves the odd-multiple obstruction. **Inverting the base element is only a way to prove a nonzero finite-page differential.** The localized abutment for a free action vanishes and would by itself certify nothing of this kind.

## Sharpness, the complex operation and a reverse test

The sign rule on real cycles rules out every nonzero multiplier of negative total sign. For the relative complex construction group the slots into pairs. At each pair start with the [eight relative monomial K3 graphs](campaign62_strata_graphs.md#a-signed-identity-with-no-discarded-summands) of total class $u_{1,2,t}\boxtimes u_{1,2,t}$. For a slot $s\ge2$ join the corresponding K3 to the fixed residual quartic in the last $2s-2$ coordinates. Use on that quartic the uncorrected inverse image $A'$ of the paired ruling of dimension $s-2$ under coordinate squares. For $s=2$ this is a zero-cycle of degree two on the binary quartic. In general it is a cycle of degree $2^{s-1}$, by the $s-1$ paired quadratic equations.

The join of the two uncorrected rulings gives the full pulled-back ruling. The join of a K3 hyperplane section with $A'$ gives $2^{s-1}h_X^s$. Indeed first join the ambient hyperplane plane with $A'$ and then intersect by the quartic equation, which restricts the plane by its quartic section with no extra component at the end of the join. This is the correction required for $u_{s,2,t}$. For $s=1$ no join is needed. Apply the coordinate powers $m/2$ independently to pull the quartic cycles to the desired degrees. They are finite flat and the correction scales by $(m/2)^s$. Joining by the projective bundle of lines and using proper pushforward, as in the [sixfold construction](campaign62_strata_graphs.md#bringing-the-identity-back-to-both-sixfolds), yields signed integral cycles over the whole punctured base. Taking the exterior product of the pairs gives one copy over $\mathbf Q(i)$. Adding its conjugate by field trace gives an integral rational cycle of class $2U$ for positive total sign. A single parameter loop excludes odd $k$ because the classes are nonzero and every factor changes sign.

For a control at $t=1$, change the signs of the paired diagonal equations of each ambient hypersurface to obtain $\sum_j(x_{2j}^{2m}-x_{2j+1}^{2m})=0$. On the target split quadric use the rational isotropic space $y_{2j}=y_{2j+1}$. Individual pullbacks and hyperplane corrections now give one copy over $\mathbf Q$. The geometric degree, complex topology and signed intersection sizes agree after a complex diagonal change of coordinates. The real incidence geometry has changed. In reverse the full obstruction on the original real locus predicts that no increase in the graph budget will overcome loss of the constant-field choice. For a permissible constant extension of a rational relative recipe, a field with a real embedding still fails, whereas degree two by adjoining $i$ succeeds.

No equality of representatives in Chow, minimal equation complexity for the joined representatives, or classification over arbitrary totally imaginary fields follows. The conclusion settles the multiplier for integral Betti realization over the specified fields independently of the incidence menu.
