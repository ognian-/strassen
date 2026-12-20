# What the square sees and what an exact decoder must pay

**Follow-up.** [Campaign XXIV results](campaign24.md) implement the extension below, including [the complete three-copy frontier](campaign24_extraction.md).

20 December 2026 · [Campaign XXIV proposal](campaign24_plan.md) · [Unassisted extraction proofs](campaign24_square.md) · [Pilot](eto_pilot.py) · [Results](../artifacts/campaign24/eto_pilot.json) · [Checks](../test_eto_pilot.py)

**Adopt the square and the arithmetic comparison tests in XXIV.** The paper gives a family whose geometric values coincide. On that same family we can measure the exact cost of erasing coefficients, the cost of retaining a shared label and the consequences of allowing one more site. This gives independent tests for the distinction between an optimum and a common construction that ran through [XXIII](campaign23.md).

The transfer already works in both directions. [Our four-leg argument](campaign24_square.md) rules out the three-copy $4\times5$ CZ extraction left open after Corollary C.6 of the paper. Conversely the paper's square yields a new operational reading of the Smith factors of [Theory 150](campaign13_labels.md). The recommendation below extends existing assignments. The pilot has not executed Campaign XXIV.

## What I used from the paper

I checked Tokuhiro Eto's December 2026 preprint [on ResearchGate][rg] against the [versioned Zenodo deposit][zen], including the hypotheses of §§3–7 and the constructions in Appendices B–D. The numbered page links below use the [parallel PDF][pdf]. The deposit I read has 72 pages and SHA-256 `08b48302e0c9ed6d22bf84961d2648479efd885413160d10b84431467d40ba22`. The [author's availability statement][code] says the Lean library is private pending review. I did not rebuild it or independently verify the underlying ERH manuscripts. The present arguments are separate from that formalization.

| Source method | Hypothesis that matters here | Use in our work |
|---|---|---|
| [Theorems 3.4–3.5 and Proposition 3.7][spectral] | Normalize by positive mean width. The direct-sum upper bound is the extra step from preflat to spectral point at a placement. | Test our proposed prices on flagged sums before treating them as additive. Keep the label needed to separate summands. |
| [Theorem 4.3][relation] and [Table 1][blocked] | On integral tensors the unrestricted-growth sign relation and the two-error relation agree. The blocked relation is included. The reverse blocked inclusion is open. | Compare two certificate formats while retaining the growth budget, common block list and allowed seeds. |
| [Proposition 5.1][minor], [Proposition 6.2 and Lemma 6.3][crt] | One composite approximant and a different approximant at each prime have different requirements. Passing between the estimates uses a sum bound. | Test whether the same signed support, schedule and witness survive combining local data. |
| [Theorems 7.7–7.8][square] and [Appendix C][pure] | Every square rational coefficient matrix without zeros has maximal square value in this construction. The proof uses a centre, auxiliary wires and degeneration. | Compare unassisted exact extraction with exactly one paid edge. Record the ring and whether each wire is returned. |
| [Theorem D.1][grid] | The grid proof needs a sum law, a translation condition and the arithmetic estimate on infinitely many grid sizes. | Test typed expansions on small grids with literal boundary data. A finite run can disprove a proposed bookkeeping rule. |

Here a preflat retains the wire, product, regrouping and restriction laws of [§3][laws] while leaving the sum law to be tested. For a placement $y$ with positive mean width $w(y)$, the normalization is $R_y(T)=\exp(F(T;y)/w(y))$ on nonzero tensors, with $R_y(0)=0$. In the paper's convention $w$ is half the convex hull perimeter. The four square sites $(\pm1,0),(0,\pm1)$ have $w=2\sqrt2$. Two $q$-state diagonal wires have value $4\log q$. These are different normalizations from a unit-price count of individual wire labels.

Eto compares two different arithmetic inputs. One controls approximation through congruences. The [adelic comparison][adelic] fixes one geometric functional before varying the field, parameter and tensor. The equivalence of the two relations does not identify the functionals chosen by the proofs. For us the order of choices is experimentally important. It is the same logical issue that produced 178 [dispatch failures](campaign23_geometry.md#prices-that-arrive-before-or-after-a-choice) when the decoder had to choose before learning the price.

## A. The exact price of one assisting edge

The following is a deduction here. Let $C$ be an $m\times n$ matrix of nonzero entries over a principal ideal domain $R$ with fraction field $K$. Write
$$
T_C=\sum_{x,y}C_{xy}\,e_x\otimes e_x\otimes e_y\otimes e_y,
\qquad X_{m,n}=T_{\mathbf1},
$$
where $\mathbf1$ is the all-ones matrix. The leg order is $a,a',b,b'$. Only $a',b'$ share a wire, with diagonal coefficients $w_1,\ldots,w_s$. Allow arbitrary linear maps over $R$ at the four sites and require exactly $dX_{m,n}$ with $0\ne d\in R$. The dimensions of both output diagonals are unchanged. The wire is consumed.

**Edge criterion.** The target is attainable if and only if the entrywise quotient matrix
$$
D_{xy}=d/C_{xy}
$$
has entries in $R$ and factors over $R$ as $D=L\,\mathrm{diag}(w)\,M^t$ with $s$ columns in each factor. In particular with all wire coefficients one, the minimum is $\mathrm{rank}_K D$ if every entry of $D$ belongs to $R$. Otherwise no size works.

**Necessity.** Let $A,B$ act on the two unassisted legs. Each is square and invertible over $K$ because the corresponding output flattening has full row rank. Write $L_j,M_j$ for the maps on the assisted legs at wire label $j$. Apply $A^{-1},B^{-1}$ over $K$ to the two unassisted outputs just for the proof. At fixed $x,y$ this gives
$$
C_{xy}\sum_j w_j L_j e_x\otimes M_j e_y
   =d A^{-t} e_x\otimes B^{-t} e_y.
$$
Contract against $(Ae_x)^t$ and $(Be_y)^t$. The right side becomes $d$. The left side divided by $C_{xy}$ gives the required factorization with $L_{xj}=(Ae_x)^t L_j e_x$ and $M_{yj}=(Be_y)^t M_j e_y$. These entries lie in $R$ even if neither inverse does. No diagonal restriction was imposed on the maps.

**Sufficiency.** Keep the two unassisted legs unchanged. On the other two, map each $e_x\otimes e_j$ to $L_{xj}e_x$ and each $e_y\otimes e_j$ to $M_{yj}e_y$. The desired coefficient is $C_{xy}D_{xy}=d$. For unit weights a Smith factorization of $D$ attains its rank over a principal ideal domain.

Over $R=\mathbb Z_{(p)}$, sort the wire valuations and the nonzero Smith exponents of $D$ increasingly. For every $h\ge0$, there must be at least as many wire valuations at most $h$ as target exponents at most $h$. Indeed reduction modulo $p^{h+1}$ counts generators of the image. Precomposition gives a subgroup of a finite abelian $p$-group and postcomposition a quotient, neither increasing this count. Conversely match the sorted lists and multiply by the remaining powers and units. For $k$ copies the reciprocal matrix is the tensor power of the one-copy reciprocal times the single target scalar. The unweighted rational cost is multiplicative. A zero of $C$ makes this **full** target impossible by the same contraction.

### Same geometric value, different exact costs

On the seven-letter square, use $i,j=0,\ldots,6$ and a unit target scalar over $\mathbb Q$.

| Coefficients $C_{ij}$ | Square value in Eto's units | Minimum edge dimension |
|---|---:|---:|
| $1$ | $4\log 7$ | 1 |
| $1/(1+ij)$ | $4\log 7$ | 2 |
| $1+ij$ | $4\log 7$ | 7 |

The linear matrix has rank two. Its entrywise reciprocal is nonsingular. Multiply a column relation as a function of $i$ by $\prod_{j=1}^6(1+ij)$. The resulting polynomial of degree at most six has seven roots. Evaluating at $-1/j$ then isolates each nonconstant coefficient and the constant follows. This is a rational control for [clocks](campaign23_math.md#clocks), independent of the analytic kernel used there.

For the Walsh sign matrix on $2^k$ words the reciprocal is the matrix itself. Removing all signs with one assisting edge costs exactly $2^k$ states. Its Smith exponents at two have generating polynomial $(1+z)^k$, from the two-letter factors $1,2$. This extends the one-copy construction of [Eto, Lemma C.7][cz]. The [three-copy obstruction](campaign24_square.md) asks what can be retained **without** that edge, allowing reduced output dimensions.

### A second reading of Theory 150

Take the actual $343\times216$ array $A$ of the [direction columns](campaign13_labels.md), with entries $6,-1$. Build the four-leg $T_A$ using the point and the combined direction-level label. For target scalar six the correction matrix is
$$
D=6/A=A-5J
$$
entrywise, with $J$ all ones. It has **exactly the same integral row lattice** as $A$. The point $(6,0,0)$ gives a constant row $-1$ of $A$, since level six is omitted. Thus each row of $D$ belongs to the old lattice. The corresponding row of $D$ is $-6$ and the sum of all rows is $-1715$ in every column. Taking 286 times that row minus the sum recovers a constant $-1$, giving the reverse inclusion.

The [reconstruction](eto_pilot.py) checks all 74,088 entries and eliminates both arrays modulo $7^4$. At seven the weights are $1,80,125,10$ at exponents $0,1,2,3$ for each. For $k$ copies and scalar $7^b$ the nonzero Smith counts of the required correction therefore have polynomial
$$
z^b(1+80z+125z^2+10z^3)^k.
$$
The factor $6^{-k}$ is a unit at seven. The sharp unweighted price is **$216^k$** over $\mathbb Q$ or $\mathbb Z_{(7)}$. Over $\mathbb Z$ the scalar must be divisible by $6^k$, which also suffices with that many wire states. The older $36^k$ price at seven concerns copying the direction onto the point site of a **three-site** tensor. This new experiment keeps four sites and erases coefficients. It gives no improved bound for ordinary matrix multiplication or that older conversion.

### A physical test of the two quartic modes

The [XXIII digit witness](campaign23_digits.md#the-minimum-menu-on-the-fixed-sixteen-charts) differs at frequencies 4369 and 8465. Let $x,y$ be their two signs on a future. Each sign pair occurs 4,096 times among the 16,384 futures. Walsh inversion makes the change zero on 8,192 and $\pm2^{26}$ on 4,096 each.

Use the actual [phase weights](campaign23_math.md#phase) as coefficients $C_{(s,t),m}=(2+sx)(2+ty)$ on the four sign corners and the futures $m$. Compress identical columns only for computing rank. The matrix of $9/C$ is, up to ordering, the square tensor power of $\begin{pmatrix}1&3\\3&1\end{pmatrix}$. Its Smith factors are $1,8,8,64$. The minimum unweighted edge dimension is **four**, dropping to **two** on the futures with $x=y$. The two masks differ by XOR $12288$, so toggling bit 12 alone breaks that agreement. This is a price for erasing coefficients after retaining the two character labels. It does not by itself price a Walsh circuit or prove a minimum number of decision bits.

## B. Two safeguards for the arithmetic experiments

**A price based on cuts can fail the sum law.** Put three vertices on a unit equilateral triangle. The Crofton reading of [Appendix B.3][crofton] has normalized mass $R=(r_1r_2r_3)^{1/3}$ from the three cut ranks. Take a two-state wire on the first edge, then one on a different edge. They have ranks $(2,2,1)$ and $(1,2,2)$. Their flagged direct sum has ranks $(3,4,3)$. Therefore $R(S\oplus T)^3=36$ while $(R(S)+R(T))^3=32$. This exact two-wire instance is enough to reject this candidate as an additive spectral price. Retain the component ranks for lower bounds. A genuine sum law needs a separate argument. The same test applies when proposing a new tensor price from corner averages or harmonic projections, once its direct sum and tensor product have been defined.

**The Chinese remainder step can change the support bill.** Take $X=\operatorname{diag}(2,3)$. Modulo two and three it permits rank-one approximants $\operatorname{diag}(0,3)$ and $\operatorname{diag}(2,0)$ respectively. No common diagonal approximation modulo six can have rank one. Both diagonal entries must be nonzero. If off-diagonal entries are admitted,
$$
\begin{pmatrix}8&6\\12&9\end{pmatrix}
=\begin{pmatrix}2\\3\end{pmatrix}(4,3)
\equiv X\pmod6
$$
has rank one. Thus feasibility, rank and a shared legal support are three different observations. This is a finite support control, with no asymptotic conclusion about the Liouville estimates. The example suggests trying the [literal ownership tests](campaign23_history.md#two-extra-directed-services) on lifted witnesses before declaring two local optima compatible.

### A finite certificate to build next

For the [two-error comparison][relation], at power $n$ store the actual residual $S^{\otimes n}-P$ after local maps, an integer array $Z$ and the remaining real error $L$ with
$$
S^{\otimes n}-P=2^{cn}Z+L,\qquad \|L\|_\infty\le 2^{-cn}.
$$
Record the number of copies of the shared unit tensor separately from the tensor power, dyadic coefficient height, and the block and seed lists. Convert one such witness to signed bit planes. For $k$ legs, $m$ unit labels and height $h$, the multilinear expansion uses at most $m(2h+1)^k$ signed restrictions. The truncated fractional multiplier contributes at most another factor $cn$. Check the discarded low terms, the integer part and the total size bound directly. Integrality of the source is what lets nonnegative powers be moved to the integer part. If $k$ grows with $n$, the displayed factor can be exponential. Keep $k$ fixed for the initial comparison.

This is a way to challenge [the dyadic compiler](campaign23_history.md#scheduled-resets-after-symbolic-lowering) and [marked lift tower](campaign23_history.md#marked-thresholds-can-skip-arbitrarily-many-exponents). A successful expansion does not guarantee a legal blocked schedule or an exact integral conversion. Use $S=1,T=1/2$ from Theorem 4.3(d) to check that the source-integrality guard actually fires. With $T=1/2$ even a sign restriction at power $n$ has magnitude at most $2^{-n}$ in the scalar example. A subexponential sum with dyadic discounts cannot approach a half modulo one.

## C. Recommended XXIV additions, in priority order

Keep the [existing 39 assignments](campaign24_plan.md#experiments-and-controls). The following are shared experiments with a check in each direction. They add work where there is an actual mathematical connection.

| Priority and lines | Method entering the campaign | What our lines can test in return |
|---|---|---|
| 1 · `wires`, `wire-recovery`, `walsh`, `phase` | Compare pure extraction with a consumed edge, a returned catalyst and a degree-one degeneration in separate runs. Use the tight-rank reduction on pure cases. | Try $(4,4)$ and $(3,5)$ at three copies, allowing one extra span dimension. Replay [Theorem C.8][cz] including every higher coefficient and the $\kappa=1,3$ failures. Reject any purported exact map with a residual term. |
| 1 · `harmonics`, `digits`, `rdic`, `incidence`, `union`, `fold` | Carry the two actual sign labels and recompute the reciprocal rank after each edit. At the pilot mask, toggling bit 12 alone crosses from equal to unequal signs. | Run all 24 minimum menus and the source-loss histories. Compare the smallest common decoder, all ties, labelled recovery and the wire cost. A pair with equal costs and disjoint admissible repairs disproves sufficiency for decisions. |
| 1 · `jets`, `lifts`, `marks`, `witness`, `packing` | At the first skip and the unequal-fibre cases measure shared support across two primes. Compute ranks and divisibility of minors of each *same* lifted matrix. | Run the diagonal and unrestricted controls above. Compare a common admissible lift with independently reoptimized local ones, after fixing the signed positions and again after allowing changes. Keep an actual incompatible pair or a reconstructible common witness. |
| 2 · `compiler`, `eml`, `stock`, `execution` | Instrument the signed expansion and the reverse conversion at fixed height. Retain all seeds and account for terms merged before execution. | Lower both witnesses under the live-slot cap. Require the exact output or a separated high and low error, and every ownership check. A short arithmetic witness that cannot be scheduled at the same cap measures a finite distinction. |
| 2 · `fox`, `clocks`, `phase` | Keep the seven-letter rank controls. Compare sign-weighted and fixed optimization under one calibration. | For actual ball-valued measurements require certified nonzero minors or a proof of dependence. Test the unresolved tails on realizable blocks. Never infer exact rank from a floating-point threshold. |
| 2 · `paths`, `transport`, `exchange`, `rotations`, `target-code` | Contract a $2\times2$ grid of square cells along shared indices, tracking the exposed boundary. Group by cell counts only after recording positions. | Compare the six arrangements of two clean and two perturbed cells. Carry the actual mirror and root maps round the boundary. Different exposed tensors or word costs at equal counts refute the corresponding merge. Such a failure concerns our implementation of grouping. |
| 3 · `variations`, `representations`, `comparisons`, `pascal`, `chiral`, `dispatch` | Borrow interpolation and type counting from [Proposition 3.7][spectral] and [Remark C.12][interp] on fixed, explicitly polynomial families. | Recover fixed-order bills on nonnegative batch rays, then test the lower envelope at all crossings. A polynomial identity for one order need not survive optimization. Count the address and bit overhead of a shortest separating future. |

**Boundaries.** Keep the fifteen-slot binary-window tests as designed. Their slack calculations can suggest which bases to try in a four-leg construction. The square proof uses rational signs, which collapse modulo two, and supplies no new binary exclusions. There is no direct implication here for prime-ranking accuracy, angle steering, maximum-only reuse or the remaining Plan 29 production question. Those controls persist. Avoid identifying [the congruence-square problem][open] for tensors with off-support entries with the full-support coefficient theorem. Neither the finite bounds here nor the earlier arithmetic experiments decide Questions L or M of the paper.

## Reproduction

Run at repository root with the archived XXIII results. The pilot uses the Python standard library and existing composition modules. It does not need the PDF at runtime.

~~~sh
out=$(mktemp)
python -B -m composition.eto_pilot > "$out" &&
    cmp "$out" artifacts/campaign24/eto_pilot.json
python -B -m unittest -v test_eto_pilot test_frontier
python -B -m composition.frontier
~~~

[rg]: https://www.researchgate.net/publication/419592315_The_Integers_We_Thought_We_Knew_Arithmetic_Tensor_Geometry_through_the_Proofs_of_Alpoge_and_OpenAI
[zen]: https://doi.org/10.5281/zenodo.25414948
[pdf]: https://hexagonmath.org/pdf/2612.04265v1
[code]: https://hexagonmath.org/pdf/2612.04265v1#page=42
[laws]: https://hexagonmath.org/pdf/2612.04265v1#page=8
[spectral]: https://hexagonmath.org/pdf/2612.04265v1#page=10
[relation]: https://hexagonmath.org/pdf/2612.04265v1#page=16
[blocked]: https://hexagonmath.org/pdf/2612.04265v1#page=18
[minor]: https://hexagonmath.org/pdf/2612.04265v1#page=19
[adelic]: https://hexagonmath.org/pdf/2612.04265v1#page=24
[crt]: https://hexagonmath.org/pdf/2612.04265v1#page=29
[square]: https://hexagonmath.org/pdf/2612.04265v1#page=33
[open]: https://hexagonmath.org/pdf/2612.04265v1#page=36
[crofton]: https://hexagonmath.org/pdf/2612.04265v1#page=51
[pure]: https://hexagonmath.org/pdf/2612.04265v1#page=57
[cz]: https://hexagonmath.org/pdf/2612.04265v1#page=59
[interp]: https://hexagonmath.org/pdf/2612.04265v1#page=61
[grid]: https://hexagonmath.org/pdf/2612.04265v1#page=63
