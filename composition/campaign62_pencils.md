# Can two pencils detect a missing real multiplication?

[First prediction](lxii_hodge/predictions.md) · [Local widths](sixtytwo/pencils.py) · [Exact checks](../artifacts/campaign62/pencils.json) · [The next rank](campaign62_incidence.md)

**A small source genus can forbid a residual Hodge measurement in arbitrarily high degree on the other side.** For an endomorphism field of odd prime degree $d$, genus less than $d$ on either side suffices below. Simple nodes give a separate square obstruction. A change of local width restores detection in an explicit elliptic example.

Let $S$ be a projective complex K3 surface, $T=\mathrm{NS}(S)_{\mathbb Q}^{\perp}\subset H^2(S,\mathbb Q)$, with $E=\operatorname{End}_{\rm Hdg}(T)$ totally real. The cup adjoint acts trivially on $E$, since on the period line it gives complex conjugation and this embedding is faithful. Identify a Hodge endomorphism $a$ with its middle class $[a]$ on $S\times S$, using the cup form for the dual factor. This is primitive for any external product polarization and
\[
 ([a],[b])=\operatorname{Tr}_{T}(a^\dagger b).
\]
Choose $a\ne0$ of trace zero. It misses every product of divisors, both extreme Künneth classes and the diagonal. It even misses all rational Hodge isometries of $T$, since $x^2=1$ allows only $\pm1$ in this field. This residual is relative to that explicit list. We make no assumption of nonalgebraicity.

## Why actions on curves constrain the surfaces

Resolve two pencils to $p_i:S_i\to B=\mathbb P^1$ with connected smooth general fibres, identifying bases by a projectivity. A section of tensor rank two cuts the matching locus $s_0t_1-s_1t_0=0$ up to fixed components. A nonzero restriction would give a supported rational Hodge witness. The [resolution argument](campaign61_weave_support.md#resolving-and-lifting) and Lefschetz $(1,1)$ on the resolved threefolds give a rational algebraic surface combination. Take strict transforms of components dominating both factors. Components projecting into a proper curve on one side act trivially on $T$.

Correspondences on $S_i\times_B S_j$ of dimension two with rational coefficients act both on the $H^1$ of the general curves and on the $T$ of the total surfaces, canonically identified with $T$ since blowups add only divisor classes. **The first action determines the second.** Vertical components kill $T$. On a smooth open a horizontal combination is a relative divisor. Suppose its mixed Künneth class vanishes. Clear denominators and choose origins on the curves after finite base extension. Subtract both slice bundles. The normalized line bundle defines a homomorphism of Jacobians by varying its degree-zero restrictions. The mixed action is the induced map on first homology. Vanishing on one smooth fibre gives vanishing throughout the open by flatness. A homomorphism of complex tori is determined by this action. Thus the relative homomorphism vanishes and the bundle on the generic fibre is trivial by see-saw. Trace the two slices back from the extension and divide by its degree. Close the slices and the rational equivalence on the fibre product. Each slice projects into a curve on one side. Differences over omitted base values are vertical.

Both actions take transpose to adjoint. Composition on the smooth total surfaces has a cycle representative supported on matching base values by intersection with the middle diagonal. On the smooth open this gives composition of fibre correspondences. Indeed in three factors the two base equations are independent. Intersect the remaining relative divisors on that common base, then restrict to the generic point. Excess terms over bad fibres are vertical. Thus the image algebra on $H^1$ of self-correspondences maps **unitally** to a subfield of $E$. The diagonal gives the identity.

## Two obstructions

**Genus.** Let the cross-action be $A$ on curves and $b$ on $T$. Compose with the transpose. The minimal polynomial of $A^\dagger A$ annihilates $b^2$. Over $\mathbb C$ distinct generalized eigenspaces of an operator self-adjoint for an alternating form are orthogonal. Each is consequently nondegenerate of even dimension. Thus $\mathbb Q(b^2)$ has degree at most the first genus. Using $AA^\dagger$ gives the same on the other side. If $[E:\mathbb Q]=d$ is an odd prime, either genus below $d$ forces $b^2\in\mathbb Q$, then $b\in\mathbb Q$. This kills every trace-zero reading. Keeping only an operator on a $2g$-dimensional vector space would have lost a factor two.

**Simple nodes.** Suppose the first pencil has nonzero vanishing lines spanning $H^1$ after transport. Use positive turns with nilpotents
\[
 N_i(x)=m_i\langle x,v_i\rangle v_i
\]
for primitive vectors with a common sign convention. Require each corresponding second turn to be either trivial or a positive rank-one transvection of the same form. This condition excludes general higher-rank unipotent turns. If $Av_1\ne0$, intertwining gives $Av_1=c v_2$ with $c\in\mathbb Q^\times$ and $A^\dagger v_2=(m_1/m_2)c v_1$. Thus
\[
                   A^\dagger A v_1=(m_1/m_2)c^2 v_1 .
\]

Trivial second turns force $Av_1=0$. Spanning now forces $b^2$ to equal one of the resulting rational eigenvalues, including possibly zero. For simple nodes both widths are one. Thus $b$ is rational even in a real quadratic field. For ordinary Lefschetz pencils spanning follows by attaching the vanishing thimbles, since the total blown-up surface has first Betti number zero and the pencil has a section.

## A reverse test using a common marking

Suppose both rational local systems over the smooth open are absolutely irreducible and the simultaneous intertwiner equations admit $A\ne0$. Then $A$ is invertible, unique up to rational scalar, and $A^\dagger A=qI$. The invariant mixed line in $H^2$ of the curve product has type $(1,1)$. By the [global invariant cycle theorem](https://www.math.ens.psl.eu/~charles/AH.pdf#page=21) invariants are a Hodge substructure on the smooth fibre and the mixed Künneth projection respects that structure. A rational line of weight two has the asserted type. Split restriction from a smooth compactification resolving the fibre product over the bad fibres. A rational lift of type $(1,1)$ exists by polarizability. Lefschetz gives a divisor there and hence a supported cross-correspondence. By unitality $b^2=q$. The width test at a single nontrivial matched transvection now fixes the square class. In a real quadratic field a nonsquare $q$ yields detection of the one-dimensional trace-zero direction.

The [eight-letter control](../artifacts/campaign62/pencils.json) uses the positive transvections $U,V$ with off-diagonal entries $1,-1$ respectively. Compare $U,V^7$ with $U^7,V$. The first two letters force the line spanned by $\operatorname{diag}(7,1)$. Close by the inverse pair in reverse order, then repeat the block. Conjugate only the last block of the second representation by $U^7$. All local conjugacy classes, widths and the product relation survive.

The common space has dimensions $4,2,1,1,1,1,0,0,0$ on prefixes starting at zero. At letter six it disappears. One bit before commitment specifies which of the two representations is in force, or the sixth letter supplies it. This is a local-system counterexample with inverse caps. It makes no claim that both tuples are meridians of algebraic fibrations.

## An actual K3 reading

Use the degree-seven example of [van Geemen and Schütt, §7 immediately before Proposition 7.7](https://www.cambridge.org/core/journals/forum-of-mathematics-sigma/article/on-families-of-k3-surfaces-with-real-multiplication/26D90B781A518CB95969B4473C8852C8). Put
\[
 A=t^2+13t+49,\quad B=t^2+5t+1,\quad C=t^2-49,\quad
 D=t^4+14t^3+63t^2+70t-7 .
\]
The elliptic surface has equation $y^2=x^3-27ABC^2x+54ADC^3$. The [exact check](sixtytwo/pencils.py) gives $AB^3-D^2=1728t$, discriminant proportional to $tA^2 C^6$, and $j=AB^3/t$. The orders in the degree-24 discriminant at zero and infinity are one and seven, with nonzero fourth invariant there. At the two roots of $A$ they give type II and at $C=0$ type $I_0^*$ by the minimal Weierstrass orders. Their local monodromies have different traces. The rank-two local system is absolutely irreducible. A nontrivial unipotent forces its only possible invariant line to be real, and the order-six turns have no such line.

With the cross-map withheld from the inversion rule, any nonzero fibre action must match the two multiplicative places, the pair of starred fibres and the two type II places. Preserving the first two unordered pairs gives precisely $t,-t,49/t,-49/t$. The last pair removes both minus signs. Identity gives only the scalar line by irreducibility and the diagonal. Only $49/t$ can meet the requested nonsquare test, and it predicts square class seven. If the branch is initially hidden between the two surviving maps, the unordered fibre inventory cannot distinguish them. One matched multiplicative address suffices.

Now use the source's actual degree-seven rational self-map covering $49/t$, with action $\sqrt7$ on the holomorphic two-form. Its graph is contained in the predicted matching divisor. On $T$ it realizes that element up to transpose by faithfulness on the period line. Pairing against $[\sqrt7]$ gives $7\dim_{\mathbb Q}T$ and against the identity gives zero. This last calculation also works if a larger endomorphism field is present, since the real element is self-adjoint. The elliptic matching divisor itself is not ample. In any sufficiently high fixed ample power one may multiply its equation by a section of the complementary bundle, by eventual global generation. The reading then persists. No minimal ample degree is asserted.
