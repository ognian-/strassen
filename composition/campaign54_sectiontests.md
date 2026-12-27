# Assessment during LIV · What should a comparison measure?

[Source audit and recommendations](campaign54_cohomology.md) · [Branch recovery](campaign54_branches.md) · [Forest checker](liv_pilot/forestprobe.py) · [Other checks](liv_pilot/descent.py) · [Recorded strategies](../artifacts/campaign54_pilot/descent.json)

## Forests with measured increases

[Manuscript I, §13.9, pp. 108–112](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-I-Construction-and-Riemann-Roch-December-25-2026/paper.pdf#page=108) already gives the matching sum. It also recovers the labelled forest, energies, adjusted widths and normalization from a wide positive base, all single increases and all pairs. These are source results. The new questions here are the cost of one omitted calibration and of an unreliable group test.

For clarity let $M$ have adjusted widths $w_i$ on the diagonal and entries $\sqrt{E_{ij}}\ge0$ off it. In a forest every permutation that contributes to the determinant consists of fixed points and disjoint transpositions. Hence
\[
 m(G)=\sum_{F\text{ matching}}(-1)^{|F|}
       \prod_{ij\in F}E_{ij}\prod_{v\notin V(F)}w_v=\det M.
\]
At a leaf $i$ adjacent to $j$ the recurrence is $w_i m(G-i)-E_{ij}m(G-i-j)$. The code compares permutation expansion with independent matching recursion on all 339 labelled forests of sizes one through five with specified signed widths. On a triangle with widths zero and off-diagonal entries $2,3,5$, the matching sum is zero and the determinant is 60. The manuscript proves that on a simple cycle the difference between the Euler characteristic and the normalized matching sum is independent of the unary data. It explicitly leaves the constant unknown even for a triangle. Thus these numbers cannot decide that question. A useful next test is a cycle with a zero-width pendant leaf that breaks the cycle after the paired deletion, one of the source's computable controls.

In what follows take the formal class of **positive definite** forest matrices and a positive scalar $\lambda$. Measure
\[
 L_S=\lambda\det(M+\operatorname{diag}\mathbf1_S),
 \quad L=L_\varnothing,\quad C=M^{-1}.
\]
Interpretation as section lengths would additionally require a realized twist and sufficient vanishing for the base and increases. The necessary lower bounds below use the full matrix class. No realization theorem for arbitrary positive definite matrices is being imported.

### The value of knowing the normalization

Suppose $L,L_i$ are reliable and only individual pair increases are available. Then $C_{ii}=L_i/L-1$, and
\[
 C_{ij}^2=(1+C_{ii})(1+C_{jj})-L_{ij}/L.
\]
A bipartition signs $M$ into a matrix with nonpositive off-diagonal entries. Its inverse is entrywise nonnegative. For example scale by its largest eigenvalue and sum the resulting nonnegative Neumann series. Thus the entrywise absolute value $|C|$ is positive definite with inverse having nonpositive off-diagonals. Its inverse determines $M$ by absolute values. This step uses the forest or at least bipartite hypothesis.

For $n\ge2$ the sharp worst-case numbers of pair tests, even adaptively, are
\[
 \binom n2 \quad(\lambda\text{ unknown}),\qquad
 \binom n2-1\quad(\lambda\text{ given}).
\]
When $\lambda$ is known we have $\det|C|=\lambda/L$. Leave one pair $ij$ unread. Vary that symmetric entry $t$ in $|C|$. The positive definite domain is an interval. The log determinant is strictly concave there since for the nonzero symmetric variation $H$ its second derivative is $-\operatorname{tr}((|C|^{-1/2}H|C|^{-1/2})^2)$. At every admissible completion its first derivative $2(|C|^{-1})_{ij}$ is nonpositive. Two such completions cannot have the same determinant. This gives recovery with one fewer pair.

For necessity take $C$ with diagonal one and a single off-diagonal pair $-\rho$, $0<\rho<1$. Every location has the same determinant and only its pair test differs. Eliminating locations takes all but one in the worst case. For unknown $\lambda$ the identity matrix can mimic the initial readings as well, by choosing $\lambda=L\det C$ for each candidate. Until the last query there is an indistinguishable pair. This qualification matters because the normalization in I, Theorem 2.8 is fixed, while the general frame in Theorem 13.17 allows a scalar.

### Six axes and one false reply

Allow an increase on any set $S$ and retain the bit
\[
 L_S/L < \prod_{i\in S}(1+C_{ii}).
\]
Assume the earlier single measurements and base are correct, promise at most one edge, and allow at most one false reply in the subsequent bits. The bit is one exactly when $S$ contains the edge. For the concrete model $C_{ii}=1,\rho=3/5$, the checker verifies this on all 64 choices by integer determinants. Only the bits are charged. Repetitions are permitted. With more edges a strict deficit can also come from a nonzero inverse entry along a path. Thus the one-edge qualification is essential.

**Eight adaptive or nine fixed questions are necessary and sufficient.** The same prices apply if one edge is promised and the empty case is removed.

For eight adaptive, let $U,V$ be the disjoint sets of candidates requiring zero or exactly one previous false reply. For a yes set $Q$ the update after a positive reply is
\[
 U'=U\cap Q,\qquad V'=(V\cap Q)\cup(U\setminus Q).
\]
Use the complement for a negative reply. With $t$ questions remaining, $(t+1)|U|+|V|\le2^t$ is necessary by disjoint transcripts. For seven questions on 16 candidates a perfect first split would require eight edges inside $S$. No clique on at most six vertices has eight edges. With 15 candidates the first split would require seven or eight, also impossible. The archived table gives 91 reachable states where a question is needed for the eight-question solution. A second implementation recomputes disagreement counts from the history and replays all 144 candidate and error schedules. The ninth schedule per candidate is truthful. Errors scheduled after an early stop have no effect.

For a fixed panel, the answer words for distinct edges need Hamming distance at least three. A vertex must occur in at least six tests. Indeed its five incident edges would otherwise give five words of length five after padding. Appending parity gives distance at least four on six bits, demanding at least $4\binom52=40$ disagreements in total, whereas each bit contributes at most six. Thus at least 36 vertex occurrences are necessary. Also the 60 unordered pairs of incident edges require 180 disagreements. A question of size $k$ supplies $k$ occurrences and $k(k-1)(6-k)$ such disagreements, with
\[
 4k+k(k-1)(6-k)\le40.
\]
Eight questions can supply only 320 weighted units against a demand of $4\cdot36+180=324$.

Take the nine complements of the edges of a labelled $K_{3,3}$. An edge occurs in three or four tests, distinguishing it from no edge. For incident edges $xy,xz$, the distance is $6-2a_{yz}-a_{xy}-a_{xz}$ with $a$ the bipartite adjacency. This is at least three by triangle-freeness. Disjoint edges occur together in at most one test, giving distance at least four. The checker verifies disjoint radius-one neighborhoods.

## Equal lengths in different coefficient categories

### A map and its attachment

Over $R=\mathbb Q[t]_{(t)}$ put $R\xrightarrow{t^2}R$ in degrees zero and one. The kernel is zero, the cokernel has length two, the determinant has valuation two and the Euler length is $-2$. Stabilize by an identity if equal matrix sizes are wanted. Compare with $\operatorname{diag}(t,t)$. It has the same total length and determinant valuation. Reduction modulo $t^m$ gives kernel and cokernel lengths $\min(m,2)$ for the first map and $2\min(m,1)$ for the second. Already $m=1$ distinguishes them. Both become invertible over the fraction field, and completion preserves both elementary-divisor lists. Replacing a specified map by its cokernel alone can forget the attaching maps, as in [Theory 115](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-115.md). The sign of this Euler length belongs to the displayed degree convention.

[Manuscript II, §52.3](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=347) has a stronger inverse reading. The second difference $2h_j(m)-h_j(m-1)-h_j(m+1)$ counts the combined multiplicities at exponent $m$ in degrees $j$ **and** $j+1$. The adjacent torsion comes from the kernel term in Theorem 52.6. Alternating from the known bottom separates them. A finite list of precisions needs an independent exponent bound for full recovery. Applying the single-module formula without checking the adjacent degree would overcount. In our ordinary branch example the second differences of the loss $nN-h_n$ give the elementary divisors directly.

### Every subset of four arrows can agree

Let $R_N=\mathbb F_3[s]/s^N$ and consider four labelled maps $R_N^2\to R_N$ with rows
\[
 (1,0),\quad (0,1),\quad (1,1),\quad (1,u)
\]
where $u=1+s$ or $1+s+s^2$. All singleton maps are onto. Every pair contains a unit minor except the last pair, whose determinant generates $(s)$ in both cases. Every larger subset has a unit minor. Thus all subset ranks, elementary divisors and kernel lengths agree at **every** precision. The checker enumerates all domain vectors for $1\le N\le4$.

An isomorphism of labelled diagrams can act independently by units at the four targets. But preserving the first two lines forces the common source change to be diagonal and the third forces it to be scalar. The fourth therefore requires the same $u$. At precision three a calibrated column $(-(1+s),1)$ gives replies zero and $s^2$. This uses the same $u=1+s\lambda$ as the conductor, with $\lambda=1$ or $1+s$.

The example explains the role of simultaneous tests in II §§52.6–52.9. Its arrow comparison is an ordinary diagram problem. It is not a counterexample to derived recovery there. A related warning comes from [Theory 284](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory284-main-integration.md). In its specified coefficient convention, decomposing $um=b+a$ yields
\[
 (\ell\otimes u)(m\otimes v)=\ell b\otimes v+\ell\otimes av .
\]
Knowing a vector-space splitting alone supplies no multiplication rule. Our reduction to $B_c$ respects multiplication by construction. The final linear coefficient alone fails the product test, already on $t$ and $1$. A comparison to the actual Laurent operators would need coefficient maps intertwining these operations.

### Balance compared with one common basis

Take the sixth Pascal row with alternating signs. Its absolute values are $1,6,15,20,15,6,1$. Use finite places $2,3,5$ and the ordinary absolute value at infinity. Each coefficient satisfies $|a|_\infty\prod_{p=2,3,5}p^{-v_p(a)}=1$. The finite readings alone lose the sign. This is a signed control using [Theory 192's divisor convention](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory192-pascal-divisor-label.md).

Now use the rational basis matrix $A=\operatorname{diag}(6,15)$ at every place. The determinant product equals one. Replacing $A$ by $\operatorname{diag}(2,1)A$ at 2 only gives product $1/2$. Replacing it there instead by $\left(\begin{smallmatrix}1&1\\0&1\end{smallmatrix}\right)A$ preserves **every determinant**, yet cannot be induced by a single rational matrix. The unchanged real matrix already fixes that matrix entry by entry. This is a necessary consistency check on simultaneous bases. It constructs neither a synthetic comparison nor a period normalization.
