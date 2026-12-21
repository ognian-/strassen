# Campaign XXXI · Joint certificates

[Results](campaign31.md) · [Experiment definitions](thirtyone/protocol.md) · [Previous proofs](campaign30_proofs.md)

These are project deductions. The finite assertions below use the labelled input sets in the linked panels. The asymptotic attachment argument depends on the density input already specified in [XXX](campaign30_joins.md).

## Four pair readings correct two Fox errors

Keep the original eighteen rows, three marked planes and real factor cone of [XXX](campaign30_proofs.md). Index the 21 coefficients from zero in the existing `MONOMIALS` order. A marked product has one linear factor in a specified plane. We distinguish the product forms on this union, with the same factor symmetries as before. Pay one per additional observation involving at most two coefficients. The exact minimum is **four**. Append

\[
 q_{15}+q_3,\quad q_0+q_2,\quad q_0+q_{11},\quad q_6+q_{16}.
\]

The [positive examples](../artifacts/campaign30/repairs.json) include seven singleton differences at positions $0,2,3,6,11,15,16$. Each changes fewer than five old readings. Each must affect some new reading. Three two-coordinate rows cannot touch seven positions. This lower bound allows arbitrary weights on the two positions. A row is one fault location, even when it represents a sum.

### Necessary equations for a common pair of factors

Two errors are correctable exactly when every four-deletion map is injective on the allowed products. Suppose a difference survives. Twice the symmetric coefficient matrix of this quadratic, in coordinates adapted to a pair of complementary marked planes, has blocks
\[
 M=\begin{pmatrix}A&C\\ C^\top&B\end{pmatrix}.
\]
Use the inverse of the concatenated bases, up to its nonzero common denominator. A same-plane difference has a zero complementary block. For a different-plane difference, absorb signs into factors. Then $A=u v^\top+v u^\top$, $B=w z^\top+z w^\top$, and $C=u r^\top+s w^\top$. Hence
\[
 \det A=\det B=0,\qquad \operatorname{adj}(A)C\operatorname{adj}(B)=0.
\]
Indeed at rank two the image of $A$ contains $u$ and at lower rank its adjugate vanishes. The other block works identically. The nine mixed equations enforce use of the same two marked directions. None of these conditions is assumed sufficient.

### A finite homogeneous calculation

[Code](thirtyone/net.py) · [All rank tallies and exceptional rays](../artifacts/campaign31/net.json)

For every choice of four deleted rows among 22, the remaining 18 have rank 18 modulo 1,000,003. Thus the rational kernel has dimension three. Choose free coordinates using that minor. They reduce to a basis at the same prime. For **each** of the three plane pairs both block maps on that kernel have rank three, excluding same-plane differences. In three homogeneous variables form 21 quintics. Multiply each determinant by the six degree-two monomials, and include the nine mixed entries. Evaluate at $(i,j,1)$ for nonnegative integers $i+j\le5$. Any nonzero minor of the resulting matrix certifies at least that dimension of the characteristic-zero span. Evaluation uses no assumption about lifting finite-field roots.

* In 7,294 cases the dimension reaches 21 on all three pairs. This spans all quintics and leaves no projective point.
* In two cases the lower bound is 20. A rational diagonal direction of rank two belongs to the kernel and annihilates all equations. For the mixed equations this follows either from the two-coordinate representation or from the common two-column factorization of the blocks of the positive semidefinite matrix. The span therefore contains every quintic vanishing at that point. Only this direction remains.
* In 19 cases the lower bound is 17 and a rank-one diagonal direction remains. Work in a local affine chart about it. The determinants vanish to order at least two. The mixed equations vanish to order at least three. In fact at the point $A=aa^\top$, $B=bb^\top$, $C=ab^\top$ after scaling. The adjugates vanish there, and the linear term of the first adjugate kills $a$ by differentiating $\operatorname{adj}(A)A=\det(A)I$. The corresponding statement holds for $b$. Thus the span has no constant or linear terms and at most two independent quadratic terms. Quintics vanishing to order three form a space of dimension $21-6=15$. The rank bound forces the span to contain this entire space. A power of a separating linear form excludes any other projective point.

In the last two bullets, imposing $q_0=q_1=0$ extracts the stated line by exact elimination. The [real projection test](thirty/separation.py) excludes every such line. A definite two-dimensional restriction cannot come from a real split product. A rank-one block with mixed signs in the lifted physical ray cannot supply the required marked factor. Both tests are invariant under nonzero scaling. This finishes the upper bound. The [five-row pencils](../artifacts/campaign31/pencil.json) use the two binary determinant cubics and their degree-five multiples. There the exceptional root multiplicity is at least $3-\operatorname{rank}M$, and ranks reach six minus that multiplicity. The [six and seven](../artifacts/campaign31/fox.json) designs require only line tests. All are independent of the [393 outstanding diagnostics](../artifacts/campaign30/cones.json) in the older three-row experiment.

## The fourteen-slot cube has maximum rank four

[Formal identities and controls](../artifacts/campaign31/ranks.json) · [Verifier](thirtyone/ranks.py)

Use the seven nonempty binary patterns of the previous rank relaxation over characteristic zero. Each pattern supplies a sum of at most two rank-one matrices. Denote the singleton sums by $A,B,C$, the doubletons by $D,E,F$ in order $110,101,011$, and the triple by $G$. The three coordinate sums are zero. Let $T$ be the sum of all seven matrices.

Suppose $\operatorname{rank}T\ge5$. Select an invertible five-by-five minor and normalize by left multiplication, preserving all equations and upper rank bounds. Now $T=I_5$. Put $(P_1,P_2,P_3,P_4)=(A,B,C,-G)$. Substituting $A=-D-E-G$ and its analogues gives
\[
 \sum P_i=2I_5,\qquad P_i+P_j-I_5\in\{\pm D,\pm E,\pm F\}\quad(i\ne j).
\]
Write $P_i=L_i R_i$ with inner dimension two, padding with zeros. Concatenate the columns of the $L_i$ into $L$ and stack the $R_i$ into $R$. Then $H=I_8-RL$ satisfies $H^2=I_8$ and $\operatorname{tr}H=8-10=-2$.

Every principal block on two of the four groups has size four and nullity at least three. Indeed $I_5-L_{ij}R_{ij}$ has rank at most two, and multiplication by the two rectangular maps gives inverse isomorphisms between the two kernels of $I-XY$ and $I-YX$. The four-by-four principal blocks therefore have rank at most one. If a diagonal two-by-two block were nonzero, every column in that entire block row would lie on the same line, by considering each partner in turn. This contradicts invertibility. Thus every diagonal block vanishes, contradicting the trace.

For sharpness take four independent diagonal units and assign one each to the triples of decimal patterns $(1,2,3),(1,4,5),(2,5,7),(3,4,7)$ with signs $+,+,-$. Each third mask is the disjoint union of the first two. Each pattern occurs at most twice. This realizes rank four with twelve slots, consistent with the thirteen earlier eleven-slot failures. Additional circuit restrictions remain. The full four-copy CZ interval is still 44–56.

**Central zero.** For the separate [ordered envelope](campaign29_audit.md), keep $p_m>0$ and $0<t<\infty$ at $m=b-8$. Permit the remaining central ratios to decrease weakly to zero. Interpret a zero as terminating the product, with all subsequent coefficients zero. This also satisfies the right remote bounds with $u=0$. In the [two polynomial bounds](campaign28_math.md#nine-mixed-positions) the only denominator is a power of $t$. Replacing the zero suffix of ratios by a common positive $\epsilon$ and taking the limit preserves each weak sign bound. Equivalently, the old ordered boxes already include those boundary points. This combines the weaker remote assumptions of XXIX with the old right endpoint convention. The finite integer ratio chains are checks only. An isolated central hole followed by a positive coefficient remains outside this argument.

## Exact repeated-bit widths

[Static machine definition](campaign29_geometry.md#carrying-the-whole-image-through-a-refill) · [Previous packing](campaign30_proofs.md) · [Saturation test](thirtyone/saturation.py) · [Tables](../artifacts/campaign31/fold.json)

After the initial output, insert $b,b,e,f$ with $e,f$ arbitrary single bits. The same table must work at all positions. The minimum widths in increasing bit order are
\[
 (298,309,316,292,312,298,312,315,309).
\]
The three new entries are 2, 4 and 256. At 4 the earlier upper witness suffices. At 2 and 256 the [new tables](thirtyone/fold.py) direct the position-three image $(399,430)$ to the state of 390. One of $(407,438)$ and $(486,455)$ uses its corresponding ordinary state and the other uses the spare. The archive gives initial groups, reachable masks and all nine updates. Exhausting 512 starts and all 81 two-letter continuations verifies each table and each common output.

### Lower certificate

Use the [XXIX omit bound](../artifacts/campaign29/fold.json). If no initial class sends 391 and 422 together to position two, the widths are already at least 310, 316 and 310 respectively. Otherwise select that joint visit. A visit $(j,g)$ requires a state at position $j$ for all true values in $g$. Several visits in a slot require a common answer for their union. After a given word, retain only the visits which can still read that word, insert by bitwise union and again require common answers. `check` tests the empty word and all words of lengths one and two. It only discards necessary failures.

Reserve the thirteen states for the old $U$ (391 and 422 together). Add nine more position-two singletons, listed as `L` for each bit. Each has bit $b$ and is attained from itself. The pair at 391,422 has position-three images $P=(407,438)$ and $Q=(486,455)$. For each image either reserve it separately or, if it coincides with the only possible reserved state (407 or 486), follow 8 and reserve that successor. The latter holds a position-three singleton and two position-four values. The code checks every pair of the resulting 24 reservations. The only possible coincidences are exactly those excluded by the current branch. Following both 16 and 64 also forces $(471,502)$ at position four. The separate `lower` computation packs this sixteenth obligation of the original fifteen-state argument against all starts. That relaxation alone leaves a gap.

For every maximal initial group take the elements unique to it which cannot join any of the 24 reservations. Nonempty remainders from different groups require distinct additional states. At equality **all** remainders must stay together, since there is just one slot available per remainder. In a 308-slot branch start 121 fits no remainder and only one reservation, so add that visit there. This yields a list $T$ of compulsory contents for every slot at equality.

To test a possible new visit, first run `check`. Then for each legal next letter with any surviving obligation, some destination in $T$ must accept its entire image, together with the destination's compulsory visits. Recurse three times. Different hypothetical histories can choose different destinations in this relaxation. Every actual table passes by induction. Finally a position-one visit must have a viable position-two successor under $b$.

| Bit | Test value | Reserved total | Candidate slots at depths 0,1,2,3 | Possible predecessors |
|---:|---:|---:|---|---:|
| 4 | 431 | 315 in all branches | 5,4,4,3 | 0 |
| 2 | 415 | 308 or 309 | 4,0,0,0 | 0 |
| 256 | 494 | 308 or 309 | 4,0,0,0 | 0 |

All three test values contain their repeated bit. Their position-one and position-two visits are compulsory. Thus equality fails in every branch. For the two smaller bits the weaker of the two lower bounds is 309. At bit 4 the last three possibilities are the states reserved by initial values 386, 402 and 450. Pairwise packing of immediate answers alone misses the predecessor obstruction.

## Delayed attachment with one inverse deviation

[Prior theorem, density input and limitations](campaign30_joins.md) · [Code](thirtyone/attachments.py) · [Witnesses and predictions](../artifacts/campaign31/attachments.json)

### One fewer factor of $k$

Keep the XXX constants and notation, including the cited density result **as assumed there**. For fixed $0<\alpha<3\log_2(3)/7$ take $k=\lfloor\alpha t\rfloor$. The selected $\Omega(3^k)$ odd units $1<v<3^k$ have $L(v)\le12k$ ordinary steps to first arrival at 1. The greedy inverse prefix has exponent sum $S\le7k/3+o(k)$ after discarding a vanishing fraction. Both the size and time bounds in XXX have strict slack.

Group by $L$ and the residue of $D=S+k$ modulo six. There are only $O(k)$ groups. In a largest group raise each last inverse exponent by the difference between its $D$ and the largest $D$ there. Increasing this exponent by six sends the start $n$ to $64n+21$, still an odd multiple of three. It leaves the entire subsequent odd orbit fixed, increases ordinary time by six and preserves the estimate $n<2^{S_{\rm new}}$ by the same inverse formula. The new exponent sum is at most the largest old one. Thus $n<6\cdot3^t$ and $D+L\le H$ still hold. Distinct suffix roots give distinct starts by determinism.

All suffixes now have equal depth and all starts reach their respective roots at the same ordinary cut. As in XXX, no earlier odd point has depth small enough to belong to any supplied suffix. At the cut only the correct root can match. This gives a bounded any-join identity of order **$\Omega(3^k/k)$** using one adjustable last letter. The construction permits a single exponent adjustment by any multiple of six. The finite interior deviation test below has a different, smaller menu at each interior position.

### A uniform proportional delay

For these suffix roots let $N$ be the identity size. At delay $e\in[0,L]$ the answer matrix has rank at least
\[
 N(3/4)^{e+1}.
\]
Indeed two roots meeting at a given odd vertex arrive there at the same ordinary time since remaining depth is fixed. The all-ones blocks are indexed by the last odd vertex reached by time $e$. All members of one block arrive at that vertex at a common time $d\le e$. Every suffix vertex is a unit modulo three.

To count inverse paths of exact ordinary cost $d$ from a unit $y$ put $\lambda=4/3$, $w_2=1$ and $w_1=1/\lambda$ by residue modulo three. The first possible inverse cost is two at residue 2 and three at residue 1. Costs then increase by two. Child residues advance by one under $x\mapsto4x+1$, skipping the multiple of three. The sum of $\lambda^{-c}w_{\rm child}/w_y$ over all allowed letters of cost $c$ is bounded by
\[
 \frac{\lambda^{-2}}{1-\lambda^{-6}}
 \max\{1+\lambda^{-5},\lambda^{-1}+\lambda^{-2},\lambda^{-3}+\lambda^{-4}\}<1 .
\]
The three terms correspond to first tentative residues 2, 1 and 0. Induction on exact cost, starting with the empty path, bounds their count by $w_y\lambda^{d+1}$. This overcounts even if a formal path revisits 1. Division by this maximum block size proves the claim. In particular at $e=\lfloor L/4\rfloor\le3k$ the lower bound is still exponential, of order at least $(81/64)^k/k$ up to a constant. This concerns the one-way problem with a supplied odd branch. It gives no convergence criterion and no general running-time lower bound for a program that retains the input.

### Finite scan

For each registered $(k,t)$ and eligible $v$, take the greedy inverse, all last-letter lifts within the original size and horizon limits, or the second legal unit-producing exponent at **one** interior step followed by greedy choices. Deduplicate by $(D,L,v)$, preferring greedy over a last-letter adjustment and that over an interior deviation. This preserves membership in each nested menu. Then maximize identity size over the resulting cuts separately for each pair. The ratio $k/t$ is fixed within a panel. No global optimum over exponents or input encodings is asserted.

| $k$ | $t$ | Greedy | Last letter | One deviation | Cut and remaining depth | Half-delay rank |
|---:|---:|---:|---:|---:|---|---:|
| 6 | 6 | 2 | 2 | 3 | 17,25 | 3 |
| 6 | 9 | 3 | 3 | 5 | 20,38 | 4 |
| 6 | 12 | 4 | 4 | 7 | 24,30 | 5 |
| 8 | 8 | 4 | 4 | 9 | 24,43 | 8 |
| 8 | 12 | 7 | 9 | 27 | 29,54 | 15 |
| 8 | 16 | 7 | 12 | 29 | 32,54 | 16 |
| 10 | 10 | 13 | 13 | 42 | 29,80 | 23 |
| 10 | 15 | 35 | 48 | 191 | 36,70 | 70 |
| 10 | 20 | 35 | 56 | 204 | 37,78 | 71 |
| 11 | 11 | 26 | 27 | 101 | 31,82 | 59 |
| 11 | 17 | 82 | 123 | 560 | 40,77 | 153 |
| 11 | 22 | 82 | 149 | 570 | 41,82 | 172 |

The comparison at $(11,17)$ fixes horizon 203. Keeping the old $(D,L)=(39,69)$ gives 82 greedy and 437 additional distinct suffix roots for **519** total. Optimizing over cuts gives **560**. It changes the cut from 39 to 40 and the remaining depth from 69 to 77. All 560 actual starts, deviation indices and ordinary-clock rank curves are retained. The height-32 last-trit control and the negative-sign and permuted controls are separate.

## A joint witness for tied RDIC decisions

[Controller search](thirtyone/rdic.py) · [Selected blocks](../artifacts/campaign31/rdic.json)

At an observation $k$, credit $r$ and reachable balance $a$, the ordinary reply is the complete set of first probes attaining the optimal worst cost at $r$. On every forced probe affordable to both histories propagate their joint successors separately by answer. Disagreement at any depth separates a pair. This recurrence terminates by strictly decreasing candidate count. With no destination restriction, a set of pairwise compatible histories has a common ordinary reply. Its image under each forced probe and answer is again pairwise compatible, so induction gives a common continuation.

For the lower bound take the largest attained balance per credit and a largest conflicting clique among these at each observation. The upper calculation goes top down, coloring the incoming sets together with all singleton histories. It sends each whole affordable image into one child block. The numbers of states beyond one per observation match the clique sums, 430 and 278 respectively. The resulting widths are exact at those two observation conventions.

For a separate restricted experiment, permit one destination to carry at most **two distinct credit-balance records**. The first physical example uses probe 133955584 and its yes edge. The three records $(1,7),(2,29),(2,33)$ have the same ordinary reply 67108864. Every pair fits and has an unrestricted continuation, whereas all three exceed the destination capacity. The unrestricted table is a filling witness on exactly these obligations. This is a local missing triangle introduced by that particular storage rule. It is not an intrinsic failure of unrestricted pair compatibility.

## Where topology carries information

Use the [pilot's two complexes and inclusion formula](campaign31_persistence.md). All window homology here is over the binary field. A missing triangle with three affordable edges contributes one class on its own three vertices until a common witness appears. Triangles in the same large complex can satisfy relations. We retain the labelled missing faces and never sum them as a global Betti number.

### Attachment prediction

For $(11,17)$ select the most populous cut for each $L>34$, resolving ties by the smaller cut. Shuffle the suffix roots with seed $31000+L$ and take disjoint complete batches of 16. All members of a depth family go to the same fold $L\bmod3$. The [table](../artifacts/campaign31/attachments.json) has 2,018 cohorts and 32,288 distinct suffix roots. Later tails can be shared. This is a retrospective three-fold test, with no claim of independent samples or formal preregistration.

Record the last odd vertex reached at each ordinary instant. Use only frames 0 through 17 for measurements. The target is the number of literal blocks at 34. Base features are the known depths, block counts at 0, 8 and 17, total dwell repeats, and at each modulus 32, 27, 64 and 81 the two contact edge counts, total contact time and sum of residue counts. The richer control adds full run-length and pair-contact-duration histograms. Topology adds early and extended Betti numbers, image rank on first homology and the dimensions lost by flag completion at birth and surviving extension. Use five nearest training neighbours by sum of squared integer distances, scaling each absolute difference by 1,000 divided by the training range (minimum denominator one), rounding down before squaring. Average their ranks. The archive stores predictions in fifths.

| Predictor | Sum of absolute errors in fifths, by fold | Mean absolute rank error |
|---|---|---:|
| Base | 4178,4196,4156 | 1.242 |
| Base and topology | 4662,4960,4582 | 1.408 |
| Base and histograms | 4657,4942,4870 | 1.434 |
| All features | 4713,5046,4989 | 1.462 |
| Base and topology with an extra inclusion | 4774,5054,4581 | 1.428 |
| All features with an extra inclusion | 4730,5035,4864 | 1.450 |

The extra inclusion goes from frames 0–4 to 0–8. The original topological features increase error on all six paired comparisons. With this additional map the error increases on five of six and on both pooled comparisons. As a smaller matched-clock check, shuffle each of the 82 and 437 populations at the old cut separately with seed 31069. For five and 27 complete cohorts respectively, the rank sums at 34 are 76 and 389. The early-to-extended image rank sums in modulus order 32, 27, 64, 81 are $(4,2,1,0)$ and $(16,9,8,1)$. These cohorts are descriptive and may overlap the forecast set.

Reverse the question and condition on pairs still separate at 17. Among pairs with some earlier contact modulo 32, 7,774 of 108,624 merge by 34, versus 4,341 of 132,723 without contact. Modulo 81 the association reverses, 1,717 of 54,756 versus 10,398 of 186,591. This is descriptive evidence for keeping the two residue families separate. No learned steering rule is promoted.

### Areas, deadlines and noise

* **Pascal and Work2.** On each normalized polygon family, remove two coordinates after normalization. Every intact private pair still provides a diagonal area row. Eliminate those columns and check rank on the at most two missing columns using all surviving area entries. [Of 7,356 deletions](../artifacts/campaign31/pascal.json), 192 lower rank to 13. A single additional scalar per vertex $s=\sum_j(j+1)X_j$ suffices universally. Subtract the known coordinates from $s$ and from 1. The two missing coordinates solve a system of determinant $b-a$ for erased indices $a<b$. Thus the original paths, 14 signed areas and 91 ordered bracket tests all recover. Rank loss proves necessity of additional information for universal **linear area** decoding. It does not imply ambiguity of every nonlinear decoder.
* For distances, take the five interior positions from the first mixed vertex through the last mixed vertex around the private pair. Stop before the shared terminal pure vertex. At three fixed squared-distance thresholds from the intact family compare inclusion from the first three to all five frames and from the last three to all five. Reading backwards swaps these tests. Of the 192 losses, 150 leave this profile unchanged. Of the 7,164 successes, 4,489 change it. Even equal full-window distances cannot encode reversal of signed area.
* **Compiler and Walsh.** A face means that one saved order meets each named deadline, set at that operation's earliest time plus common slack. The [witness table](../artifacts/campaign31/joint.json) uses the three fixed mixed outputs in each Walsh family and normalized product labels in the compiler example. Walsh families two and four have local bars $[2,4)$ and $[3,5)$. At slack two of the second family, order indices 17, 16 and 63 witness the three pairs, with no common order. The flag complex has zero first homology there. The compiler example has no missing triple at cap 18 and up to 16 labelled failures at cap 21 as the alternative menu grows. Deadlines are recalibrated per menu. These results concern the stored representatives. At each EML edit only two alternatives are offered. Any pairwise intersecting family of nonempty subsets of two alternatives intersects globally, so this test cannot create a missing triangle. The retained choice still fails at 36 and the recomputation fills the output demand.
* **Fox and clocks.** Use both the four- and five-reading designs. Normalize each nonzero positive-witness response difference by its largest absolute reading, taking magnitudes. A single puncture set must hide all coordinates exceeding tolerance for every chosen witness. At tolerance $1/12$ and six punctures, the three masks 5124, 2305 and 525573 fit pairwise on the four-reading design, while their union costs seven. The five-reading design has the same obstruction with third mask 4195589. For both designs the first tolerance at which four deletions hide an individual witness is $1/15$. [This noise scan](../artifacts/campaign31/clocks.json) concerns a finite witness family. At zero tolerance no member can be hidden by four deletions. The four-reading theorem uses the full factor calculation above.
* For a separate local clock margin, vary one of $x,y,z$ by $\epsilon W$ in the [old missing quadratic](campaign30_proofs.md). Divide by the maximum absolute cofactor endpoint and by $(1+g)^2$ at gain $g$. Since the ordinary reading vanishes on $W$ and $p(W)=-1$, the magnitude of the first derivative at a time label is $g|\partial_j Q(c_t)|$ before normalization. Maximize over the five labels, take the worse gain in $\{1,2\}$ and the worst of the 21 sets. Interval lower bounds for the three coordinates are approximately 0.00159747, 0.00195633 and 0.00035924. The lower bound for $y$ beats the other two upper bounds. The measurement normalization and the fixed direction of perturbation are essential. This is a local slope comparison, with no uniform inverse estimate on the cone.
