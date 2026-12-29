# Two marks, eight cycles and the first gap between simultaneous and forward addition

[Prospective tests](fiftyseven/pintrees.md) · [Enumeration](fiftyseven/_values.cpp) · [Arithmetic and forward programs](fiftyseven/slopepairs.py) · [Certificates](../artifacts/campaign57/slopepairs.json) · [Marked example](../artifacts/campaign57/jointforms.json) · [Tests](../test_composition57_slopepairs.py)

**Six cycles are the first budget at which a simultaneous sum system can detect an order invisible to every forward signed addition program of the same price.** On the 733-clock put $x=1$ and compare $y=520$ with $y=76$. Both pairs have identical forward responses at six cycles. The following six simultaneous equations have exactly one solution in nonzero residues for the first pair and none for the second. Subscripts are names.
\[
 \begin{array}{lll}
  u_3+u_3=u_6,&u_6+u_6=u_{12},&u_{12}+u_{12}=x,\\
  u_8+u_8=u_{16},&u_{16}+u_8=x,&u_3+u_{16}=y .
 \end{array}
\]
The solution in increasing subscript order $3,6,8,12,16,19,24$ with $u_{19}=y,u_{24}=x$ is
$(275,550,489,367,245,520,1)$. The condition is $24y=19x$. A repeated input always uses an equality wire through a fresh zero. This adds three vertices and three edges, leaving the cycle price unchanged.

The more general conclusion is an **exact finite description of all marked responses through eight cycles on any supplied cyclic group**, including every composite size. The proof uses a reduction from integer minors to a finite family of positive sum systems, followed by a separate check that the required equations work integrally. It prices the largest connected component of a test. It gives no bound independent of the clock on the number of separately prescribed histories needed for a union of tests.

## Interface and scope

Use the [unmarked addition diagrams](lvii_pilot/loops.md) but hold two point variables $x,y$ fixed. Other point slots are private, with exact first-return layers prescribed. The observable is feasibility or the number of solutions. A reduced pair $(a,b)$ with $a\ge b>0$ represents the orders of $ax\pm by$ and $bx\pm ay$. The orders of the separate inputs are always available. Ignoring exchange and signs in **counting** coefficient pairs leaves all these readings in the actual profile. The count is universal, before merging coincidences on a specific clock.

A forward observation starts at the two marks and zero, uses ordinary addition, subtraction and copying in a directed acyclic program, and observes orders of outputs or intermediate values. No additional free unknown inputs. A known turn or a numeric clock would change the experiment. A Boolean equality can be implemented by the corresponding order-one gate. Uncharged equality comparisons between different retained values are outside this model.

| Peak cycles | Reduced pairs sufficient and attainable | Forward pairs | Distinct normalized sum systems at the new size | Search nodes at that size |
|---:|---:|---:|---:|---:|
| 0 | 1 | 1 | 1 | 1 |
| 1 | 2 | 2 | 1 | 2 |
| 2 | 5 | 5 | 2 | 6 |
| 3 | 12 | 12 | 7 | 34 |
| 4 | 31 | 31 | 37 | 295 |
| 5 | 84 | 84 | 274 | 3,755 |
| 6 | 234 | 229 | 2,738 | 64,998 |
| 7 | 653 | 623 | 35,355 | 1,469,433 |
| 8 | 1,867 | 1,721 | 572,061 | 41,861,312 |

With signs and transposes understood, the new pairs are $(2,1)$ at one, $(3,1),(3,2),(4,1)$ at two and $(4,3),(5,1),(5,2),(5,3),(5,4),(6,1),(8,1)$ at three. The first five simultaneous-only pairs are
\[
             (24,19),\ (25,7),\ (25,18),\ (27,10),\ (27,16).
\]
Distinct reduced pairs are necessary as tests of individual slopes on sufficiently large prime clocks. Choose a prime greater than twice the square of the maximum entry and greater than the number of signed ratios plus two. Different reduced signed fractions remain distinct by cross multiplication. A point pair on an omitted slope and a pair on a slope outside the list then agree on all retained tests.

## Sufficiency for arbitrary lengths, prime powers and more marks

Write the supplied group as $\mathbb Z/N$. A slot restricted to $E_m$ can be handled by inclusion and exclusion over subgroups $R_d$ for $d\mid m$. Fix one such term and a connected diagram with $s$ equations. Write $M$ for the matrix of its private variables, with coefficients $0,\pm1$. A variable on $R_d$ has column $(N/d)M_j$ and parameter modulo $d$. For right hand side $v$ supplied by the fixed slots, test membership in the integer lattice with columns
\[
                         [\,M\operatorname{diag}(N/d_j)\ \ N I_s\,].
\]
Its index $I$ is the greatest common divisor of full minors by Smith reduction. Membership means that adjoining $v$ leaves this index unchanged. In a compatible term the number of preimages is $\prod_j d_j$ divided by $N^s/I$. This follows from the kernel size of the map of finite groups. All scaling factors are part of the lattice.

Every new minor expands along $v$. Removing identity columns and taking out the fixed column multipliers leaves a linear form in the marks. Each coefficient is a signed determinant of a subgraph of the incidence graph. Its absolute value is at most $2^h$ at cycle budget $h$, since matching differences inject into the binary cycle space. In testing divisibility by $I$, the order modulo $N$ of the form suffices. Indeed changing an input representative by $N$ changes the new determinant by a multiple of $I$, since $N I_s$ is present. If $c$ is the common removed factor, any nonzero coefficient vector $a$ in the form can first be made primitive by moving its gcd to $c$. Then $I\mid cN$ by Bézout. The test on the primitive form is divisibility by $I/\gcd(I,c)$, a divisor of $N$. An order tells exactly which such divisibilities hold. Recombine the inclusion and exclusion and multiply independent component counts.

In particular on a **tree with any number of fixed slots** the exact state is the list of orders of all signed subset sums. All coefficients are $0,\pm1$. Conversely compute a chosen signed sum on a tree using each named slot at most once and fresh zero leaves for sign changes. If two orders differ, prescribe the intermediate layers of the first evaluation. That test fails on the second, even for the feasibility observer. This proves both directions and extends the [two-slot result](lvii_pilot/boundary.md).

## Why a finite list smaller than the coefficient box suffices

Consider a nonzero two-mark form with both coefficients nonzero in the preceding minor expansion. With the rows and private columns surviving the identity-column expansion, take the matrix of the two marks and those private columns **before scaling**. There is one more column than row. Each of the two determinants obtained by dropping a mark is nonzero. Its rational kernel therefore has dimension one, and its marked coordinates have ratio given by those determinants up to sign and exchange.

Take a kernel vector. Delete zero coordinates. Identify equal absolute values after changing column signs so all remaining values are positive. Denote the distinct values in order by $w_1<\cdots<w_n$ and normalize to positive integers of gcd one. The reduced system still has nullity one, because every solution lifts by inserting the zeros, signs and repetitions. A gate with one active occurrence is impossible. A gate with two either cancels or identifies equal absolute values, so it leaves no constraint. Every remaining nontrivial row has the form
\[
                              w_i+w_j=w_k,\qquad i\le j<k.
\]
There are at least $n-1$ independent such rows.

**Cycle accounting must precede identification of remote equal values.** In the original zero-deleted system choose independent rows spanning its row space. Say there were $t$ active columns. These $t-1$ rows are connected on them since each connected part has a nonzero restricted solution. With two or three active incidences per row, the cycle count is exactly the number of selected three-incidence rows. This count cannot exceed $h$. On identifying equal absolute values the two-incidence rows vanish, and the remaining chosen rows still span the reduced equations. Thus $n-1\le h$. This argument does not charge an artificial cycle for a numerical coincidence.

We are left with a finite problem. Take increasing normalized integer values that satisfy $n-1$ independent sum equations. Every coordinate is at most $2^{n-1}$, by the same matching bound on cofactors of this reduced system, with parallel occurrences counted separately. Include every reduced ratio of two entries, and the equality case. This proves sufficiency at every budget, before checking which tests are attainable.

## Arithmetic attainment

For **each first appearance** of a pair $(a,b)$ through eight loops, the archive supplies a tuple containing the literal entries $a,b$ and $n-1$ independent equations. If $L$ is their matrix, the minor deleting the first column has absolute value exactly $w_1$. Its signed cofactor vector spans the line of $w$ and hence is $\pm w$. Its maximal minors therefore have gcd one. By Smith reduction the solutions over **every** cyclic group are exactly $uw$ with $u\in\mathbb Z/N$. A rational one-dimensional kernel alone would not justify this step.

With two slots marked at the $a,b$ positions, projecting the solutions gives exactly the pairs with $bx-ay=0$. Indeed $a,b$ are coprime, so a Bézout combination recovers the unique $u$. Introduce two private shifted copies at these slots and require the changes from the marks to lie in $R_d$. This adds two trees and no cycle. The test now succeeds precisely for $bx-ay\in R_d$, since $(r,s)\mapsto br-as$ maps $R_d^2$ onto $R_d$. There are exactly $d$ compatible shifts on success. A subgroup or unrestricted hidden slot is implemented by taking the finite union over **exact** supplied layers. Every successful case has a single witnessing layer prescription. Varying $d$ recovers the order. Reversal and exchange give all signs and placements. The [composite check](fiftyseven/jointforms.py) enumerates the solutions and all correction pairs for the six-loop example on twelve additional clocks, including sizes on which 3, 8 or 24 is a nonunit.

## Why the forward comparison is exact

Starting at 1, use a signed addition chain to reach two positive values $a,b$ in the same list. Each new sum introduces a variable and a gate, adding one cycle. The system is already saturated by forward substitution. Its transpose also gives a two-input forward program for $ax+by$. Place the two inputs at the two addressed outputs and add contributions in reverse order, sending the sign of each occurrence along its edge. Delete steps not contributing to either output. For $r$ retained additions there are $2r+2$ contributions including the two inputs, distributed across $r+1$ nonempty sums. This uses $r+1$ binary additions after free sign transport, at most $r$ cycles on two inputs.

Conversely keep the ancestors of one forward reading involving both marks. Suppress unary copies and zero leaves. For $s$ binary operations the graph has $3s$ incidences and $2s+2$ vertices, hence $s-1$ cycles. Run the same construction backwards starting at 1 on the chosen output. The signed adjoints at the inputs are its two coefficients. The $2s$ contributions at the $s+1$ nonterminal vertices use $s-1$ additions. Absolute values suffice for the resulting scalar chain because signs can be moved to the next sum. Deleting zero and repeated terms does not increase its length. This proves the bidirectional price comparison. The checker enumerates all reachable sets by adding every sum or absolute difference, including doublings. It also checks the larger list obtained by allowing common scaling of a coefficient pair. The two counts agree through eight.

On 733 the signed ratios through six forward cycles occupy 720 of 732 unit slopes. Both 520 and 76 lie outside. All nontrivial mixed forward readings have full order on both, even if recorded together. Through five cycles the simultaneous and forward lists coincide. The displayed system succeeds exactly on 520. Thus the six-cycle delay is sharp on **actual points**. The first-prime search for this particular comparison started at 29. This is a feasibility separation, independent of clock timing.

## Replaying the enumeration

The [integer search](fiftyseven/_values.cpp) lists equations in increasing order of result and first operand. At a fixed result the first operand must strictly increase and the second decrease. At a larger result at least one operand must increase relative to each earlier pair. These are necessary for the sorted positive values. Keep a basis of independent rows by fraction-free elimination. The free coordinates are actual entries in their original order, with a common positive denominator. A positive consecutive difference must have at least one positive suffix sum of coefficients on the free entries. Expand those entries as sums of strictly positive successive gaps to see this necessary condition. The last row must involve the largest slot. A leaf has one free coordinate. Normalize by gcd, require strict positivity and ordering, deduplicate identical tuples, and take every primitive pair. Conversely a legitimate system has an ordered independent basis, so it survives all filters. A separate verifier tests each saved basis by an exact determinant, and smaller controls enumerate value sets and signed vector programs directly. The initial nine-slot trial stopped at 35 million nodes. The complete search used a cap of 82 million and finished strictly below it.

The envelope proof applies at every budget. Exact integral realization of every possible ratio beyond eight remains open here, as does minimum **total** measurement cost for the universal profile.
