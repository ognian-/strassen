# Gadget composition IV-B · Pascal composition, angles and Work2 paths

**17 December 2026** · [Campaign IV](campaign4.md) · [Exact results](../artifacts/campaign4b/scorecard.json) · [Run the experiments](#7-reproduction) · [Tests](../test_composition4b.py)

Three results change how we can search.

1. **One binary gadget determines the other six** whenever it occurs in a minimum two-by-two matrix product. A local rule using three permutations constructs the completion. All 3,375 seeds and all 36 minima were checked.
2. **A Pascal substitution can retain order.** A marked power in each slot recovers every coefficient over any commutative ring. For a particular Work2 word whose lifted edge chain is zero, a smaller height already detects the first surviving term.
3. **Angles depend on what is being compared.** Changing height preserves cycle angles for independent Gamma inputs with arbitrary coordinate shapes. Partial sharing can change every angle. On compiler edits the angles between factors detect opportunities that survive unchanged cycle measurements. They give an imperfect ranking.

These are results of this repository, with no priority claim. The earlier [Pascal note](pascal.md) and [height, angles, Gamma and Work2 calculation](pascal_routes.md) supply the initial definitions. The comparisons below fix the indicated bases, input identification, output addresses, orientations and coefficient rings.

## 1. Completing the binary two-by-two product

### Read the lines at a seam

Interpret each factor mask as a row-major $2\times2$ matrix over $\mathbb F_2$ with the low bit first. For $(A,B,C)$ form the three linear maps
$$
 V_0\xrightarrow{A^\top}V_1\xrightarrow{B^\top}V_2\xrightarrow{C}V_0.
$$
This orientation pairs the input functionals against matrices and keeps the output in its original order. Each space has three lines represented by its nonzero vectors $1,2,3$ in bit notation. A frame here is a triple of line permutations $H_i$ around the triangle with $H_2H_1H_0=1$.

**Rule for one atom.**

* Three invertible maps give their own frame if the composite is identity.
* For three maps of matrix rank one, form the incoming image line $I_i$ and outgoing kernel line $K_i$ at each vertex. They must be distinct. Put $D_i=(I_i,K_i,I_i+K_i)$, with positions numbered modulo three. Read $H_i$ from $H_iD_i(s)=D_{i+1}(s+1)$. The three shifts close up.
* All other cases are rejected.

Thus the relative positions of two lines at the *same* vertex matter. In the centred three-letter Pascal simplex, equality has cosine 1 and distinctness has cosine $-1/2$. These measurements give the incidence test. The actual line labels and cyclic order determine the transport. A scalar cosine alone forgets them.

### Construct the inverse

There are $6^2=36$ frames. Every permutation of these three lines comes from a unique binary invertible matrix because a pair of distinct lines is a basis and the third is their sum. For each frame take its invertible atom. Then try the six orders $D_0$. Propagate the orders by the displayed rule. At edge $i$, take the unique rank-one binary map with kernel $K_i$ and image $I_{i+1}$. These six atoms and the invertible atom give the recipe. No lookup of successful decompositions is needed.

For example, the seed $(1,1,1)$ has order $(1,2,3)$ at every vertex. Its frame cycles $1\to2\to3\to1$ at each edge. The completion in numeric masks is
~~~
(1,1,1) (2,4,15) (4,15,4) (10,10,12) (12,12,10) (14,14,14) (15,2,2)
~~~

The following query accepts a nonempty prefix and returns its entire minimum. A repeated atom or incompatible frames give `None`.

~~~python
from composition.frames import extend
print(extend([(1, 1, 1), (2, 4, 15)]))
~~~

**Finite proof.** [frames.py](frames.py) enumerates all $15^3$ atoms, reconstructs the seven elements for every frame, verifies seed membership and replays all 64 binary coefficients. The resulting set equals the independently enumerated set of [minimum recipes](campaign3.md#6-three-extra-dimensions). This last comparison supplies completeness. The local rule has 216 accepted rank-one triples, 36 accepted invertible triples and 3,123 rejections. Each accepted atom occurs in exactly one recipe. Two distinct seeds extend together precisely when they have the same valid frame. This concerns unordered binary supports at budget seven. Choices of integer signs, other dimensions and larger budgets require additional data.

## 2. Composition before and after the Pascal fold

### A criterion for substituting into one slot

Let $Q$ send a word to its commutative monomial. Extend linearly over a commutative ring and keep the output label. A graft into slot $s$ inserts the inner input word and sums over the internal label. For the folded inner vector $B=(B_i)$, a word $w$ then contributes
$$
 B_{w_s}(x)\prod_{j\ne s}x_{w_j}.
$$

**Proposition.** With at least two slots and at least two letters, this operation depends only on the outer folded polynomial for every outer lift exactly when $B_i=x_i H$ for a common polynomial $H$.

Indeed exchanging slot $s$ with another requires $B_i x_j=B_j x_i$ after cancelling a common monomial. Comparing terms without $x_i$ shows $x_i$ divides $B_i$. The identities then equate all quotients. Conversely the graft simply multiplies the old fold by $H$. This is a formal coefficient argument, valid even with zero divisors. Summing the graft over **all** slots always descends, as $\sum_i B_i\partial_i Q$. It counts each incidence with its multiplicity. For $B_i=x_i H$ it gives $dH Q$ in degree $d$.

For homogeneous branches of heights $a,b$ multiplication adds heights. Self-multiplication of the current value doubles height even if both wires read one stored node. Multiplying by the original sum adds one. Recording just an equal number of incident edges cannot distinguish the [two balanced wirings](pascal_routes.md#identical-incident-counts-can-hide-different-products).

### Recovering order by changing heights

Assign positive integer weights $w_1,\ldots,w_d$ to slots and substitute $x_i^{w_s}$ for letter $i$ in slot $s$. The endpoint coordinate for $i$ is the sum of weights of the slots carrying that letter.

**Sharp height bound.** With at least two letters this map distinguishes every word exactly when all subset sums of the weights are distinct. A collision of subset sums gives a collision using just two letters, by putting the second letter on the complementary slots. Conversely each coordinate recovers its subset. The $2^d$ sums lie between 0 and the total height, so height at least $2^d-1$ is necessary. Weights $1,2,4,\ldots,2^{d-1}$ attain it. The inverse reads the unique letter carrying each bit. Each monomial coefficient is then the original ordered coefficient, including over rings of small characteristic.

The claim is about **one positive slot-power substitution**. It uses no numerical interpolation. In the bilinear case $T(x^{\circ2},x)$ retains the ordered cell $(i,j)$ at $2e_i+e_j$. It still stores all $k^2$ independent values. The exponential height cost makes this more useful as a lossless reference than as a general speedup.

### Which copies distinguish actual signings?

[grafts.py](grafts.py) starts from the same 3,136 normalized signings passing the square modulo four as [Campaign IV](campaign4.md#2-a-certificate-for-integer-signs). For the 872 exact squares it grafts the indicated vector into the first slot of the integer error $E$ and folds the result. The columns count signings.

| Additional requirement | Passing | False acceptances |
|---|---:|---:|
| Square only | 872 | 584 |
| $E(S(x)x,x)=0$ for the sum $S$ | 872 | 584 |
| $E(X^2,X)=0$ with matrix squaring | 428 | 140 |
| $E(x^{\circ2},x)=0$ with coordinate squares | 288 | 0 |
| Vanishing join boundary as well as the original square | 288 | 0 |
| Ordered replay | 288 | 0 |

For a $2\times2$ matrix the entrywise identity $X^2=\operatorname{tr}(X)X-\det(X)I$ reduces the matrix test on this kernel to $-\det(X)E(I,X)$. It detects a single marked direction. For every exact square the two matrix grafts sum to zero after folding, as the derivative formula requires. The coordinate-square test succeeds for arbitrary bilinear supports by the height bound.

## 3. Object per dimension and top cycles

Use the relative address of [Work 1185](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-1185.md) on a concrete class of circuits. Each input and the output are copies of a fixed rank-$k$ module. Keep the actual sparse support $D$ with its coefficients. Record arity $a$, exposed rank $b$, eliminated rank $e$, chain degree $q$ of the input join, coherence cell degree $r$, carrier and Pascal height $h$. The code reports the size of $D$ in the address. The input join takes a separate copy of the $k$ letters in each slot.

For a one-port graft, $a'=a_1+a_2-1$, $b'=b_1+b_2-2k$, $e'=e_1+e_2+k$ and $q'=q_1+q_2$ since $q=a-1$. With ordinary slot degrees $h'=h_1+h_2-1$. Substituting a homogeneous vector of degree $h_2$ into a slot of weight $w$ instead changes the outer height by $w(h_2-1)$. These formulas measure the labelled contraction tree. A shared implementation can store fewer nodes.

The tests compare both bracketings of three and all five bracketings around the associativity pentagon of four $2\times2$ matrices, before folding. We mark the operation as a point, the associativity comparison as an edge, and the pentagon as a filled comparison with constant semantic value. The coherence degree is supplied by the comparison we choose.

| Comparison | Support size | $a$ | $b$ | $e$ | $q$ | $r$ | $h$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Two matrices | 8 | 2 | 12 | 0 | 1 | 0 | 2 |
| Three | 16 | 3 | 16 | 4 | 2 | 1 | 3 |
| Four | 32 | 4 | 20 | 8 | 3 | 2 | 4 |
| Four with slot weights $1,2,4,8$ | 32 | 4 | 20 | 8 | 3 | 2 | 15 |

The Pascal layer dimension remains three throughout. Chain degree refers to the [join of the input alphabets](pascal.md#5-more-than-two-slots). Work2 route graphs instead have graph degree one for the packet cycles.

**A composition invariant and its limit.** A top cycle has zero sum in each input slot at every fixed output and other input word. Grafting two such operations gives a top cycle. Sum over a surviving outer slot and the outer marginal kills it. Sum over an inserted slot and the inner marginal kills it. However the part of top homology invisible to the polynomial fold can become visible.

Take $u=e_0-e_2$, $v=e_1-e_2$ and the triangle $u\otimes v-v\otimes u$ at output 0. The inner operation has output slices $u\otimes u$, $v\otimes v$, and zero. Both are cycles. The outer fold vanishes. The first-slot graft has zero boundary but folds to
$$
 (x_0-x_2)^2(x_1-x_2)-(x_1-x_2)^2(x_0-x_2).
$$
Thus the kernel of the fold on cycles is not closed under arbitrary slot substitutions. Keeping a choice of slot has an observable consequence even when the cycle condition survives.

## 4. Gamma geometry with varying dimension and shared inputs

### A formula with three coefficients

Use the [previous marked derivative](pascal_routes.md#5-all-four-questions-in-one-measurement)
$$
 D_Z(X,U)=T^{h-2} X^\top ZU,\qquad T=\sum_i X_i ,
$$
for skew tables $Z,W$ of circulations and height $h\ge2$. The pairing is the raw second moment of two marked derivatives. To vary the input law write
$$
 X_i=A_i+V_i,\quad U_i=B_i+V_i .
$$
All components on the right are independent Gamma variables of rate one and shapes $\alpha_i-c_i,\beta_i-c_i,c_i$ respectively. Zero shape denotes a deterministic zero component. Require positive marginal shapes and $0\le c_i\le\min(\alpha_i,\beta_i)$. Thus $c_i$ is also the covariance of $X_i,U_i$.

Set $\rho_i=c_i/\alpha_i$, $b_i=\beta_i-c_i$, $v_i=\rho_i(1-\rho_i)/(\alpha_i+1)$. Conditional on $X$, the shared part $V_i/X_i$ has the beta law of shapes $c_i,\alpha_i-c_i$, taking the constant endpoint values in the degenerate cases. This follows by the same total-and-proportions change of variables as in the [simplex calculation](pascal_routes.md#from-sums-of-squares-to-a-gamma-family). Hence
$$
 m_i=\mathbb E[U_i\mid X]=b_i+\rho_i X_i,\qquad
 s_i^2=\operatorname{Var}(U_i\mid X)=b_i+v_i X_i^2 .
$$
The conditional product before the radial factor is the polynomial
$$
 P(X)=(X^\top Zm)(X^\top Wm)+
 \sum_i s_i^2(X^\top Z)_i(X^\top W)_i .
$$
Write $P_d$ for its homogeneous degree-$d$ part and $C_d=\mathbb E P_d$. For a monomial of exponent $\eta$, the moment is $\prod_i(\alpha_i)_{\eta_i}$ using rising factorials. With $A=\sum_i\alpha_i$ and $r=2h-4$, splitting $X$ into total and proportions gives
$$
 \boxed{\mathbb E[D_ZD_W]=\sum_{d=2}^4 C_d(A+d)_r},
 \qquad (A+d)_r=\frac{\Gamma(A+d+r)}{\Gamma(A+d)} .
$$
Thus the three coefficients suffice at **every height** for this sharing model. [gamma_geometry.py](gamma_geometry.py) computes them exactly for rational shapes. An independent test expands the full product directly in $A_i,B_i,V_i$ at heights two and three.

**Adding a coordinate.** Extend each cycle by zero. The $C_d$ remain unchanged and only the radial argument shifts from $A$ to $A+\alpha_{\rm new}$. In particular the unnormalized height-two pairing is unchanged. For independent legs $c=0$ only $C_2$ remains. The common radial multiplier cancels from every angle of nonzero vectors, even with unequal shapes. For independent normalized inputs the pairing is $C_2/[(A)_2(\sum_i\beta_i)_2]$. Normalizing correlated inputs requires their joint law.

**A class of correlated inputs preserving every angle.** Set $\alpha_i=a$, $\beta_i=b$ and $c_i=c$ for every coordinate and write $\rho=c/a$. Then $m=(b-c)\mathbf1+\rho X$ and $X^\top Zm=0$. Column $j$ of a skew table has zero diagonal, so its linear form is independent of $X_j$. Zero column sums remove the means. Thus
$$
 (C_2,C_3,C_4)=\langle Z,W\rangle_F
 \big(a(b-c),0,\rho(1-\rho)a^2\big).
$$
The common multiplier preserves angles whenever it is positive. For $U=X$ every marked derivative vanishes and an angle is undefined.

**A normalized example.** Take $P$ uniform on the three-letter simplex. With probability $p$ use its cyclic permutation as $Q$, otherwise take an independent uniform vector. Both marginals stay fixed. For the unit triangle the second moment is $(1-p)/24+p/10$, using the fourth moments of $P$ on the permuted branch. At $p=1/2$ this gives $17/240$. This normalized mixture and the additive Gamma model are distinct couplings.

### On the actual Work2 graph

Use the archived orientations, vertex indices $0,\ldots,40$ and the [same star contraction](pascal_routes.md#4-a-work2-transformation-on-the-actual-loops). On contraction, add the shape triples along each fibre. This pushes the law forward by summing the component variables. The new vertex 29 represents thirteen old vertices. We evaluate the contracted cycles in the new coordinates. We do not assume the contraction is an isometry.

For a reproducible contrast use $\alpha_i=1+(i\bmod3)$, $\beta_i=1+((2i+1)\bmod5)$, and either zero sharing or $c_i=(i\bmod4)/4$. These shapes are experimental choices. The equal-shape control starts with all marginal shapes one and zero sharing. There are 91 distinct pairs among the 14 loops. Compare exact signed squared cosines at heights 2 and 8. The program also evaluates heights 3 and 4.

| Model | Graph | Nonorthogonal pairs at 2 / 8 | Angles changed | Cosine of 49 and 519 at 2 / 8 |
|---|---|---|---:|---|
| Equal, independent | Original | 3 / 3 | 0 | 0.25000 / 0.25000 |
| Equal, independent | Contracted | 0 / 0 | 0 | 0 / 0 |
| Unequal, independent | Original | 77 / 77 | 0 | 0.25187 / 0.25187 |
| Unequal, independent | Contracted | 91 / 91 | 0 | −0.06766 / −0.06766 |
| Partially shared | Original | 79 / 91 | 91 | 0.25158 / 0.25710 |
| Partially shared | Contracted | 91 / 91 | 91 | −0.07181 / −0.05230 |

For transports 49 and 519 the partially shared original has $(C_2,C_3,C_4)=(171/8,33/8,1/4)$. On contraction these become $(-11171/4,3929/2,-441/4)$. The sign of a cross term may change while the cycles remain independent. This example separates a change in the input law, a change in the graph and a change in height. It supplies no universal assertion that correlation always changes angles.

## 5. From Work2 loops to ordered words and higher relations

### Based paths and the two attachments

[route_words.py](route_words.py) checks the source incidence, homology and [relative filler columns](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/evidence/Work2-actual-free-attachment-v1.json) by digest and by reconstruction. Root the graph at 29. Read the non-tree edges in increasing edge-index order with sign. Each of the fourteen paths $29,c_i,i,i+14,29$ crosses precisely one positive chord. In generator order the transport IDs are
~~~
561 519 49 100 98 101 107 99 563 562 50 568 564 47
~~~
The star contraction erases the first step of each path. The section replaces the first outward step by the two-step path through the original corner. It recovers the based generator exactly. Extending by reversal and concatenation gives inverse maps on reduced words of the two graph fundamental groups. In particular the fourth generator survives even though the chosen chord 43 itself contracts.

Use the [marked matching](pascal_routes.md#match-to-the-existing-multiplication-supports) to send each contracted triangle to its own addressed gadget triangle, reading from the minority-colour root. The program records all path images. Their wedge is a constructed comparison across 144 output graphs. This choice does not identify a rewrite history with a legal edit of one multiplication scheme.

The [Work2 comparison](../poly_complex_atg.md#6-work2-and-proof-geometry) uses two different receivers.

* Filling all fourteen packet loops kills their entire free group. The archived columns check the signed boundaries. The based words specify which disks are used in this graph model.
* In [Theory 358](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory358-work2-group.md), kill generators 5 through 14 and impose the six pairwise commutators on 1 through 4. The quotient is $\mathbb Z^4$. On the corresponding graph cover keep the starting deck vertex of every edge, including the ten stationary edge labels. A positive signed word index here is one-based. Vertex, coordinate and product labels elsewhere are zero-based.

### A check above the edge chains

A lifted commutator traverses an actual square. Its boundary in the cover is $(T_i-1)e_j-(T_j-1)e_i$, even though forgetting translations makes its ordinary edge sum zero. Use increasing coordinate order on each cubical cell and the alternating sum of translated upper faces minus lower faces. All six lifted commutator paths equal these boundaries. Subdivision into three edges per direction gives nine faces per disk with the correct subdivided boundary.

Following the [higher comparison of Theory 359](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory359-work2-adjudication.md), we check the four oriented triple-cube boundaries and then the alternating relation among them. Each triple boundary has six signed squares and subdivides to 54. The four-dimensional cube boundary has eight signed triple faces and subdivides to 216 cubes. In all five cases the lifted chains are nonzero, their next boundary is zero, and forgetting the deck labels gives zero on the coarse cells. The four-dimensional cube is used only to describe its boundary. In the three-skeleton this is a nonzero top cycle since there is no four-cell. These computations do not rederive the entire homotopy module or the separate 324-coordinate period problem.

### A word that even the lifted edge test misses

Let $[u,v]=uvu^{-1}v^{-1}$ and take the word in the original free generators
$$
 w=[[g_1,g_2],[g_3,g_4]] .
$$
Its reduced length is 16. Each inner commutator returns to its starting deck vertex, so the two inverse traversals cancel the lifted edge chains exactly. The word is nontrivial in the graph and becomes trivial after the commutator disks are attached.

Expand $g_i$ as $1+X_i$ and $g_i^{-1}$ as $1-X_i+X_i^2-\cdots$ in ordered words through degree four. These are inverse series in the truncated algebra. The first nonconstant term of $w$ is
$$
 (X_1X_2-X_2X_1)(X_3X_4-X_4X_3)
 -(X_3X_4-X_4X_3)(X_1X_2-X_2X_1).
$$
All eight words disappear in the ordinary Pascal fold. Weights $(1,2,4,8)$ retain every word. To detect this particular term, **height seven is minimal** among positive slot-power substitutions. Each of the two slot pairs must have unequal weights, forcing total height at least six. At six both pairs use $\{1,2\}$, and the two block orders cancel. At seven $(1,2,1,3)$ gives eight distinct endpoints. The code exhausts the positive compositions through the first success and finds eight successful weight lists at seven. This height measures the substituted leading coefficient. It is independent of the length of the path.

## 6. Which measurements steer a search?

### Observations and labels

[steering.py](steering.py) computes every score without calling a lift solver or a shared circuit optimizer. For a pair of terms let $p,q,r$ denote the squared cosines of their corresponding factors. Work in the displayed Euclidean coordinates unless specified. The pair scores below are summed over distinct unordered pairs. On an edit use the change in each **whole host** score so reuse of unchanged forms counts. This also makes the score invariant under reordering products or flipping factor signs.

| Score | Larger values favour |
|---|---|
| Light | Smaller total support weight, the independent-form criterion at fixed budget |
| Reuse | Fewer distinct nonsingleton signed forms up to sign, counted separately on the three legs |
| Align | $p+q+r$ |
| Sharp | $p^2+q^2+r^2$, the squared-cosine score after a quadratic feature map |
| Tensor | $pqr$, the squared cosine of the rank-one terms |
| Tangent | $pq+qr+rp-2pqr$, the squared projection of one unit term on the affine rank-one tangent space at the other |
| Gamma | Align using the second-moment inner product $2u^\top v+(\sum u_i)(\sum v_i)$ |
| Planes | Sum of squared cosines of the principal angles between the two affine tangent spaces |

For Tangent, split each factor into its component along the other factor and its orthogonal complement. The tangent space keeps the radial component and the three components perpendicular in exactly one slot. Their squared norms sum to $pqr+(1-p)qr+p(1-q)r+pq(1-r)$. Thus this measures the angle of a direction to a space. For Gamma we chose independent shape-$1/2$ inputs, giving the displayed Gram form up to a common factor. This is a measurement on linear forms. Section 4 instead measures the response of cycles.

For Planes, let $P,Q,R$ project onto the factor lines of one product. Its affine tangent projector is
$$
 I\otimes Q\otimes R+P\otimes I\otimes R+P\otimes Q\otimes I-2P\otimes Q\otimes R .
$$
Take the trace of the product with the corresponding projector of the second term. For leg dimensions $l,m,n$ this gives
$$
 2(p+q+r)+(l-4)qr+(m-4)pr+(n-4)pq+4pqr .
$$
The tests also compute this overlap by summing squared cosines of actual orthogonal tangent bases. In the equal four-dimensional case the score is exactly twice Align plus four times Tensor. It carries no extra independent information there.

We report exact pairwise ordering probabilities rounded to three decimals. AUC is the fraction of positive-negative pairs for which the positive scores higher, counting ties by half. An AUC of 0.5 is a tie in this aggregate. When only one class is present the statistic is undefined. No thresholds were fitted. These finite panels share structure and some were used to develop the questions. They do not estimate performance on arbitrary new targets.

### Binary completion and arithmetic signing

For composition take all unordered pairs of the 252 atoms that are individually possible. A positive means both occur in one of the independently enumerated binary minima. This conditions on admissibility of each singleton. The row with the fixed seed $(1,1,1)$ has 251 candidates, a subset of the [earlier 3,374 second moves](README.md). For lifting take unsigned binary representatives. A positive means there is an exact signed unit lift **on those supports**. The first two arithmetic rows enumerate all minima of two [Campaign III targets](campaign3.md#the-fixed-family-stops-at-four). The five-output row reproduces the [selected Campaign IV sample](campaign4.md#a-separate-four-by-four-search). All 143 already lift over $\mathbb Z[1/3]$, so that label would give no discrimination.

| Target | Positive / total | Light | Reuse | Align | Sharp | Tensor | Tangent | Gamma | Planes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Binary pairs | 756 / 31,626 | .501 | .459 | .411 | .378 | .515 | .455 | .427 | .416 |
| Fixed seed | 6 / 251 | .337 | .465 | .162 | .162 | .424 | .265 | .188 | .162 |
| Mask 10001720585 | 4,492 / 5,616 | .552 | .683 | .497 | .500 | .523 | .493 | .475 | .495 |
| Mask 10001978130 | 1,056 / 1,280 | .670 | .752 | .410 | .417 | .394 | .398 | .383 | .400 |
| Five outputs | 119 / 143 | .674 | .687 | .353 | .403 | .333 | .352 | .322 | .339 |

On the pair panel the negative sum of residual contraction ranks scores .822. The negative sum of squared ranks scores .819, with a top tie of 324 genuine completions and no failures. Frame agreement scores 1 and selects all 756. It was derived from the binary panel and then verified exhaustively. On the signing panels Reuse is the most consistent of the listed scores. Even within the five-output case the Align score changes from .657 at six products to .390 at seven, with just two negatives at six. We found no angular certificate for signing.

### Compiler comparison before choosing a winner

First replay the 557 reported [Campaign IV substitutions](campaign4.md#reopening-the-windows). The before and after bases have identical coordinates in the common union in every case. Only five windows have any cycles in the full host, all on Oh–Kim–Moon. For each of these the three cyclic outputs give $3^2+2^2+1^2=14$ ordered Gram entries. Four heights, three common shapes and two choices of normalization yield 336 comparisons per window. All 1,680 agree. In fact equality in the union identifies the actual edge chains, so **any fixed pairing of those chains** will agree. Predicting a price change requires measuring something else. These windows were already selected using costs.

For a separate candidate set, take pairs sharing a factor up to sign. After moving that sign and cyclically displaying the common factor first, use
$$
 s\otimes u\otimes v+s\otimes x\otimes y
 =s\otimes(u-\epsilon x)\otimes v+
   s\otimes x\otimes(y+\epsilon v)
$$
for $\epsilon=\pm1$ in both orders. Require nonzero signed unit forms, a changed support set, distinct owners and no support collision. Enumerate these changes before ranking. Compare equivalent orders and overall signs in a fixed gauge. In the four 23-product hosts also take all second steps and remove every signed presentation already present at distance zero or one, deduplicating by the entire signed host. Keep one path per endpoint. The scores were held fixed for this second panel. Some endpoints share a first step or common forms with the first panel.

Every installation is checked on all ordered coefficients. Each final presentation passes the independent Brent checker. Prices use [the exact Campaign IV model](campaign4.md#finite-model-and-exact-search) of binary disjoint-support sums of signed subforms with free signs and fan-out. All price intervals closed. A positive saves additions against the starting host.

| Host | One step, better / equal / worse | Exactly two steps, better / equal / worse |
|---|---|---|
| Block-26 | 0 / 0 / 204 | Outside the 23-product panel |
| Courtois–Bard–Hulme | 1 / 1 / 4 | 3 / 3 / 4 |
| Laderman | 0 / 0 / 0 | 0 / 0 / 0 |
| Oh–Kim–Moon | 1 / 2 / 9 | 1 / 2 / 54 |
| Smirnov | 0 / 4 / 12 | 0 / 4 / 106 |
| Total | 2 / 7 / 229 | 4 / 9 / 164 |

| Host and distance | Light | Reuse | Align | Sharp | Tensor | Tangent | Gamma | Planes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Courtois–Bard–Hulme, 1 | 1 | .500 | .200 | .600 | 0 | 0 | .800 | .200 |
| Oh–Kim–Moon, 1 | .864 | .864 | 1 | 1 | .364 | .636 | 1 | .909 |
| Courtois–Bard–Hulme, 2 | .714 | .500 | .810 | .762 | .143 | .476 | .429 | .571 |
| Oh–Kim–Moon, 2 | .679 | .973 | .982 | .982 | .143 | .625 | .589 | .804 |

The one-step winners are the [same two pairs](campaign4.md#results-with-disjoint-support-sharing). Under the slot assignment printed there, the squared cosine between Oh–Kim–Moon left factors 2 and 12 goes from $1/4$ to 1. The new form is the negative of the retained one. Right factors 2 and 19 go from 0 to 1. The left, right and output stages change from $(24,17,33)$ to $(22,18,33)$. A gain in one stage can coincide with a loss in another. The per-slot comparison requires the chosen assignment, while Align sums over all pairs. Courtois–Bard–Hulme instead saves two additions while its Align score **falls** by $3/2$.

At distance two all four gains save one addition each. None beats the best one-step results. On Oh–Kim–Moon Align ranks the gain above 55 of 56 negatives but still puts a negative first. On Courtois–Bard–Hulme it puts a gain first. A useful next test would compare rankings on more hosts with enough profitable changes to separate a scoring rule from a single host feature. Until then keep the exact optimizer as the acceptance criterion.

## 7. Reproduction

Run at the repository root with Python 3.11 or later. Set `COMPOSITION_CACHE` to the [verified Campaign I corpus](README.md#7-reproduce-the-campaign) for all five hosts. The optional `COMPOSITION_WORK2` points to the pinned continuation's evidence folder. Only the three explicitly checked JSON records are read there.

~~~sh
export COMPOSITION_WORK2="$HOME/poly_complex/poly_complex/evidence"
python -B -m composition.campaign4b geometry --evidence "$COMPOSITION_WORK2" > geometry.json
python -B -m composition.campaign4b prediction > prediction.json
python -B -m composition.campaign4b edits --cache "$COMPOSITION_CACHE" > edits.json
python -B -m composition.campaign4b scorecard > scorecard.json
diff -u artifacts/campaign4b/scorecard.json scorecard.json
COMPOSITION_PREDICTION=1 python -B -m unittest -v test_composition4b
~~~

Without `--evidence` the compact Work2 reconstruction still runs and `verified` is false. Without `--cache` the edits command runs the local Block-26 host only. The prediction command regenerates the selected five-output sample. The edits command repeats the full original window search as well as both shear panels. All JSON scores use exact rational strings and `top` records the number of positives and the size of the highest tie. The edit records include the signed replacements, intermediate prices and changes of score. [test_composition4b.py](../test_composition4b.py) includes the independent component expansion and the tests of heights, paths, boundaries, reconstruction and rankings.

## 8. Implications for the next campaign

* **Composition.** Test which other small operations admit recovery from a marked frame. The binary proof uses every permutation of three lines being linear and each rank-one map being forced by its kernel and image. Larger spaces need additional data.
* **Geometry.** Use the three Gamma coefficients to distinguish height sensitivity from a change of graph. Look for an intrinsic choice of shared components coming from a circuit's actual inputs. The example in Section 4 specifies them by hand.
* **Topology.** Compare ordered coefficients of genuine compiler rewrite histories. The correspondence here lives on the chosen wedge of output triangles. A map that respects legal moves, their inverses and their attaching relations still needs construction.
