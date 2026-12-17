# Pascal height, angles, Gamma and the Work2 loops

**Follow-up to [From gadget occurrences to the Pascal simplex](pascal.md)**

[Campaign IV-B](campaign4b.md) extends these measurements to unequal shapes
and correlated inputs, and follows the based Work2 paths through their
attaching words and lifted cube boundaries.

The earlier note counted ordered choices by total degree. It gave a metric on coefficients and a graph whose cycles are invisible to squaring and one derivative. Four questions remained.

| Question | Earlier work | Result here |
|---|---|---|
| Is height a number of repeated multiplication incidences? | [Theory 9][copy] distinguishes sharing from explicit copying. [Theory 191][faces] counts recurrence faces. | Height counts factor slots after expansion. A balanced visit count is weaker. We exhibit two different balanced wirings giving the same square. |
| What happens to angles? | [Theories 132][gram] and [133][covariance] transport Gram matrices. [Work 2232][fan] compares angle defects at fixed disk topology. | We compute angles of steps, projected steps, polynomial features and loops. Some change even when integral homology is preserved. |
| How does Gamma enter as dimension increases? | [Theory 379][simplex] and [Work 41957][total] already compute the total and proportion coordinates, Jacobian and metrics of a Gamma family. | We obtain the mass of one Pascal site, its dimension shift and an exact Gamma-weighted inner product on marked loop observations. |
| Can the cycle invariant undergo Work2 transformations? | The [earlier comparison](../poly_complex_atg.md#6-work2-and-proof-geometry) covered several Work2 constructions separately. | We transport the actual 41-vertex incidence graph through a tree contraction. Its 14 loops can be matched to 14 triangles across the gadget panel. The matching requires markings. |

**Scope.** This is a calculation on the [pinned continuation][pc] and the existing [36 binary supports](campaign3.md#6-three-extra-dimensions). The counts and transforms below use the original Work2 incidence records. The identification with gadget outputs is constructed here. The old Work2 histories, the group comparison and the later 324-coordinate period optimization are different problems. We do not infer a common origin or an equivalence of complete computations.

## 1. Three ways to multiply a sum by a copy

Write $S(x)=x_1+\cdots+x_k$. Let $h$ denote the number of linear-factor slots in a fully expanded product. The Pascal layer is $\{\alpha\ge0:\sum_i\alpha_i=h\}$ on the integer lattice. Its affine dimension is $k-1$ for $h>0$.

**Appending one factor.** At every word attach one extension of each of the $k$ types. Each step raises height by one. The predecessor weights, including multiplicity, must travel with the edges. At height $h$, every letter occurs in $k^{h-1}$ words at each particular slot. Grouping by endpoint gives

$$
 M_h(\alpha)=\sum_{i:\alpha_i>0}M_{h-1}(\alpha-e_i)
             =\frac{h!}{\prod_i\alpha_i!}.
$$

**Multiplying two copies.** Reuse the same height-$a$ sum of terms as both inputs of a product. Ordinary distributivity pairs every term on the left with every term on the right, even though both inputs have the same value. More generally, cutting each word after its first $a$ positions proves

$$
 M_{a+b}(\gamma)=\sum_{\alpha+\beta=\gamma}M_a(\alpha)M_b(\beta).
$$

Thus multiplying by a fresh copy of the original linear sum gives $h\mapsto h+1$. Squaring the current result gives $h\mapsto2h$. A circuit with $m$ successive squarings starting from $S$ has $m$ product gates and height $2^m$. At a product node the heights of the two incoming branches add even when they point to the same stored value. For homogeneous quantities this is a grading rule. For sums of different degrees keep a set of layers or homogenize.

**Copying just the selected label.** A basis-copy rule $e_i\mapsto e_i\otimes e_i$ followed by multiplication gives $\sum_i x_i^2$ on the unweighted sum. It misses the cross terms of $S^2$. Likewise, repeating a product as $r$ parallel contributions to an additive output gives $rS^2$ at height two. Multiplying those $r$ contributions together gives $S^{2r}$. A diagram must specify how its incidences are combined.

### Identical incident counts can hide different products

Let $C_{ij}$ count visits from letter $i$ to letter $j$ in two copies of the input. If every row and column has $r$ visits, then $C$ is balanced. To reproduce $S(x)S(y)$ on independent inputs, every entry must equal one. For example $kI$ has $k$ visits at every endpoint but gives $k\sum_i x_i^2$ on the diagonal.

Even imposing the correct square leaves choices. Over the integers, $x^\top Cx=mS(x)^2$ and equal row and column totals are equivalent to

$$
 C=m\mathbf1\mathbf1^\top+Z,\qquad Z^\top=-Z,\qquad Z\mathbf1=0,\qquad r=mk .
$$

Indeed the diagonal entries are $m$ and the two orders of each pair sum to $2m$. Summing all entries fixes $r$. For nonnegative counts additionally require $|Z_{ij}|\le m$. At $m=1$ the following two matrices have three visits per endpoint and the same square.

$$
 \begin{pmatrix}1&1&1\\1&1&1\\1&1&1\end{pmatrix},
 \qquad
 \begin{pmatrix}1&2&0\\0&1&2\\2&0&1\end{pmatrix}.
$$

Their difference, up to orientation, is precisely the [triangle circulation](pascal.md#4-an-integral-inverse-for-bilinear-gadgets). The second wiring visits one ordered cell twice and its reverse zero times. Demanding an actual visit once per ordered cell resolves the ambiguity. If the two ends of each product are indistinguishable by design, it is the unordered coefficients that matter.

## 2. Angles require a choice of vectors and metric

Take the ordinary Euclidean metric on exponent coordinates. The layers have unit normal $n=\mathbf1/\sqrt k$, so their geometric height above the origin is $h/\sqrt k$. Appending the $i$th letter moves by $e_i$. The following three angles concern the very same step rule.

| Vectors | Cosine |
|---|---:|
| Different raw steps $e_i,e_j$ | $0$ |
| A step $e_i$ and the height normal $n$ | $1/\sqrt k$ |
| Different steps projected into a layer | $-1/(k-1)$ |

For the last row subtract $\mathbf1/k$ from every step. The squared length becomes $(k-1)/k$ and the off-diagonal dot product becomes $-1/k$. Thus three choices give $120^\circ$, four give about $109.47^\circ$. These are angles at the centre of a regular simplex. Edges between distinct corners meeting at one corner make $60^\circ$.

The [degree-$h$ feature vector](pascal.md#a-euclidean-realization-of-the-sum-of-squares) $\nu_h(x)_\alpha=\sqrt{M_h(\alpha)}x^\alpha$ instead satisfies

$$
 \cos\angle(\nu_h(x),\nu_h(y))=(\cos\angle(x,y))^h
$$

for nonzero real vectors, by the multinomial identity. At $60^\circ$ the cosine changes from $1/2$ to $1/4$ on squaring. In contrast the differential on the unit sphere scales every tangent length by $\sqrt h$ and hence preserves **local tangent angles**. Endpoint angles, tangent angles and the angles between projected incidence steps are different observables.

## 3. Raising the dimension and raising the height

Here $\Gamma$ denotes Euler's Gamma function. The [Gamma and Fox H discussion](../poly_complex_atg.md#9-fox-h-functions-clocks-and-inverse-data) concerns other transforms. For this calculation the only analytic inputs are the [Gamma recurrence][gamma] and the [multidimensional beta integral][beta].

For fixed $h$ the number of sites is

$$
 N(h,k)=\frac{\Gamma(h+k)}{\Gamma(h+1)\Gamma(k)},\qquad
 \frac{N(h,k+1)}{N(h,k)}=\frac{h+k}{k}.
$$

A new letter increases the layer dimension by one. It leaves the old face with final exponent zero unchanged, including every individual multinomial weight. The total number of ordered words changes from $k^h$ to $(k+1)^h$. By comparison $N(h+1,k)/N(h,k)=(h+k)/(h+1)$ at fixed dimension.

### An exact volume for each coefficient

On the probability simplex $\sum_i p_i=1$ let $B_\alpha(p)=M_h(\alpha)p^\alpha$. These Bernstein polynomials form a partition of unity. With Euclidean surface measure $d\sigma$, **every site has the same integrated mass**,

$$
 A(h,k)=\int B_\alpha\,d\sigma
 =\sqrt k\,\frac{\Gamma(h+1)}{\Gamma(h+k)} .
$$

Indeed the coordinate chart using $p_1,\ldots,p_{k-1}$ has Gram matrix $I+\mathbf1\mathbf1^\top$ of determinant $k$. The beta integral in those coordinates gives $\prod_i\Gamma(1+\alpha_i)/\Gamma(h+k)$. The factorials cancel against the multinomial coefficient. Consequently

$$
 N(h,k)A(h,k)=\frac{\sqrt k}{\Gamma(k)},\qquad
 \frac{A(h,k+1)}{A(h,k)}=\frac{\sqrt{(k+1)/k}}{h+k},\qquad
 \frac{A(h+1,k)}{A(h,k)}=\frac{h+1}{h+k}.
$$

The first quantity is the total Euclidean volume of the unit layer. Dilation to the layer of height $h>0$ multiplies it by $h^{k-1}$. These are integrated weights of overlapping basis functions. They do not define a disjoint tessellation. Under uniform **probability** measure, the weight of each site is simply $1/N(h,k)$.

### From sums of squares to a Gamma family

Let the $X_i$ be independent Gamma variables of shape $a>0$ and rate one. Put $T=\sum X_i$ and $P_i=X_i/T$. The substitution $X_i=TP_i$ has Jacobian $T^{k-1}$ in the first $k-1$ proportion coordinates. The density splits into a Gamma total of shape $ka$ and independent Dirichlet proportions with shapes $(a,\ldots,a)$. This is the common-rate case of [Theory 379][simplex]. Selecting $a=1/2$ corresponds to $X_i=g_i^2/2$ for independent standard normal $g_i$. Thus adding one real square adds **one half** to the shape of the total. The same radial integral gives unit-ball volume $\pi^{k/2}/\Gamma(1+k/2)$ by integrating $e^{-\|x\|^2}$ in Cartesian and polar coordinates.

For integer $\alpha_i\ge0$ the angular moments are

$$
 \mathbb E B_\alpha(P)=M_h(\alpha)
 \frac{\Gamma(ka)}{\Gamma(ka+h)}
 \prod_i \frac{\Gamma(a+\alpha_i)}{\Gamma(a)} .
$$

Uniform proportions use $a=1$. At $a=1/2$, $k=3$, $h=2$, each pure square receives $1/5$ and each mixed site $2/15$, summing to one. The unweighted multinomial counts alone therefore do not specify the angular measure. [Theory 387][metric] gives an independent warning about using a Jacobian alone to identify metrics and generators. Varying $a$ is a continuous change of measure on a fixed simplex. It supplies no graph or chain complex in fractional dimension.


## 4. A Work2 transformation on the actual loops

Use the [Work 2506 incidence record][incidence], [Work 2507 homology record][homology] and [Work 2512 presentation][work2]. Vertices are complete routes. Edges are native or natively composed faces. Graph degree one is globular degree two. Keep this degree shift throughout. The following calculations use the serialized graph and its 14 signed boundaries, without reconstructing the earlier in-memory histories.

### First pass through the Pascal layers

For any simple graph, put a letter $e_i$ at every vertex. Replace each edge $ij$ by the two-step path

$$
 e_i\ \longrightarrow\ e_i+e_j\ \longleftarrow\ e_j
$$

in heights one and two, traversing the second step backwards to go from $i$ to $j$. This is a subdivision of the graph. The selected height-two sites correspond exactly to reciprocal pairs. Orient $ij$ from smaller to larger index. A unit flow becomes two coefficients $+1,-1$ on the two incoming incidences. They cancel at the product site, and the original divergence remains at the letter sites. Thus the association with a skew table in Section 1 is an **integral chain construction**. With orthonormal edge bases, subdivision doubles squared lengths and preserves angles. Adding a common exponent vector to all sites copies the construction at higher layers.

For Work2 this gives 95 vertices and 108 edges, with $108-95+1=14$ independent cycles. Only the stated incidences have been included. Filling every loop because the ambient geometric simplex is contractible would lose the very obstruction being measured.

### A tree contraction with a visible angular cost

Use zero-based indices from the record. The original 41 vertices and 54 edges admit the following concise description. For $i=1,\ldots,14$ the oriented squares are

$$
 c_i\to i\to i+14\to29\to c_i .
$$

For $i=1,2,8$ take $c_i=0$. Assign $30,\ldots,40$ in increasing order to the other eleven corners. The [code](pascal_routes.py) retains the original transport IDs and intersection strata. It verifies all endpoints, signs and labels against the pinned record. The 14 columns have determinant $-1$ on the archived ordered chord minor, so the cycles form an integral basis.

Contract the star from 29 to $0,30,\ldots,40$. It is a tree with 12 edges. The quotient has 29 vertices and 42 edges, arranged in fourteen triangles

$$
 *\to i\to i+14\to * .
$$

They share only the vertex $*$. Collapsing this tree is a homotopy equivalence. An inverse up to homotopy replaces each visit to the common vertex by the unique path through the tree connecting the relevant endpoints. This keeps both the free fundamental group of rank 14 and the integral cycle lattice. At the coefficient level let $L$ send each old vertex basis vector to its new vertex. The skew matrix transforms by $Z\mapsto LZL^\top$. Internal edges cancel, and $L^\top\mathbf1=\mathbf1$ preserves zero divergence.

There is **metric loss**. In the original unit-edge Gram matrix each square has squared length four. Transports $49,519,561$ use edge $(0,29)$ with the same negative orientation. Their three pairwise cosines are $1/4$. Every other distinct pair is orthogonal. After contraction the Gram matrix is $3I_{14}$. If $u_j$ are the coefficients in the archived oriented basis and $B=\{49,519,561\}$, the exact lost squared length is

$$
 \left(\sum_{j\in B}u_j\right)^2+\sum_{j\notin B}u_j^2 .
$$

This is the energy carried by the collapsed edges. Transporting the old Gram form as extra data could preserve those angles. Giving the new edges unit weight performs a different operation.

### Match to the existing multiplication supports

For each of the 36 seven-product binary recipes and each output separately, form the reciprocal graph of the [Pascal note](pascal.md#4-an-integral-inverse-for-bilinear-gadgets). The new calculation checks its actual edges, beyond counting its cycles.

* Of 144 recipe-output graphs, 130 are forests and 14 consist of a triangle and an isolated vertex. All four triples of the four input coordinates occur.
* The 14 triangles occur respectively $3,4,4,3$ times at row-major outputs $0,1,2,3$. Combining the two diagonal outputs gives $6,4,4$, the sizes of the [Work2 intersection strata][strata].
* **Choice made here.** Match stratum 0 to the diagonal outputs, 1 to output 1 and 2 to output 2. Within each block pair increasing transport IDs with lexicographically sorted (recipe, output, vertex triple) addresses. This gives one of $6!4!4!$ possible block-preserving pairings before choosing orientations. It supplies no semantic reason that a stellar intersection should represent a particular output.

To realize a graph map, retain each cyclic component with its recipe and output address. Mark vertices 0 and 1 of every input alphabet. Each triangle has one vertex of minority colour. Glue those fourteen vertices to a common basepoint, and use the other two vertices in increasing order. The contracted Work2 graph maps isomorphically to this wedge by the displayed order of each loop. In particular its cycle lattice maps bijectively to the **direct sum** of all 144 cycle lattices. The isolated vertices and forest components contribute no cycles. The unmodified disjoint union has different connected components. No single recipe has 14 independent cycles, and this map does not send rewrite histories to signed factor changes.

### A useful mark that the comparison suggests

For any integral combination of the original Work2 loops the entries $(Z e_{29})_{i+14}$ give the 14 coefficients individually. Indeed each directed edge from $i+14$ to 29 is private to one loop. On the wedge the root column plays the same role. The indicator of the original singleton 29 and the pullback of the new root indicator differ on the contracted vertices. They should not be interchanged in a general chain calculation.

On the multiplication side use the two fixed vectors
$$
 \mathbf1=(1,1,1,1),\qquad v=(1,1,0,0).
$$
On every triangle, $v$ restricts either to the minority vertex indicator or to its complement. Since $Z\mathbf1=0$ on a cycle, $Zv$ reads the root column up to sign.

**Result.** On each of the 36 fixed supports, the square polynomial together with the two coefficient vectors $T(x,\mathbf1)$ and $T(x,v)$ determines every ordered entry over any commutative coefficient ring. Apply this one output at a time to the difference of two tables. The square and first vector leave only a circulation. It vanishes on a forest. On a triangle it is a scalar multiple of its oriented cycle. The second vector reads this scalar with coefficient $+1$ or $-1$, requiring no division. These observations can be obtained as the coefficients of $1,s,t$ in $T(x,x+s\mathbf1+tv)$.

Exactly six binary choices of the second vector work uniformly, namely the indicators of any two of the four coordinates. Every other binary vector is constant on one of the four triples. Over a field, for a triangle no single direction $w$ in addition to the square suffices on arbitrary tables. A nonzero three-by-three alternating matrix annihilating the restriction of $w$ is given by the cross-product matrix of that restriction, or any nonzero alternating matrix if the restriction is zero.

This closes a specific gap in the previous census. Of 3,136 normalized signings passing the square modulo four, 304 also passed the all-ones direction and 288 passed ordered equality. The second direction rejects **all remaining 16**. They occur eight apiece on two recipes. The proof covers arbitrary coefficients on these allowed cells because it uses only the graph. It does not show that the compressed test is faster than replay or that it works on a new support.

### Changing the Work2 setup

* **Adjoin the fourteen disks.** The [archived relative attachments][attach] use those exact 14 columns. After contraction one can fill the corresponding triangles. This kills the whole first homology. These are additional allowed identifications. In an ordered tensor problem a change along a cycle changes the answer on independent inputs, so such a disk needs a separate semantic justification.
* **Retain four meridians.** [Theory 358][group] uses [chords 29, 30, 36 and 43][chosen]. Their coordinates pick out transports $561,519,49,100$, respectively. The other ten generators are killed and six commutator relations imposed. The resulting first homology is $\mathbb Z^4$. Chord 43 lies in our contracted tree. Its edge reading cannot simply disappear. For the increasing edge orientations one has
  $$
  e_{43}^*-e_{31}^*=\delta\mathbf1_{\{3,17,30\}} .
  $$
  Check this on all 54 edges by taking head minus tail. Thus the surviving edge 31 gives the same value **on cycles**. This repairs the marking at the cohomology level. The literal based paths and disks still require their own maps.
* **Keep higher or metric information.** [Theory 359][deck] retains ordered words, deck translations and higher relations. The [later period problem](../poly_complex_atg.md#correction-on-the-original-cochains) uses another coefficient system and 85 period conditions. Neither is reconstructed by this comparison on ordinary integral cycles. In particular a commutator can have zero ordinary edge chain and still be a nontrivial loop before filling.


## 5. All four questions in one measurement

The following calculation uses the height of a product, a sum multiplied by a copy, the Gamma dimension parameter and the angle between two graph cycles.

Let $z,w$ be oriented circulations on a simple $k$-vertex graph. Write $Z,W$ for their skew tables, so $\langle Z,W\rangle_F=2\langle z,w\rangle$ in the unit-edge metric. Multiply the two sides by as many copies of the input sum as desired. For positive integers $b,c$ and height $h=b+c$ use

$$
 F_z(x,y)=S(x)^{b-1} S(y)^{c-1} x^\top Z y .
$$

Taking $b=c$ gives the same number of extra sum incidences on both sides. On the diagonal this polynomial is identically zero. Separate the copy along $y=x+t(u-x)$. Its first coefficient is

$$
 D_z(x,u)=[t]F_z(x,x+t(u-x))=S(x)^{h-2} x^\top Z u .
$$

Every derivative hitting a sum factor multiplies $x^\top Z x=0$. Thus the first coefficient sees total height but cannot see how the extra incidences were divided between the two sides. The second coefficient is
$(c-1)S(x)^{h-3}(S(u)-S(x))x^\top Z u$ for $h\ge3$. When $S(x)=S(u)=1$ even this distinction disappears. A mark that varies the total is needed to see the split.

**Derived angle formula.** Take $P,Q$ independent Dirichlet proportion vectors from Section 3, with common shape $a$. Their second moment matrix is

$$
 \mathbb E[PP^\top]=\frac{I+a\mathbf1\mathbf1^\top}{k(ka+1)} .
$$

Independence gives a second moment on each input leg. Zero row and column sums kill both all-ones terms. Therefore

$$
 \mathbb E[D_z(P,Q)D_w(P,Q)]
 =\frac{2\langle z,w\rangle}{[k(ka+1)]^2}.
$$

Now take independent unnormalized Gamma vectors $X=T P$, $U=R Q$. The derivative acquires the factor $T^{h-1}R$. Multiplying by the radial moments and cancelling gives

$$
 \mathbb E[D_z(X,U)D_w(X,U)]
 =2a^2\frac{\Gamma(ka+2h-2)}{\Gamma(ka+2)}
 \langle z,w\rangle .
$$

Thus every loop length is rescaled uniformly within this model, and every angle between nonzero loops is preserved. Raising $h$ by one multiplies squared lengths by $(ka+2h-2)(ka+2h-1)$. For the three Work2 loops sharing an edge the cosine remains $1/4$ at every height. Their cosine becomes zero after the tree contraction. The change comes from the particular graph map, and cannot be undone by changing this common Gamma shape or height.

Independence and equal shapes are substantive assumptions. Reusing the same sampled vector on both sides makes the derivative zero when $U=X$. A shared *law*, a shared *sample* and a second marked input implement three different operations.

## 6. Reproduction and limits

From the repository root, run

```sh
python -B -m composition.pascal_routes
python -B -m unittest -v test_pascal_routes
```

The first command prints each Work2 transport ID, its chosen binary recipe, zero-based output and rooted triangle. To verify the compact reconstruction against the original data, add `--evidence ~/poly_complex/poly_complex/evidence` to the first command. It reads two frozen files, checks their SHA-256 digests and compares the incidence and chord data. The ordinary tests need no sibling checkout.

The tests cover the self-product recurrence, equal integrated masses, projected angles, a direct monomial integration independent of the closed Gamma pairing, the signed chord minor, contracted Gram matrix, transported cochain, all binary marks and the modulo-four false positives. I also compared the relative attachment columns and the public Theory 358 tree and selected chords against the frozen graph. I did not rerun the higher homotopy or period-optimization campaigns.

[pc]: https://github.com/ognian-/poly_complex/tree/b0b5416e2567c51dce4047d60ee34fdc2055e96f
[gamma]: https://dlmf.nist.gov/5.5#E1
[beta]: https://dlmf.nist.gov/5.14#E2
[copy]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-9.md#L443-L460
[faces]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191-pascal-incidence-census.md
[gram]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory132-length-angle-volume-transport.md
[covariance]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory133-length-angle-volume-covariance.md
[fan]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/typed-triangle-angle-laboratory.md
[simplex]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory379-synthesis-v1.md#L99-L107
[total]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-41957.md#L5
[metric]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory387-synthesis-v1.md#L15
[incidence]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/evidence/Work2-native-prism-incidence-v1.json
[homology]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/evidence/Work2-native-prism-homology-v1.json
[work2]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work2-native-prism-presentation-theorem.md
[strata]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/evidence/Work2-prism-context-strata-v1.json
[attach]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/evidence/Work2-actual-free-attachment-v1.json
[group]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory358-work2-group.md
[chosen]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory358/root/work2-poly-group-comparison.json
[deck]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory359-work2-adjudication.md#L25-L41
