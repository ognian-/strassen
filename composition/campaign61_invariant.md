# LXI · When period measurements decide support

[Question and scope](lxi_hodge/scope.md) · [Previous argument](lxi_hodge/followup.md) · [Forecast](sixtyone/invariant.md) · [Evidence](../artifacts/campaign61/invariant.json) · [Tests](../test_composition61_invariant.py)

Fix a smooth hypersurface $X=V(F)\subset\mathbb P^{n+1}_{\mathbb C}$, $n=2p>0$, degree $d$. Take a nonzero section represented by a homogeneous polynomial $f$ of degree $1\le k\le d$. Write $D=V_X(f)_{\mathrm{red}}$. Throughout, use Betti cohomology over $\mathbb Q$ unless another coefficient system is specified. The question is whether a given class $\alpha$ in the middle degree becomes zero on $X\setminus D$.

There are three different observations of the **same marked vector**.

1. Does it stay Hodge to every order in the indicated family?
2. Does it return to itself after every loop?
3. Is it supported on $D$?

The second and third questions agree on **every** middle class. For primitive rational Hodge inputs the first asks whether the orbit is finite. For $k<d$ and $d\le (p+1)(d-2)$ the three answers agree, **without any smoothness assumption on the section**. This also covers a [single complex $(p,p)$ character](campaign61_invariant_moving.md#a-single-complex-character-also-works-below-the-degree) and includes $d=33$ on the fourfold for every $k<33$. At $k=d$ all Taylor tests can pass even for a smooth divisor supporting no nonzero primitive class.

The proofs below reconstruct and extend the proposed tests. They use standard Hodge theory and a hyperplane monodromy theorem with its hypotheses checked separately. They do not prove existence of a support at one of these degrees, algebraicity of all supported classes or a descent statement for cycles. They carry no literature-priority claim.

| Result | Argument or test |
|---|---|
| All sections of degree below $d$ in the stated degree range | [Veronese model and independent argument for nodes](campaign61_invariant_moving.md) |
| Effective bound on the number of Taylor orders | [Local length, uniform polynomial matrices and exact Fermat costs](campaign61_invariant_jets.md) |
| One class, five powers, an actual infinite orbit and a finite nontrivial orbit | [Fermat quartic surface](campaign61_invariant_quartic.md) |
| Cost at degree 33 of the last pure power | [Character test](campaign61_invariant_jets.md#the-degree-33-return) |

## Support is the fixed part

Set $S=\mathbb C[x_0,\ldots,x_{n+1}]$, $A=S_{d-k}$, and write $B\subset A$ for the open locus where $X_g=V(F+fg)$ is smooth of degree $d$. This is a connected Zariski open containing $0$. The monodromy acts on the entire marked fiber at $0$. Then
\[
 \ker\big(H^n(X)\to H^n(X\setminus D)\big)
      = H^n(X)^{\pi_1(B,0)}.                                      \tag{1}
\]

**First inclusion.** Localization and duality identify the kernel with the image of $H_n(D)$ in $H_n(X)$ after Poincaré duality. Indeed $H^n_D(X)$ is identified with the Borel–Moore homology of $D$ in degree $n$, ordinary homology here by properness. The maps of $D$ into the fibers are the restrictions of one map from $D\times B$ to the family. Over a trivialized interval of any path they are homotopic, including for singular $D$. Thus each image vector is transported by this one family and every loop fixes it. If the vector is Hodge, its type is preserved as well. The homology maps have flat kernel, and by strictness their image is a quotient of one fixed mixed Hodge structure with the usual duality twist.

**Converse.** In $\mathbb P^{n+1}\times A$ take the incidence variety $T$ of $F(x)+f(x)g(x)=0$. Retain two open subsets.

* $T_B$ is the smooth projective family over $B$. It is irreducible since its smooth positive-dimensional hypersurface fibers are connected and $B$ is smooth and connected.
* Over $U=\mathbb P^{n+1}\setminus V(f)$ the set $T_U$ is an affine bundle of rank $\dim A-1$. The evaluation to $\mathcal O(d-k)$ is surjective, and specifying $-F/f$ specifies one point of the line bundle in each fiber. This also covers rank zero.

The intersection contains $X\setminus D$ at $g=0$ and is therefore dense in both smooth irreducible opens. Take a smooth projective compactification $K$ of their union, for example by resolving the closure away from that union. It also compactifies $T_B$. By the [global invariant cycle theorem, Charles–Schnell, Theorem 33](https://arxiv.org/pdf/1101.3647#page=21), any invariant vector is the restriction of a class in $H^n(K)$.

Restrict this lift to $T_U$. Pullback identifies $H^n(U)$ with $H^n(T_U)$ as mixed Hodge structures by affine-bundle invariance and functoriality. The image from $K$ must lie in $W_n H^n(U)$. This is the [lowest-weight image of a compactification](https://arxiv.org/pdf/0708.0130#page=1), here the image of $H^n(\mathbb P^{n+1})$. No normal-crossings assumption on $V(f)$ is necessary. For example, with $N=n+1$ the cokernel of restriction injects into
\[
 H^{n+1}_{V(f)}(\mathbb P^N)\simeq H_{2N-n-1}(V(f))(-N),
\]
of weights at least $n+1$ by properness. But $\mathcal O(k)$ is trivialized on $U$ by $f$, so $h|_U=0$ rationally. The class $h^p$ generates that ambient cohomology and $p>0$. Hence the restriction to $T_U$ and then to $X\setminus D$ is zero.

This is why lifting only over a small contractible disk is insufficient. One must have both the entire family over $B$ and the entire affine bundle over $U$ available in the argument. For $k=d$ a different lift of the same section adds a scalar multiple of $F$. This changes the pencil coordinate and possibly the affine point at infinity. Equation (1) gives the same fixed part. For $k>d$ the family has no nonzero multiplier and (1) need not hold.

**A boundary on the ambient argument.** For a smooth projective ambient $Y$ the same argument with a globally generated multiplier line bundle and connected smooth hypersurface fibers gives
\[
 H^n(X)^{\pi_1(B)}=
 \operatorname{im}\big(H^n(Y)\to H^n(X)\big)+
 \ker\big(H^n(X)\to H^n(X\setminus D)\big).
\]
Indeed subtract an ambient lift of the lowest-weight restriction before the last step. The two summands need not be disjoint. Dropping the ambient one requires an argument. For instance on $Y=A_0\times\mathbb P^1$ with $A_0$ an abelian surface, embed $A_0$ as a constant slice. Every class is ambient. More generally, to realize this difference with a nonempty proper moving section, take $X$ the graph of a pencil without base points on $A_0$, defined by a section of $L\boxtimes\mathcal O(1)$ for the induced line bundle $L$. Take $f$ another such section. Restriction gives a divisor in $|2L|$ when the determinant of the two pairs is nonzero. Its curve components can support only $(1,1)$ classes, whereas all of $H^2(A_0)$ is fixed. One explicit choice is $A_0=E_1\times E_2$, a degree-two map $E_1\to\mathbb P^1$ with coordinate sections $a,b$ and equations $a s+b t$ and $b s-a t$ in fiber coordinates $[s:t]$. The determinant $-a^2-b^2$ cuts a nonempty finite union of fibers over $E_1$. The multiplier bundle is trivial. On the smooth locus the graph or its linear change of fiber coordinates is still a connected surface.

## One generic pencil suffices

For $\dim A=1$ the line is already the full family. Otherwise write $\Delta(g)$ for the discriminant of the moving equation. If constant, $B=A$ and there is nothing to prove. Remove repeated factors for the next argument. The discriminant does not vanish at zero. There is a nonempty open set of directions $[u]\in\mathbb P(A)$ where the polynomial in $t$ obtained on $g=tu$ has constant degree and distinct roots. Indeed the projection of the reduced discriminant to the directions is generically finite and separable on each component, and one excludes the directions of its points at infinity. Equivalently a reduced factor cannot divide its own radial derivative unless it is homogeneous, which a nonconstant factor nonvanishing at zero cannot be.

Over these directions take the tautological line bundle with the punctures deleted. This is a locally trivial topological bundle with a zero section, by local continuous separation of the roots. Evaluation from its total space to $B$ surjects on fundamental groups. Off the zero section it is an isomorphism onto a dense open of the smooth $B$. A loop based at a point in that open can be displaced from the closed complex complement by transversality. Move the basepoint from zero to such a point along a good punctured line. In the bundle, fiber loops and lifts of base loops by the zero section generate the fundamental group by the homotopy sequence. The latter evaluate to constant loops. This proves surjectivity from **one good radial line through zero**, including on the monodromy representation. Based meridians around its distinct punctures suffice. Their number is bounded by $(n+2)(d-1)^{n+1}$ for $d\ge2$ by the degree of the resultant of the partial derivatives. This bounds the generators. A specified class may need fewer tests.

There is also a second, cohomological argument for the fixed part alone. For $k<d$ take a general $g$ cutting a smooth divisor $E$ on $X$. Apply (1) with the degree-$d$ equation $fg$ to the radial line. The image of $H_n(D\cup E)$ in $H_n(X)$ is the sum of those from $D$ and $E$. In the Mayer–Vietoris sequence the next term $H_{n-1}(D\cap E)$ has weights at least $1-n$. Thus the weight $-n$ part comes from the two individual homologies by strictness. This is all that can map to the pure target of weight $-n$. The image from $E$ is ambient by weak Lefschetz on $H^{n-2}(E)$ and the Gysin formula. This includes $n=2$. The ambient class $h^p$ is already supported on $D$, since $k h$ is the divisor class with its scheme multiplicities. This argument gives equality of fixed spaces whenever $E$ is smooth, even if the line was not proved to generate the full group. If $E$ is singular the [quartic example](campaign61_invariant_quartic.md) includes a strict enlargement.

## What all Taylor orders test

Take now a rational primitive Hodge vector $\alpha$. Pair its flat continuation with a moving frame of $F^{p+1}$, the Hodge filtration. The cup pairing and the reality of $\alpha$ make vanishing of these pairings equivalent to type $(p,p)$. Use holomorphic germs at zero, including the constant terms.

**All Taylor orders vanish for all multipliers if and only if the monodromy orbit is finite.** In fact testing all orders on one good pencil is equivalent.

* Vanishing gives the holomorphic identity locally, hence throughout the universal cover. In particular each monodromy translate is Hodge at the original fiber. The rational span of the orbit is monodromy stable, and the primitive polarization is definite there up to sign by the Hodge–Riemann relations. Intersect the span with the integral lattice modulo torsion. This is a full lattice preserved by the action. Its isometry group is finite, since each basis vector has finitely many possible images of its own norm. The pencil version uses the surjectivity just proved.
* Conversely take the connected cover associated to the stabilizer, of degree exactly the orbit size. It is finite étale by the [Riemann existence theorem, Milne, Theorem 3.4](https://www.jmilne.org/math/CourseNotes/LEC.pdf#page=28). Apply global invariant cycles on the cover to a smooth compactification of the pulled-back total space. The image of its cohomology in the fiber is a flat quotient with constant Hodge structure, by strictness and the constant kernel as above. Thus the specified class, of type $(p,p)$ at the marked point, retains its type. This gives every Taylor identity at the origin.

The cover is minimal for single-valued continuation of the class. It need not carry a chosen cycle with no further choices. Its existence alone cannot give support downstairs. In (1) the orbit must have **one** element. In the degree range of the [moving-part proof](campaign61_invariant_moving.md), the full family at $k<d$ has no finite moving part, so the two tests coincide there.

### Integral cost of checking an orbit

With integral monodromy matrices available, there is a separate finite stopping rule. Clear denominators of the input and take the lattice generated by its orbit inside the torsion-free Betti lattice. Iterating addition of generator images and inverse images stabilizes by Noetherianity. If its rank is $r$ and the orbit finite, the induced action is a finite subgroup of $\mathrm{GL}_r(\mathbb Z)$. Reduction modulo three is injective on that subgroup. For completeness, a nonidentity element of prime order in the kernel would have the form $1+3^a C$ with $a\ge1$ and $C$ nonzero modulo three. Raise to that prime order. The linear term has lowest valuation for prime order different from three, and likewise at three because the other two binomial terms have valuation at least $a+2$. Both contradict identity. Passing to a prime-order element rules out all torsion. Thus enumeration through closure or more than $|\mathrm{GL}_r(\mathbb F_3)|$ distinct vectors decides finiteness. This bound can be enormously larger than the needed observation count.

For **fixation** it suffices to test the marked vector modulo three in the orbit-generated lattice itself. If all generators fix its residue, the reduction of the lattice is generated by just that vector. Thus its rank is at most one. For a nonzero input the only possible actions are signs, distinguishable at three. With a known finite orbit, equality of all action matrices modulo three detects equality integrally, but individual residues in an arbitrary larger lattice can still coincide. The [four-line comparison](campaign61_invariant_quartic.md) exhibits the latter loss. This distinction between an observation lattice and a realization lattice parallels the [LIV arithmetic readback problem](campaign54_hodge.md).

## Boundaries and verification

The argument uses exact comparison data when evaluating a period, and requires separate justification of any computed monodromy matrices. The uniform jet bound in the companion chapter concerns equations of section degrees **strictly below** $d$ in its degree range. There is no asserted upper bound on the section degree needed for an arbitrary rational Hodge class. A support of a class and its expression by specified algebraic cycles remain separate outputs, including on a resolution.

The [script for the character and degree bounds](sixtyone/invariant.py) and the [Picard–Fuchs replay](sixtyone/invariant_pf.py) have deterministic evidence. From the repository root run

~~~sh
for panel in invariant invariant_pf invariant_planes; do
    python -B -m composition.sixtyone."$panel" --out "/tmp/$panel.json"
    cmp "/tmp/$panel.json" "artifacts/campaign61/$panel.json"
done
python -B -m unittest -v test_composition61_invariant
~~~

Formal proofs are not claimed. The incidence family, cover argument, primitive character enumeration and chosen rational periods have different hypotheses. In particular tests in the character basis only become rational claims after a comparison or an explicit rational projection.

## Return to the historical inverse Chern question

[Two planes and a weighted cycle](campaign61_invariant_planes.md) reconstructs the Theory 123 tangent change from 27 to 47 and the Theory 146 plane inventory. The same tangent rank occurs when no single projective complete intersection can produce the marked vector. A [quadratic obstruction and a transverse Catalan algebra](campaign61_invariant_slice.md) separate equal and unequal weights. The latter calculation also supplies a direct return to the planar arithmetic study. The [replay](sixtyone/invariant_planes.py) has its own [evidence](../artifacts/campaign61/invariant_planes.json) and can be run as the additional panel named invariant_planes above.
