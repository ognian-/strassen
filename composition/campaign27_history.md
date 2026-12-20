# Campaign XXVII · Hidden edits, paid order and returning both outputs

20 December 2026 · [Assignment](campaign27_plan.md) · [Frozen choices](twentyseven/protocol_history.md) · [Earlier derivations](campaign26_history.md) · [Tests](../test_composition27_history.py)

A single 24-reading basis now covers **all positive four-letter contents**, including equal and partially equal multiplicities. A second design using 25 native readings corrects any one erasure at every equal content. A hidden dilation can require two more bits alongside a pooled derivative. Across 1,890 nontrivial restoration histories the exact combined fee for correcting one mistaken answer falls from 776,051 with fixed probes to 150,875 with adaptive probes. All 260 Walsh edits admit 36 live slots when a pair of outputs can be recombined per segment. In the signed stock program, even a consumed merge leaves the 32-slot barrier intact under the original ownership rule.

The [archives](../artifacts/campaign27/) separate elapsed time from deterministic evidence. An identity about unrestricted sizes below uses the given hypothesis on the degree, endpoint edit, content or grammar. A price optimum always refers to its stated menu.

## Jets under one hidden continuation

[Driver](twentyseven/jets.py) · [Complete prefix histograms and collision witnesses](../artifacts/campaign27/jets.json) · [Single-edit digit laws](campaign26_history.md#jets-under-repeated-edits-and-dilation)

Take $x=(a,b)$ in $\mathbb Z^2$, $j=3^s$ with $s\ge1$ and $k\ge1$. At two the same conclusions hold for every odd $j\ge3$. Through degree $j$, let $F=p^E/((6-aX)^j(6-bX)^j)$ where $E$ is minimal for coefficient integrality at $p$. Define
\[
 D_k(x,t)=(F(x+p^kt)-F(x))/p^{k-1}\pmod p.
\]
Write $t=(u,v)$. The edit and the subsequent operation are hidden. The observed terminal vector is one of
\[
 D_k(x,t+r),\qquad D_k(x,t+pr)=D_k(x,t),\qquad D_{k+1}(px,t).
\]
In the third case the reference also dilates. Observe degrees 1 through $h$ of this net digit. Either both components of each edit may vary independently, or they must coincide within each edit.

**Shortest prefix.** The operation cannot always be identified even from the entire vector, by the zero edits. The original digit is recoverable exactly if constant, since $r=-t$ can mask any first edit. The terminal digit itself has the following exact shortest prefix. Zero means no observation is required.

* At three, use $j$ if $3\mid a+b$ and either $k=1$ or $3\nmid a$. Otherwise use zero. Only the top degree can change, and dilation makes the whole digit vanish. The repeated-amplitude case has the same answer because doubling is a unit.
* At two with mixed endpoint parity, use two in either model. The first two operations give zero. After dilation the binary derivative has independent first two coefficients in $u,v$ because the new halved endpoints have opposite parity. The equal nonzero amplitudes first show in degree two.
* For both odd, repeated amplitudes need zero. For independent amplitudes put $d_0=(j-1)/2$. Use $j$ if $d_0$ is even and $E=3j-1-v_2\binom{j+d_0-1}{d_0}$. Otherwise use one. The undilated possibility is supported at degree $j$ precisely under this condition. The new digit depends only on $u+v$ and has that first coefficient.
* For both even, set $z=(a/2\bmod2)+(b/2\bmod2)$ as an integer, $d=2^{v_2(j+1)}$, $w=d$ for $d\le j$ and 2 otherwise, $f=3$ if $d=2$ and 2 otherwise. The independent case follows this table.

| Precision | $z=0$ | $z=1$ | $z=2$ |
|---|---:|---:|---:|
| $k=1$ | $w$ | $\max(w,f)$ | $f$ |
| $k\ge2$ | 1 | $d+1$ if $d\le j$, else 2 | 2 |

Repeated amplitudes with both endpoints even use two exactly when one of $z=1$ and $k=1$ holds. Otherwise they use zero.

**Proof of the table.** Work modulo two through degree $j$. Next to the original possibilities add the dilation set $\{0,X\}$, which reduces to zero for repeated amplitudes. Write $R=(1-X)^{-j}$. At $k\ge2$ the original sets are the spans of $X$, of $XR,XR/(1-X)$, and of $XR^2/(1-X)$ respectively. In the middle set the first two coefficients distinguish all four elements. The closest match to $X$ is $XR/(1-X)$, differing first at $1+d$ if visible. This follows from $(1-X)^{-(j+1)}=1+X^d+\cdots$. In the last set the nonzero element differs from $X$ in degree two.

At $k=1$ put $U=1+R$, $V=U^2$. The three original sets are $\{0,U,V\}$, $\{0,U,U+V\}$ and $\{0,U+V,V\}$. In each set the first two coefficients distinguish the elements. The comparison of $U$ with $X$ first differs at $d$ if visible. For $U+V$ that degree is $f$. When $d=2$ both quadratic coefficients cancel and $U$ has a nonzero cubic coefficient. Under repetition the first edit either flips both endpoint parities or changes neither, giving the stated shorter rule. Every necessary comparison uses actual admissible digits.

**Checks.** All XXVI controls were rerun, including the 1,056 exposed binary changes, both jump laws, signed lifts, cancellation and three successive precisions. The new sample takes all 64 ordered endpoint pairs from $-2,-1,0,1,2,3,4,7$, $k=1,2,4$ and $j=3,9,27$. At two, independent terminal prefix lengths $1,2,3,4,5,9$ occur $120,352,28,12,16,48$ times. Repetition reduces this to 216 empty and 360 length-two prefixes. At three, 420 are empty and each top degree occurs 52 times for each law. The extra odd binary checks use $j=5,7,15,23$. The archive gives colliding pairs one degree short and complete collisions where recovery fails.

## Witness for both local digits and a signed action

[Driver](twentyseven/witness.py) · [Cells, excluded masks and signed posteriors](../artifacts/campaign27/witness.json) · [Primitive-row proof](campaign26_history.md#witness-for-the-nonlinear-edit-at-every-prefix)

At $j=3^s$, let $A,B$ be the derivative columns of $6^{3j}/((6-aX)^j(6-bX)^j)$ at the public endpoints, in degrees 1 through $j$, divided by their joint integer gcd. For $1\le h\le j$ the observation is $(Au+Bv)_{1:h}\bmod 6^k$. An undisclosed $\delta\in\{0,1\}$ multiplies the reference and the edited endpoints by $6^\delta$. The target consists of the two new normalized **changed digits** through the same $h$,
\[
 D_{k+\delta}\big(6^\delta x,(6/p)^{k+\delta}(u,v)\big),\quad p=2,3 .
\]
This choice compares responses at their actual precisions. Recovering a declared absolute scale is a separate task.

**Two bits suffice conditional on the observation, and are sharp.** At three the previous primitive-row result determines the undilated answer, while the dilated answer is zero. At two we distinguish three cases.

1. With both endpoints even the first primitive row gives $u+v$ modulo two. This leaves at most two undilated responses and fixes the dilated response. With both odd there are at most two undilated and two dilated responses by the sum rule.
2. With mixed parity and $h<j$, the undilated joint answer is zero. A dilated answer can have any of four binary amplitude pairs and zero ternary part. If all four are present, one already represents the undilated zero.
3. With mixed parity and $h=j$ the full primitive columns contain an odd entry, giving at least one relation on $u,v$ modulo two. There are at most two dilated answers plus the undilated one.

Enumerate the possible residue pairs modulo $6^k$ and the two operations in a given observation class and send the index of the distinct response. For $(a,b,j,k,h)=(0,1,9,1,2)$ the first two pooled rows vanish modulo six and dilation gives all four distinct binary answers. Under repeated amplitudes there are at most three joint answers. With mixed parity only the dilated binary part can vary within one branch. With matching parity dilation gives zero and the undilated binary part has at most two values. In each case the undilated ternary part is fixed. With $(-2,2,3,1,3)$ one pooled cell attains three. These are information bounds with access to the observed class. Among fixed subsets of the three raw bits $u\bmod2,v\bmod2,\delta$, all three are needed over the whole family, or $\delta$ and either parity under repetition. Sufficiency follows from the same formulas. Counterexamples to each smaller mask are in `checks.lacks`. The sample uses all representatives $0,\ldots,5$ of each amplitude at the jet precisions. It also recomputes XXVI through $j=81$, including the undilated exceptional first precision, all derivative rows and large signed endpoints.

**Retained decision.** Use the actual 77 histories of the next section. Alongside the disclosed terminal coefficient, require the entire two-prime response and a compatible minimizing recipe for every possible candidate at each deadline. Within one coefficient fibre, two distinct initial digit choices conflict on at least one candidate at an inherited deadline. Conversely fixing this choice and terminal coefficient fixes all three candidate menus. The exact classes are therefore the pairs of initial choice and terminal changed vector. At terminal one each history gives two classes. At zero the counts for two, three and four classes are 31, 16 and 30 respectively. The retained old coefficient and the dilation flag always suffice. Neither alone suffices throughout, and among these two bits plus a same-precision flag this is the unique minimum common subset. For the action alone the retained coefficient suffices everywhere. The distinction accounts for a factor of two in the largest response alphabet.


## Marks through one more endpoint edit

[Driver](twentyseven/marks.py) · [Count search](twentyseven/marks.cpp) · [Prices, actual paths and recipes](../artifacts/campaign27/marks.json) · [Inherited observation game](campaign26_history.md#marks-and-the-price-of-retaining-the-incompatible-digit)

We rechecked the 2,201 incompatible signed occurrences with the same two earlier prices and the 24 supports admitting no signing. On each of the 77 histories where reusing the initial bit strictly improved depth with two resets, take the hidden choice of the earlier digit pair and the previous candidate menu. After that edit the endpoint pair either increases by $(6,6)$, increases by $(36,36)$ or is multiplied by six. Reveal the new absolute normalized degree-two coefficient modulo two. For **each** previous digit choice both terminal bits occur. The revealed bit alone therefore resolves none of the inherited conflicts.

Retain the two earlier replacement deadlines and request an additional signed optimum after toggling the askable label indexed by the terminal bit. A response must include the common price and a common minimizing signed recipe at every deadline, or shared infeasibility. Within each disclosed branch the candidate and retained initial bit determine all three menus. This also proves sufficiency when repeated labels are allowed. A count costs its number of attached labels, including the initial bit at every use. The disclosed terminal bit is public. Repeated attachments need a fresh epoch, with at most two resets.

**Exact depth and fee.** The 154 disclosed games reduce to 55 distinct optimizations. Store the candidate set, labels touched in the current epoch, remaining depth and remaining resets. A set is terminal precisely when contained in a maximal subset supporting a joint answer at all three deadlines. Partition by population count on each allowed nonempty label subset, add its size to the largest child fee and minimize. Taking a reset only on the first repeated attachment loses nothing. On any path this greedy partition into consecutive disjoint epochs uses the fewest resets. Constant labels can be removed from a question without changing its partition. At the final question first eliminate masks failing to separate an incompatible pair, then check all common answers on every child. This last check protects against larger obstructions.

A count of $r$ labels can always be replaced by $r$ singleton tests, reusing already known answers. Therefore unrestricted optimal fee follows by a second, singleton-only recursion and its value is also a sufficient depth. With no resets left the same lower bound applies on untouched labels. Solving each depth through the first attainment of this floor examines 10,532,019 count masks in the depth search. The verifier follows the true signed recipes on every leaf and checks the physical labels and reset budget.

| Minimum depth for both disclosed branches | Histories |
|---|---:|
| 2 | 12 |
| 3 | 61 |
| 4 | 4 |

Final unrestricted fees 3, 4 and 5 occur on 2, 49 and 26 histories. For example, on zero-based histories 92, 93 and 106 the worst fee over the two disclosed branches is **14, 6, 5** at depths three, four and five. A depth limit changes the optimal way to spend retained information.

## Packing with one erasure or one wrong answer

[Driver and independent replay](twentyseven/packing.py) · [Fixed and adaptive solvers](twentyseven/packing.cpp) · [4,185 distinct games](../artifacts/campaign27/packing.json) · [Source prices and obstructions](campaign26_history.md#packing-with-a-chart-charge-at-every-probe)

Keep all 113 unchanged forty-row supports identified by RDIC. They induce the same decisions. For each of the 261 joint and 224 projected histories, a fourth loss is one of 44 possible addresses. Each of three choices of first restoration admits three second choices, including the instruction to restore the new loss. With frozen pair price $C$, the cost of a sequence is the price of the two remaining losses. Keep all actions within $\epsilon$ of the best. In **first** mode the new address becomes public before the second choice. In **both** mode commit to both now. A request for **all** needs the entire qualifying set, while **one** accepts any common choice. A leaf must serve the whole possible-address set. The all-triples extension keeps all 1,890 nontrivial joint histories at zero tolerance when committing to both actions.

There are eleven binary predicates, equality to each of six charts and five row-index bits. Each may be complemented and repeated on fresh labels. A query on $X$ costs $1+|X|+3\,\#\mathrm{charts}(X)$. Precommitted queries use the full domain. Adaptive ones may trim either polarity to the remaining possible addresses. Worst-case prices include every question even if its answer is erased or false.

**Fixed repetitions.** Every minimal group with empty intersection of replies here has size two or three, including 195 triple obstructions in the joint first-choice zero-tolerance sample. For each such group, require some pair of binary words at distance at least 1, 2 or 3 for honest, one-erasure or one-wrong service respectively. For erasure, all varying positions of a triple must lie in a single coordinate for a shared transcript. Pairwise distances at most one force exactly this. For one wrong answer, pairwise distances at most two give a common received word for any triple. Relative to the coordinatewise majority word, the three disagreement supports are disjoint. If each has size at most one, the majority works. If one has size two, both others are empty, and flipping one majority bit works. This argument stops at triples.

Branch on a still violated group, adding one copy of any differing predicate. Every feasible extension must do so. No predicate ever needs more than the required distance in copies. Memoize the multiplicity vectors. The Python check literally constructs the admissible received transcripts for each optimum and intersects all their answer sets.

**Adaptive repetitions.** Let $H(S)$ be the least honest fee, zero whenever the set $S$ can be served immediately. For each nontrivial split $A,B$ of $S$ use the cheaper polarity. Add that fee to the larger cost of the two children and minimize. Under one possible erasure, take the maximum of the two recursively protected children and $H(S)$ for the erased answer. Under one possible wrong answer maintain $C\subseteq S$ of still-clean addresses. For a received branch matching $A$ the child is
\[
 (S',C')=(C\cup A,C\cap A).
\]
The other uses $B$. Each transition decreases $|S|+|C|$ and an empty $C$ reduces to honest observation. A constant predicate cannot help since an honest reply leaves the state unchanged. Honest fees lower-bound protected fees. Trial fee caps only prune certified infeasibility or choices unable to improve the incumbent. All three recursions use exact address-level intersections. A second implementation verifies the returned trees.

Table entries are **maximum / sum** across the original samples, including zeros. The archive also gives all precommitted prices and all projected full-set demands.

| Pricing and deadline | $\epsilon$ | Honest | Erased | Wrong |
|---|---:|---:|---:|---:|
| Joint first, one | 0 | 47 / 4,904 | 63 / 8,275 | 100 / 12,442 |
| Joint first, one | 63 | 47 / 4,740 | 63 / 8,027 | 100 / 12,066 |
| Joint both, one | 0 | 55 / 11,272 | 70 / 14,892 | 111 / 23,156 |
| Joint both, one | 63 | 55 / 11,255 | 70 / 14,879 | 111 / 23,122 |
| Joint first, all | 0 | 56 / 12,993 | 72 / 16,851 | 113 / 26,052 |
| Joint both, all | 0 | 56 / 13,395 | 72 / 17,293 | 113 / 26,710 |
| Projected first, one | 0 | 21 / 3,154 | 34 / 5,884 | 50 / 8,379 |
| Projected first, one | 63 | 21 / 357 | 34 / 640 | 50 / 920 |
| Projected both, one | 0 | 54 / 10,332 | 70 / 13,814 | 109 / 21,311 |
| Projected both, one | 63 | 51 / 5,386 | 67 / 7,410 | 106 / 11,495 |
| Joint both, one, all triples | 0 | 55 / 73,005 | 70 / 98,136 | 111 / 150,875 |
| Same all triples, fixed | 0 | 173 / 259,220 | 332 / 516,831 | 505 / 776,051 |

Among 4,185 distinct nontrivial games, 3,913 adaptive erasure prices beat twice the honest adaptive fee and 3,981 correction prices beat three times that fee. The latter count for fixed questions is 1,382. The adaptive optimum can improve by choosing subsequent predicates and by paying for fewer attachments after trimming. The measurements combine both effects.


## Pascal recovery on every equality stratum

[Driver](twentyseven/pascal.py) · [Cells, determinant certificate and deletion tests](../artifacts/campaign27/pascal.json) · [Probability reduction](campaign26_history.md#pascal-pair-cells-for-every-unequal-positive-content)

**One common basis.** Sort the four known positive multiplicities as $s_0\le s_1\le s_2\le s_3$, breaking ties consistently. Assign the multiplicities $(s_0,s_3,s_1,s_2)$ to letters $0,1,2,3$ respectively. There are 24 classes of words by order of first appearance. Each scalar cell counts words in each class with the specified ordered pair of letters at the indicated two positions in the first four, using zero-based code $4i+j$. Use these 23 cells.

| Positions | Codes |
|---|---|
| 01 | 4, 6, 9, 11 |
| 02 | 8, 14, 2, 7 |
| 03 | 11, 4, 2 |
| 12 | 6, 13, 11, 3 |
| 13 | 14, 2, 11, 9 |
| 23 | 1, 8, 4, 2 |

For the last measurement assign the four letters in order to $J,U,R,L$, where
\[
 J=\operatorname{diag}(1,1,0),\quad L=E_{22},\quad R=E_{22}+E_{12},\quad
 U=J+D,\quad D=E_{11}+E_{23}.
\]
Insert $D$ after the first two positions of the prefix of length four, left-bracket the five matrices and take the $(1,3)$ entry. Sum over all words in each class. Apply the 24 rows to the same arbitrary rational bill on classes. The proportionality of repeated-letter counts creates **no exception**, even at $(1,1,1,1)$. The bill is uniquely recoverable.

**Proof.** In class $\sigma$, let $n_i$ be the count of its $i$th letter, $S_i=\sum_{r\ge i}n_r$, $N=S_0$, and $C_\sigma$ the number of words. A prefix using $t$ distinct letters of counts $b_i$ has conditional probability
\[
 \frac{\prod_{i<t}n_i^{\underline{b_i}}}{N^{\underline4}}
 \prod_{i<t} S_i/n_i.
\]
The first factor is sampling without replacement. Dividing by the original first-appearance probability cancels all unseen-letter factors, yielding the second. Every nonzero contribution here has $t\ge2$ because the pairs use unequal letters and the current starts by bracketing the first two entries. Remove the positive column factor $C_\sigma S_1/[(N-1)(N-2)(N-3)]$. The resulting contribution before its scalar weight is
\[
 \prod_{i=2}^{t-1} S_i \prod_{i<t}(n_i-1)^{\underline{b_i-1}} .
\]
This polynomial of degree at most two also vanishes whenever any letter is overdrawn. The reduced determinant thus has total degree at most 48 in the four nonnegative integer arguments
\[
 (s_0-1,\ s_1-s_0,\ s_2-s_1,\ s_3-s_2).
\]
On their lattice simplex of total degree through 48 compute all exact determinants and mixed forward differences at the origin. In the product binomial basis there are **267,987 negative coefficients and 2,738 zeros**. The constant is $-33,554,432$. The basis functions are nonnegative on these integer arguments. This proves strict negativity on the whole orthant, including faces and the origin. The driver uses signed entries in the XXVI exact elimination routine and checks direct determinants outside the interpolation simplex, including gap parameters $(52,59,61,73)$ and $(87,0,45,91)$.

**Search and checks.** The old equal-family cells were tried first. No labelling of the $D_+$ insertion at position two retained a single strictly nonzero determinant sign for all the vertices with gap parameters 0 or 50. The [test suite](../test_composition27_history.py) finds zero survivors across both signs and all marker positions, keeping the exceptional one-letter prefixes where needed. A sign change is a failure of this certificate, which alone cannot establish a zero at integer content. The new basis was chosen after exploration. With integer seed 27001, a pilot sampled independent cell rows at multiplicity one, taking four per position pair except one with three. It screened content and current permutations on the sixteen vertices and twelve further gap vectors, then used directional and small-degree differences. Draw 109 gave the displayed cells. A degree-12 screen still admitted two choices on these same cells with 4,757 and 434 opposite-sign coefficients in the full certificate. The displayed cells and assignment completely specify the independent exact verification. It requires no sampling. On the 13 inherited unequal examples and three equal examples the driver counted actual prefix completions, recovered all 38 signed bills, and checked all one-coordinate erasures below. It also recomputed the XXVI unequal-content determinants.

**One erasure.** In this basis a further scalar pair cannot repair the loss of the current at multiplicity one. The alternating parity bill vanishes on all such pairs. For a further native current on the first four positions test all 288 signed choices, including absence of a marker and every labelling. A scalar row repairs deletion $i$ precisely if its expansion in the basis has nonzero coefficient at $i$. At multiplicity one every such candidate misses at least four deletions. The best recorded $D_+$ at the start with labelling $(1,2,0,3)$ misses indices $0,2,15,22$. An integer bill vanishing on all basis rows except index zero is in `failure.kernel`. Among the 288 choices, 16 four-attachment readings and 78 five-attachment readings detect that particular bill.

An independently acquired sum of all 24 readings gives a valid **coded** 25th probe at every positive content. Subtract the remaining readings if a basis coordinate is erased. If the sum is erased use the original basis. The sum must itself survive loss of any of the original readings. Charge its own 51 attachments, giving 102 in total. The 23 pair rows alone fit twelve disjoint-position epochs by matching complementary pairs. Each complete acquisition takes thirteen epochs including the marked one. In the sample the marked and sum readings require at most 38 and 43 signed bits respectively. A native 25-reading design for all positive contents remains open.

### A different native design corrects any erasure at every equal content

The following search was added after the obstruction above. At multiplicity one, each cell for distinct letters is supported on exactly two class permutations differing by a transposition of the two remaining positions. Multiplying columns by the permutation signs turns it into an oriented edge. Thus 23 independent pair rows are exactly a spanning tree on the 24 vertices. If a pair row is deleted the tree splits into two components. Its remaining rows span the zero-sum subspace on each component.

Write $a,b$ for two additional current rows and $u,v$ for their respective alternating totals. To correct either current erasure require $uv\ne0$. To correct a pair erasure, the two vectors of signed component sums must be independent. Equivalently, on either component $K$ the quantity
\[
 \sum_{\sigma\in K}\operatorname{sgn}(\sigma)(u b_\sigma-v a_\sigma)
\]
must be nonzero. This converts the search on a path into excluding zero proper partial sums.

Use the following path of zero-based lexicographic permutation indices.

~~~text
17 16 22 23 18 19 13 12 2 4 10 7 1 15 21 0 5 3 9 11 6 8 14 20
~~~

For each adjacent pair use the cell prescribed by their two matching positions. Take $D_+$ after the second letter for both currents, with assignments $(J,U,R,L)$ and $(J,R,U,L)$ respectively. The path was selected by trying successive second assignments and searching for a Hamiltonian path with nonzero proper sums. At most four uses of each position pair were allowed. A search ordering by remaining degree with random ties used initial integer seeds 27051 through 27054 and at most 2,000 visited nodes per attempt. The actual path specifies the certificate independently of that ordering.

In the reduced normalization at multiplicity one the alternating totals are $-4,4$, with absolute proper partial sums between 8 and 32. For any common positive multiplicity $m$ the **25 deletion minors** have degree at most 48 by the same prefix reduction. For each, the driver lists the exact initial determinants below its first certified start $m_0$, followed by all 49 forward differences at $m_0$. Initial values are nonzero and the differences have one strict sign per minor. The largest $m_0$ is 20. This proves all deletions invertible throughout the equal family. A direct evaluation at 179 and independent tests at 193 check the extrapolation. These are native measurements at **56 attachments**. All 13 inherited unequal examples also pass, as do the 330 sorted positive contents with maximum multiplicity at most eight under the earlier assignment of contents to labels. The latter results are finite checks. The universal four-variable claim above still uses the first basis and the coded sum.

## Chiral averages and order selection

[Driver](twentyseven/chiral.py) · [Trace comparisons, costs and all probe outcomes](../artifacts/campaign27/chiral.json) · [Earlier currents](campaign26_history.md#chiral-ordered-readings-and-a-single-reset) · [Basing controls](twentysix/knots.py)

Keep the free pure-square letters $x=a^2,y=b^2$ of the three-strand braid, modulo the central full twist. Write $X=x^{-1},Y=y^{-1}$. Conjugation by $a$ takes $(x,y)$ to $(x,YX)$ and by $b$ to $(XY,y)$ in that quotient. The driver checks these and their inverses by the integral two-dimensional matrices, tracking the central signs. For lifts $1,a,b,ab,ba,aba$ the six image pairs are
\[
 (x,y),\ (x,YX),\ (XY,y),\ (y,YX),\ (XY,x),\ (y,x).
\]
All sums below are unnormalized. Dividing by the number of lifts or rotations would preserve the comparisons. A source generator is represented by its reduced image above. In current measurements substitutions are concatenated literally so that the location of the inserted operator is specified.

**Truncated Magnus series.** Use the noncommuting series $x_i\mapsto1+T_i$ with inverse series through degree three. The cyclic trace adds coefficients on each orbit of monomials under rotation. It annihilates additive commutators because products $uv$ and $vu$ have the same cyclic image. Thus it identifies conjugates. The six-lift sum after trace is also independent of the chosen lifts for unmarked pure words. Changing a lift by a pure braid acts by inner conjugation. This argument does not automatically transport a separately inserted fixed marker.

For $w=xyXY$ the first losses under conjugation by $a,ab,aa$ have degrees 2, 3, 3. Averaging the six lifts alone leaves a degree-three discrepancy under $a$, with coefficients $-1,1$ at $T_x^2T_y$. Tracing removes the differences on these tests, including the cyclic controls $xy,yx$. Through degree three the unmarked commutator itself becomes indistinguishable from the unit after trace. Its expansion in degrees two and three is a sum of additive commutators. The driver also inserts a third independent letter at each shared source position and compares all four versions. Trace with strand sum hides all these particular differences too. In the separate free **Artin** alphabet, the relation $aba=bab$ already fails at degree one. Both signs of stabilization on six words also fail at degree one in the extra variable, although the cofactor control agrees before and after each stabilization. This is no proof of closure descent.

**Current.** Map $x,y,X,Y$ to $J,L,R,U$ as above with either $D_\pm=\pm E_{11}+E_{23}$. The marker can be absent or placed after any number of selected source letters. For cyclic sums rotate the source before placing the marker. In particular with $D_-$ at the start the cyclic six-lift sums for $w$ and its $a$-conjugate are 6 and 11. Free reduction of the latter changes 11 to 7. A single ordinary sum costs $n$ attachments on a word of length $n$, plus one for a marker. Each generator has total image length eight across the lifts. Charge $8n$ plus six if marked for a strand sum and multiply by $n$ for all source rotations. The same image lengths price the substitutions in the Magnus comparison. These prices exclude any implicit sharing.

**Jones decision check.** Encode the low eight mask bits in increasing position order using any two different letters, summing over records. Retain the XXVI size-461 and size-431 examples, both phases and both insertion states. For each of the 15 nonempty scenario subsets and each of the two pricing laws, optimize the complete 14-test order on the summed records. Equality of its cost to the sum of individual minima is necessary and sufficient for a common decision by additivity. Test every observation fibre by this criterion. Results agree between the two sizes.

| Menu over 240 encodings | Price per record, plain / marked | Distinguish phase at known insertion | Common decision in each fibre | Identify all four scenarios |
|---|---:|---:|---:|---:|
| Original | 8 / 9 | 12 | 12 | 4 |
| Cyclic | 64 / 72 | 12 | 12 | 4 |
| Six strand lifts | 64 / 70 | 154 | 64 | 56 |
| Both | 512 / 560 | 154 | 108 | 104 |

Cyclic summation multiplies each parity gap by eight because rotations preserve parity. It can change the increment for inserting 32. For $D_+$ at the start and encoding $(R,U)$ the 431 cyclic readings are $5064,9672,5074,9682$ in pre-even, pre-odd, post-even, post-odd order. At 461 they are $5364,9972,5374,9982$. The ordered one-letter substitution has no unmarked phase gap by multilinearity. Variable-length strand substitutions alter that argument. Nine unmarked strand sums and thirteen unmarked combined sums now resolve all four scenarios. For example $D_-$ with no marker and $(Y,x)$ after both sums gives $472,-40,471,-41$ at 431. Useful decision information here coexists with the explicit basing failure.


## Stock including consumed merges

[Driver](twentyseven/stock.py) · [Branches and rejected inventories](../artifacts/campaign27/stock.json) · [Literal peak-32 executions](../artifacts/campaign26/stock.json) · [Single-axis distances and retained service](campaign24_history.md)

Retain trial `dc56932e`, all 25 starting occurrences, the 17 available sources, sealed terms, selector and original designation. Write $F:P\to Y+Q$, $B:Y+Q\to P$, $T:Y\to A+G$ for the three required operations. $G$ is held from its designated producer and $Z$ is the R2 witness. Count algebraic equations up to moving signed terms between sides and reversing the global sign. Only $F,B$ may repeat an equation. Allow one further signed one-axis merge, including immediate production of $Z$ or any subsequent consumption. All other operations are ordinary one-axis splits.

**Claim. Peak 32 remains optimal.** The previous four verified schedules still work. For a lower bound, at peak 31 net size permits at most six ordinary splits. Replace any merge $u+h\to v$ by the split $u\to v+(-h)$, leaving the old occurrence of $h$ unused. This preserves the equation. Relax the occupancy limit and collisions during this substitution. Each required path is still supplied using at most seven ordinary splits. Conversely to restore the merge, the opposite of the sacrificed daughter must be supplied elsewhere as a separate occurrence. This necessary condition remains valid if the merge produces $Z$ directly.

Call a path ordinary if its input is one of the initial terms and no special operation has occurred on it. Relaxed split distances to $P,Y,Q,Z$ from the starting set are four each. Pairs $PY,PQ,PZ,YQ,YZ,QZ$ cost at least $6,6,6,5,5,7$ and both triples $YZP,YZQ$ cost seven. These follow from the verified single-axis split graphs and [two-fork recurrence](twentyfive/stock.py). The distances to $Z$ from $P,Y,Q,A$ are $4,3,3,2$. From $A$ the distances to $P,Y,Q$ are $2,1,3$. The one-step returns from $A$ or $P$ to $Y$ repeat a forbidden equation. A one-step return from $Q$ to $Y$ is illegal. None of $P,Y,Q$ can be a sibling of $Z$.

**Classification of the seven-split relaxation.** Consider the last special ancestor of the required $Z$ occurrence.

* If $Z$ is ordinary and $B$ comes first, the ordinary triple $YZQ$ is required. If $F$ comes first, ordinary $P,Z$ leave at most one split outside their ancestry. The single $Y$ supplied by $F$ cannot serve both $B,T$. A second $Y$ from a special output would need a forbidden one-step return. Thus the ordinary triple $YZP$ is required. If $T$ comes first, ordinary $Y,Z$ leave at most two further splits. $B$ next needs ordinary $Q$, since $A$ cannot supply it in two. $F$ next needs ordinary $P$ or the two-step path $A\to P$.
* Last ancestor $B$ costs at least four splits to start the services and four more to reach $Z$. Last ancestor $F$ requires $F$ first, four splits to $P$, and three from $C=Y$ or $Q$ to $Z$. But $B$ must still obtain $C$. Restoring $C$ at the first split would require zero, at the second repeats the preceding equation, and at the third would make $C,Z$ siblings.
* Last ancestor $T$ leaves at most five splits before or outside the final path from $A$. With $B$ first one needs ordinary $Y,Q$ plus $A\to Z$. With $F$ first one needs ordinary $P$ at cost four. No ordinary $Y$ remains affordable. Doing $B$ before $T$ then fails by the one-step return exclusion. Doing $T$ before $B$ requires $Y$ from the same $A$ ancestry as $Z$, since $Q$ cannot return it in one. If $T$ itself comes first, ordinary $Y$ costs four. $F$ next would require $P$ from $A$ alongside $Z$, since ordinary $Y,P$ cost six. $B$ next requires ordinary $Q$ or the pair $Q,Z$ from $A$. That pair costs four and would exceed the budget.

One apparent six-split exception deserves care. A shared path from $A$ to $Y,Z$ has cost **two** before the equation restriction. Every minimizing fork starts by repeating the $T$ equation. The code checks this explicitly, then enumerates *all* three-split variants, allowing nonminimal paths before and after the fork. The other surviving split sets are at their minimum lengths. This accounts for a relaxed plan with fewer than seven splits too.

| Ordinary leaves | From $A$ | Split sets | Pass equation uniqueness | Possible directed reversals before checking the sibling |
|---|---|---:|---:|---:|
| $Y,Z,Q$ | none | 188 | 48 | 672 |
| $Y,Z,P$ | none | 28 | 0 | 0 |
| $Y,Q$ | $Z$ | 412 | 64 | 896 |
| $Y,Z$ | $P$ | 56 | 16 | 224 |
| $P$ | $Y,Z$ | 1,980 | 114 | 1,596 |
| $Y$ | $P,Z$ | 144 | 0 | 0 |

Among 3,388 orientations just **two** have the required opposite literal offered by another producer or the initial set. Both occur in the $Y,Q$ plus $A\to Z$ family. In each, a merge input is short by one occurrence after accounting for every required use. The archive gives both full failed inventories. A separate legal-prefix search over operation subsets, occupied columns and the first consumer also terminates after three states each. Thus the lower bound is independent of the order of the three services and of whether the extra merge is terminal. Changing designation, releasing $G$, relaxing equation uniqueness, allowing more mergers or changing the factor grammar are outside this bound.

## EML recombination of two signed outputs

[Driver](twentyseven/eml.py) · [Occurrence graphs, plans and bills](../artifacts/campaign27/eml.json) · [No-recomputation cut](campaign26_history.md#eml-arrival-cuts-and-exact-symbolic-simplification)

Retain the 16 inputs and all 16 Walsh outputs, including both returned values of any changed pair. An edit admits its fresh numeric value and separate signed owner simultaneously. The owner remains through the last signed update using that difference. Count both operands and newly allocated results on their common step. The previous cut of 37 with a single arrival assumed 16 disjoint output paths. We test a change of basis at two outputs and explicitly charge recomputation from the input values.

**Real identities and register reuse.** Let $E(x,y)=\exp(x)-\log y$, $X(x)=E(x,1)$, $L(s)=E(1,X(E(1,s)))$ and $H(x)=L(E(x,X(x)))$. Here $L(s)=\log s$ for $s>0$ and $\exp x-x\ge1$, so $H$ is real on the full real line. All other logarithm arguments are positive exponentials or one. Then
\[
 y+x=E(x,X(E(H(x),X(y)))),\qquad
 y-x=E(H(x),X(E(x,X(y)))).
\]
Computing $H(x)$ takes five gates, shared among uses of the same $x$. Either remaining update takes four. In particular use $d=\mathrm{old}-\mathrm{fresh}$ and add $-W_{kq}d$ on output $q$ when replacing input $k$. The old value can die at $X(\mathrm{old})$ while the fresh one stays through return. An uncompressed run of this graph takes $78n$ gates at peak 37 for $n$ arrivals.

**One recombination.** Let $W_{kq}$ be the Walsh signs, column 0 all positive. If all changed addresses have the same sign $s$ in column $j\ne0$, let $M=\{k:W_{kj}=s\}$. For original outputs $Y_0,Y_j$ compute
\[
 C=Y_0+sY_j-\sum_{k\in M}x_k=\sum_{k\in M}x_k.
\]
The graph consumes both old outputs, paying for the initial addition and eight subtractions before arrivals. Update $C$ in place of output zero and omit channel $j$. For each arrival the 15 updates share one $H(d)$. At the end take the sum $D$ of the eight unchanged complementary inputs. Return **both** $C+D$ and $s(C-D)$, using $D-C$ for negative $s$. This recomputes $D$ once and uses it twice. The signed contribution of every changed input reaches both outputs. No owner is released while its signed difference remains needed.

For a segment of $n$ edits the result costs $18+16n$ source operations and $162+74n$ lowered gates. The 18 includes nine initial, seven complementary and two final operations. The lowered graph reaches **36** at simultaneous arrival with no reliance on a separately delivered descriptor. All register identities are tracked by occurrence, with a returned set of 32 distinct roots. Each independently launched segment starts with 32 values and the unit, then $n$ fresh loads and $n$ separate owners. Consecutive segments can carry the returned values in place. If the constant is kept across returns it adds one slot at a boundary of size 32. The source verifier compares the coefficients of every original and fresh value at every output.

**Exact coverage of this menu.** A constant product of two distinct Walsh columns is needed on the edited addresses for this shared signed half. Every such product is a nontrivial Walsh character already represented by pairing with column zero. Enumerate these 15 choices for every contiguous segment and minimize the segment count by suffix recursion, keeping the number of minimizing plans with zero as the first channel. Of the 260 archived histories, **107 use one segment, 129 two and 24 three**. The first six-address failures require two. No width above eight can use one since the matching half has size eight. Width eight starting at zero uses $j=8,s=1$. The single-segment claim applies only when the sign test passes.

Across the earlier 16-patch stream, 60 edits use 18 segments and 60 one-at-a-time arrivals. Patch totals are **1,284 source and 7,356 lowered gates**, excluding initialization. Two width-eight histories need two segments. The earlier initialization choices and control schedules, including the 20 arrivals at cap 43 and the exact fixed-graph cuts, are recomputed. The new result starts with the stored Walsh values. It gives no cap-36 bound on cold initialization and no global lower bound on other exact recombinations.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Pascal, paths and signed closure.** At multiplicity one, pairing positions orients edges on the 24 permutations. One-erasure correction becomes a nonzero signed sum on every edge cut of a tree. The new path passes all 25 deletions for every equal content and for 330 bounded sorted contents. For XXVIII, transport the cut formula to the Catalan and signed closure graphs, where the orientation or the expected rank may fail on odd components. In reverse use their spanning trees and cycle controls to select alternate 23-row designs. Test all 25 determinants over two-level contents first, then all four gap parameters using exact determinants. An actual zero at integer content excludes a design. A mixed sign in a difference table only excludes that certificate.
2. **Hidden normalization, signed decisions and live state.** Two conditional bits suffice for the nonlinear response, whereas a single retained old coefficient allows every signed decision in the 77 histories. Giving that bit a price yields the exact 14, 6, 5 tradeoff on three histories. In XXVIII ask the same questions when the terminal coefficient arrives one deadline later. Use the pooled-response partition to propose groups of recipes before seeing the new coefficient and test their joint signed minimizers. In reverse use a signed conflict to force the choice of a second physical jet observation, with the original bit charged until its last branch. Distinguish any extra cost of a physical bit from the information bound. Repeat on the reset controller’s conflicting prefixes.
3. **Restoration, delayed answers and reliability.** The 195 triple conflicts admit an exact fixed-distance criterion, but 3,981 distinct adaptive prices improve over honest triplication. Move the one-wrong recurrence to delayed chart decisions, carrying separate clean and spent address sets at each owner. In reverse release only the chart identifier before the first action and delay the row predicate to the second. Price the same 1,890 histories and test a shared first action across owners. Keep the four binary words $000,011,101,110$ as a negative control for extending the triple criterion to larger obstructions. All pair distances are two yet no common received word lies within radius one.
4. **Ordered currents, phase and basing.** The cyclic strand sum gives 104 full Jones separations and 108 compatible order partitions. The commutator contrast disappears under a degree-three trace, even though a paid ordered current can still detect free reduction. Use the exact price windows to choose a second signed reading for ambiguous phase fibres, then test it against the same basing and stabilization controls. In reverse extend the cyclic Magnus comparison through degree four, where products of the degree-two commutator may survive. Demand agreement under legal free reductions and test the surviving scalar on the actual records at its full acquisition price. A trace that removes the needed signal or a reading depending on a forbidden base point fails the corresponding use.
5. **EML, Walsh and consumed stock.** Sharing a signed half between two output paths on a segment avoids the 37-slot obstruction. A signed factor merge at 31 instead fails because a second required occurrence is missing. In XXVIII allow one change of compressed Walsh pair without returning all 32 values in between. Charge the carried input combinations, arrivals and every output return. In reverse allow a second stock merge at 31 and apply the signed inventory test before enumerating schedules. Translate each surviving pair of equations to an explicit shared computation and test whether a temporary live collision invalidates it. Reuse an arithmetic identity only with both original signs and owners restored. The current single-merge result must still reproduce as a restriction.

## Reproduction

Run at repository root with Python, a C++20 compiler and GMP development headers for the faster determinant path. The Python determinant fallback is exact and slower. No search seed is needed to verify the two displayed bases.

~~~sh
for panel in jets witness marks packing pascal chiral stock eml
do
    python -B -m composition.campaign27 "$panel" --seconds "/tmp/$panel-27-seconds.json" > "/tmp/$panel-27.json"
    cmp "/tmp/$panel-27.json" "artifacts/campaign27/$panel.json"
done
python -B -m unittest -v test_composition27_history
python -B -m composition.frontier
~~~

The eleven tests include direct rational coefficients with signed lifts and additional degrees, posterior intersections, independent two-count minimization, a separate cap recursion for one wrong answer, literal word counts, the previous basis screen, exact native deletions, trace conjugacy, signed input inventories and gate-by-gate inclusive live intervals. The stopwatch files are deliberately separate from the reproducible reports.
