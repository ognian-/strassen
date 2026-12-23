# Campaign XLIV · Boundary geometry, signed covers and valuation clocks

[Report](campaign44.md) · [Proofs](campaign44_proofs.md) · [Boundary records](../artifacts/campaign44/boundary.json) · [Reproduction](fortyfour/protocol.md)

Reviewed [jackyreaps/zero-regiment-calculus at 1ecaf17](https://github.com/jackyreaps/zero-regiment-calculus/tree/1ecaf1745b4f0d858c3e65445a340d001660d3fe) against [Strassen at 0d117c0](https://github.com/ognian-/strassen/tree/0d117c0b69bb59888758c41b63883cb57919d84c). The source review concerns definitions, proofs and hypotheses. The Lean project was not rebuilt. These experiments adapt the ideas to the Strassen models. They use no code from the external repository.

## 1. Pascal geometry — the endpoint the direction search missed

The [overlay](https://github.com/jackyreaps/zero-regiment-calculus/blob/1ecaf1745b4f0d858c3e65445a340d001660d3fe/ZeroRegimentCalculus.md#L78-L101) multiplies the state and the shell ceiling by the same factor. This preserves their ratio. The paper [identifies its derivative with a Jackson difference](https://github.com/jackyreaps/zero-regiment-calculus/blob/1ecaf1745b4f0d858c3e65445a340d001660d3fe/ZeroRegimentCalculus.md#L218-L226). The [Lean product rule](https://github.com/jackyreaps/zero-regiment-calculus/blob/1ecaf1745b4f0d858c3e65445a340d001660d3fe/ZeroRegimentOperatorTheory.lean#L36-L41) requires divisibility for its integer quotients. In the geometry experiment use exact mass changes and interval bounds for real distances.

In our two-channel [half-prior model](https://github.com/ognian-/strassen/blob/0d117c0/composition/campaign41_geometry.md), put $H_i=n_i+1/2$, $s=\sum H_i$ and $K_i=\sqrt{H_i/(1+s)}$. For odd $m$ the rule
$$
 n_i\longmapsto m n_i+(m-1)/2
$$
lands on the lattice and preserves $H_i/s$. The radial coordinate moves from $\operatorname{arsinh}\sqrt s$ to $\operatorname{arsinh}\sqrt{ms}$. The proportions stay fixed while the augmented probability of the slack coordinate changes. This is a useful control for our angular, homogeneous and Gamma comparisons. The existing choice of half prior is an assumption.

Start with the $1\times2$ cell at the origin and outer sites $(8,0),(0,16)$. Compare the above radial rule with $(9m-1,0),(0,17m-1)$. Each paired comparison has exactly the same two masses. The latter rule also moves the angles. Using the [XLIII finite extension solver](https://github.com/ognian-/strassen/blob/0d117c0/composition/fortythree/diameter.py) gives these rounded lower endpoints.

| Scale | Fixed proportions | Along the coordinate axes |
| ---: | ---: | ---: |
| 1 | 1.07151521 | 1.07151521 |
| 3 | 1.06642492 | 1.08837012 |
| 9 | 1.07301877 | 1.09577407 |
| 27 | 1.07511953 | 1.09853275 |
| 81 | 1.07580801 | 1.09950051 |
| 243 | 1.07603616 | 1.09983143 |

Every upper endpoint is approximately 1.09999965. Each row uses separate six-site problems, so the first column can fall. The solver certifies the active bases with rational weights and interval signs. A different argument proves the limit.

### A conditional theorem

Assume one price on all finite lattice sets as in [XLI](https://github.com/ognian-/strassen/blob/0d117c0/composition/campaign41_geometry.md#every-translated-unit-square). It is monotone, submodular on intersecting sets, equals distance on pairs and half perimeter on triples, and ignores a point strictly inside a triangle already present. Write $Q=ABCD$ in cyclic order, $A=(0,0)$ in counts, $B=(i,0)$, $C=(i,j)$, $D=(0,j)$, and $U$ for half the perimeter. Write $E=(1,0)$ and $F=(0,1)$ in **Klein coordinates**. If $B$ is strictly inside $ACE$ and $D$ strictly inside $ACF$ in that disk, then $\delta(Q)=U$.

**Proof.** Take actual lattice sites $G=(9m-1,0)$, $J=(0,17m-1)$ with $m=3^k$. Their Klein images converge to $E,F$, so both strict inclusions hold eventually with $G,J$ substituted. Submodularity on $ABC,ACD$ gives $\delta(Q)\le U$. Use it next on $Q,ABCG$ and on $QG,ACDJ$. Delete the two interior points from the separate prices. This yields
$$
 \delta(Q)\ge \delta(ABC)+\delta(ACD)+\delta(QGJ)-\delta(ACG)-\delta(ACJ).
$$
The key choice is to lower-bound $\delta(QGJ)$ by $\delta(CGJ)$. Expanding triple prices gives
$$
 0\le U-\delta(Q)\le \tfrac12\big(d(G,A)+d(A,J)-d(G,J)\big).
$$
The Klein image of $A$ is $(1/2,1/2)$, exactly the midpoint of the two ideal endpoints. The Euclidean midpoint $P_m$ of the two finite Klein images lies on the hyperbolic geodesic between them. The right side is at most $d(A,P_m)$ by the triangle inequality. This goes to zero by continuity inside the disk. Only pair distances enter the limit. No price is assigned to ideal points. This proves the claim.

The [previous tilt test](https://github.com/ognian-/strassen/blob/0d117c0/composition/fortytwo/diameter.py#L86-L110) screened strictly positive ideal coordinates. The two boundary directions are decisive here. With outward rational boxes for the square roots, all six oriented triangle determinants exceed $9/10000$ on each of 16 further cells. Up to exchange of the axes the new sizes are
$$
 (1,2),(1,3),(1,4),(1,5),(1,6),(2,2),(2,3),(2,4),(3,3).
$$
The [405-cell panel](https://github.com/ognian-/strassen/blob/0d117c0/artifacts/campaign42/diameter.json) now has 90 conditional equalities, counting both orientations and the 74 earlier successes. The other 315 cells remain open by these tests. The result requires a common price extension. It does not force any six-site optimizer or physical compiler cost to equal half perimeter.

## 2. Walsh and gadgets — exact support pruning, then sign recovery

For equal-length balanced trit words use the [repository arithmetic](https://github.com/jackyreaps/zero-regiment-calculus/blob/1ecaf1745b4f0d858c3e65445a340d001660d3fe/ZeroRegimentCalculus.lean#L247-L301), which is addition modulo three with signed representatives. Its squared norm is $N(u)=(1+\Delta)|\mathrm{supp}(u)|$. Checking a coordinate occupied zero, one or two times gives
$$
 2N(u)+2N(v)-N(u+v)-N(u-v)=3(1+\Delta)|\mathrm{supp}(u)\cap\mathrm{supp}(v)|.
$$
This extends the equal-register calculation. It measures overlap and loses the relative sign. The [parallelogram obstruction](https://github.com/jackyreaps/zero-regiment-calculus/blob/1ecaf1745b4f0d858c3e65445a340d001660d3fe/ZeroRegimentMetricGeometry.lean#L108-L119) uses the trit operations. For $\Delta>-1$, placing the three letters at the vertices of an equilateral triangle of side $\sqrt{1+\Delta}$ in each of mutually orthogonal planes realizes $N(u-v)$ as squared Euclidean distance. The obstruction gives no curvature parameter for our Pascal model.

In the [XLIII four-port Walsh problem](https://github.com/ognian-/strassen/blob/0d117c0/composition/fortythree/crossing.py), the sum of two signed rectangles is over the integers. Every target entry is odd. Overlap and noncoverage both force an error because their sums are even. For support masks $M,L$ a lower bound is $16-|M\mathbin{\triangle}L|$. This is a direct connection to the original gadget coverage question. Sign consistency on the exclusively covered cells remains essential.

* The 225 possible nonempty rectangles give 25,425 unordered support pairs with repetition. The overlap-only test leaves 3,055,728 of 5,121,600 signed pairs. Adding uncovered cells leaves 302 support pairs representing 149,504 signings.
* On each exclusive region fix a row-sign vector up to a common flip. For a column with active rows $I$, the minimum mismatch count is $(|I|-|\sum_{i\in I}r_i H_{ij}|)/2$. Minimize the column sum over eight row patterns independently for the two terms. This is exact for counting nonzero residuals because the other cells are already forced errors.
* Exactly eight support pairs reach three errors. They split one row from the other three, or one column from the other three. All are disjoint exact covers. Every residual has three entries of magnitude two.

**Sign and placement rule.** For a singleton row $r$, the remaining three rows have a unique column $c$ of unanimous agreement after row signs are chosen. Indeed, the restrictions of the four Walsh columns to those rows give four different sign patterns up to a global flip by orthogonality. Matching each column majority gives three errors, one in each other column. Write $\sigma$ for swapping the two binary digits of an index. The error in row $i\ne r$ occurs at
$$
 j=c\mathbin{\oplus}\sigma(i\mathbin{\oplus}r).
$$
The minority row agrees with the omitted row before that row is removed, so $(i\oplus r)\cdot(j\oplus c)=0$ modulo two. The unique nonzero perpendicular is the bit swap. This gives $4\cdot4\cdot2=32$ signed pairs including transposition.

For an order $p$ of labels $0,1,2,3$ on both axes, replaying the 32 patterns against the archived median-star and unit correction charges gives **25 exactly when $p_0\oplus p_2=3$, and 23 otherwise**. This checks all 24 orders. The formula is specific to this physical model. For more rectangles retain a parity bound on residual support. At odd multiplicity above one, several signs interact, so the exclusive-region calculation alone is insufficient.

## 3. Collatz rivals — one exact valuation class explains the moving rows

The [streak identity](https://github.com/jackyreaps/zero-regiment-calculus/blob/1ecaf1745b4f0d858c3e65445a340d001660d3fe/collatz/CollatzStatement.lean#L53-L101) and [boundary identity](https://github.com/jackyreaps/zero-regiment-calculus/blob/1ecaf1745b4f0d858c3e65445a340d001660d3fe/collatz/ZeroRegimentBoundaryHandoff.lean#L85-L120) suggest retaining the length of the initial run of unit valuations. Our [existing accelerated words](https://github.com/ognian-/strassen/blob/0d117c0/composition/thirtythree/rival.py#L7-L35) already retain the affine offset and clock. For $s=\pm1$ write $T_s(z)=(3z+s)/2^{v_2(3z+s)}$ on positive odds. While valuations are one,
$$
 T_s^k(z)+s=(3/2)^k(z+s).
$$
For $z+s\ne0$ this run has exactly $v_2(z+s)-1$ steps. The minus-map fixed point $z=1$ has an unbounded run.

Take the two [six-bit winners](https://github.com/ognian-/strassen/blob/0d117c0/artifacts/campaign43/rival.json) with cutoffs $(25,23)$, depths $(1,2)$, no right split, and left splits 23 and 24. A raw row changes bins precisely at left clock 24 with right clock at most 23. Let $a,b$ be the first two valuations from $x$, $c$ the first from $y$, and $h=T_s^2(x)=T_s(y)$. The shared nine steps have total valuation $9+u$. The campaign clock counts both odd operations and divisions. Then
$$
 a+b+u=4,\qquad c+u\le4,\qquad 2^c(3+2^a)\equiv 2^{a+b}\pmod 9.
$$
The congruence follows by eliminating $h$ modulo nine since $x,y$ are odd multiples of three. Enumerating positive $a,b,c$ and nonnegative $u$ leaves only $(3,1,3,0)$.

Here $h+s=9(x+3s)/16$. Nine consecutive unit steps require $2^{10}\mid h+s$. Solving the join equations, imposing divisibility by three and substituting back gives the entire family
$$
 x=3(2^{14}t-s),\qquad y=3(3\cdot2^{13}t-s),\qquad h=27\cdot2^{10}t-s
$$
for integral $t$ with positive inputs. Conversely these formulas give odd outputs with exactly the prescribed valuations, including the fixed case. The common endpoint after the nine steps is $2\cdot3^{12}t-s$.

| Map | $t$ | $x$ | $y$ | $h$ | Endpoint |
| --- | ---: | ---: | ---: | ---: | ---: |
| $3z-1$ | 0 | 3 | 3 | 1 | 1 |
| $3z-1$ | 1 | 49,155 | 73,731 | 27,649 | 1,062,883 |
| $3z+1$ | 1 | 49,149 | 73,725 | 27,647 | 1,062,881 |

These are all changed input pairs below $6\cdot3^9$ on both inputs. In a larger window $t=2$ enters first for the plus sign at $y=147453$, then the minus sign at $y=147459$. The address $(\lfloor x/6\rfloor\bmod3,\lfloor y/6\rfloor\bmod9)$ repeats with period three in $t$.

### The component test

[Rebuild](fortyfour/rival.py) the two bipartite graphs from **all** admitted rows at each exclusive bound. For split $k$ use left vertex $2(\lfloor x/6\rfloor\bmod 3)+[L>k]$ and right vertex $6+\lfloor y/6\rfloor\bmod9$. The local test requires an edge in a two-vertex component of one graph whose two ends occur in distinct components of the other. Require a witness in each direction. This tests the old tied cuts at fixed cutoffs. The search over cutoffs is separate.

| Exclusive bound | Rows, minus and plus | Split 23 | Split 24 |
| ---: | ---: | --- | --- |
| 118,098 | 22, 22 | passes | passes |
| 147,453 | 26, 24 | passes | passes |
| 147,454 | 26, 25 | passes | passes |
| 147,460 | 27, 25 | passes | fails |
| 354,294 | 61, 59 | passes | fails |

At 147,460 the smallest qualifying minus component before imposing the size test has three vertices. The plus side still has a pair. With words required to reach one no earlier than the specified end, both tests still pass at 147,460 and only split 23 passes at 354,294. Truncating both clocks at the first one instead admits 76 and 84 rows already in the first window. Neither cut passes any of the five windows with this convention. The algebra of the streak explains the new rows in the fixed clock only. The finite graph tests imply no assertion about global convergence.

## 4. Three rectangles and three boxes

Write $H_{ij}=(-1)^{i\cdot j}$, with indices in the two-bit cube. Each signed rectangle is an integer rank-one matrix with entries in $\{0,1,-1\}$. A sum of three has rank at most three. Hence at least one entry must be corrected. If a single error $e$ at $(i,j)$ suffices, then
$$
0=\det(H-e e_i e_j^T)=\det(H)(1-eH_{ij}/4).
$$
Here $H^{-1}=H/4$. Thus $e=4H_{ij}$. The [replayed witness](../artifacts/campaign44/triples.json) attains this with $e=4$ at $(0,0)$. Its three terms all contribute $-1$ there. A unit cell charge and a charge proportional to the magnitude give different rankings. This is a useful stress test for a geometric compiler that prices only visited cells.

For the $2\times2$ multiplication tensor, flatten a triple of addresses to $16a+4b+c$ with $a=2i+j$, $b=2j+k$, $c=2i+k$. There are eight target entries. Each signed rank-one term reduces modulo two to a nonempty Cartesian box chosen from $15^3=3375$ supports. The [full loop](fortyfour/triples.cpp) over $\binom{3377}{3}$ unordered triples with repetition minimizes the Hamming distance between the target and their XOR. The minimum is five and 272 triples attain it, 56 of them pairwise disjoint. Every parity error requires an integer correction. Using three distinct singleton target boxes attains the bound of five, one for each remaining target entry. The count 272 concerns parity only. This experiment supplies neither a new tensor rank nor a multiplication algorithm of reduced complexity.

## 5. What scales and what stays fixed

The radial control separates a normalization from a metric claim. Write $h_i=mH_i$ and $w=1+ms$. Then $h_i/\sum h_i$ is fixed, $K_i^2=h_i/w$ changes, and for $D f=(f(m')-f(m))/(m'-m)$,
$$
 D(X/W)=\frac{W(m)D X-X(m)D W}{W(m)W(m')}.
$$
For $X=h_i$ this is exactly $H_i/(w(m)w(m'))$. In particular the direction of the spatial vector is constant even though its distance from the origin grows. A Gamma measurement such as $B(h_1,h_2)=\Gamma(h_1)\Gamma(h_2)/\Gamma(h_1+h_2)$ still changes. For odd integral $m<m'$ the ratio of successive values is the product of the two rising factorials $(mH_i)_{(m'-m)H_i}$ divided by $(ms)_{(m'-m)s}$. All lengths here are integers. This gives a separate mass-sensitive control. No identity for the Fox optimization is assumed.

The [triangular cascade](https://github.com/jackyreaps/zero-regiment-calculus/blob/1ecaf1745b4f0d858c3e65445a340d001660d3fe/docs/05_ADVANCED_MATHEMATICAL_TOOLS.md#L40-L49) motivates the reversible program check in the [proof notes](campaign44_proofs.md#programs-and-absence-bills). The [reflection example](https://github.com/jackyreaps/zero-regiment-calculus/blob/1ecaf1745b4f0d858c3e65445a340d001660d3fe/foundation/PeanoRefutation.lean#L42-L49) motivates an information test. In the jet experiment erasing the two new columns commutes as a map on labelled endpoints. Nevertheless the price of retaining either one changes in the presence of the other. The mixed term is the saving from the first copy, since both copies induce the same split. This is a concrete reason to retain labelled prices when identifying states in the smooth model.
