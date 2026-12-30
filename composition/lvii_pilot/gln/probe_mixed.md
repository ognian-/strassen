# From primary agreement to joint Hecke lists

[The fixed panel](probe_lift.md) · [Projected cofactor geometry](probe_geometry.md) · [Agreement at every prime](probe_primary.md) · [Final rank table](conjugate.md)

For the seven pairs in [the primary calculation](probe_primary.md), three fixed Gaussian character tests determine the four labelled products. We finish the proof here. The delicate point is *which primary components belong to the same entry*. Agreement of multisets in each primary quotient alone can lose this information.

Assume a discrepancy and retain the whole lifted group. Forgetting tags gives the free equalities. Applying any one primary evaluation gives the four label equalities with numerical tag coefficients. Primary evaluations collectively distinguish **individual** tags by the structure of finitely generated abelian groups. Thus whenever a free product position has multiplicity one, its two product tags agree already.

Use $L$ for the direction span of the free first input $A$ and $m$ for its mean. By [coprimality](probe_geometry.md#the-first-slot-projects-to-one-point), $A'$ has the same span and mean. A column is a projected position of $B$ modulo $L$. The occupied columns and their multiplicities agree for $B,B'$. Within a column $y$ the free equation and its primary versions read
\[
           AB_y=A'B'_y,\qquad CB_y=C'B'_y,
\]
with all exponent coordinates retained and the first-input projections understood separately in each label. A column of cost one forces $A=A'$ freely by the common mean, hence $B=B'$ freely by cancellation. Its one tag ratio fixes the multiplier relating $A',C'$ to $A,C$ at every primary evaluation. When $A$ has all positions distinct this forces a common tag multiplier for both first factors in the original group ring, contradicting [independence at a detecting evaluation](probe_lift.md#the-common-multiplier-and-its-symmetry).

## First rank two, second rank nine or eleven

If $A$ has distinct positions, [the projected hulls](probe_geometry.md#the-first-slot-projects-to-one-point) require at least six columns. One costs one since $b\le11$. This finishes the case as above.

Otherwise both first inputs have one position. Let $F$ be the hull of the multiplier **before** numerical specialization. Translate the supports of $\Delta_0,\Delta_1$ back by $-m,+m$ respectively to compare them with the same $B$ positions. When $F$ is a point, the two six-term sets overlap in at most two positions, so they require at least ten, with at most one repeat. Each set has an exclusive singleton. For nonpoint $F$, each requires at least [ten vertices](probe_geometry.md#cost-of-a-centrally-symmetric-summand), and each has a vertex outside the other hull by noncontainment. At least eleven positions are required. If this fits, all are single. Thus in either surviving case each label has an exclusive singleton.

For a singleton $y$ let $r_y$ be its $B'/B$ tag ratio. At any primary evaluation the sums of the two tags of $A$ and of $r_y A'$ agree. Apply the same result to the square of that evaluation to get equality of the second power sums. Therefore the products agree at every primary evaluation, and $r_y^2$ is independent of $y$ as an actual tag. All ratios differ by elements killed by two.

There are at most two ratios. Project to the finite 2-primary torsion summand, which is injective on the subgroup killed by two. Fourier inversion using its characters identifies the two projected multisets of $A$ and $r_yA'$ there. A nonempty multiset of size two has translation stabilizer of size at most two. This bounds the number of ratios, including when there are many involutions in the original tag group.

The two exclusive singletons must have different ratios. Each kills just one of $A-r_y A'$ and $C-r_y C'$ after stripping the common exponent in each. Hence *every* singleton contributes at most one position to the two discrepancies counted separately. A repeated position contributes at most two, also bounded by its cost. Total cost is at least $6+6=12$, impossible.

## Reduction for ranks three and four

From here $b\in\{3,5,7\}$ is prime, with $a=3$ or $4$ as in the primary calculation. [Collinear first supports](probe_geometry.md#the-first-slot-projects-to-one-point) have been excluded. If the first support is an affinely independent triangle at rank three or tetrahedron at rank four, the [simplex irreducibility argument](probe_primary.md#excluding-a-box) gives free equality of first inputs and then of second inputs.

In these dimensions $B$ has more than one position by dimension four of the free product. At any primary evaluation it is nonzero as a Laurent polynomial. Vanishing would require every multiplicity divisible by the evaluation prime, impossible with prime total and multiple positions. This holds also for $B'$. So $AC'=A'C$ numerically at every primary evaluation. The same irreducibility argument works with nonzero complex coefficients, making $A',C'$ common scalar multiples of $A,C$. As their positions are all distinct, primary separation of the individual ratios gives the impossible common multiplier in the whole group.

It remains to consider **four first slots spanning an affine plane**. Write $q$ for the number of projected $B$ columns. The projected cofactor hulls are two-dimensional, hence $q\ge3$. A singleton gives free equality as above. If no singleton exists then necessarily $b=7$ and the costs are $2,2,3$.

### Three projected columns

We use this geometry also when there is a singleton. For $q=3$, both projected discrepancy hulls, adjusted by $\mp m$, must be the same triangle on these columns. The common summand $\pi F$ must be a point, since a nontrivial summand of a triangle is a positive homothetic copy and cannot be centrally symmetric. Every projected cofactor position thus survives. In a fibre a nonzero tag-free scalar Laurent polynomial times a nonzero tag-valued polynomial cannot vanish, by looking at one tag at a time.

Use [the two off-diagonal cell sets](probe_geometry.md). For brevity denote their triangle vertices by $r_i,u_j$, so their varying parts are $r_i+u_j$ and $-r_i+u_j$ for $i\ne j$. Each projected triangle vertex receives one cell of each circuit sign by affine independence and the balanced three-against-three relation. Pairing opposite signs gives just six matchings. The following table describes the plane they kill for the first cofactor.

| Number | Matchings | Kernel |
|---|---|---|
| 1 | Same column in the array | Entire first coordinate plane |
| 1 | Same row | Entire second coordinate plane |
| 3 | One opposite pair of the six-cycle, then adjacent pairs | $\langle r_i-r_j,u_i-u_j\rangle$ for an edge $\{i,j\}$ |
| 1 | All three opposite pairs | Graph obtained by killing $(r_i-r_j)+(u_j-u_i)$ for all pairs |

The graph changes sign for the second cofactor. Killing the second plane gives opposite triangles. The mixed edge cases give $\{0,r,u\}$ versus $\{0,-r,u\}$ up to translation with $r,u$ independent. Only the entire first plane works. The projected triangles then already agree before translation, so $\pi m=0$.

After removing the common translate and the column monomial, the discrepancy polynomials in the three columns $YW,W,Y$ are respectively
\[
                   -s_i l_i f,\quad l_i f,\qquad
       (s_0,s_1,s_2)=(1,X,Z),\quad (l_0,l_1,l_2)=(X-Z,Z-1,1-X).
\]
Here the index $i$ selects the column, and the two entries refer to labels zero and one. Each column thus has at least two positions in each label. Its hull contains the segment of $l_i$ as a Minkowski summand. The three directions are pairwise nonparallel.

### Recovering the free lists in the absence of a singleton

Consider a cost-two column. If either free second pair is repeated, so is the other by reducing the column equality modulo two. A planar first input with four slots cannot have all multiplicities even. Equality of means then gives free equality of the first inputs.

Suppose free equality still fails. Both second pairs here are binomials and their directions are parallel. Indeed compare this column with the cost-three column by eliminating the first input in the free equalities. If the binomials had different directions they would be coprime, since a common Newton summand of nonparallel segments must be a point. One such binomial would divide a positive three-term sum. Set the binomial to zero with exponent variables of 2-power order. This is possible by taking roots of $-1$ on a common rational grid, and an odd sum of such roots cannot vanish.

Project along the shared direction $h$. Both second pairs have the same mean and project to the same location. The first inputs have the same projected multiplicities. A singleton first fibre would force the lengths of the second pairs to agree, giving free equality. Hence there are two first fibres of two slots each. In either fibre, the free comparison of products of two pairs determines the unordered two lengths, allowing zero, by the total width and the second sorted point from the bottom. If the second lengths differ, they are exchanged with the first lengths. Both are positive, so all four sums in each fibre occur singly. Primary equality now gives agreement of the individual product tags at all positions, contradicting the nonzero cofactor column. Thus we always have $A=A'$ and $B=B'$ freely.

## Four distinct planar first positions

A singleton second column settles this case, so consider costs $2,2,3$.

**No parallelogram.** As above $AC'=A'C$ numerically at every primary evaluation. Let $\theta_x$ be the $A'/A$ tag ratio at $x$. A unique ordered difference $x-z$ gives $\theta_x=\theta_z^\sigma$ as tags. A repeated nonzero difference requires either a parallelogram or three equally spaced collinear points. In the latter case the fourth point is joined by unique differences to all three, and the endpoints are joined to each other. In either allowed case the graph of unique differences is connected with a triangle, so the relations force a single $\sigma$-fixed multiplier.

**Parallelogram and a repeated cost-two column.** At odd primary evaluations this repeated pair is nonzero and the column gives a common scalar between the first vectors. At 2-primary evaluations use the odd column instead. Write $A$ up to translation as
\[
                        a_0+a_1 U+a_2 V+a_3 UV
\]
with independent monomials $U,V$ and coefficients of 2-power order. If $a_0a_3\ne a_1a_2$, enlarge the lattice so $U=x^m,V=y^m$. Apply Eisenstein in $y$ at a simple divisor of $a_0+a_1x^m$, which is coprime to the leading coefficient. Thus $A$ is irreducible. It cannot divide the cost-three column by the number of hull vertices and must divide $A'$ instead. Their identical Newton hulls force a constant quotient.

If $a_0a_3=a_1a_2$, set $U=-a_0/a_1$ and vary $V$ over all 2-power roots. These angular assignments lift since raising to any positive integer power is surjective on the union of the 2-power roots. The odd column stays nonzero at every such choice, forcing $A'$ to vanish identically in $V$ at that $U$. Interchange $U,V$ to get the second factor too. Since $A'$ has exactly the same four positions, it is proportional. This argument only needs these choices of roots. Other linear factors on an enlarged grid can have different orders. The odd column gives the same multiplier for $C,C'$. Individual ratios again agree before evaluation.

**Parallelogram and both cost-two pairs distinct.** Each such column needs two product positions of multiplicity at least two, since singleton products already agree and every discrepancy column needs two positions. Only a parallelogram edge can occur twice as an ordered difference. The second pair must therefore be an edge, and its two collisions are separated along the *other* edge, necessarily the direction of $l_i$. The two columns thus have independent second-pair directions. At each primary evaluation $A'/A$ equals both second ratios $B_y/B'_y$. Those belong to independent one-variable fields whose intersection consists of constants, by extending the two directions to independent coordinates. The same multiplier relates $C,C'$. We again get global proportionality.

## A doubled first position

Let $r$ be doubled and $u,v$ single on a triangle. At every primary evaluation we claim that $A'=\theta A$ and $C'=\theta C$ for the specific $A'/A$ tag ratio at $u$.

A singleton column proves this directly. Otherwise use the odd cost-three column at 2-primary evaluations. At odd primary evaluations the doubled coefficient cannot vanish, and $AC'=A'C$ gives proportionality by simplex irreducibility. The same reasoning works at two if $A,A'$ both retain their triangles, even if $C$ becomes a binomial since it is then coprime to $A$. If either first polynomial loses its doubled term, set the ratio monomial of its surviving binomial to the 2-power root cancelling it. Vary the remaining independent position over 2-power roots. Both odd columns stay nonzero. The other first polynomial must vanish for all these values, also losing its doubled term and becoming proportional. In all cases the second label gives the same multiplier.

The ratios of the two single slots and their $\sigma$ images thus agree as actual tags. Divide $A'$ by this $\sigma$-fixed tag and multiply $B'$ by it. The four input polynomials now coincide with their primed versions after each primary evaluation, using cancellation of the nonzero specialized $A$ to recover $B$. Every singly occupied $B$ position agrees as a tag. Write $D$ for the difference at $r$, necessarily nonzero, and $J=B-B'$, supported on repeated $B$ positions. Then
\[
 \Delta_0=e^r D B+A'J,\qquad
 \Delta_1=e^{-r}D^\sigma B+C'J.                         \tag{1}
\]
At a position with $J\ne0$, its two contributions from $u,v$ are nonzero before collisions, since single tags are units. At single $B$ positions the central contributions from $D,D^\sigma$ are nonzero before collisions.

### Three columns

A singleton is impossible since (1) would give only one position in its discrepancy column. For costs $2,2,3$ first consider the cost-two columns. A pair of distinct $B$ positions gives two positions in each discrepancy. At a repeated $B$ position $J$ must be nonzero since one position would not suffice. It gives the two off-centre positions and possibly the centre. All three would form a triangle with a segment summand, impossible. Each discrepancy in either column is therefore a pair. The two $l_i$ directions are different, so the common summand $F$ is a point.

Both cost-two pairs cannot be repeated since their discrepancy directions would both be $u-v$. Neither can both be distinct, since the shifts from label one to zero would both be $2r$ instead of two distinct $s_i$ exponents. Exactly one is repeated.

In the cost-three column $J$ cannot vanish. If it did, both labels need at least two occupied $B$ positions. Three singleton positions would all survive, impossible since $F$ is a point. With two positions both must survive in both labels, forcing the shift $2r$ already used. Thus $J$ is supported at one repeated position. Both off-centre pairs again occur, except that a possible extra single $B$ slot can interrupt only one of the four distinct offsets
\[
                     \pm(u-r),\qquad \pm(v-r).
\]
At least one label retains a pair parallel to $u-v$, contradicting the remaining direction.

### At least four columns

Now $q\ge4$. Let $M$ be the number of distinct $B$ positions and $d$ the number repeated. Each discrepancy has at most
\[
                        M+2d\le 2b-M\le10
\]
positions by (1).

If $F$ is not a point, [the symmetric summand bound](probe_geometry.md#cost-of-a-centrally-symmetric-summand) forces equality with $F$ a segment. Thus $b=7$, $M=q=4$, $d=3$. The column counts of vertices of $\Delta_0$ are $3,3,3,1$. All ten vertices are paired parallel to the segment. Its direction is transverse to $L$ because of the singleton column. Each three-point column is a translate of the same triangle on $r,u,v$. Project these triangles along the segment in four-space. Each remains a triangle, and the total projected multiplicity is even everywhere. Over the field of two elements this says the trinomial of that triangle times the sum of its three translating monomials is a monomial, supplied by the remaining singleton. A nonmonomial cannot be a unit of a torsion-free Laurent domain. Thus $F$ is a point.

The two discrepant supports are now exact translates of the six-cell cofactor sets. After subtracting $r$ for label zero and adding $r$ for label one, they meet in at most two points. Call a projected column active when $J$ is nonzero there. Without any active column the union alone would require ten $B$ positions. A lone active column contains at most three points of either cofactor, since every four are affinely independent. The other columns must contribute at least three positions to each adjusted support. At least one on each side must be exclusive, and by (1) each exclusive position in an inactive column requires a repeated $B$ position. Thus the inactive columns alone cost four distinct positions plus two repeats. The active column costs at least two more, impossible.

With at least four columns, total cost at most seven and at least two active columns, we can choose two active columns of costs two and at most three. In the first both labels have the off-centre pair at $u,v$ or their reflections. In the second at least one such pair remains by the same four-offset argument. One cofactor then has two parallel chords on four distinct points. This contradicts affine independence.

The contradiction exhausts the mixed-prime possibilities. The three prescribed observations determine all four labelled products in these seven rank pairs, with two excluded by [the global lower bound](conjugate.md).
