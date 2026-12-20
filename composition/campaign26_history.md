# Campaign XXVI · Repeated edits, ordered observations and retained outputs

20 December 2026 · [Assignment](campaign26_plan.md) · [Frozen choices](twentysix/protocol_history.md) · [Earlier proofs and controls](campaign25_history.md) · [Tests](../test_composition26_history.py)

One fixed set of **24 scalar pair measurements works for every unequal positive four-letter content** after ordering by the known multiplicities. On the equal family one marked reading needs just the first four hidden positions. A single binary observation resolves an entire nonlinear edit family, though bundling that bit with other questions can make reuse valuable. In the signed programs, moving the designated output earlier removes the stock obstruction at 32. In the EML patch a live-register cut rules out 37 by reordering alone. One exact identity then makes 37 attainable.

All prices below use the indicated observation or operation menu. The [archive](../artifacts/campaign26/) separates elapsed time from deterministic evidence. The unbounded results have arguments independent of the measurement sample.

## Jets under repeated edits and dilation

[Driver](twentysix/jets.py) · [Tables and counterexamples](../artifacts/campaign26/jets.json) · [Single-edit proof](campaign25_history.md#jets-and-the-first-incompatible-degree)

Fix $j=3^s$, $s\ge1$. The binary assertions also apply to any odd $j\ge3$. For $g=(6-aX)^j(6-bX)^j$ through degree $j$, let
\[
 c_i=\binom{j+i-1}{i},\qquad S_i=\sum_{h=0}^i c_h c_{i-h}a^h b^{i-h},\qquad
 E=E_p(a,b)=\max_{i\le j}(2j+i-v_p(S_i)).
\]
Write $F=p^E/g$, so $F_i=p^E S_i/6^{2j+i}$. The XXIV jump laws and XXV lower-digit stability apply to an arbitrary integer edit $x=(a,b)\mapsto x+p^k t$ with $t=(u,v)$ and $k\ge1$. In particular $E$ stays fixed. At the final degree the jump of the maximum is $s+1$ exactly for $3\nmid a+b$ at three and one exactly for odd $a+b$ at two. Otherwise the jump is zero.

**Whole changed digit.** Let $D_k(x,t)=(F(x+p^k t)-F(x))/p^{k-1}\pmod p$. The following formulas make the first failure composable.

* For $p=3$, $D_k$ vanishes unless $3\mid a+b$ and either $k=1$ or $3\nmid a$. In these cases $D_k=2^{-3j}(u+v)X^j$.
* For $p=2$ and odd $a+b$ it vanishes. For both odd, put $d=(j-1)/2$. The result is $(u+v)X^j$ if $d$ is even and $E=3j-1-v_2(c_d)$. Otherwise it vanishes.
* For both even at two, put $A=a/2,B=b/2$ and $H(A,B)=(1-AX)^{-j}(1-BX)^{-j}$. At $k=1$ the result is $H(A+u,B+v)-H(A,B)$. For $k\ge2$ it is
\[
 H(A,B)jX\left(\frac u{1-AX}+\frac v{1-BX}\right).
\]

Indeed XXV's coefficient estimates at three allow only the top coefficient to change. For opposite units the two top derivatives of $S_j/3^s$ are one modulo three. For nonunits at $k=1$ the top power of each divided endpoint reduces to that endpoint by Frobenius. The same unit $2^{-3j}$ remains in both cases. At two the odd-argument estimates there exclude every lower degree, and every binary unit reduces to one. In the even case $E=2j$ and the rescaled arguments change by $2^{k-1}t$. Expanding directly gives the first-precision formula and retaining the linear term thereafter gives the second. These formulas are for the absolute difference, including the factor $H$.

**Continuation.** At equal precision the sum of successive digits evaluated at their actual intermediate endpoints is exactly $D_k(x,\sum t_i)$ by telescoping. This matters at $k=1$ where a binary parity can flip. For example $a=b=0$, $u=v=1$ at two produces a first change in degree two, and the same edit again restores the entire first digit. At strictly increasing precisions the first changed vector persists modulo $p^k$ for every later continuation, since all subsequent changes have valuation at least $k$. A sign flip of $a$ is an admissible edit precisely when $p^k\mid 2a$ and contributes $u=-2a/p^k$. Simultaneous flips follow by the same substitution.

**Change of normalization.** Dilate both endpoints by $p^r$, $r\ge1$, and the precision to $k+r$. The new exponent is $2j$. Homogeneity gives an exact relation for the change in each normalized coefficient, including the inverse operation when endpoints are divisible,
\[
 \Delta F'_i=p^{ri-(E-2j)}\Delta F_i .
\]
An originally changed degree $i$ is still visible in the new last digit exactly when $ri-(E-2j)=r$. A smaller shift is impossible there by lower-digit stability. At three every dilated digit vanishes. At two the new first change is degree one for odd $u+v$, or degree two for odd $u,v$ with $r=1$ and odd $a+b$. Otherwise the new digit vanishes. Thus an old first degree one survives, degree two disappears, and an old binary top degree survives at that position only for $r=1$ and odd $c_d$. Dilation may make a previously invisible degree visible. For $(a,b)=(0,1)$ at two the original mixed-parity rule is stable, while dilation by two with $u=v=1$ gives degree two.

**Checks.** All XXV records are recomputed. On its 64 ordered pairs at each of $j=3,9,27$ and $k=1,2,4$, there are 456 changed binary digits of 2,304, including 256 affecting more than one coefficient, and 936 ternary changes of 5,184. Two individually nonzero changes at the same precision cancel completely 696 times at two and 2,808 times at three. In the binary sample dilation by two preserves 384 of the old first changed positions and exposes 1,056 formerly stable cases. At four these counts become 288 and 768. Of the congruent nontrivial sign choices including flips of zero, 104 of 867 change a binary digit and 21 of 210 a ternary digit. The archive retains increasing and signed three-level continuations, dilations through $r=3$ and additional odd binary sizes $5,7,15$.

## Witness for the nonlinear edit at every prefix

[Driver](twentysix/witness.py) · [Prefix fibre counts and examples](../artifacts/campaign26/witness.json)

Assume $j=3^s$, $s\ge1$. Let $A,B$ be the two derivative columns of $6^{3j}/g$ in degrees 1 through $j$, both divided by the **same positive integer gcd of all their entries**. At a prefix of length $h$ observe $(Au+Bv)_{1:h}\bmod 6^k$. For known integer $a,b$ the required answer is the matching prefix of
\[
 2^{E_2}3^{E_3}/g(a+6^ku,b+6^kv)\pmod {6^k}.
\]
The exponents refer to the unedited endpoints. The digits $u,v$ may be arbitrary integers or constrained by $u=v$.

**Exact criterion.** The extra observation $A_1u\bmod 6^k$ suffices for all endpoints, both digit laws, every positive precision and every prefix. Some extra information is necessary exactly when
\[
 k=1,\quad h\ge2,\quad a\equiv b\pmod4,\quad 2\mid a .
\]
In that case a single parity of $u$ suffices.

**Proof.** By the jet formulas the local answer changes only in the last digit, with amplitudes multiplied by $(6/p)^k$ and output multiplied by the other normalizer. These are units. Write the undivided columns as $6^{j-i}(\partial_a S_i,\partial_b S_i)$. A row attaining the minimum local valuation among all entries becomes a unit where that valuation is attained.

At three with both arguments divisible by three, $v_3(t c_t)=s$ for $1\le t\le j$ implies valuation at least $j-i+s+i-1$ for every entry. The first row attains this bound in both columns with equal entries. With opposite units the minimum is $s$ at degree $j$, where both derivatives divided by $3^s$ are one modulo three. Thus the relevant sum $u+v$ is known whenever the prefix can change. Outside those cases the answer is constant modulo $3^k$.

At two with odd arguments a change can occur only in degree $j$ in the stated odd-argument case. In that case the raw entries below $j$ have valuation at least $3j-E_2$ while both degree-$j$ entries have valuation $3j-E_2-1$. Indeed apply the changed-digit formula separately with unit coordinate edits and let $k$ increase. After dividing the change by $2^k$ the higher Taylor terms tend to zero in the local field, leaving the derivative with the same leading residue. Removing the normalizer gives precisely these bounds. The pooled top row therefore detects $u+v$ modulo two. For mixed parity the required answer is constant at two.

For even arguments all raw entries have valuation at least $j-1$ by homogeneity. The first row $j6^{j-1}$ attains it in both columns. Writing $a=2a', b=2b'$, the raw difference of the two second-row entries is $j(a-b)6^{j-2}$. If $a',b'$ differ in parity this gives an invertible binary two-row system after division. At prefix one the sum alone suffices. If $a',b'$ agree in parity, symmetry makes the two primitive columns equal modulo two at **every** degree. The jet formula at $k\ge2$ then depends only on the sum. At $k=1$ the first row of $Au$ supplies the missing parity. Necessity follows already from $(u,v)=(0,0)$ and $(3,3)$. Their pooled observations agree modulo six in every row, while the second target coefficient differs modulo two because both equal parities toggle. This also proves necessity with repeated digits.

The experiment replays all XXV tangent and pooled-prefix controls. It then tests all 144 residue pairs in $[0,11]^2$ plus six larger signed pairs at each of $j=3,9,27,81$ and $k=1,2,3,5$. It compares all 36 base-six edits and the repeated subfamily on every prefix. For each size and either law, precisely 21 of the 150 pairs require the observation at $k=1$ from prefix two. No higher-precision case does.

## Packing with a chart charge at every probe

[Driver and tree verifier](twentysix/packing.py) · [Exact recurrence](twentysix/packing.cpp) · [All 485 histories](../artifacts/campaign26/packing.json) · [Pair prices](../artifacts/campaign24/packing.json)

For each of XXV's 261 joint and 224 projected zero-regret failures, keep the 47 physical addresses and all 44 possible fourth losses $q$ after the triple $x,y,z$. With $C$ the frozen excess-price matrix, restoring $x$ first leaves three choices of second repair, with costs $C_{zq},C_{yq},C_{yz}$. The last one restores $q$ itself. Cycle the triple for the other six choices. Keep all pairs within $\epsilon$ of the minimum over nine. In **first** mode the fourth loss becomes public before the second choice. In **both** mode the policy must already specify the second action, with “restore the new loss” an available instruction. In each mode request one qualifying answer or the entire set of ties, including the tolerance when positive.

A probe trims a chart equality, a row-index bit or its complement to the remaining set $S$, giving $X$. Charge $|X|$ attachments, three identifier bits per distinct chart represented in $X$, and one answer. A positive branch must reset before any further useful question. A negative branch needs no reset because all future attachments can be restricted to $S\setminus X$. With $d$ questions and $r$ resets left, a common answer ends the search. Otherwise minimize
\[
 1+|X|+3\,\#\mathrm{charts}(X)
 +\max\{F(X,d-1,r-1),F(S\setminus X,d-1,r)\}
\]
over both orientations of each informative probe. A terminal positive child is free even when $r=0$. No nonconstant predicate can occur twice on a path, so 11 levels suffice. Taking the first depth attaining the unrestricted optimum breaks price ties. Replaying all trees in Python checks each action intersection, depth, peak cumulative fee, attachments and resets.

| Pricing | $\epsilon$ | Deadline | Answer | Impossible with 0 / 1 resets | Fresh max / sum | Full probes fail 1 erasure / 1 wrong |
|---|---:|---|---|---:|---:|---:|
| Joint | 0 | first | one | 11 / 0 | 47 / 4,904 | 55 / 174 |
| Joint | 0 | first | all | 236 / 2 | 56 / 12,993 | 261 / 261 |
| Joint | 0 | both | one | 156 / 0 | 55 / 11,272 | 261 / 261 |
| Joint | 0 | both | all | 250 / 2 | 56 / 13,395 | 261 / 261 |
| Joint | 63 | first | one | 10 / 0 | 47 / 4,740 | 49 / 168 |
| Joint | 63 | first | all | 236 / 2 | 56 / 12,993 | 261 / 261 |
| Joint | 63 | both | one | 155 / 0 | 55 / 11,255 | 261 / 261 |
| Joint | 63 | both | all | 250 / 2 | 56 / 13,395 | 261 / 261 |
| Projected | 0 | first | one | 0 / 0 | 21 / 3,154 | 22 / 102 |
| Projected | 0 | first | all | 224 / 33 | 54 / 11,591 | 224 / 224 |
| Projected | 0 | both | one | 170 / 0 | 54 / 10,332 | 224 / 224 |
| Projected | 0 | both | all | 224 / 34 | 57 / 11,703 | 224 / 224 |
| Projected | 63 | first | one | 0 / 0 | 21 / 357 | 0 / 10 |
| Projected | 63 | first | all | 154 / 4 | 53 / 10,795 | 224 / 224 |
| Projected | 63 | both | one | 59 / 0 | 51 / 5,386 | 131 / 134 |
| Projected | 63 | both | all | 224 / 8 | 54 / 11,588 | 224 / 224 |

Fresh means unlimited resets. The sums use the original zero-budget sample even at 63. Charging addresses increases the optimum depth over XXV's minimum-depth first-action trees in 63 joint and 14 projected cases at zero regret with fresh probes and a single answer. The independent [RDIC panel](../artifacts/campaign26/rdic.json) agrees on the two fresh joint first-action maxima and sums. A larger universe matters for the earlier deadline. Its all-triples sweep includes histories that permit an unobserved first action but still need probes to commit the second action.

**Reliability.** For the last column treat all eleven probes as fixed, once each. For every received transcript group all possible originating addresses and intersect the complete answer sets. An empty intersection proves failure even when every pair could be served. The first-action joint zero-regret sample has 159 minimal pairs and 195 minimal triples of distinct answer classes, counted per history. In both-action mode the joint sample has 1,954 pairs and no minimal triples, while the projected version still has two triples. These are counts of abstract minimal obstructions. Their simultaneous reachability at a received word is checked separately. For instance the binary words $000,011,101,110$ have pairwise intersecting radius-one balls with empty common intersection.

**Reverse transfer to the [search pilot](campaign26_search.md).** Keep its ten minimal bad triples, placing their eleven distinct mask names in sorted order on the 44 futures of the first joint history. This part is an embedding test. The placement maps synthetic pilot labels onto physical addresses. Use the first eleven positions or indices $\lfloor43j/10\rfloor$, $0\le j\le10$. Exhaust all 2,048 fixed panels with the cheaper orientation on the full address set and fresh probes. Exact, one-erasure and one-wrong prices are respectively **31, 72, infeasible** on the prefix and **23, 48, 101** on the spread placement. In the prefix case the full words 65, 513 and 833 are all within distance one of 577. This is a joint obstruction independent of which subpanel is priced.

## Pascal pair cells for every unequal positive content

[Driver](twentysix/pascal.py) · [Integer interpolation and schedule certificates](../artifacts/campaign26/pascal.json)

Let the four positive multiplicities be sorted, with $a$ copies of $m$ and $4-a$ copies of $m+h$, $m,h\ge1$ and $1\le a\le3$. A word belongs to one of 24 classes given by its order of first appearance. A scalar cell counts words in each class having a specified ordered pair of letters at two of the first four positions. Rows act on arbitrary class bills. With zero-based letters the cell code $4i+j$ requests $i$ at the earlier position and $j$ at the later one.

| Positions | Four cells |
|---|---|
| 01 | 12, 2, 11, 3 |
| 02 | 9, 2, 3, 8 |
| 03 | 11, 6, 12, 3 |
| 12 | 7, 12, 8, 13 |
| 13 | 13, 11, 7, 12 |
| 23 | 14, 2, 1, 11 |

**These same 24 rows recover every rational bill throughout all three families.** Pair each list with the complementary positions, entry by entry. Each of 12 epochs uses the four positions once. The schedule has 48 attachments, 44 repeat visits and 11 resets between epochs. These prices attain the rank lower bound for pair-only linear recovery with one touch per position per epoch. If labels are supplied unsorted, a known permutation brings them into this convention. The result uses that ordering.

**Reduction.** In class $\sigma$ set $n_i$ to the content of its $i$th letter, $S_i=\sum_{v\ge i}n_v$, $N=S_0$, and $C_\sigma$ the number of words in the class. Consider a four-symbol prefix whose first appearances follow the class. Suppose it contains $t$ distinct letters of multiplicities $b_i$. Its conditional probability equals
\[
 \frac{\prod_{i<t} n_i^{\underline{b_i}}}{N^{\underline4}}
 \prod_{i<t}\frac{S_i}{n_i}.
\]
Indeed the first factor samples the prefix without replacement. Among unseen letters the next first appearance is chosen proportionally to its remaining multiplicity, giving the second factor after dividing by the original class probability. Our cells all require distinct letters, so $t\ge2$. Remove the positive column factor $C_\sigma S_1/[(N-1)(N-2)(N-3)]$. Each admissible prefix contributes
\[
 \prod_{i=2}^{t-1}S_i\prod_{i<t}(n_i-1)^{\underline{b_i-1}}
\]
to the reduced cell, including zero when a letter is overdrawn. This is a polynomial of total degree at most two.

**Sign certificate.** The reduced determinant has total degree at most 48. Evaluate it exactly by fraction-free elimination at $m,h\ge1$, $m+h\le50$. The 1,225 mixed forward differences at $(1,1)$ are its coefficients in the basis $\binom{m-1}{i}\binom{h-1}{j}$, $i+j\le48$. The coefficient at $(0,0)$ is nonzero and the counts below exclude any sign change on the positive integer quadrant.

| Low multiplicities $a$ | Positive | Negative | Zero |
|---:|---:|---:|---:|
| 3 | 1,167 | 0 | 58 |
| 2 | 0 | 1,218 | 7 |
| 1 | 1,223 | 0 | 2 |

In the requested $a=3,h=1$ case the determinant is
\[
 2^{20}(m+1)(2m+1)^8m^{11}(4m-1)^4(2m-1)^{12}P(m-1)
\]
where the coefficients of $P$ in ascending order are
$108,2160,20634,122580,492217,1369031,2631538,3421142,2873608,1425600,341568,19040$.
All three factorizations at $h=1$ are verified at 49 values with degree at most 48.

The addresses are an exploratory discovery. XXV's balanced basis search at $a=3,m=h=1$ with permutation seed 278 reproduces them. The displayed certificate uses the addresses directly. Checks compare independent cell counts on the 13 old unequal examples and reconstruct all 38 signed bills on each. Signed widths are at most 38 bits there. The reduced polynomial is also evaluated against direct prefix sums at $(80,93)$ outside the interpolation grid. On the equal contents with $m=1,2,3$ these particular 24 cells have ranks 19, 23, 23.

**Post hoc extension to every unequal positive content.** The direct sorted convention has both determinant signs on three-value examples. For instance $(1,1,2,3)$ is negative and $(2,2,3,7)$ is positive. We tested fixed letter permutations to see whether a single chamber would remove the sign changes. Write the weakly increasing multiplicities as $s_0,s_1,s_2,s_3$ and label the four letters in order of multiplicities
\[
 (s_1,s_2,s_0,s_3).
\]
Choose any consistent ordering within ties. Under this single relabelling, the displayed **same 24 cells work for every unequal positive content**, including ties. No knowledge of the class bill is needed to choose the labels.

For a reproducible finite proof put $x=s_0-1$, $y=s_1-s_0$, $z=s_2-s_1$, $w=s_3-s_2$. Use the previous reduction with these four nonnegative variables. The matrix entries still have total degree at most two and are determined by their values on the 15 tuples of total at most two. Apply fraction-free determinant elimination to all $\binom{52}{4}=270{,}725$ nonnegative tuples of total at most 48. Take forward differences starting at zero separately along each of the four axes, truncating each line to the remaining degree. The result is the complete expansion of the determinant in products of binomial polynomials. Of the 270,725 coefficients, **269,559 are positive and 1,166 zero**. In particular the coefficients of $\binom y1,\binom z1,\binom w1$ are
\[
 158561429460646625280000,\qquad
 150813793533767712768,\qquad
 120367356051456.
\]
All pure $x$ coefficients vanish. Thus the determinant vanishes on the equal family and is strictly positive at every other nonnegative integer tuple. The archive's `unified.profile` gives the number, minimum, maximum, zero count and sum of coefficients at each total degree. The [GMP accelerator](twentysix/pascal.cpp) uses bounded integer matrix entries and arbitrary precision for elimination. A pure Python path evaluates the same recurrence. Independent direct prefix checks include $(x,y,z,w)=(52,59,61,73)$ beyond the grid, all 13 earlier unequal contents relabelled and all 38 bills. The result leaves the price of an **unknown** letter order or an unlabeled multiplicity vector open.

## Chiral ordered readings and a single reset

[Driver](twentysix/chiral.py) · [Position scans, ordered controls and schedules](../artifacts/campaign26/chiral.json) · [XXV cofactor and full-word formulas](campaign25_history.md)

This is the finite ordered commutator model. Use $J=\operatorname{diag}(1,1,0)$, $L=E_{22}$, $R=E_{22}+E_{12}$, $U=J+D$ with $D=D_{\pm}=\pm E_{11}+E_{23}$. For a hidden word, take an ordered subsequence, insert $D$ after $p$ selected positions, bracket from the left and read entry $(1,3)$. Charge one attachment for each selected hidden position and one for the inserted operator. Compare sums over even and odd first-appearance order at equal letter multiplicity $m$.

**A universal reading costs five.** Any subsequence of at most two positions leaves two unobserved letters whose transposition reverses sign. Three observations with a repetition do the same. With three distinct labels observed at any three positions, the signed completion count is a constant times the sign of their ordering followed by the remaining letter. This follows by simultaneously relabelling the entire completion. For both signs of $D$ the corresponding alternating sum of the three-position bracket vanishes as an entire matrix for every marker position, as checked by the 24 permutations. With no marker, four positions still fail at $m=1$ by Jacobi. Hence a universal nonzero gap needs at least five attachments in this menu.

Take the first four hidden positions. With three distinct labels the number of completions of a fixed prefix in the indicated order is $H(m-1)/m$ and with four it is $H$, where
\[
 H=\frac{(4m-4)!}{((m-1)!)^4}.
\]
The three-letter term is zero at one. Thus the even-minus-odd gap is $H[c_3(m-1)/m+c_4]$. The coefficients below result by summing the ordered brackets over restricted-growth prefixes and the 24 assignments. They are checked against literal full-word sums at $m=1,2$.

| Insertion $p$ | $D_-$ pair $(c_3,c_4)$ | $D_+$ pair |
|---|---:|---:|
| absent | $(4,0)$ | $(12,0)$ |
| 0 | $(-2,1)$ | $(8,-1)$ |
| 1 | $(2,-1)$ | $(-8,1)$ |
| 2 | $(4,-2)$ | $(-16,2)$ |
| 3 or 4 | $(4,0)$ | $(-16,0)$ |

The signed prefix reading at position zero fails at two even though its full-word control works. With $D_+$ at position two the gap is **$-2H(7m-8)/m$**, never zero for positive integers. Recomputing XXV's 23-row cofactor polynomial preserves its sign and the alternating kernel. This five-attachment current therefore completes the very same 23 pair rows for the entire equal family. We reconstruct the 38 signed bills at $m=1,2,3,4$ and separately rescan the marker on the entire word through six, checking the earlier full-word signed formula.

**Coupling to held information.** Keep two missing interior labels out of six. With $h$ omissions seen in the current epoch, the ordinary reading is $V_h\in(8352,5568,3712)$. Add $\alpha$ times the chosen phase total at exactly one question, with $\alpha=1,1856,2784,4640$. A held phase bit alone previously gave adaptive seven versus fixed nine attachments at the minimum four questions with one reset. The old lower bounds for the interior problem are six and eight after granting that bit for free. Each possible interior state must still obtain a phase-sensitive reading. Before its first such reading both phases can follow the same transcript. For the one-use current this adds five inevitable attachments.

The new absolute phase gap is 2 at one, 144 at two, and at least 21,840 from three on, since $H$ and $7-8/m$ increase. At the specified scales it never equals any difference among the three interior readings. Thus one can recover both the interior reading and the phase at that question and execute the original unit-scale trees. This proves sharp **11 adaptive versus 13 fixed** for all $m$ in the one-use model. A separate disclosure would use an extra question. The driver validates every path through $m=4$, including all answer widths and prior aliases.

**Transfer to Jones decisions.** Keep the two 461- and 431-record examples, the latter with counts $(3,92,24,0,36,16,0,94,34,4)$ before inserting one extra 32 per side. The [order optimization](twentyfive/representations.py) gives zero pooled excess before insertion and positive excess after it under both laws. At 431 the excesses are 43,318 and 301. Read each record by its low eight mask bits in increasing position order. Uniformly encode zero and one by any distinct ordered pair of the four letters, summing the resulting scalar over records. Proper subsets are blind to even versus odd because the omitted bit pairs the parity classes. The common counts do not affect that gap. Without the insertion of $D$, multilinearity reduces the parity difference on all eight slots to a bracket of eight identical differences, which vanishes.

Among $2\cdot12\cdot10=240$ full probes per example, 12 separate phase and four distinguish all four combinations of phase and insertion. Use $D_+$ first with $R,U$ for zero and one. Before and after the edit, in even and odd order, the readings are $(627,1203,628,1204)$ at 431 and $(671,1247,672,1248)$ at 461. The 12 sums with the interior readings are distinct in either case. Holding the full ordered scalar for one question and charging all nine attachments gives **15 versus 17** at four questions and one reset, verified on all 60 combinations in each example. The phase lower bound applies even to a decoder asking only for one minimizing order after the insertion, since a strict pooled excess excludes a shared minimizer. These aggregate measurements use the specified low-bit encoding. Constructing the records carries a separate cost.

**Descent control.** For the three-strand ordered examples encode $x,y,x^{-1},y^{-1}$ by $J,L,R,U$ respectively. Read $xyx^{-1}y^{-1}$ and the two supplied conjugate words with signed index lists $(2,-2,-1,-2,1,2)$ and $(1,-2,-1,-1,1,2)$. With $D_+$ first the scalar values are $2,0,0$ before and after free reduction. The controls $xy$ and $yx$ both give zero at every insertion with either sign. This ordered statistic loses basing invariance. In particular it cannot serve directly as a closure invariant. See also the [knot calculations](../artifacts/campaign26/knots.json).

## Stock with both inverse services and no other repeated equation

[Driver](twentysix/stock.py) · [Literal operations and provenance](../artifacts/campaign26/stock.json) · [Original split bounds](campaign24_history.md)

Retain trial `dc56932e`, the 25 initial terms, 17 available sources, sealed terms, selector and designated ownership. In the signed one-axis splitting grammar write $P\leftrightarrow Y+Q$ for the two required services, $Y\to A+G$ for the designated operation, $G$ its protected result and $Z$ the R2 witness. Permit a single merge whose output is surplus, unused and distinct from $Z$. Canonicalize signed factors up to legitimate sign movements. To identify an algebraic equation put all terms on one side and take the smaller sorted signed triple up to global reversal. The two fixed inverse services are the sole exemption from uniqueness.

**Peak 32 is attainable.** The new step is to finish the designated operation before the last ordinary split. That releases its other result $A$ for a fresh surplus join. One of the four witnesses has the following literal digest prefixes. Here $Y=$ `c056b44e`, $Q=$ `df69b5f6`, $P=$ `274745f3` and $Z=$ `476dcea0`.

| Step | Consumed | Produced | Live |
|---:|---|---|---:|
| 0 | `e734ab0f` | `6e3b31c7`, `8601bb85` | 26 |
| 1 | `6e3b31c7` | `d9afacf8`, `21417a0d` | 27 |
| 2 | `21417a0d` | `2b803b54`, `064ed5a1` | 28 |
| 3 | `2b803b54` | `5f575d68`, `53a7fda2` | 29 |
| 4 | `53a7fda2` | $Y$, `1061686e` | 30 |
| 5 | `1061686e` | $Q$, `a607ec0b` | 31 |
| 6 | $Y,Q$ | $P$ | 30 |
| 7 | $P$ | $Y,Q$ | 31 |
| 8 | $Y$ | $A=$ `4bf9aba0`, $G=$ `d6029da8` | 32 |
| 9 | $A$, `5f575d68` | `55001b50` | 31 |
| 10 | `064ed5a1` | $Z$, `c3549fd8` | 32 |

The archived schedules give the two output slots of each producer and the exact source occurrence of every consumption. They check the integer tensor identities, all guard conditions, live columns, hydration and selector. The input $Y$ at step 8 is the one returned by step 7. The consumed $A$ at step 9 leaves $G$ held.

**What was enumerated.** Reconstruct the 31- and 33-slot controls and the 80 older terminal merges. Enumerate the 28 shortest ordinary split sets for leaves $Y,Z,P$ and 188 for $Y,Z,Q$ by XXV's three-axis fork recurrence. Only 48 of the latter and none of the former pass equation uniqueness. Across the 216 sets generate 2,214 possible joins of available literals, 202 surviving uniqueness. Search every legal ordering by the subset of consumed operations and actual live inventory. There are 41,612 memoized states and four clean solutions, each with reverse, forward, designated, merge in that order. This search explicitly permits the designated operation to move. As a separate test, replace a split $u\to v+r$ by $u+(-r)\to v$ and an extra split $w\to(-r)+(w+r)$ paid from a free surplus. All 36 distinct candidate families fail. This last test covers only one type of consumed merge.

**Lower bound for an unused surplus output, including an early designated step.** Peak 31 would allow at most six ordinary splits by net size. Erase the merge from the ancestry of required occurrences. The controls give individual costs four for $P,Y,Q,Z$. Ordinary $P,Z$ require at least six, $Y,Z$ and $Y,Q$ at least five. Both ordinary triples $Y,Z,P$ and $Y,Z,Q$ cost at least seven. These are relaxed lower bounds before imposing ownership. Distances from $P,Y,Q,A$ to $Z$ are $4,3,3,2$, and from $A$ to $P,Y,Q$ are $2,1,3$.

* If the ancestry of $Z$ contains a special operation, that last special ancestor must be the designated step. Otherwise the first special costs at least four and the final path to $Z$ at least three. A designated ancestor uses the remaining two splits exactly. Reverse cannot be first, as $Y,Q$ already cost five. If the designated step is first, a second ordinary $P$ or $Q$ alongside $Y$ would exceed four splits. The final path from $A$ cannot supply $Q$, and $P$ would have to be a sibling of $Z$, excluded by their different supports on multiple axes. If forward is first, reverse still needs $Y$ after the designated step. There is no extra ordinary $Y$ alongside $P$ at four splits. Returning $Y$ from $A$ in one split repeats the designated equation, and $Y,Z$ cannot be siblings at the second split.
* With ordinary $Z$, reverse first needs the ordinary triple $Y,Q,Z$. Forward first requires ordinary $P,Z$ and uses the entire budget. Its one output $Y$ cannot feed both remaining special operations. A designated first step requires ordinary $Y,Z$. The one remaining split from $A$ cannot supply $P$ or $Q$, and either as an additional ordinary leaf would force a triple.

**If the designated step is required last**, 32 also fails under these uniqueness and surplus rules. Now seven ordinary splits are available. For service-derived $Z$, reverse first costs at least five and then at least three further splits. Forward first needs four. The only possible remaining path spends three splits from $C=Y$ or $Q$ to $Z$ before reverse, since $P$ is four away. The path must restore the consumed $C$ for reverse. Restoring it at the first split would require zero, at the second repeats the preceding equation, and at the third makes $C,Z$ siblings. All are excluded. For ordinary $Z$, reverse first needs the $Y,Q,Z$ triple. Forward first already needs ordinary $P,Z$, leaving at most one split outside that ancestry. One additional $Y$ must be available for reverse or the designated step. Splitting $P$ to produce $Y$ repeats the service and $Q-Y$ is illegal. Thus this $Y$ is ordinary as well. The exhausted seven-split triples cover both cases. These exclusions leave arbitrary **consumed** merge outputs open.

## Marks and the price of retaining the incompatible digit

[Driver and signing audit](twentysix/marks.py) · [Decision search](twentysix/marks.cpp) · [Histories, trees and signed minimizers](../artifacts/campaign26/marks.json)

Select all 2,201 XXV equal-price conflicts with disjoint optimal replacements, keeping every case, panel, outside label value, candidate identity, digit pair and toggle deadline. The 63 distinct colliding digit pairs occur in the first-precision binary exception proved above. For each realized orientation read the actual **degree-two target coefficient modulo two**, encodable as one label. Retain the first two target coefficients and an endpoint witness for that orientation. Thus the comparison is among 719 histories and 1,042 realized orientations, reduced to 221 distinct games with as many as 162 states. The latter counts give each distinct game the same solution wherever it recurs. Totals below count each realized orientation once.

**Decision.** The observer knows which two digit pairs are possible and the public panel information. The hidden state is the current candidate mask and which of the two edits occurred. Before supplying the first replacement, learn enough to give a minimum-price signed replacement and price at both deadlines. The first digit toggles one of the first six askable labels, the second toggles another or restores the first one. Each question counts ones on any subset of current askable labels, optionally including the coefficient bit as one more label. Touching a label twice needs a reset. Compare asking for the bit alone first, including it in at most one count, and allowing it in a fresh count after reset. The last policy models a physically retained label. The bit value is hidden when it occurs inside a pooled count.

**Exact recursion.** At each deadline collect all sets of states accepting a common minimum-price signed recipe, with infeasibility as its own reply. Intersect the two lists and retain maximal sets. A cell can terminate exactly when it lies inside one of these sets. Recursively split by the count on each nonempty subset of changing labels, retaining the current cell, already used labels, questions left, resets left and bit availability. A constant label adds a known offset, so deleting it cannot hurt. Postponing a reset to the first overlap is sufficient, since moving it later across disjoint questions leaves at least as many labels usable. When no reset remains, any fibre equal on the still readable labels must itself admit a common reply.

Giving away the bit lets the two projections use separate trees. Write $d$ for the larger minimum depth. Every mixed tree induces such a tree on each projection by removing fixed offsets. The dedicated bit followed by the two optimal trees costs $d+1$. Thus only depth $d$ needs to be tested for each mixed policy. Repeating the projection bound at intermediate cells and checking forced fibres prunes the recursion. The search examined 3,451,091,574 count masks across 49,285,240 memoized states. The Python verifier replays every returned tree, intersects actual optimizing sets at every leaf and checks signed coefficient identities. It recomputes all 24 impossible supports too.

| Resets | Sum of depths, dedicated / once / reusable | Maximum depths in same order | Reuse saves over once | Reuse saves over dedicated |
|---:|---:|---:|---:|---:|
| 0 | 2,733 / 2,275 / 2,275 | 6 / 5 / 5 | 0 | 458 |
| 1 | 2,697 / 2,094 / 2,035 | 5 / 5 / 4 | 59 | 662 |
| 2 | 2,675 / 2,092 / 2,015 | 4 / 4 / 4 | 77 | 660 |

For target 1,118,792, panel zero with outside value zero, take $(a,b,j)=(0,0,3)$ and edits $(0,2)$ or $(5,3)$. Their first two target coefficients are $(0,0)$ and $(0,3)$ modulo six. At the second toggle nine candidates give equal-price conflicts. With two resets, the 136-state game takes four questions dedicated or once, **three** with reuse. In `reports[3]` the mixed root is mask 929, including bit 512. The tree has a peak of 16 attachments and up to three bit touches. The dedicated solution uses 12 attachments. Globally, summing worst attachments of the exhibited trees across orientations at two resets gives 4,260 dedicated, 4,444 once and 5,656 reusable. These attachment totals are audited witnesses at minimum depth. Their own minimization is open. An equal-value bit on all 2,201 conflicts, or a price alone, would still leave a pair of indistinguishable states with no common minimizer.

## EML arrival cuts and exact symbolic simplification

[Driver](twentysix/eml.py) · [Schedules, two full graphs and billing](../artifacts/campaign26/eml.json) · [Earlier seed and width controls](campaign25_history.md#eml-signed-seed-lifetimes-and-edited-state)

Retain the 16 old inputs and 16 output channels. At each replacement keep the new value for return, and keep a separate signed owner through the last signed update using that difference. Releasing old values and allocating results use inclusive live intervals. A constant costs one register. The computations charge symbolic lowered gates, with exact source arithmetic and no approximate exponential evaluation.

Let $E(u,v)=\exp(u)-\log v$, $X(x)=E(x,1)$, $L(s)=E(1,X(E(1,s)))$ and $G(x)=E(L(X(x)),X(x))$. For $s>0$, $L(s)=\log s$ exactly. The lowered graph for a difference uses separate $G$ forks on its operands. On each fresh input $x$, replace $L(X(x))$ by $x$. This removes exactly three gates per arrival and one live register at the fork. The alias is valid for every real $x$.

**Any topological ordering of these fixed shared graphs, without recomputation**, has peak at least $36+2k$ before the alias and $35+2k$ after it, for a block of $k$ new values and owners arriving together. Consider the first freshly computed $G(x)$ among that block.

* Sixteen paths carry the original outputs to the updated roots. They stay disjoint because each root depends on its own old output and no other. Each must still have a live value.
* Each of the 16 input channels contributes an old value or an old-only intermediate until its difference consumes that branch. A processed channel instead retains its new value. The current channel and every other member of the block still have an old-only path to the difference, which cannot complete before their own $G$. No path here merges with an output path before its difference. The driver checks these dependencies on the graphs.
* All $2k$ new values and owners are present. So is the unit constant, used again downstream of the fork. The new-only registers $X(x)$, $L(X(x))$ and the just allocated $G(x)$ are simultaneous. The alias reuses the already counted fresh $x$ for the middle one.

The count gives $32+2k+1+3$ and $32+2k+1+2$. Other work in flight can only add to it. To attain the bounds, prepare the negative old branch first, produce the new difference, update positive outputs together, then prepare the negative difference before processing the negative outputs. Replay all 260 histories, comprising every cyclic start at widths 1 through 16 plus the four additional stream histories. For each history verify every possible contiguous block against the measured inclusive curve. All fit the formulas exactly. The original source fits $33+2k$. The old order alone at width eight starting at zero gives 38 whether or not the alias is applied. Reordering alone gives 38. Both together give 37 and lower the gate bill from 1,662 to 1,638.

| Shared cap | Source gates | Lowered gates | Patch arrivals | Patch labels | Source patch loads |
|---:|---:|---:|---:|---:|---:|
| 37 | 1,260 | 16,367 | 60 | 60 | 376 |
| 38 | 1,260 | 16,327 | 60 | 60 | 376 |
| 43 | 1,259 | 16,167 | 20 | 60 | 376 |

Gate totals include initialization with the prior direct menu. Each patch beats a fresh run in both gate counts on this stream. Contiguous arrival blocks can hold at most one, one and four edits respectively. The alias and reordering therefore save eight arrivals over the 28-block cap-43 control, with cuts at 4 and 8 instead of 2, 5 and 8 on a width-eight edit. The driver recomputes the signed seed controls including both 20-slot schedules. These cut bounds apply to the specified dependencies and ownership rules. Other exact simplifications or recomputation may change them.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Pascal, chiral and recovery after erasure.** In the four-variable calculation, a single permutation removes every sign conflict throughout the unequal family. Equality is a genuine rank loss, and the same 24 rows fall to 19 at multiplicity one. Feed the 23 equal-family pair rows and the five-attachment marked current into the unequal determinant calculation. Seek one common 24-reading basis across the equality boundary, then a 25th reading keeping rank after every one-erasure choice, as in the [knot panel](../artifacts/campaign26/knots.json). In reverse take a first failed deletion, express the invisible class bill explicitly, and test which marker positions recover it at minimum charge. A positive determinant with an untested tie stratum or just one successful deletion fails the uniform claim.
2. **Chiral, Jones and basing.** Four full probes recover both the parity class and the inserted record on the 431 and 461 witnesses. Their phase information is invisible to every proper subset. The commutator reading changes under both conjugations, while the [Magnus comparison](../artifacts/campaign26/knots.json) first changes at degrees two and three on those same words. Test cyclic summation and averaging over the relevant strand permutations of the marked histories, starting with the degree-two and degree-three terms. In reverse feed the surviving probes into the [Jones interval](../artifacts/campaign26/representations.json) and test every candidate for a hidden insertion under both price laws. Require legal basing and stabilization checks separately. A surviving scalar that admits incompatible minimizing decisions in one fibre is insufficient.
3. **Jets, witness and protected marks.** One extra binary residue resolves the nonlinear problem for all prefixes. As a pooled count label it still benefits from reuse in 77 two-reset histories. Dilation erases all ternary changes while exposing 1,056 formerly stable binary cases on the original test. Take each of the 77 strict examples through one more endpoint edit, allowing an unknown choice between same-precision correction, an increasing digit and dilation. Price the smallest distinguishing prefix when the next normalization is hidden. In reverse impose the actual signed optimizer intersections on the jet equivalence classes and compute a minimum-attachment tree at each attainable depth. Reject any policy merging two states that disagree after a legal continuation, even if both current prices and current coefficients match.
4. **Packing, search and RDIC.** The physical first-action sample has 195 joint triple obstructions at zero regret. The first history already has a possible wrong transcript shared by three addresses with pairwise-compatible answers. Committing both restorations makes all 261 joint histories fail even the full one-erasure panel. Begin with the [113 unchanged 40-row supports](../artifacts/campaign26/rdic.json) and allow repeated fresh questions. Minimize worst fee under one erased or corrupted answer, keeping both deadlines and a lower bound from every simultaneous obstruction. In reverse apply the winning question sequences to the changed profiles repaired by a single-row swap. A successful answer decoder on an unchanged support does not certify feasibility on the changed support.
5. **Stock, EML and signed program scheduling.** In the 32-slot stock execution a required output can arrive early, releasing its sibling for a fresh merge. In the 37-slot EML program an exact identity removes one simultaneous register at a forced fork. Search every consumed merge at stock cap 31 by first fixing its two incoming paths and the first downstream service. Apply the EML path cut to their unmerged live occurrences before assigning surplus. In reverse allow a fresh EML value to serve two uses through a single exact recombination, seeking cap 36 with the owner and returned value still charged. Check every signed source column and old-output dependency. A cut using a shared path twice or a schedule dropping the last returned value invalidates the comparison.

## Reproduction

Run at repository root with the archived prerequisites through XXV and `artifacts/campaign26/retention_pilot.json` available. The marks and packing panels compile temporary C++20 programs. Pascal uses the optional GMP accelerator when available, falling back to the same exact determinant method in Python. Its full grid can be considerably slower without GMP.

```sh
checkdir=$(mktemp -d)
for panel in jets witness packing pascal chiral stock marks eml
do
    python -B -m composition.campaign26 "$panel" --seconds "$checkdir/$panel-seconds.json" > "$checkdir/$panel.json" || exit 1
    cmp "$checkdir/$panel.json" "artifacts/campaign26/$panel.json" || exit 1
done
python -B -m unittest -v test_composition26_history
python -B -m composition.frontier
```

All eight deterministic reports were generated twice and compared byte for byte, including the complete stock setup, adaptive count search and four-variable interpolation. The nine tests include fresh signed amplitudes and higher jet degrees, independent physical price recursion, a direct two-count exclusion for the one-use bit, literal small word counts, a pure Python four-variable interpolation check through total degree five, signed occurrence lineage and live intervals derived from both full width-eight graphs. Stopwatch values belong to the separate `-seconds.json` files.
