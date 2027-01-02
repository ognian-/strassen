# One repeated site is still insufficient at ten

[Forecast](campaign66_product_forecast.md) · [Earlier no-loop proof and notation](campaign65_product_grid.md) · [Fifteen products](campaign62_product.md)

For a degree-ten detector under the earlier six-conjugate reduction, the products of **different** conjugates together must occupy **at least two distinct loop weights** $2e_i$ in the ternary phase readings. This says nothing about squares of monomials as ordinary polynomials. Here is a proof by coupling the polar equations of two different shapes.

## The constraints lost by keeping just triples

Assume a single loop $C=C_0$ and write $S_i=D_{0i}$ for the five stars from zero, $D_{ij}$ for the ordinary edges on sites $1,\ldots,5$. Missing terms count as zero. Use $Y_h$, the six-vector of conjugates on the 81 phases, and $d=\dim\langle Y_h\rangle$ over the function field as in LXV. Every pair of entries gives distinct projective readings over all phases. On every disjoint minor of $Y_hY_h^{\mathsf T}$ with determinant polarization $B$ we have
\[
 \det C=0,\qquad B(C,S_i)=0,\qquad
 B(S_i,S_j)+B(C,D_{ij})=0.
\]
Indeed $4e_0=e_0$ occurs only as the loop square and $e_i$ only via $C,S_i$. To check the enumeration, simultaneous translations of the one-entry pattern have minimum totals seven and ten. In degree four only a unit plus a triple is possible. The last equation and orthogonality of **all** edges sharing an ordinary vertex are the [two decompositions](campaign65_product_grid.md#coupling-two-decompositions). In particular $C$ need not be orthogonal to an ordinary edge.

## Why the ambient dimension drops

Recall the following argument from the [rank-six test](campaign65_product_grid.md#six-independent-readings-are-impossible). Suppose $d=6$. Take a nonzero frequency matrix $M$ in the off-diagonal entries and a nonzero phase increment $g$ such that all frequencies changing along $g$ are polar-orthogonal to $M$ in every disjoint minor. This holds for an ordinary edge $M=D_{ij}$ and $g=e_i-e_j$.

In any disjoint two-by-four block $M$ has rank at most one, since in rank two all changing matrices have row space in its row space. Projection away from this space leaves a constant block along $g$, impossible by distinctness in the first factor and full span in the second. In a rank-one block $ab^{\mathsf T}$ project both factors modulo their lines. Again the result is constant along $g$, and neither projected vector vanishes because the lines have phase-invariant ratios while the readings move. Thus $b$ belongs to the span of the two consecutive four-entry readings. In particular it has at most one zero. As proved there, every occupied conjugate index has degree at least four, the occupied indices form a clique and the off-diagonal array is $\gamma\lambda_s\lambda_t$ there. Using an occupied row outside any four entries shows $\lambda$ belongs to the span of $Y_h,Y_{h+g}$ globally, by uniqueness on any two entries. Consequently a single fixed vector suffices for this increment:
\[
                         Y_{h+g}\in\langle Y_h,\lambda\rangle.
\]

Here the polarization gives more. Write $Y_{h+g}=a_h Y_h+b_h\lambda$. In a nonzero disjoint block of $M$ project both factors away from the restrictions of $\lambda$. The block of outer products is unchanged along $g$ and still nonzero by the preceding argument. Thus $a_h^2=1$. The ratio $a_h$ is unique and the phase shifts carry $\lambda$ into a scalar multiple of itself since its coordinate ratios are obtained from one frequency. Applying these shifts to the identity gives the same sign at every $h$. The third iterate forces $a_h=1$. In particular **all vector differences along any occupied ordinary edge direction lie on its own fixed line**.

Every ordinary triple contains an edge, since otherwise the frequency two on its indicator is absent. All three values are compulsory in every nonzero direction by the distinct-ray argument of LXV. If the ordinary graph is connected, four edge increments span the phase space, so $d\le5$. If disconnected, it consists of two cliques, of sizes $1,4$ or $2,3$, since no independent triple exists. Within a triangle two successive increments add to the third. Their three fixed lines must agree. Indeed Fourier expansion of the vector-valued function $h\mapsto Y_h$ puts each nonzero coefficient varying on an increment in that increment's line. If two lines differ, no active frequency can vary on both, but then their sum varies on some active frequency of **each** type, impossible. Each type occurs since the rays are distinct along both increments. It follows that the three independent within-component increments charge at most two lines in total. The three cosets of their span thus put every reading in the span of two lines and three initial vectors. Again $d\le5$.

## Reduction to a conic

Once $d<6$, frequencies absent off the diagonal disappear altogether. Indeed, as in [LXV](campaign65_product_grid.md#if-fewer-readings-are-independent-every-diagonal-is-determined-too), each such matrix is diagonal with entries conjugates of the same coefficient. It is zero or invertible, and its image lies in the proper span. Pass by congruence to that span. The matrices are symmetric, and the polar identities now hold on **all** minors. Write $C=cc^{\mathsf T}$ with scaling allowed over an extension. By $B(C,S_i)=0$, each star lies in the tangent space $cv^{\mathsf T}+vc^{\mathsf T}$.

Suppose $d\ge3$. Every occupied ordinary edge must have rank one. Rank at least three would kill every changing term along its increment by polar orthogonality. Rank two confines all changes to its plane, so the difference of consecutive outer products, of rank two with image the span of the two consecutive readings, puts all readings in that plane. Incident ordinary edges of rank one are proportional. Each connected ordinary component with edges thus has just one line $aa^{\mathsf T}$. A star incident to that component lies also in the tangent space at $aa^{\mathsf T}$. If $a,c$ differ projectively, their tangent spaces intersect exactly in the line $ac^{\mathsf T}+ca^{\mathsf T}$, by taking $a,c$ as the first two basis vectors. Both stars on the ends of each such edge are nonzero since the loop and the edge have nonzero polarization.

There is at most one such component. Indeed two stars with nonzero classes of $v$ modulo $c$ have nonzero mutual polarization on some minor. For example take a linear functional annihilating $c$ but neither of the two classes, and restrict to it and a functional taking value one on $c$. This would contradict the missing edge between the components. Moreover all stars outside this one component have $v=0$ modulo $c$, by the same reasoning. So the span of all images has dimension at most two. If there is no such component, at most one star has nonzero $v$ modulo $c$, again giving dimension at most two. This proves $d=2$.

## The forced clique and its missing matching

In coordinates with $C$ supported at the first diagonal entry and normalized there to one, write
\[
 S_i=\begin{pmatrix}p_i&q_i\\q_i&0\end{pmatrix},
 \qquad (D_{ij})_{22}=2q_iq_j.
\]
Let $I$ be the ordinary sites where $q_i\ne0$. At least two are needed or the second diagonal entry of every outer product vanishes. Every pair in $I$ is occupied. From $B(S_i,D_{ij})=0$ the mixed entry of that edge is $p_i q_j=p_j q_i$. A shear of the first row and corresponding column now makes all $p_i$ in $I$ and all these mixed entries zero. For $i\in I$, $j\notin I$ the edge has lower diagonal zero, its mixed entry vanishes by the same star equation, and polarizing against another edge in $I$ at $i$ kills its first diagonal too. Thus there are no mixed ordinary edges.

For the frequency $2e_0+2e_i$ the determinant gives
\[
             -q_i^2+\sum_{\text{complementary matchings }ab,cd}
                       B(D_{ab},D_{cd})=0 .
\]
This is [the complementary equation](campaign65_product_grid.md#the-determinant-form-and-the-graph-on-six-sites), unchanged since two *distinct* loop sites are unavailable. For $i\in I$, the other $|I|-1$ vertices in $I$ must match internally, hence $|I|$ is three or five. On either clique divide each edge's first entry by its nonzero second diagonal entry. These ratios sum to zero on incident pairs by their polar equation. A triangle forces every ratio there to vanish. Consequently five is impossible since all matchings then pair proportional matrices.

Write $a,b$ for the two outside sites in the remaining case. The frequency $2e_i+2e_a$ for $i\in I$ has missing edge and at most one matching on the complement, pairing $S_b$ with the edge on $I\setminus\{i\}$. This forces $S_b=0$, since it was already confined to the first diagonal. Likewise $S_a=0$. Now **no** term varies under $e_a-e_b$, a contradiction.

With two occupied loops the first display already changes. The coefficient at one loop's square can include the other loop times the edge between them. The control of all six site characters from LXV has the required nontrivial polar cancellations but fails the distinct-ray test on pairs. A next test is to remove two loop sites at once and follow triangles on the four untouched sites. This proof advances a necessary condition on complex detectors. It does not construct one or assert that representation by a cycle follows from the equations.
