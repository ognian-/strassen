# Can tree information force a Collatz attachment?

21 December 2026 · [Campaign XXX proposal](campaign30_plan.md) · [Pilot](collatz_pilot.py) · [Finite results](../artifacts/campaign30/collatz_pilot.json) · [Checks](../test_collatz_pilot.py)

**Assessment of the supplied Collatz handoff.** Pursue the constructive problem and the information question together. The most useful idea from `ogi-phylo` is to retain the set of physical parents compatible with a partial solution. An unlabelled inverse tree loses all distinctions in a natural finite experiment. Its edge words have **exactly $2\cdot3^k$ distinct responses** at depth $k$, even when the continuation has to reach 1. A separate bound gives an identity submatrix of order $\Omega(\sqrt q)$ under the handoff’s actual logarithmic clock.

There is also a constructive gain. **For every fixed $0<\lambda<1$, all sufficiently large intervals $(\lambda R,R)$ contain a certified leaf.** For example $R\ge2^{71}$ suffices for $\lambda=0.949$. This uses elementary integer arithmetic. Combining the construction with a predecessor theorem gives positive lower density in such intervals, even with any fixed number of ternary digits prescribed. Both hypothetical basins would have that property. Fixed *additive* width remains open, as does the proposed implication to a forbidden tensor test.

The constructions and lower bounds below are deductions for this assessment. No claim of priority or proof of Collatz is intended. The local projects `ogi-phylo` and `poly_complex` were used as references only.

## Which gap must be filled?

On positive odd inputs write $T(n)=(3n+1)/2^{v_2(3n+1)}$. A candidate leaf is $6j+3$ for $j\ge0$. It has no odd predecessor. Certification requires a finite path to 1. Every other odd $u$ has a candidate predecessor $(2^a u-1)/3$ for exactly one $a$ between 1 and 6, by reduction modulo 9. Thus convergence of all candidates suffices.

The handoff's gap equivalence is sound. Start at the certified leaf 3 and a sufficiently large $(2^{6j}-1)/3$. If every pair of certified endpoints more than six apart admits one interior certified leaf, subdivision terminates by induction on the number of candidate locations. Conversely universal convergence supplies every interior candidate. An endpoint path always includes 1, so unrestricted joining is exactly convergence. A short join can save work verifying it.

A useful computable certificate is the word $w=(a_1,\ldots,a_k)$ in **forward** order. Put $S_0=0$, $S_i=\sum_{j=1}^i a_j$, $S=S_k$, and

\[
 C=\sum_{i=0}^{k-1}3^{k-1-i}2^{S_i},\qquad 3^kn=2^S u-C .
\]

For positive odd $u$ and positive letters, this gives a candidate mapping to $u$ precisely when $2^S u-C\equiv0\bmod 3^{k+1}$. Reduce modulo 3 and remove the last inverse step. Each integral predecessor is positive and odd, and the final factor of three makes the starting value a leaf. Interval membership adds the two strict inequalities on this same numerator. The [homogeneous calculation](pascal_projective.md) suggests keeping both scale and translation. Here they are the entries of the product of matrices with rows $(3,1)$ and $(0,2^{a_i})$.

## A constructive interval theorem

### Forcing a chosen scale

Fix any positive odd target $u$ prime to 3, a depth $k\ge2$, and a class $\ell\equiv3\bmod 6$ modulo $6\cdot3^r$, $r\ge0$. Define

\[
 H=18\cdot3^r,\qquad B_i=H+4(i-1)\quad(1\le i<k).
\]

**Lemma.** For every integer $S>B_{k-1}$ there is a word of length $k$ with total $S$ that starts at a leaf $n\equiv\ell\bmod 6\cdot3^r$ and ends at $u$. Its translation satisfies
\[
 0<C<\frac{16}{13}2^{B_{k-1}} .
\]

**Construction.** Start with $z=2^S u$. For $i=k-1,\ldots,2$, take $S_i$ from $B_i-3,\ldots,B_i$ so that $z-2^{S_i}$ is 3 or 6 modulo 9. Then replace $z$ by $(z-2^{S_i})/3$. The starting $z$ is a unit modulo 3 and remains one. Two of the four exponents give the correct parity for divisibility by 3. Their powers are distinct modulo 9, so at most one makes the difference divisible by 9. The windows are ordered and disjoint.

After these steps choose $1\le S_1\le H$ with
\[
 2^{S_1}\equiv z-3-9\ell\pmod{3^{r+3}}.
\]
The right side is a unit. The order of 2 modulo $3^m$ is $2\cdot3^{m-1}$, since $v_3(4^{3^j}-1)=j+1$ by cubing. This proves existence with the stated range. Now $n=(z-3-2^{S_1})/9$ has the required ternary residue. Successive differences of $0,S_1,\ldots,S_{k-1},S$ are positive. Expanding the divisions gives the affine certificate above, including oddness. For the bound, the summands of $C$ are dominated in reverse order by $2^{B_{k-1}}(3/16)^j$, including $S_0=0$. Sum the geometric series. In particular $C<2^S u$.

### Covering an interval

For an integer $K\ge2$ sort the mantissas $3^k/2^{\lfloor\log_2 3^k\rfloor}$, $2\le k\le K$, into $p_1<\cdots<p_{K-1}$. Append $p_K=2p_1$. Put

\[
 m_K=\min_{1\le i<K}p_i/p_{i+1},\qquad
 \lambda_K=m_K-\frac8{13}(2/3)^K .
\]

**Theorem.** For every $R\ge u\,2^{3K+H-7}$, some $2\le k\le K$ gives a leaf of the prescribed class with
\[
 \lambda_K R<n<R,\qquad T^k(n)=u.
\]

For each $k$ choose $S=\lfloor\log_2(3^kR/u)\rfloor$. The cutoff implies $S\ge H+4k-7=B_{k-1}+1$ since $3^k\ge 2^k$. Select the $k$ maximizing $2^S u/3^k$. In logarithmic coordinates multiplication by $R/u$ rotates the mantissas around the circle. The first point at or after 1 lies at most the largest circular gap away. Hence the selected scale is in $[m_K R,R]$. The lemma subtracts a positive amount bounded by
\[
 \frac{C}{3^k R}
 <\frac{16}{13}\frac{2^{H+4k-8}}{3^k R}
 \le\frac8{13u}(2/3)^K.
\]
Here the middle expression increases with $k$ at fixed $R$. This proves both strict inequalities. Irrationality of $\log_2 3$ makes these rotations dense, so $m_K\to1$. For example, pigeonholing multiples gives an arbitrarily small nonzero rotation in one direction, whose consecutive repetitions give an arbitrarily fine finite cover. Thus $\lambda_K\to1$.

| Maximum odd steps $K$ | Sufficient $R/u$ for $r=0$ | Lower bound on $n/R$ rounded down |
|---:|---:|---:|
| 8 | $2^{35}$ | 0.864877 |
| 16 | $2^{59}$ | 0.935505 |
| 20 | $2^{71}$ | 0.949033 |
| 32 | $2^{107}$ | 0.962167 |
| 64 | $2^{203}$ | 0.986540 |
| 200 | $2^{611}$ | 0.990669 |

For example, `near(1, 2**71 + 1, 20)` returns **2,329,402,584,999,744,910,677** with word $(13,6,4,7,1,4,7,3,5,3,3,34)$. It reaches 1 in twelve odd steps. The algorithm uses integer shifts, divisions and comparisons. For fixed $r$ it takes $O(K+1)$ arithmetic operations with $O(K+\log R)$-bit numbers after precomputing the small residue table. The pilot also recomputes the bound by sorting. The parameter $H$ grows exponentially in $r$.

In particular consecutive certified leaves have ratio tending to one. The proof does not make the difference six. The same supply of paths would occur near a fixed target in a different component.

### How many leaves, and how soon?

[Mazur's predecessor theorem](https://www.proofatlas.ai/formalizations/positive-lower-density-collatz-predecessors/) supplies positive lower density for each fixed target prime to three. His [logarithmic-time result for 1](https://www.proofatlas.ai/formalizations/positive-density-log-time-collatz/) is a separate statement. **A stronger input for this application is available.** [Kenny Lau, Theorem 1.3 and Remark 1.4](https://hexagonmath.org/pdf/2610.00249v2#page=1) give at least $\lfloor c(b)N\rfloor$ odd $u<N$ reaching a fixed odd $b$ prime to 3 in at most $10.46\ln(u/b)$ ordinary steps and $3.4881\ln(u/b)$ accelerated steps. Here $c(b)>0$ is explicit and extremely small. See also the [formalization repository](https://github.com/AxiomMath/CollatzPositiveDensity). This review used the theorem statement, without rebuilding Lean.

Fix $\lambda<1$ positive and choose $K$ with $\lambda_K>\lambda$. Write $D=2^{3K+H-7}$ and $N=\lfloor R/(2D)\rfloor$. For each of Lau's odd witnesses $u<N$, use $u$ itself if it is prime to 3. Otherwise use $v=T(u)$, which is prime to 3 and at most $2u$. In both cases call the result $v$. It still reaches $b$. There is a multiplicity issue here because many $u$ can have the same $v$. A fixed cutoff on the first valuation bounds this multiplicity.

Choose a fixed $J$ with $2^{-J}<c(b)/4$. Among the odd witnesses discard multiples of three with $2^J\mid 3u+1$. There are at most $N/2^J+1$ such integers. Each $v$ now has at most $J$ sources, itself and at most one for each exponent $1,\ldots,J-1$. Apply the interval theorem to every distinct $v\le R/D$. Each resulting $n$ supplies at most $K-1$ distinct $v$ via its first $K$ iterates at depths $2,\ldots,K$. Thus for all sufficiently large $R$ there are at least
\[
 \frac{c(b)N}{2J(K-1)}
\]
distinct leaves reaching $b$ in $(\lambda R,R)$ in the chosen class. The initial word costs $S+k\le\log_2(R/v)+(1+\log_2 3)K$ ordinary steps. For a changed target $u/v<2^J$, so the total is at most $10.46\ln(R/b)+O_{K,J}(1)$. The accelerated bound is $3.4881\ln(R/b)+K$.

For the handoff's first $q=3^t$ leaves, there is an even simpler uniform clock. Apply Lau with $N=\lfloor9q/32\rfloor$. Keep an odd multiple of 3 unchanged and otherwise prepend its one candidate predecessor with $a\le6$. The image is below $6q$, with multiplicity at most two. Thus **$H_t=\lceil10.46\ln q\rceil+7$ ordinary steps suffice** for both positive-density samples for fixed targets $1,b$ at all sufficiently large levels. There is no bound here on the hitting time of an arbitrary input. The open implication in the handoff now concerns the circuit for bounded paths.

## The information carried by a tree

In the local `ogi-phylo` checkout the [distinct-topology counter](../../ogi-phylo/docs/topology-count/experiment.py#L164-L213) propagates the possible physical parents of a child choice. Two required child choices must have a common parent. The [conditional chart](../../ogi-phylo/src/topology_family_incoming.cpp#L97-L142) keeps the entire response to outside states when combining tied trees. The [A12/B12 example](../../ogi-phylo/publication/A12-B12.md) gives equal counts of 2,027,025 with disjoint sets of optimizers under two exterior conditions. These are sibling-checkout references. The local research notes include work beyond the checkout's `134810e1` commit.

For Collatz, use a grammar of **labelled paths**. A forward word has a set of possible endpoints. Two paths required to join at the same vertex need the intersection of those sets, including the same integer lift. Alternative ways to attach give a union. To count leaves, project to the starting integer before deduplicating. A single leaf can meet several ancestors. Preserve the word and cost for witness recovery. A finite display count requires a separate coverage argument to apply to all starts.

### Exact number of distinguishable parent classes

Fix $k\ge1$. Allow exponents $1,\ldots,6$ at each of the first $k$ steps. Unfold inverse paths from any odd root $u$ prime to 3, initially allowing revisits. At each internal unit there are three integral inverse branches in that alphabet. One ends at a multiple of three and the other two continue. Upon forgetting the exponents and integer labels, all these truncated trees have identical shape, including which vertices can continue. For the experiment with the self-loop forbidden we will use a final step whose source exceeds 1.

Consider the question whether the specified word reaches $u$ from *some* candidate. The owner of a word is
\[
  \omega(w)=2^{-S}C\bmod 3^{k+1}.
\]
It is a unit. The certificate above shows that the word works precisely for $u$ in that class. For each of the $2\cdot3^k$ unit classes choose an odd representative. The inverse tree gives exactly $2^{k-1}$ words that end at leaves at depth $k$. Their supports are disjoint, and the counts account for all $6^k$ words. The matrix of word acceptance by unit class has full column rank over **every** field.

**The distinction survives a fixed target of 1.** Append a single final exponent $a$. Its source has to be $u=(2^a-1)/3$. As $a$ runs over $4,6,\ldots,2\cdot3^{k+1}+2$, those sources visit all residues modulo $3^{k+1}$ once, since 4 generates the subgroup $1\bmod3$ modulo $3^{k+2}$. All sources exceed 1. Keep the unit residues. Pick one prefix per class. These prefixes and suffixes give an identity submatrix of order $2\cdot3^k$ for first arrival at 1. Earlier arrival is impossible because the odd image of 1 is 1.

Thus an exact deterministic one-way message sent **after the prefix, before the final exponent** needs at least $\lceil\log_2(2\cdot3^k)\rceil$ bits at known $k$. Sending the class attains it for this question. Any linear representation factoring this acceptance matrix across the same cut needs dimension at least $2\cdot3^k$. For example $(1,2,8)$ works from 75, whereas $(2,1,8)$ fails. Exponent 34 reverses the outcomes. Equal total exponent, depth and unordered letters lose the distinction.

This is an information bound on a recognizer of words. The bits grow linearly in $k$. The final exponent can be exponential in $k$ and the represented integer can be extremely large. No lower bound on the time to find the attachment of a specified integer follows. For an interval query even the exact class is insufficient without magnitude. For instance $u=5$ and $23$ agree modulo 9. With exponent 1 they give respectively 3 and 15, which lie on opposite sides of the cutoff 9.

### Many distinctions survive a logarithmic clock

The large final exponent in that proof is avoidable at the cost of a constant fraction of the parent classes. Here is a bound for the actual search window, using [Lau's theorem](https://hexagonmath.org/pdf/2610.00249v2#page=1).

**Proposition.** Put $q=3^{2k}$. Accept a prefix of $k$ letters from $\{1,\ldots,6\}$ and a supplied suffix if their concatenation is the first-arrival word of some one of the first $q$ candidate leaves, within $\lceil10.46\ln q\rceil+7$ ordinary steps. For all sufficiently large $k$, the prefix-by-suffix matrix contains an identity of order $\Omega(3^k)=\Omega(\sqrt q)$. In particular the deterministic fixed-length message needs at least $\frac12\log_2 q-O(1)$ bits. A linear factorization across this cut needs dimension at least $\Omega(\sqrt q)$ over any field.

**Supply of suffixes.** Apply the bounded-multiplicity argument above with $b=1$ and $N=\lfloor3^k/2\rfloor$. This supplies at least $c_*3^k$ distinct odd units $1<v<3^k$ reaching 1 within $12k$ ordinary steps, for a fixed $c_*>0$ and all sufficiently large $k$. Indeed $10.46\ln3<12$, and replacing a multiple of 3 by its odd successor only shortens the path. Remove 1. Take the suffix from each $v$ only to its first arrival.

**A short prefix for almost all unit residues.** From $v$ perform $k-1$ inverse steps. At each unit $y$ try the least $a\in\{1,2\}$ for which $P_a(y)=(2^a y-1)/3$ is integral. If this gives a multiple of three, take $a+2$ instead. Call this a fallback. It succeeds because $P_{a+2}(y)=4P_a(y)+1$. Finish with the one exponent at most six that gives a leaf.

Over the complete set of units modulo $3^k$ the number of fallbacks has the binomial law with $k-1$ trials and probability $1/3$. To see this, condition on the current low trit and all trits already revealed. The next fresh trit of $y$ makes $P_a(y)\bmod3$ uniform, since increasing $y$ by 3 increases $P_a$ by a unit. After fixing it, the higher trits remain uniform. Division has consumed one digit and the optional affine repair has unit slope. Induct. This argument counts residues, with no probabilistic assumption on the suffixes. Chebyshev's inequality gives $o(3^k)$ unit residues with more than $(k-1)/2$ fallbacks. Discard these residues even if every one of them belonged to the suffix sample.

**Fit and separation.** For each remaining $v$ the forward prefix has total exponent $S\le 2(k-1)+(k-1)+6=3k+3$. Its leaf satisfies $0<n<2^S v/3^k<8^{k+1}\le6q$ for $k\ge3$. The full word costs at most $16k+3$ ordinary steps, within the stated clock. The prefix cannot visit 1 before $v>1$. Different $v$ are distinct modulo $3^{k+1}$, so a prefix joined to any other selected suffix is impossible by the owner equation. This proves the identity claim. If the prefix cost may be disclosed for free, take a single cost class and lose at most a factor $2k+4$ in the count.

The [pilot](collatz_pilot.py) constructs such submatrices for $3\le k\le11$. At $k=11$ it finds 35,716 eligible suffixes, discards 2,760 with too many fallbacks and retains **32,956** compatible pairs, including **3,194** with one common prefix cost. The longest combined path costs 178 ordinary steps. These are constructive lower bounds. The matrix entries concern complete **words**, with the start inferred. A solver receiving $n$ directly has different information. Nor is the rank of this acceptance matrix the rank fraction required by the Tate test.


## The tensor proposal

For targets 1 and $b>1$ let $A,B$ be the labels reaching those targets by the chosen ordinary horizon. A start reaching both would imply that $b$ reaches 1 since the forward orbit from 1 has no other odd member. Under a counterexample take $b=T(m)$ for a missing leaf $m$. The two sets are disjoint, with both sizes at least $\alpha q$ for a fixed $\alpha>0$ at sufficiently large $q$ by the clock argument.

Index by the field of order $q=3^t$. Write $a=|A|$, $d=|B|$, $e=|A\cap B|$. The proposed diagonal matrix has entries $1-\mathbf1_A(x)\mathbf1_B(x+u\xi)$ for $u\ne0$. At zero its rank is $(q-e)(q-1)$. For every nonzero displacement its rank is $q(q-1)-ad+e$, since multiplication by that displacement permutes the nonzero field elements. Thus under disjointness the fractional rank drops by at least $\alpha^2$. **Only three counts are visible to these ranks.** Randomly permuting the labels or replacing the trees by arbitrary sets with these counts leaves the rank profile identical.

The [OpenAI Tate manuscript's test model](https://github.com/openai/math/blob/main/preprints/The-Tate-conjecture-for-divisors-in-positive-characteristic-December-19-2026/build/main.tex#L704-L785) assigns one input symbol to each tensor factor. The [quantitative corollary](https://github.com/openai/math/blob/main/preprints/The-Tate-conjecture-for-divisors-in-positive-characteristic-December-19-2026/build/main.tex#L994-L1028) permits a finite abelian quotient and arbitrary finite workspace. The handoff's one-row parameter check is correct. With $s$ a prime power of order $t^2$, joint error and zero-sum corank at most $t^{-10}$, and a fixed charged gap, the three error terms tend to zero. The same template list must work across symbols, with a single basis identification per tuple. The global displacement $\xi$ is the sum of separately supplied symbols. Computing the diagonal after receiving $\xi$ has already done the step that needs justification.

### A direct obstruction to the literal diagonal

Suppose there are at least two cells, $A$ is nonempty, and $B$ is nonempty and proper. Work in characteristic different from 3. Demand the literal diagonal on the workspace tensored with identity on the cell memories. Let the local tuple have $D$ letters besides identity. **Then $D+1\ge q$.**

Fix the same input and output basis index in the first memory factor and vary its symbol $v$. All resulting diagonal entries, even as the other symbols and workspace index vary, lie in the span of 1 and the $D$ local diagonal functions of $v$. Fix $x\in A$. By varying another cell's symbol and the workspace multiplier $u$, this span contains every function $\mathbf1_B(z+u(v-v_0))$ for any $z,v_0$ and $u\ne0$. For fixed $v_0$ sum over $u$, once with $z\in B$ and once with $z'\notin B$, then subtract. The result is
\[
 q\,\mathbf1_{\{v_0\}}(v)-1.
\]
At $v_0$ the difference is $q-1$. Elsewhere the two sums omit $z$ and $z'$ respectively from the field. Thus the span contains every point indicator. This proves the bound, irrespective of how much auxiliary workspace is supplied. For scalar memories the bound is sharp for exact evaluation by using an indicator basis and enumerating symbol tuples. This uses a large alphabet.

The argument rules out literal reproduction with polynomially many letters in $t$ in that layout. It does **not** rule out more general changes of representation, approximation in rank, or an operator with different entries achieving the requisite rank inequalities. The right next question is which feature of the actual arithmetic would force such an operator. A construction using only abstract disjointness, density, or common unlabelled tree shape would also apply to artificial disjoint sets.

### A concrete connection to the cyclic control

Under the indexing $F^j(3)$ modulo $6q$ with $F(n)=64n+21$, two labels agree modulo $3^r$ exactly when the corresponding leaves agree modulo $6\cdot3^r$. Indeed $v_3(F^i(3)-F^j(3))=1+v_3(i-j)$ for distinct $i,j$, by the same cubing identity. Define $P_r=\sum_c |A_c||B_c|$ by partitioning the labels modulo $3^r$. Then $P_r-P_{r+1}$ counts exactly the ordered pairs whose difference has valuation $r$. Dividing by $q(2q/3^{r+1})$ gives the cyclic defect.

For **each fixed** $r$, the interval theorem with $r+1$ prescribed digits puts a positive fraction of each target's leaves in each fixed class. Take $R=6q$ and an ordinary horizon $\lceil11\ln q\rceil+7$ to absorb the fixed additive costs for large $q$. Two classes agreeing modulo $3^r$ and differing at the next digit already supply a positive lower bound for that defect. This goes beyond arbitrary disjoint dense sets. The constants deteriorate with $r$. Nothing here controls the minimum over $0\le r<t$ as $t$ grows. In particular $r=t-1$ tests pairs in the same triple of actual representatives. This is a more informative experimental target than the field rank alone.

## Finite checks and recommended next experiment

The [archived pilot](../artifacts/campaign30/collatz_pilot.json) reproduces the handoff's 195,250 inverse tests, including 481 leaf preimages, and its original 1,024 three-leaf gaps. For each additional width pick the earliest join over all interior leaves and both endpoint paths. Break a tie of interior choices by smaller starting value. The next 1,024 gaps start at $6j+3$ for $1024\le j<2048$. The 512-odd-step cap left no unresolved starts in these samples. This is measured path length with endpoint reuse free. The first and second samples have distinct left endpoints but some paths and boundary values in common.

| Interior leaves | Original joined within 16 | Next joined within 16 | Original maximum | Next maximum |
|---:|---:|---:|---:|---:|
| 1 | 613 | 508 | 75 | 92 |
| 2 | 834 | 739 | 55 | 65 |
| 4 | 966 | 911 | 46 | 44 |
| 8 | 1,018 | 998 | 28 | 32 |

The largest second-sample join for one interior leaf is $10617$ between $10611$ and $10623$, meeting at 5. At depth seven all 279,936 words partition into 4,374 classes of 64. The pilot checks the last exponent in modular arithmetic at every depth through seven and checks all mismatched continuations directly through depth three.

For $q=81$ and 128 ordinary steps the ranks at zero and any nonzero displacement are $(720,780)$ for plus and $(6480,5805)$ for minus. The latter rule has genuinely separate 1 and 5 cycles. We made no density assumption on it. The field computation at this level enumerates the multipliers in the handoff's polynomial basis. Across $2\le t\le6$ and horizons 32, 128 and 512 on both signs, the cyclic counts from literal displacements match the differences of nested partition counts. At $t=6$ and 512 steps, every one of the 729 plus starts reaches 1 and 687 reach 5, so both field ranks equal 30,576. A missed hit by a deadline remains unknown.

~~~sh
python -B -m composition.collatz_pilot > /tmp/attachment-check.json
cmp /tmp/attachment-check.json artifacts/campaign30/collatz_pilot.json
python -B -m unittest -q test_collatz_pilot
~~~

### What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **A response must survive an outside choice.** The [two-reset controller](campaign29_geometry.md) tests the complete image of each input. Transfer parent intersections from `ogi-phylo` to finite interval queries, where projecting away heights can create false joins. In reverse insert the exponent 8 versus 34 example as a distinguishing continuation in a controller minimizer. Require agreement with literal paths after every merge.
2. **A bounded search can still hide a large interface.** Lau supplies a common clock linear in $t$, and the word experiment needs $2\cdot3^k$ logical states. Tighten the bounded identity estimate when the cut moves from $k=t/2$ towards $k=t$ and the ordinary clock stays fixed. Conversely use its smallest surviving identity submatrix to test the [compiler's](campaign29_audit.md) proposed memory cuts. Report states, bits, arithmetic work and operator dimension separately.
3. **Which digits are actually mixed?** Measure $P_r-P_{r+1}$ from the parent sets for $t-r=1,2,3$ at several horizons. In reverse use the smallest layer to choose a digit retained by the grammar. Include relabelled sets with identical field rank, the minus map and disjoint residue classes. A persistent zero layer defeats that cyclic separator on its stated domain. A finite positive minimum gives no uniform theorem.

**Priority for Campaign XXX.** Start with the bounded identity construction and measure how much survives when the query gives the starting integer and asks for any attachment. The word lower bound allows adversarially chosen suffixes. The search problem lets the solver choose its own witness. Keep the 41 standing assignments intact. A rank-only construction must still exhibit its actual local letters, common templates, workspace and worst input splitting.
