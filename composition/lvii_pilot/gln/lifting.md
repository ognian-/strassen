# The extension left over after computing the Arthur layers

[Unramified example](unramified.md) · [Block lengths](parity.md) · [Local coordinates](jets.md) · [Finite checks](lifting.py) · [Data](../../../artifacts/campaign57_pilot/gln_lifting.json)

A line in an associated graded space may have no actual cuspidal lift. This is the issue in [Gaitsgory, Lafforgue and Raskin, Remark 3.3.12](https://arxiv.org/pdf/2603.26925#page=34), reiterated in [their December manuscript, Remark 2.6.3](https://arxiv.org/pdf/2612.29494#page=28). In our family one can specify exactly what is missing from the list of graded pieces.

For a fixed specialization $\sigma_m$ of [the unramified example](parity.md) put $d=2\lfloor m/2\rfloor$. The local calculation below gives a Boolean family of $2^d$ pieces. Exactly $d$ of them are curves through the specified point. One can discard every lower piece of dimension at least two in deciding whether the top line lifts. The remaining information consists of a linear subspace of $K^d$ describing which constants can be shared across the curves, and one obstruction vector in a quotient of dimension $d$. Here $K=\overline{\mathbf Q}_\ell$, $\ell\ne17$.

**Status.** The decomposition of the parameter and the last algebra lemma are direct arguments. The application to compactly supported functions is conditional on the cited geometric results, with the full-support qualification of [the unramified calculation](unramified.md#4-from-parameters-to-dimensions). This gives a criterion. We have not computed the actual automorphic extension class for $m>1$.

## 1. Which lower pieces can meet this point?

Write $q=17$ and fix one of the arithmetic homomorphisms $\rho$ on the unramified curve. In lifts use
\[
  \sigma_m(w)=\rho(w)\otimes D_m^{\deg w},
  \qquad D_m=\operatorname{diag}(q^{(m-1-2i)/2})_{0\le i<m}.
\]
The projective sign is understood. We ask for **all** Arthur homomorphisms giving this same specialized parameter, allowing a complementary Weil factor of nonzero weights. Purity is imposed only on the original, top choice.

For any such homomorphism, the new $\mathrm{SL}_2$ centralizes the geometric image. Its lift commutes honestly by connectedness. There are four inequivalent orthogonal geometric planes with multiplicity $m$ by [the weight calculation](parity.md#2-can-the-local-choice-of-improper-conjugator-vary). One can see this even for projective geometric data by taking the finite preimage of the geometric group in $\mathrm{SO}_8$. The four pairs of reciprocal lines are distinct, and the geometric reflection exchanges each pair. The commutant on the multiplicity space preserves a symmetric form for odd $m$ and an alternating form for even $m$.

The arithmetic generator exchanges the planes in two cycles of length two. For a Lie triple $(E,H,F)$ the specialized generator has adjoint eigenvalues $q,1,q^{-1}$ on the three operators respectively. Its square preserves each plane and acts on the multiplicity operators by conjugation by $D_m^2$. Therefore $E$ has entries only immediately above the diagonal, $F$ only immediately below and $H$ only on the diagonal. The triples agree on the two planes in each cycle. This leaves two independent strings of length $m$.

On a string the coefficient of an edge of $E$ is nonzero exactly when the reverse coefficient of $F$ is nonzero. Indeed the action is a direct sum of simple $\mathfrak{sl}_2$ modules, and one can diagonalize simultaneously the Arthur diagonal and the commuting complementary factor of the squared Frobenius. The resulting total weight spaces on a string are one-dimensional. Equivalently, on each simple summand $D_m^2$ is the product of the new diagonal and a scalar after splitting its multiplicity space. Each summand thus occupies a consecutive interval of distinct indices. The nonzero edges constitute chains.

Use a basis with antidiagonal form $J_{i,m-1-i}=(-1)^i$. The equation $E^\top J+JE=0$ forces reflected edges to have equal coefficients. Conversely on any collection of consecutive intervals invariant under reflection take all uncut upper entries to be one. On an interval of length $b$ take lower entries $i(b-i)$ for $1\le i<b$ and diagonal weights $b-1,b-3,\ldots,1-b$. These satisfy the brackets and the form. They integrate to the required group action, with complementary factor obtained by dividing out the new diagonal. It is semisimple, since on each interval the residual diagonal is scalar and it commutes with the finite part. Diagonal isometries on the multiplicity spaces normalize all nonzero upper entries to one. Solve recursively from the middle using reciprocal scalings on reflected vertices, taking a square root at an uncut central edge if needed. Use the same scalings on exchanged planes. These changes commute with the given specialization and have the required determinant on the tensor product.

Different cut sets cannot be identified by a conjugator centralizing $\sigma_m$. The two geometric rotations have nonzero trace upstairs, so their lifts are fixed, including sign. This fixes each joint line on the eight-dimensional factor. The fourth power of the chosen Frobenius has distinct positive weight scales on the other factor, fixing its weight spaces. Thus conjugation cannot move a missing edge. The finite matrix on the first factor has fourth power scalar, which is all this argument needs.

There are $\lfloor m/2\rfloor$ independent mirrored breaks in each string. Label the corresponding subset of the $d$ possible breaks by $I$. If one string has lengths $(b_i)$ and the other $(c_i)$, its nilpotent partition has these lengths each repeated **four** times. Each choice lies in the closure of the top orbit, as is also seen by letting the chosen coefficients of the raising operator go to zero together with their reflections while retaining all others. Several subsets can give the same orbit. Their preimages over the specified point are still distinct.

## 2. Local equations for the graded pieces

Use [Gaitsgory, Lin and Reeves, Theorem 3.7.2 and Corollary 3.7.3](https://arxiv.org/pdf/2602.11343#page=43) for the normal affine components of the excursion algebra, and [the December GLR paper, §§1.2–1.3](https://arxiv.org/pdf/2612.29494#page=20) for the twisted quotient description and the shift by the Arthur diagonal. In this section the excursion algebra is the spectral algebra in those papers. We make no comparison of its full action with the geometric construction of individual shtuka operators.

Complete at the point $\sigma_m$. The full coarse ring, and the rings of the branches indexed by $I$, admit the following simultaneous coordinates
\[
        R=K[[x_1,\ldots,x_d]],\qquad
        R_I=R/(x_i:i\notin I).
\]
Here is a justification of both the dimension and the scheme structure.

* For a chosen interval decomposition, keep the complementary geometric part fixed. In the corresponding centralizer of the new $\mathrm{SL}_2$, the identity component of its geometric automorphism group is, up to finite central isogeny, a product over the four planes. On a given plane group the intervals of the same length $b$. With multiplicity $n_b$ their factor is $\mathrm{SO}_{n_b}$ when $m,b$ have the same parity and $\mathrm{Sp}_{n_b}$ when they differ, since the invariant form on the simple module has sign $(-1)^{b-1}$. In the latter case the multiplicity is even. Each factor has rank $\lfloor n_b/2\rfloor$. The rank sum on one plane is the number of mirrored **pairs of intervals**. Every interval fixed by reflection contains the midpoint, so at most one interval can be fixed. All other copies occur in pairs, even among intervals of the central length. The number of pairs equals the number of mirrored breaks on its string.
* Frobenius interchanges the two copies belonging to a cycle, up to inner actions. In our bases the extra diagonal on each multiplicity space has reciprocal scalar entries on paired intervals and 1 on a central interval. It belongs to the identity component. For two copies of a connected group interchanged by the twist, twisted conjugation reduces to ordinary conjugation of the product. One first absorbs the inner factors by translation, then normalizes one coordinate to identity. Consequently the connected quotient has dimension the rank of one copy per cycle. Finite central quotients and the additional finite component action do not increase that dimension. The upper bound for the component is therefore $|I|$.
* On the [formal coordinates of the two cycles](jets.md#1-two-groups-of-planes) impose equality of adjacent scalings precisely along the uncut edges. Use the logarithms of successive scaling ratios on the first half of each string for $x_i$, using reciprocal scalings on its second half. The change from logarithms of positive-weight scalings is triangular with diagonal one, except for a final two at even length. It is invertible in characteristic zero. The surviving $|I|$ coordinates give actual variations of the complementary Frobenius, since the scalings are constant on each retained simple interval. They arise from the torus of the twisted quotient. The [quadratic place differential](jets.md#2-a-place-and-its-differential) has full rank on the ambient variables and therefore on each such coordinate subspace.
* Thus the map of the completed coarse local ring of this branch to the power series ring in these $|I|$ coordinates is surjective by formal inversion. Its source is a domain by normality and [excellence for local rings of finite type over a field](https://stacks.math.columbia.edu/tag/0C2T). The dimension upper bound now forces injectivity. The case of every edge cut is the zero orbit and gives the ambient ring itself. The evaluation maps to the other completions are the indicated coordinate restrictions, since they agree with the explicit families. This argument uses a single spherical point as a chart on each branch. The different starting points above the same spherical system need not be distinguished by this chart.

By [GLR, Corollary 1.4.8](https://arxiv.org/pdf/2612.29494#page=23) and [Lemma 2.3.3](https://arxiv.org/pdf/2612.29494#page=25), each orbit contributes sections of a line bundle via a finite morphism. Completion separates its finitely many points above $\sigma_m$ and each completed line bundle is free of rank one. Thus the completed graded pieces are copies of $R_I$, one per subset, summed **within** an orbit. This uses full support. It also uses the classical finiteness over a local Hecke algebra from [Gaitsgory, Lin and Reeves, Theorem 4.4.2](https://arxiv.org/pdf/2602.11343#page=49), so the modules under consideration are finite over noetherian rings.

For $1\le m\le4$ the split groups on the automorphic side are of types $D_{4m}$ for odd $m$ and $B_{4m}$ for even $m$. In characteristic 17 the four [full-support checks](unramified.md#4-from-parameters-to-dimensions) work in precisely the same way. All linear Levi blocks have size at most 16. In odd orthogonal type the signed Weyl group allows all signs, so characteristic coefficients suffice. The even orthogonal case also uses the Pfaffian. For larger $m$ we require the needed spectral hypotheses separately. In particular a linear block of size 17 prevents reusing the trace-form argument on its center.

The top orbit corresponds to $I=\varnothing$, hence to a line. Under the same inputs the dimensions of the relevant *algebraic discrete graded* spherical spaces are those of [the parity table](parity.md), by ellipticity of the complementary parameters, purity in GLR Proposition 2.1.6 and exhaustion. This count includes $m=1$. At $m>1$ it gives upper bounds on cusp dimensions.

## 3. A finite obstruction on the axes

The following argument is commutative algebra. Let $\mathfrak m$ be the origin of $R$, and write the completed extension as
\[
           0\longrightarrow B\longrightarrow M\longrightarrow K\longrightarrow0.
\]
Use the filtration with lower pieces $R_I$ just calculated. A splitting is equivalent to an eigenvector lifting the top line, because an $R$-map from $K$ picks out an element annihilated by $\mathfrak m$. Every nonempty $I$ gives a positive-dimensional domain and has zero socle. Thus no vector supported only at the point can lie in $B$. Here the socle is the subspace killed by the maximal ideal.

This criterion passes between completion and the original module. The common kernel of the finitely many generators of the point ideal commutes with flat localization and completion, and is already a vector space over the residue field. A nonzero such subspace of the compactly supported functions is cuspidal by [GLR, §2.6.1](https://arxiv.org/pdf/2612.29494#page=28). Conversely any locally finite nonzero contribution at the point contains a common eigenvector. The absence of a lower socle also gives uniqueness of a lift of a fixed top vector.

**Discard the higher-dimensional lower pieces.** The pieces with $|I|\ge2$ occur in a closed lower part of the filtration after completion. For this, compare the partitions with the common repetition of four removed. A one-cut partition has one full block $m$ and at most three more blocks. Any partition dominating it must retain a full block and have at most four blocks in total. A multiple-cut partition has either no full block or at least four further blocks besides it. Necessity of dominance for orbit closure follows by semicontinuity of the ranks of all powers. Hence one can take the union of closures of the multiple-cut orbits. The closed-support filtration and intersection property are as in [GLR, Corollary 1.1.7](https://arxiv.org/pdf/2612.29494#page=18).

Call the resulting submodule $B_0$. For $|I|\ge2$,
$\mathrm{Hom}_R(K,R_I)=\mathrm{Ext}^1_R(K,R_I)=0$
by the Koszul complex, since at least two variables are regular in succession. This vanishing passes through the filtration to $B_0$. The exact sequence for $B_0\subset B$ gives an injection
\[
       \mathrm{Ext}^1_R(K,B)\hookrightarrow
       \mathrm{Ext}^1_R(K,N),\qquad N=B/B_0 .
\]
Thus splitting can be decided on $M/B_0$. The higher-dimensional pieces may constrain which extensions are realized. They provide no additional obstruction once the projected extension splits.

**Reduce to dimension $d$.** Suppose $d>0$, set $t=x_1+\cdots+x_d$ and $A=K[[t]]$. The module $N$ has one axis $R_{\{i\}}$ per coordinate. These are free of rank one over $A$, so $N$ is free of rank $d$. Choose any lift $w$ of one on top, now in $M/B_0$. The exact criterion is
\[
          \boxed{[tw]=0\quad\text{in}\quad Q=N/tN.}
\]
Indeed the class is independent of the lift. If it vanishes, correct $w$ by an element of $N$ to arrange $tw=0$. Each $x_iw$ then belongs to $N$ and is killed by $t$, hence is zero. The converse follows by choosing a splitting. This argument also shows that $[tw]$ lies in the socle of $Q$. At $d=0$ there is no obstruction.

**Identify the data in $Q$.** Over $K((t))$ the axes have distinct characters, with $x_i=t$ on just the $i$-th and zero on the others. They split simultaneously, for instance by taking one linear combination with all its eigenvalues distinct. Normalize the resulting coordinates so that the projection of $N$ to each axis is exactly $A$. Applying $x_i$ shows $t A^d\subset N\subset A^d$. Consequently for a subspace $L\subset K^d$ with all coordinate projections onto,
\[
       N=\{f\in A^d:f(0)\in L\},\qquad
       Q\simeq L\oplus(K^d/L),\qquad
       x_i(l,\bar v)=(0,\overline{l_i e_i}).
\]
The two coordinates are the constant and the linear coefficient modulo $L$. The description allows changes of scale on the axes. It gives
\[
 \mathfrak m^2 Q=0,\qquad
 \dim_K\operatorname{soc}Q=d-\dim L+\#\{i:e_i\in L\}\le d .
\]
Both the zeroth and the linear coefficients can matter. No higher coefficients are required in this quotient.

### Two controls for the distinction

At $m=2,3$ both axes lie in a **single** orbit layer, so $N$ splits as the two axis rings and $L=K^2$. There are at most two scalar obstructions. At $m=4$ the two kinds of one-cut partitions after suppressing the common repetition are $(4,2,1,1)$ and $(4,2,2)$. The second dominates the first. Distinct orbit layers permit an extension in the abstract model.

For example, on two axes take $N=\{(f,g): f(0)=g(0)\}$ and $M'=A^2$ with quotient $f(0)-g(0)$. Take $w=(1,0)$. The two corrections for $x_1 w,x_2 w$ can be solved separately, and $tw=(t,0)$ vanishes in $N/\mathfrak m N$. But $tw$ survives in $N/tN$ since $(1,0)$ has incompatible constants. The exact sequence does not split. Replacing $M'$ by $N\oplus K$ gives the same graded pieces and a split extension. One may add the two unused axes and all higher pieces by direct sums. These examples show what the graded list alone cannot decide. They do not identify the actual automorphic module.

This yields a concrete question for the project's arithmetic cohomology and search lines. Compute the shared-constant subspace $L$ and the image of $tw$ for an actual automorphic extension, with $m=2$ as the first case. Taking a rank, a trace or even the complete table of Jordan partitions beforehand loses the very attachment that must be tested.
