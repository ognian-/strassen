# Lifting a Weyl orbit sum without dividing by two

[Review](../../campaign57_gln.md) · [Six outputs](integral.md) · [The 24-output order](selectors.md) · [Exterior algebra tests](clifford.py) · [Tables](../../../artifacts/campaign57_pilot/gln_clifford.json)

The issue arose in pricing joint Langlands measurements. A regular function on a group restricts to a Laurent polynomial on its torus. An orbit sum on the torus gives a potential lower bound on prices. To **attain** it one needs a regular invariant of arbitrary group inputs, including inputs which do not commute. In even orthogonal type the two orbits split by orientation are easy to combine. Separating them over the integers is the interesting step.

## Restriction theorem

Let $G=\mathrm{SO}_{2n}$ for the split hyperbolic quadratic form, or its adjoint quotient $\mathrm{PSO}_{2n}$, with $n\ge 3$. For the diagonal split torus $T$, the usual Weyl group $W$ and any finite number of variables $r$, restriction
\[
           \mathbf Z[G^r]^G\ \longrightarrow\ \mathbf Z[T^r]^W
\]
is **surjective**. The actions are simultaneous conjugation and simultaneous Weyl action respectively. Each individual orbit sum lifts integrally. Consequently surjectivity holds over every coefficient ring, since a Laurent polynomial invariant under a permutation of the monomial basis is a linear combination of orbit sums over that ring. There is no assertion of injectivity for several inputs. Even over a field a commutator can distinguish tuples which restriction never sees.

For context compare [Sikora, Theorem 2.1 and §7](https://arxiv.org/pdf/1207.5284#page=2) on character varieties of free abelian groups over the complex numbers, and [the higher-dimensional restriction problem for Lie algebras](https://arxiv.org/abs/2207.03147). We give the construction needed here, with no claim about priority. Use the smooth special orthogonal group of the quadratic form, including at 2. The group-scheme inputs on smoothness, connected fibres and the scalar centre are in [Conrad, Appendix C, especially C.3.8](https://math.stanford.edu/~conrad/papers/luminysga3.pdf#page=323). All polynomials below are over $\mathbf Z$ unless specified.

### 1. Choosing an orientation

Write $V=P\oplus P^*$ with $P$ free of rank $n$, $Q(u,v)=v(u)$. Let $p_i,q_i$ be the two dual frames. In $C=\operatorname{Cl}(V,Q)$ use $x^2=Q(x)$. On $S=\bigwedge P$ let $p_i$ act by left exterior multiplication and $q_i$ by contraction. These give $C=\operatorname{End}(S)$ integrally. Indeed $p_i q_i$ and $q_i p_i$ are the complementary occupied and vacant projections, so products give singleton projections. Creation and contraction then give every matrix unit up to sign. Reordering Clifford words gives at most $2^{2n}$ spanning monomials, exactly the rank of the target. Even elements preserve the two parity blocks $S_+,S_-$.

For an isometry $g$ let $\alpha_g$ be its graded automorphism of $C$. Define
\[
   L(X)=\sum_{i=1}^n(p_iXq_i+q_iXp_i).
\]
This commutes with every $\alpha_g$, since the tensor being contracted is the inverse polarization of $Q$. For $0\le j\le n$ define $L_j$ on $C^{\rm even}$ first over $\mathbf Q$, by the coefficient of $t^j$ in
\[
       (1+t)^{(n+L)/2}(1-t)^{(n-L)/2}. \tag{1}
\]
The coefficient is a rational polynomial in $L$, of parity $j$. Extend by zero on $C^{\rm odd}$.

**The divisibility step.** A matrix unit $E_{A,B}$ of $S$ is even just when $D=A\triangle B$ has even cardinality. A summand of $L$ vanishes for $i\in D$. Otherwise it flips membership of $i$ in both subsets, with sign $(-1)^{\#\{a\in D:a<i\}}$. This follows by counting the two exterior reorderings. On this fixed $D$ block the nonzero flips $H_i$ are commuting signed involutions. On a simultaneous eigenvector with $u$ positive and $v$ negative signs, $u+v=n-|D|$ and $L=u-v$. Thus (1) on the entire block equals
\[
                     (1-t^2)^{|D|/2}\prod_{i\notin D}(1+tH_i). \tag{2}
\]
This proves integrality even for the off-diagonal matrix units. Checking only diagonal units would not justify an integral operator. The extension to the odd part is zero by definition. For $|D|=1$ the same attempted binomial formula on the odd part would in general introduce a half at degree two.

### 2. From a linear operator to a covariant on the group

Use the integral isomorphism
\[
 C\otimes C^{\rm op}\ \longrightarrow\ \operatorname{End}(C),
 \qquad U\otimes V\longmapsto (X\mapsto UXV)
\]
given on matrix units by ordinary left and right multiplication. Write $L_j(X)=\sum_a U_a X V_a$. The tensor, hence the following function, is unambiguous
\[
                    F_j(g)=\sum_a\alpha_g(U_a)V_a. \tag{3}
\]
Both factors can be taken homogeneous of parity $j$. For example, the projector onto even matrices is $X\mapsto P_+XP_+ + P_-XP_-$ with $P_\pm$ the two block projections. Compose it with the polynomial over $\mathbf Q$ in (1). Each summand then has left and right parity $j$. The corresponding tensor submodule over $\mathbf Z$ is a direct summand, so this holds integrally by (2).

The tensor is fixed under $\alpha_h\otimes\alpha_h$ by equivariance of $L_j$. Thus $F_j(hgh^{-1})=\alpha_h F_j(g)$ and $F_j$ is even. For a scalar $\eta$ with $\eta^2=1$ one has $F_j(\eta g)=\eta^j F_j(g)$, including over rings with nilpotents. Taking a product of the $F_j$ and tracing on **one** parity block gives a simultaneous special orthogonal invariant. Indeed over an algebraically closed field of characteristic zero the connected group preserves each matrix factor of $C^{\rm even}$ and an automorphism of a full matrix algebra preserves its trace. The polynomial identities extend over $\mathbf Z$ by flatness of products of the smooth group. This argument chooses no lift of a group input to a spin representation.

For a torus element with eigenvalues $z_i,z_i^{-1}$ the automorphism $\alpha_g$ is conjugation by the diagonal $D_g$ on $S$ with entry $\prod_{i\in A} z_i$ on $A$. Thus (3) equals $D_g L_j(D_g^{-1})$. On diagonal matrices (2) uses ordinary unsigned flips. At $A$ the answer is
\[
                 e_j(z_1^{\sigma_1},\ldots,z_n^{\sigma_n}),
       \qquad \sigma_i=1\ (i\in A),\quad -1\ (i\notin A). \tag{4}
\]
Tracing on one block sums over sign choices with one specified parity of the number of minuses. This is how we select the desired orientation.

### 3. Lifting a monomial orbit

A monomial has $n$ columns $u_i\in\mathbf Z^r$. Its $i$-th contribution is the associated Laurent monomial on the $i$-th hyperbolic pair. The Weyl group permutes columns and changes any even number of signs. Group the nonzero columns up to sign and choose one representative $u$ per type with multiplicity $m_u$. Form the word $g(u)=g_1^{u_1}\cdots g_r^{u_r}$ in fixed order. Negative powers are regular on the group.

* If the number of nonzero columns $s$ is less than $n$, a vacant position absorbs a sign change. Multiply $\operatorname{tr}(\bigwedge^{m_u} g(u))$ in the vector representation over all types. On a torus the terms using $s$ different positions give exactly the orbit sum, each monomial once. A choice of the same plane twice uses both signs for that type or shares that plane between types. Its resulting monomial has fewer than $s$ occupied positions. Subtract the integral lower orbit sums by induction, beginning with 1.
* If $s=n$, take the trace of $\prod_u F_{m_u}(g(u))$ on the block in (4) corresponding to the required sign parity relative to the chosen representatives. The factors may again be ordered arbitrarily but consistently. In the disjoint terms the resulting monomial uniquely identifies every assigned type and every sign. Each occurs exactly once, **even with repeated columns**. Any overlap leaves a position vacant. The lower orbit sums have just been handled.

For the adjoint torus the sum of column entries in each input is even. Collisions and sign changes preserve this condition. The exterior power in the first step and $F_{m_u}$ in the second have the same scalar weight $m_u$ on their word. Thus each product descends along the faithfully flat scalar $\mu_2$ quotient, independently in each variable. This proves the theorem.

The construction applies to the excursion convention by taking $r$ ratios against a common extra leg. These are transformed by simultaneous conjugation. It gives regular measurements and makes no choice of an integral lattice in the space of automorphic forms. The distinction matters in the [priced example](selectors.md).

## Checks at the bad prime

* In rank four the product $F_2(g)F_2(h)$ contributes $\binom42\cdot 8=48$ disjoint assignments on each block. The two sets of full monomials have opposite sign parity. All 96 retain coefficient one over $\mathbf F_2$.
* Over $\mathbf F_2[\epsilon]/(\epsilon^2)$ with a Laurent variable $t$, the trace of the vector representation on $(t,1,1,1)$ changes by $\epsilon(t+t^{-1})$ when multiplied by the central scalar $1+\epsilon$. Testing only field-valued signs at 2 would incorrectly permit this trace downstairs.
* Swapping both pairs $p_i,q_i$ for $i=1,2$ and taking the same torus element as second input gives $\operatorname{tr}([g,h])-2n=t^2+t^{-2}-2$. This descends to the adjoint group and vanishes on toral tuples. It stays nonzero as a Laurent polynomial after reduction modulo two. So surjectivity leaves room for further observations at nontoral inputs.
* [The replay](clifford.py) checks (2) against $(j+1)L_{j+1}=L L_j-(n-j+1)L_{j-1}$ on every even matrix unit for $2\le n\le5$. At $n=4$ the 128 even units have 1,072 nonzero output coefficients over all degrees, including coefficients of absolute value two. The [tests](../../../test_composition57_gln_clifford.py) use direct creation and contraction matrices and rational non-root-of-unity diagonal elements. A second check uses products of integral unipotents preserving the hyperbolic generators under conjugation. Two such noncommuting operations give different traces on the two parity blocks. An even change of frame intertwines their operators and an improper one exchanges the readings.
