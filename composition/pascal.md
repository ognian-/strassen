# From gadget occurrences to the Pascal simplex

**Research note before [Campaign IV](campaign4.md)**

The [follow-up on height, angles, Gamma and Work2](pascal_routes.md)
transports the cycle invariant through an actual Work2 graph contraction.
It also resolves the 16 remaining modulo-four errors in Section 6 with
a second marked direction.

**Has `poly_complex` already studied this?** Yes for the coefficient homomorphism, and in considerable generality. [Theory 134][assign] expands a product of different linear forms by grouping assignments of rows to variables. Equal unit weights give the Pascal simplex exactly. [Theory 1][conv] already gives the multiplication law on labelled faces. There are also results on Euclidean metrics, homology of occurrence quotients and geometric cycle computations. I found no single construction in the reviewed material carrying all of these structures through a signed matrix-multiplication gadget.

The distinction matters in practice. On the [36 minimum binary supports](#6-what-happens-on-actual-gadgets) for two-by-two matrix multiplication, **872** normalized signings compute every matrix square correctly. Only **288** compute every product correctly. One marked direction separates the two sets on this panel. [Section 4](#4-an-integral-inverse-for-bilinear-gadgets) explains exactly when such a test suffices for arbitrary coefficients on a given support.

This note develops three maps. The first takes a computation to a polynomial. The second equips the same coefficient simplex with a Euclidean metric. The third recovers an ordered computation from a specified amount of extra information. The topology depends on which map is being studied.

## 1. What was already in the continuation

I searched the 82,382 top-level Markdown files of the [trimmed continuation][pc] for the construction and related vocabulary, including exponent vectors, assignments, symmetric powers, Pascal incidence, squares, occurrence folds, orbit complexes and the compiler. I followed selected links into code, evidence and the later syntheses. The [source register](../poly_complex_sources.md) records the snapshot checks. The search cannot exclude another version in omitted campaign directories or work expressed in different language. Statements about the continuation below report the named sources. The subsequent proofs and experiments are developed here without a claim of priority.

| Question | Closest result in `poly_complex` | What still needs to be specified here |
|---|---|---|
| Is there an algebra homomorphism? | [Theory 1, §§7.5–7.6][conv] multiplies signed exponent signatures by convolution. It realizes the result geometrically. [Work 40's toric formulation][toric] describes relations among monomial presentations. | Which occurrences are independent, which labels are identified, and which outputs stay separate? |
| Did the project use an actual multinomial simplex? | [Claim 134.25][assign] gives the general weighted sum. The [code][acode] checks the multinomial counts for three slots and three variables. [Claim 134.26][costs] studies minimum assignment costs. | Assignment counts are positive. Signed coefficients can cancel. A minimum assignment alone need not give the valuation of a signed sum. |
| Was coefficient geometry studied? | [Theory 134][t134] computes rank 16 for 24 discrete Hessian readings on 20 positions of $H(3,4)$. Only the four-dimensional affine ambiguity remains. A locally valid metric field can fail to integrate. | Which metric comes from the original occurrence coordinates? |
| Is the binary case connected to object-per-dimension? | [Theory 191][pas] attaches [recurrence faces][faces] and measures carries. [Claim 191.51][depth] calls observer depth a relative rank. [Works 1162][axis] and [1185][axes] separate arity, boundary, chain and coherence degrees. | Supply a map for each axis one intends to preserve. |
| Is there a metric inverse? | The [occurrence relift theorem][relift] gives the symmetric least-norm lift and its second jet for a general finite block sum. [Theory 163][weight] gives a reversible, multiplicity-weighted operator on functions. | A coefficient sum and a function constant along fibres use reciprocal metric conventions. |
| Is anything topological known? | [Theories 161][shuffle], [163][occ], [165][young] and [166][integral] treat labelled shuffles, flags, orbit modules and the integral kernel. [Theory 167][toggle] separates individual moves from linear descent. | Their flags and our ordered input slots define different complexes. |
| Does the geometric compiler meet this calculation? | [Theory 242][octic] obtains the relation $s^2\odot t^2-(st)\odot(st)$ in a second response on an octic. [Theory 328][compiler] solves in cycle-class coordinates. [Work 42531][transport] already uses signed Pascal translations of a moving jet. | Distinguish a free polynomial in class symbols, its actual intersection product and a change of expansion point. |

A precise topological precedent deserves emphasis. Fix a multiplicity vector $e$ and map proper subsets of its labelled occurrences to count vectors in the proper product of intervals $[0,e_i]$. [Theory 163][occ] pushes flags along this map. With a repeated colour the target contracts, while the source retains its sphere orientation. [Theory 166][integral] reports one integral sign line in degree $\sum e_i-2$ in the kernel complex. That construction fixes the available inventory $e$. The Pascal layer below fixes the **number of slots** and lets the inventory vary.

## 2. Which simplex and which homomorphism?

Let $k$ be the number of variables and $d$ the number of slots. Use nonnegative coordinates and put

$$
 \Lambda_{d,k}=\{\alpha\in\mathbb N^k:\ \sum_i\alpha_i=d\},
 \qquad M_\alpha=\frac{d!}{\prod_i\alpha_i!}.
$$

For $d>0$ the layer consists of $\binom{d+k-1}{k-1}$ lattice points in a $(k-1)$-simplex. Stacking the layers up to degree $D>0$ gives a $k$-simplex. Thus the usual Pascal triangle has line segments as rows. With three variables the rows become triangular layers.

There are three distinct square constructions.

| Expression | Occupied sites | Coefficients |
|---|---|---|
| $(\sum_i x_i)^2$ | $2e_i$ and $e_i+e_j$ for $i<j$ | 1 and 2 |
| $(\sum_i x_i^2)^d$ | $2\alpha$ with $\alpha\in\Lambda_{d,k}$ | $M_\alpha$ |
| $\sum_\alpha M_\alpha^2$ | Pairs of words having the same counts | This is the squared ordinary coefficient norm of $(\sum_i x_i)^d$. |

The sum of squares itself is the second row at $d=1$. At $k=3,d=2$ the second row gives $x^4+y^4+z^4+2x^2y^2+2x^2z^2+2y^2z^2$. The map $\alpha\mapsto2\alpha$ is a bijection onto the even sites. It doubles lengths in the exponent plane and multiplies $(k-1)$-volume by $2^{k-1}$. It leaves the multinomial weights unchanged. Extending the same affine dilation to every cell of a chosen triangulation preserves its topology. Filling the intervening odd sites is a separate operation.

### From paths to coefficients

For a word $w=(i_1,\dots,i_d)$ write $\alpha(w)=\sum_r e_{i_r}$. Words are in bijection with **paths** starting at zero whose steps add one coordinate unit. Its endpoint has $M_\alpha$ incoming paths. For a table of occurrence weights $t_w$, write

$$
 Q_d(t)_\alpha=\sum_{\alpha(w)=\alpha}t_w,\qquad
 \Phi_d(t)=\sum_\alpha Q_d(t)_\alpha x^\alpha .
$$

Since $\alpha(uv)=\alpha(u)+\alpha(v)$, concatenating words and extending bilinearly gives $\Phi(tu)=\Phi(t)\Phi(u)$ on the direct sum of all degrees, including the empty word. This is the map from the tensor algebra to the symmetric algebra. Its kernel is generated by adjacent swaps of letters taken as differences. Indeed every word sorts by these swaps, and the sorted words map to distinct monomials. Thus **coefficient vectors are in bijection with polynomials**. To recover a word, record its endpoint and its index among paths ending there, for example in lexicographic order. Arbitrary occurrence weights additionally require the individual contributions within each fibre.

For weights $t_w=\prod_r a_{r,i_r}$, the recurrence is

$$
 C_0(0)=1,\qquad C_r(\alpha)=\sum_{i:\alpha_i>0}a_{ri}C_{r-1}(\alpha-e_i).
$$

It computes the coefficients of $\prod_r(\sum_i a_{ri}x_i)$. This reproduces the [Theory 134 example][acode] with rows $(1,2,3),(2,1,4),(3,5,1)$. The coefficient sum is $6\cdot7\cdot9=378$. With rows $(1,1),(1,-1)$ the two paths to $(1,1)$ cancel. Substituting monomials $x^{v_i}$ for the letters pushes the endpoint further to $\sum_i\alpha_i v_i$. Distinct endpoints can now agree, exactly as in the octic relation in Section 1. Finite sums and a homogenizing variable cover general polynomials.

For the [gadget calculus](../theory.md), first keep the colours apart. An ordered tensor $T$ at output $o$ maps to $\sum_{ij}T_{ijo}x_i y_j$. A term $(a,b,c)$ contributes $c_o(a\cdot x)(b\cdot y)$. This is a linear bijection between coefficient arrays and **bihomogeneous polynomials of bidegree $(1,1)$** with fixed output labels. It does not reconstruct the rank-one decomposition. Identifying $y=x$ is a second, lossy operation. Moreover, inserting general bilinear operations into one another requires agreement on every shared slot. The concatenation law alone gives no such agreement.

### Beyond polynomials

The same criterion applies to compositions of operators. Assign a linear transition operator $P_i$ to each letter. The map sending a word to its operator product factors through the endpoint counts exactly when all $P_i$ commute. Necessity follows by swapping two letters, and sufficiency follows by sorting. For instance, for a walk with independent choices of commuting translations, the total transition after $d$ steps groups by multinomial counts even if several count vectors reach the same location. With order-sensitive moves an adjacent swap contributes $P_iP_j-P_jP_i$ between the unchanged prefix and suffix. Different initial states or final observations may kill this commutator. Keeping the input and output maps is therefore part of testing whether a given process descends.

### The dimensions have separate roles

An ordered $d$-fold product has arity $d$. Its count vector has total degree $d$ and lives in affine dimension $k-1$. Its individual path has $d$ edges. The complex in Section 5 has top degree $d-1$. The original gadget can be a three-cell even when the polynomial degree is two. Grafting a homogeneous operation of degree $b$ into one linear slot replaces that slot by $b$ slots and changes degree by $b-1$. A nonhomogeneous substitution needs several layers. None of these rules determines the number of exposed wires or the degree of a coherence relation.


## 3. Euclidean measurements and the sum of squares

### The metric of a coefficient

Represent $Q_d$ by its zero-one matrix $Q$. Each column contains a single one. Different rows have disjoint support, so $QQ^\top=D=\operatorname{diag}(M_\alpha)$. For $c=Qt$ over the reals,

$$
 s(c)=Q^\top D^{-1}c,\qquad
 \|t\|^2=\sum_\alpha\frac{c_\alpha^2}{M_\alpha}+\|t-s(c)\|^2 .
$$

Indeed $Qs=I$ and $t-s(c)$ lies in the kernel orthogonal to the image of $Q^\top$. This specializes the [occurrence theorem][relift]. The first summand is the minimum squared energy of a lift. On the fibre-constant subspace the raw coefficient map scales each orthogonal axis by $\sqrt{M_\alpha}$ and hence volume by $\prod_\alpha\sqrt{M_\alpha}$. Including the kernel collapses volume whenever the kernel is nonzero. A function $f$ pulled back to all words has squared norm $\sum M_\alpha f_\alpha^2$, which explains the opposite weights in [Theory 163][weight].

For three variables and two slots, nine unit word contributions have squared norm 9. The six ordinary coefficients have squared norm $3+3\cdot4=15$. The inverse-multiplicity norm returns 9. Over the integers the constant lift exists exactly when every $M_\alpha$ divides $c_\alpha$. An arbitrary integral section can always select one word per fibre but need not respect slot permutations.

This also gives the multinomial extension of the [earlier Pascal price](../poly_complex_atg.md#from-pascal-rows-to-a-measured-tensor). Copy the word at two sites, apply the count map at both and retain the common endpoint. The diagonal entries are $M_\alpha$. At unit separation the local exponential price is $\sum_\alpha p^{-\lambda v_p(M_\alpha)}$. In contrast the rectangular map $Q$ itself has an integral section and all its nonzero Smith factors are one. The multiplicities appear in the composite $QQ^\top$.

There is a direct comparison with [Theory 134's discrete Hessian][hessian]. For $|\beta|=d-2$ take $f(\alpha)=\log M_\alpha$. The factorial ratios give

$$
 f(\beta+2e_i)+f(\beta+2e_j)-2f(\beta+e_i+e_j)
 =\log\frac{(\beta_i+1)(\beta_j+1)}{(\beta_i+2)(\beta_j+2)},\qquad i\ne j .
$$

Rescaling each variable by a positive constant adds an affine function to the log coefficients and leaves these readings unchanged. Thus the local comparison survives a change of units that generally changes the ordinary coefficient norm.

### A Euclidean realization of the sum of squares

Define the real vector $\nu_d(x)_\alpha=\sqrt{M_\alpha}x^\alpha$. Its inner product is $(x\cdot y)^d$ by the multinomial expansion. Hence

$$
 \|\nu_d(x)\|^2=(\textstyle\sum_i x_i^2)^d,\qquad
 \|D\nu_d(x)v\|^2
 =d\|x\|^{2d-2}\|v\|^2+
 d(d-1)\|x\|^{2d-4}(x\cdot v)^2
$$

for $x\ne0$, by differentiating once in each argument. On the unit sphere tangent lengths scale by $\sqrt d$, radial lengths by $d$. These are local factors. The squared chord distance between unit vectors after mapping is $2-2(x\cdot y)^d$.

For odd $d$ the unit-sphere image is homeomorphic to the sphere. For even $d$ it is homeomorphic to real projective space. Equality of images requires $(x\cdot y)^d=1$, which identifies exactly the stated points, and the continuous bijection from the compact quotient is a homeomorphism. For $k\ge3$ the first integral homology changes from zero to $\mathbb Z/2$ in the even case by the [cellular calculation for projective space][hatcher]. If only the squared coordinates of $\nu_d$ are retained, the map factors through $p_i=x_i^2$. The pure coordinates $p_i^d$ recover every $p_i$. This last image is a contractible simplex up to homeomorphism. Squaring the coordinates can therefore erase even the residual antipodal topology.

### A concrete geometric compiler calculation

Use the [split quadric fourfold of Theory 328][quadric]. Its plane classes $a,b$ have identity intersection Gram matrix and $h^2=a+b$. The primitive direction is $a-b$. The change of generators is
$H=\left(\begin{smallmatrix}1&1\\1&-1\end{smallmatrix}\right)$.
On formal homogeneous products its $j$th column in degree $d$ is the signed Pascal expansion of $(a+b)^{d-j}(a-b)^j$. Call the matrix $H_d$ in the ordinary monomial basis.

**Derived.** With $W_{jj}=1/\binom dj$ for $0\le j\le d$,

$$
 H_d^\top W H_d=2^d W,\qquad
 \operatorname{Smith}(H_d)=(1,2,4,\dots,2^d).
$$

For the first identity $H/\sqrt2$ is orthogonal on each slot. Its tensor power preserves the symmetric subspace and therefore the minimum-lift metric above. For the second, integer row and column additions and signs take $H$ to $\operatorname{diag}(1,2)$. Their induced degree-$d$ maps still have integral inverses. Acting on the monomials now gives the displayed powers of two. Thus lengths in this metric scale by $2^{d/2}$ and the lattice index is $2^{d(d+1)/2}$.

The point where geometric information enters is explicit. On the actual fourfold, evaluating the formal quadratic $A a^2+B ab+C b^2$ by top intersection gives $A+C$. Two independent directions are lost. For instance $(a+b)^2$ and $(a-b)^2$ both have degree two as zero-cycles. On a product of $d$ copies of the fourfold, external products of the two plane classes instead retain the ordered coordinates. Pairing with the corresponding external products gives the identity matrix by multiplication of intersection numbers. Taking the quotient by permutation differences gives the formal monomial calculation. Passing from a product of varieties to an intersection on one variety is a new map with its own kernel.

## 4. An integral inverse for bilinear gadgets

Fix one output, an identification of the two input alphabets, and the allowed ordered cells $S\subseteq[k]^2$. The unknowns are integer entries $T_{ij}$ supported on $S$. We can read the square and one marked direction together by setting $y=x+\epsilon\mathbf1$, $\epsilon^2=0$. Here $\mathbf1$ has every coordinate one, including when the coordinates index matrix entries.

$$
 T(x,x+\epsilon\mathbf1)=\sum_i T_{ii}x_i^2+
 \sum_{i<j}(T_{ij}+T_{ji})x_ix_j+\epsilon\sum_i r_i x_i,
 \qquad r_i=\sum_j T_{ij}.
$$

Write $s_{ij}=T_{ij}+T_{ji}$ for $i<j$. The column totals follow by subtracting $r_i$ from $2T_{ii}+\sum_{j\ne i}s_{\min(i,j),\max(i,j)}$. One **direction** here returns a vector of coefficients. One scalar evaluation would be weaker.

**Cycle theorem, derived here.** Build a graph $G_S$ with vertices $1,\ldots,k$ and an undirected edge $ij$ precisely when $i\ne j$ and both orders are allowed. The kernel of the displayed observation is naturally the integral cycle lattice $H_1(G_S;\mathbb Z)$. In particular the observation is injective exactly when $G_S$ is a forest.

**Proof.** In a difference of two tables giving the same square, all diagonal and one-way entries vanish. On each reciprocal pair a difference is $(z,-z)$. Orienting the edge toward the larger index makes the row-sum constraint exactly zero divergence, up to the overall boundary sign. A graph has no two-cells. Thus every such flow is a homology class and every such class gives a difference. The same argument works modulo two because the signed incidence equation reduces with it.

**Exact inverse.** Choose a spanning forest and record one ordered entry for every edge outside it. Subtract the known diagonals, one-way cells and both entries on each marked edge from the row totals. At a leaf the remaining row total gives the outward entry, and the square coefficient gives the reverse entry by subtraction. Remove that edge and continue. Check the original readings at the end. [The implementation](pascal.py) uses no division. On the image this is a bijection. The number of supplementary scalar coordinates is
$$
 \beta_1(G_S)=|E|-k+\#\{\text{components, including isolated vertices}\}.
$$
It is minimal among linear scalar readings for arbitrary tables, by dimension over $\mathbb Q$. Requiring a common factorization of the entries can reduce it.

For a concrete failure take the matrix
$$
 Z=\begin{pmatrix}0&1&-1\\-1&0&1\\1&-1&0\end{pmatrix}.
$$
Both $Z(x,x)$ and $Z(x,\mathbf1)$ vanish but $Z(e_1,e_2)=1$. One marked edge fixes its coefficient. On a real table, setting $f_{ij}=T_{ij}-T_{ji}$ gives the exact energy identity
$$
 \|T\|_F^2=\sum_i T_{ii}^2+\tfrac12\sum_{i<j}(s_{ij}^2+f_{ij}^2).
$$
Over the integers $s_{ij}$ and $f_{ij}$ must have matching parity. Reading one ordered entry avoids the division by two that a sum-and-difference inverse would require.

**Invariance and limits.** A relabelling acting simultaneously on both inputs induces a graph isomorphism. Forest choice changes coordinates on its cycle lattice. Changing the identification between inputs can change the lattice itself. A full transverse variable $y=x+\epsilon z$ always recovers $T$ from the $x_i z_j$ coefficients, at the cost of retaining every ordered entry. In contrast differentiating $T(x,x)$ along the diagonal never detects the skew part.


## 5. More than two slots

**Derived.** Take $d\ge2$ copies of the discrete $k$-point set, $k\ge2$, and form their simplicial join $J$. A facet chooses one letter in each slot. Give the vertices the slot order. Then the top chain module is the word module, and the boundary takes the $d$ different one-slot sums with alternating signs. These sums land in distinct face groups indexed by the missing slot. For $d=2$ this is the bipartite graph of ordered cells.

Let $U=\ker(\mathbb Z^k\xrightarrow{\sum}\mathbb Z)$. With every word allowed,

$$
 \widetilde H_{d-1}(J;\mathbb Z)=U^{\otimes d},\qquad
 0\longrightarrow K\longrightarrow U^{\otimes d}
 \xrightarrow{\ \Phi_d\ }\operatorname{Sym}^d U\longrightarrow0 .
$$

Indeed split $\mathbb Z^k=U\oplus\mathbb Z e_k$. Zero sum in slot $i$ removes the second summand in that slot. There are no higher cells. On the surviving chains $\Phi_d$ sends the basis differences $e_i-e_k$ to $x_i-x_k$ and multiplies. These linear forms are part of an integral change of variables, so all degree-$d$ monomials in them are independent and attained. Consequently the ambiguity after **both** the one-slot sums and the commutative polynomial are known has rank

$$
 \operatorname{rank} K=(k-1)^d-\binom{k+d-2}{d}.
$$

At $d=2$ this is $(k-1)(k-2)/2$, the cycle rank of the complete reciprocal graph. With forbidden words retain the subcomplex generated by the allowed facets and restrict the polynomial map to its top cycles. The full-support dimension formula may then fail. $K$ is a subgroup of top homology selected by labels. It is preserved by isomorphisms that commute with the boundary and the polynomial map. An arbitrary homotopy equivalence of unlabelled carriers need not preserve it, consistent with [Theory 1's examples][top].

The required jet order can change. Take the determinant of three columns of differences $(x_1-x_4,x_2-x_4,x_3-x_4)$, one column per input. The form is separately linear and vanishes if one input is the all-ones vector. Its restriction to three equal inputs and every first variation there vanish because two columns still coincide. The coefficient of $st$ at inputs $(x,x+su,x+tv)$ is the determinant on $(x,u,v)$, equal to one for $e_1,e_2,e_3$. Thus a mixed second jet can be necessary even with all margins retained. In general independently perturbing the last $d-1$ slots and retaining their full mixed coefficient recovers the ordered multilinear form.

## 6. What happens on actual gadgets?

[The finite probe](pascal.py) uses a separate output label for each matrix entry. For each binary recipe form $S_o$ from the **union of all visits** at output $o$ before cancellation. Sum the graph ranks of Section 4 across outputs. Use the row-major identification of the two matrices. A sign choice keeps each zero fixed and replaces every occupied factor entry by $+1$ or $-1$. Normalize the first occupied entry in each input factor to $+1$ by transferring signs to the output factor. We count normalized signings per recipe, without further equivalence moves.

The three tests below are nested. The comparison uses formal coefficients even in finite characteristic.

1. The square polynomial is correct in every output.
2. The square and the first-order coefficient at $(X,X+t\mathbf1)$ are correct.
3. The full ordered tensor is correct in every cell, including all unwanted cells.

| Panel | Sum of cycle ranks per recipe | Square | Square and one direction | Ordered |
|---|---:|---:|---:|---:|
| All 36 binary minima for $2\times2$, tested modulo 4 | 0 to 3 | 3,136 | 304 | 288 |
| Same supports, integer equality | 0 to 3 | 872 | 288 | 288 |
| Block-26, $3\times3$ | 0 | 20 | 8 | 8 |
| Courtois–Bard–Hulme | 0 | 448 | 256 | 256 |
| Laderman | 0 | 4,096 | 4,096 | 4,096 |
| Oh–Kim–Moon | 6 | 256 | 128 | 128 |
| Smirnov | 0 | 1,920 | 512 | 512 |

All side-three rows concern one fixed support presentation each with integer equality. The four named imports use the [Campaign I verified cache](README.md#7-reproduce-the-campaign). For 28 two-by-two recipes every output graph is a forest. Another 4, 2 and 2 recipes have total cycle ranks 1, 2 and 3 respectively. **No false acceptance remains over the integers on these panels after adding the direction.** Sixteen remain modulo four on the two-by-two panel, all on the two rank-three recipes. The ambient cycle theorem permits nonzero errors on cyclic graphs. Factor sharing and the restriction to signs constrain which errors actually occur.

**A reproducible false acceptance.** The [seven signed terms](../test_pascal.py#L148-L162) in `test_false_square` have exactly one erroneous output. With one-based matrix indices the error in $C_{22}$ is
$$
 2(A_{12}B_{21}-A_{21}B_{12}).
$$
It vanishes identically at $B=A$. At $B=A+t\mathbf1$ it contributes $2t(A_{12}-A_{21})$. These are polynomial identities over the integers. Testing on binary inputs modulo two would miss both coefficients.

**Why the count is exhaustive within each support.** Each signed visit has value $\prod_{\ell=1}^3(1-2b_\ell)\equiv1-2\sum_\ell b_\ell\pmod4$. The binary recipe already solves the target modulo two. Subtract the target, divide by two, project to the square, and solve the resulting affine binary system. Every exact square solution must occur here. The code enumerates its normalized solutions and replays the integer tensor before applying all three tests. A second construction in the tests builds bit equations directly from visits and checks the size and membership of the enumerated affine sets for all 36 recipes. These counts are about the specified supports. They give no lower bound for arbitrary arithmetic circuits.

### Reproduction

From the repository root with Python 3.11 or later run

```sh
python -B -m composition.pascal
python -B -m unittest -v test_pascal
```

With `COMPOSITION_CACHE` pointing to the verified corpus, run `python -B -m composition.pascal --cache "$COMPOSITION_CACHE"` and rerun the tests. The program prints a histogram grouped by reciprocal pairs, cycle ranks and the two triples of counts. The tests also check every directed support on three letters, the quadric transform through degree seven and small join boundary matrices. No sibling checkout is required.

The next research question is whether a small set of marked directions can certify correctness **before** enumerating every signing, under the exact restrictions of the host. The triangle and the alternating cubic are controls for any proposed universal rule.

[pc]: https://github.com/ognian-/poly_complex/tree/b0b5416e2567c51dce4047d60ee34fdc2055e96f
[hessian]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory134-discrete-Hessian-faithfulness.md
[hatcher]: https://pi.math.cornell.edu/~hatcher/AT/AT.pdf#page=153
[assign]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory134-product-coefficient-assignments.md
[conv]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-1.md#L921-L992
[toric]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/toric-ideal-markov-graver-refit.md
[acode]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory134_factorization.py#L139-L151
[costs]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory134-assignment-valuations.md
[t134]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-134.md#L5-L11
[pas]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191.md#L5-L7
[faces]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191-pascal-recurrence-faces.md
[depth]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191-object-per-dimension-port.md
[axis]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-1162.md
[axes]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-1185.md
[relift]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/occurrence-relift-second-jet-theorem.md
[weight]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory163-weighted-quotient-proof.md#L5-L47
[shuffle]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-161.md#L5-L26
[occ]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-163.md#L67-L126
[young]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-165.md#L25-L42
[integral]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-166.md#L26-L37
[toggle]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-167.md#L17-L36
[octic]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory242-second-response.md#L11-L50
[compiler]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory328-compiler.md#L8-L28
[quadric]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory328-compiler.md#L30-L40
[transport]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-42531.md#L5-L7
[top]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-1.md#L530-L575
