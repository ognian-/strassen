# Reusing the degree-seven graph in both directions

[Study](campaign63_strata.md) · [Elliptic pencils](campaign62_pencils.md#an-actual-k3-reading) · [The same regulator tests on the scrolls](campaign63_strata_regulators.md) · [Finite checks](sixtythree/strata.py)

Use the actual elliptic K3 $S$ in [van Geemen–Schütt §7.6](https://www.cambridge.org/core/journals/forum-of-mathematics-sigma/article/on-families-of-k3-surfaces-with-real-multiplication/26D90B781A518CB95969B4473C8852C8). We use their Picard rank 16 and degree-seven map with two-form multiplier $\sqrt7$ as inputs. Put
$$
 A=t^2+13t+49,\quad B=t^2+5t+1,\quad C=t^2-49,\quad
 D_0=t^4+14t^3+63t^2+70t-7 .
$$
The equation is $y^2=x^3-27ABC^2x+54AD_0C^3$. Let $\lambda(t)=49/t$. Use the minimal smooth projective model. Its generic elliptic curve over $\mathbf Q(t)$ has the indicated origin.

## An identity already in rational Chow

Replace the generic map $g_t:E_t\to E_{\lambda(t)}$ by the pointed map obtained by subtracting the image of the origin. This preserves the differential on the generic curve and the multiplier on the base-wedged two-form. The result is a degree-seven isogeny. It is defined over $K=\mathbf Q(\sqrt7)$. Indeed the degree-seven kernel is algebraic over the function field, and so is the pointed identification with the target. An isogeny with a prescribed pullback multiplier on the invariant differential is unique in characteristic zero, by subtracting two homomorphisms. The two-form multiplier prescribes this differential using the known base derivative and rational differential trivializations. Hence automorphisms fixing $K(t)$ fix the map. The nontrivial constant conjugation $\sigma$ sends it to the negative isogeny. The composite $g_{\lambda(t)}g_t$ is $[7]$ by its differential and $\lambda^2=1$ as a base operation. Thus the inverse-direction isogeny is exactly the dual.

On $S^2$ take the rational projector $P$ to the transcendental part of $H^2$. More explicitly, from the diagonal subtract $S\times o,o\times S$ and
$$
             \sum_{i,j}(N^{-1})_{ij}D_i\times D_j ,
             \qquad N_{ij}=D_i\cdot D_j .
$$
Take a degree-one point $o$ on the zero section. Use for the $D_i$ the fiber, origin and the components away from the origin of the $I_7$ and two $I_0^*$ fibers of the [checked pencil](campaign62_pencils.md#an-actual-k3-reading). The fiber and origin give a unimodular rank-two block. The root lattices are $A_6,D_4,D_4$ with negative sign. Thus $|\det N|=7\cdot4\cdot4=112$ and these classes exhaust the rational divisor space by the given rank. The sum is defined over $\mathbf Q$ by invariance under the permutations of components, using rational descent by trace. The product rules give $P^2=P$ and $P^t=P$ in rational Chow. Picard degree zero on the K3 is trivial.

Let $\Gamma$ be the closure of the graph of the pointed map, $G=P\circ\Gamma\circ P$ and multiply correspondences by composition. Then in $CH^2(S_K^2)_{\mathbf Q}$,
$$
                G^2=7P,\qquad G^t=G,\qquad \sigma G=-G .
                \tag{1}
$$
In particular this reuse claim is stronger than comparing the two actions on the periods.

Here are details on the boundary of the graph calculation.

* The span of exterior product correspondences of total codimension two is a two-sided ideal under composition. Composing with an exterior product just acts on its first or last slot by the correspondence or its transpose. Projection by $P$ on both sides kills the ideal, since one side is either the whole surface or a divisor.
* On the generic elliptic product, divisor classes modulo the two slices are determined by the homomorphism of the two Jacobians. This follows by rigidification along the two origins and the see-saw principle. A graph realizes the pointed homomorphism, its transpose the dual. Hence each identity in (1) holds on its appropriate generic fiber modulo slices when using the unprojected graphs. For the square one first composes the graphs on the smooth common open. The two base equations are independent in three factors and the graphs compose there with multiplicity one.
* Closing a generic slice leaves a correspondence supported over a curve on one side. After normalization of that curve the surface component is a divisor on the curve times $S$. Since $\operatorname{Pic}^0(S)=0$, after descent with rational coefficients its class is a sum of the two kinds of slices. Its push therefore lies in the product ideal. The same holds for any piece over a point in one factor. Remaining vertical components of the matching loci are products of fiber components. These observations apply by localization after shrinking the common open to spread the generic rational equivalences. Inserting $P$ changes nothing modulo the product ideal and removes that entire error. This proves (1).

The cohomology contraction is the trace of the transpose followed by the other action. Since $\dim T=22-16=6$ and $G$ acts there with square seven, the irreducible rational polynomial $x^2-7$ gives trace zero. Thus
$$
                  (P,P)=6,\qquad (P,G)=0,\qquad (G,G)=42 .
$$
The graph acts on the two slots as $P\mapsto G,\ G\mapsto7P$, giving a physical non-isometric exchange with known gain. Repetition of the raw graph without the projection would also retain vertical, extreme and divisor terms.

## The two constant symbols and the reverse boundary

On $S_K^2$ form $e_7=P\{5\}+G\{7\}$ and $f_7=P\{35\}$ in $CH^3(S_K^2,1)_{\mathbf Q}$. Intersection and trace with $P/6,G/42$ give exactly the unit rows of [the scroll calculation](campaign63_strata_regulators.md#two-cycles-and-their-exact-contractions). On the particular input $G\{5\}$, the raw identity projection gives zero and the raw graph projection gives $42\kappa 5$. With the indicated normalization these two axes split a Tate plane over $K$. Its least coefficient ranks for $e_7,f_7$ are two and one. The pushout, embedding, return and enlarged-weight examples therefore have exactly the degree and splitting proofs given for the scrolls.

The finite-place linear comparisons of $e_7,f_7$ over $K$ remain true. Their metric interpretation changes. On the valuation input above 7, exchanging the two normalized axes changes the squared norm by a factor of seven. At a coefficient prime different from 5 and 7 the two squared lengths divided by six are $u^2+7v^2$ and $(u+v)^2$ in the notation of the scroll calculation. Equality would require $u=3v$, which was excluded. At coefficient 7 itself the valuation and logarithm already give distinct local ranks.

Replace the constants by two free coordinates $x,y$. The signed residues of $P\{x\}+G\{y\}$ give **the actual Chow correspondences** $P,G$ at zero in the two coordinates, with their negatives at infinity. Conversely the single cycle $G\{x\}$ gives both $G$ at its boundary and, after composing on the output with $G/7$, the cycle $P\{x\}$ by (1). Thus one projected input graph is sufficient as a generator under composition and rational combinations. Zero inputs cannot supply a nonzero cycle, and the identity projector alone generates only its own line. This operation is distinct from producing a two-direction extension from one fixed unit symbol. After restriction to a free circle, residue detects whether the correct geometric projector was used.

## Arithmetic descent by changing the scalar

A higher cycle can retain the real multiplication direction over $\mathbf Q$ even though $G$ changes sign. Take
$$
             a=\frac{2+\sqrt7}{2-\sqrt7}
                =-\frac{11+4\sqrt7}{3},\qquad \sigma a=a^{-1}.
$$
By (1) the class $G\{a\}$ is invariant in rational Chow and descends by half the trace. Consider
$$
                        w=P\{5\}+G\{a\}.
$$
Above 3 the two factors $2\pm\sqrt7$ vanish at opposite primes, each with order one since their norm is $-3$. Hence the marked $G$-readings there have opposite unit valuation coefficients. The $P$-reading is seen above 5. The global coefficient over $\mathbf Q$ here splits as an ordinary Tate line and a Tate line twisted by the nontrivial character of $K/\mathbf Q$. This follows directly by conjugating the two cycles defining the inclusion and projection. Both summands are needed since both projections are nonzero already over $K$. The first two-symbol example $e_7$ itself lacked this invariance.

**Reverse the test at thirteen.** Seven is a nonsquare modulo 13, so the coefficient completion $K_{13}$ is the unramified quadratic extension. Both 5 and $a$ are units. Their logarithms are nonzero and lie in the invariant and anti-invariant directions for conjugation. Thus the local Kummer class of $w$ after restriction has rank **two over $\mathbf Q_{13}$ from units alone**. In the [finite control](../artifacts/campaign63/strata.json),
$$
      5^{12}\equiv1+13\pmod{169},\qquad
      a^{14}\equiv1+26\sqrt7\pmod{169}.
$$
Consequently the logarithms divided by 13 are $12$ and $2\sqrt7$ modulo 13. Replacing $a$ by 7 restores the rank-one unit observation but destroys the arithmetic descent of the second symbol. At the [two marked Kummer places](campaign63_strata_kummer.md#actual-independent-readings) the same rational prime splits in $\mathbf Q(i)$ and gives two different geometric measurements. A rule using only the number of rational primes would miss both mechanisms.

These constructions use one actual K3 graph and the given real multiplication field. They do not construct correspondences for the remaining odd-prime real multiplication problems, nor do they identify an unprojected rational graph with its projected class.
