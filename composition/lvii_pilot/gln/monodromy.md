# How much monodromy can a local factor see?

[Review](../../campaign57_gln.md) · [Local normalization](normalization.md) · [Calculation](monodromy.py) · [Data](../../../artifacts/campaign57_pilot/gln_monodromy.json)

**Problem.** The semisimple Weil representation of dimension $n$ is known. Its compatible nilpotent operator $N$ is hidden. A probe $B$ returns the entire standard inverse local factor of the tensor product with $B$. Charge the dimension of $B$. What is the smallest fixed panel that determines the Weil–Deligne isomorphism class for every allowed $N$? What is the value of choosing the next probe after seeing the first answer?

There is an exact answer to the fixed problem. The largest necessary probe dimension is at most $\lfloor n/2\rfloor$, with equality in examples at every $n\ge2$. The total minimum dimension has a different formula. For one family of dimension $2K$ it is $K(K+1)/2$ for a fixed choice and **$K+1$ adaptively** for $K\ge2$. The least largest dimension on that family stays $K$, even with feedback.

The calculation uses the [two operators and their tensor rule](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Reciprocity/RegularWeight/PadicGroups/LocalLanglands/Statement.lean#L40-L81) and the [primitive trace filtration](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/GaloisRepresentations/WeilDeligne/PrimitiveTraces.lean#L9-L17). It grew out of the three-step object and quotient in `poly_complex` 160.119 and 160.121, the whole-intersection problem and the project's search for private distinguishing observations. The standard ingredients include [special representations](https://math.berkeley.edu/~apaulin/NumberTheoryNotes.pdf#page=103) and [interval decomposition](https://arxiv.org/abs/1210.0819). The prices and tests here are derived for this experiment. No claim to priority.

The distinction from a local converse theorem matters. We assume the **whole Weil action** and measure **inverse $L$-polynomials** of tensor products on the parameter side. For comparison, [Half-rank twists and the local Langlands correspondence for GL(n)](https://hexagonmath.org/pdf/2612.06448v1#page=1) concerns matching $\gamma$-factors across a proposed bijection on irreducibles and supercuspidals. These are different hypotheses, clients and conclusions.

## 1. One probe gives a complete rank measurement

Work over $\mathbb C$, with a Weil group $W$ having inertia $I$, $W/I\simeq\mathbb Z$, geometric Frobenius $\Phi$ and character $\nu$ trivial on $I$ with $\nu(\Phi)=q^{-1}$, $q>1$. Take semisimple Weil actions with finite inertia image, including on the probes. Impose $\rho(w)N=\nu(w)N\rho(w)$. The observation is
\[
 P(V;X)=\det(1-X\Phi\mid(\ker N)^I).
\]
Write $S_k$ for a chain of length $k$, with basis $e_0,\ldots,e_{k-1}$ of characters $1,\nu,\ldots,\nu^{k-1}$ and $S e_j=e_{j+1}$, with the last image zero. For an irreducible $\tau$ set $B_{\tau,k}=\tau^\vee\otimes S_k$, with zero monodromy on the first factor.

**Kernel identity.** [The coordinate proof in Lean](Chain.lean) checks both projections and their transport. The coefficient of $e_{k-1}$ identifies
\[
 \ker (N\otimes 1+1\otimes S)\ \simeq\ (\ker N^k)\otimes\nu^{k-1}
\]
as Weil modules. Indeed the equations for $\sum v_j\otimes e_j$ are $Nv_0=0$ and $Nv_j=-v_{j-1}$. Given the last vector $v$, the unique earlier vectors are $(-N)^{k-1-j}v$. Existence says exactly $N^k v=0$. The coefficient map has the displayed twist. One can first tensor $V$ by $\tau^\vee$.

Let $\sigma=\tau\otimes\chi$ for an unramified character $\chi$. Then the multiplicity of the polynomial factor
\[
 1-Xq^{1-k}\chi(\Phi)
 \quad\text{in}\quad P(V\otimes B_{\tau,k};X)
\]
is the multiplicity of $\sigma$ in $\ker N^k$. Indeed inertia invariants in $\tau^\vee\otimes\ker N^k$ are $\operatorname{Hom}_I(\tau,\ker N^k)$. The $\chi(\Phi)$-eigenspace for Frobenius consists of the $W$-maps out of $\tau\otimes\chi$. The Frobenius operator there is semisimple. A power centralizes the finite inertia image, so on irreducibles that power is scalar, and semisimplicity persists under products, duals and invariant subspaces in characteristic zero. Self-twists can repeat the name of the same irreducible. Read each distinct type once.

**The other end.** Taking the coefficient of $e_0$ instead gives the exact sequence with image $\ker N\cap\operatorname{im}N^{k-1}$ and kernel the preceding tensor kernel twisted by $\nu$. For $\tau=1$ the ratio
\[
 \frac{P(V\otimes S_k;X)}{P(V\otimes S_{k-1};X/q)}
 = \det(1-X\Phi\mid(\ker N\cap\operatorname{im}N^{k-1})^I)
\]
uses denominator 1 at $k=1$. Exactness on invariants follows by finite averaging. Consecutive trace differences on these spaces are the addresses in the clone's [`pr` and comparison results](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/GaloisRepresentations/WeilDeligne/PrimitiveTraces.lean#L1105-L1127). This is a link by an explicit map. In particular a kernel dimension and the full trace functions used there have different information content.

## 2. Passing from ranks to intervals

Split the known irreducible Weil types into orbits under tensoring by $\nu$. The orbits have no periods, since the determinant on $\Phi$ would change by a nontrivial power of $q$. On an orbit write $f_i$ for the multiplicity of $\sigma_i=\sigma_0\otimes\nu^i$. Schur's lemma makes $N$ a chain of arbitrary linear maps
\[
 \cdots\longrightarrow\mathbb C^{f_i}\longrightarrow\mathbb C^{f_{i+1}}\longrightarrow\cdots
\]
on the multiplicity spaces. All supports are finite. A change of basis on each multiplicity space is exactly the allowed Weil-equivariant isomorphism. The same description applies to probes.

By the interval decomposition for a linearly ordered finite chain, the isomorphism class is a multiset of intervals. Write $r(a,b)$ for the rank from $a$ through $b$, so $r(a,a)=f_a$. This counts intervals containing $[a,b]$. Möbius inversion gives the number equal to $[a,b]$ as
\[
 r(a,b)-r(a-1,b)-r(a,b+1)+r(a-1,b+1).
\]
Zero-extend at the boundary. The kernel identity reads the full row $r(a,a+k)$ from one probe by subtracting each graded kernel multiplicity from the known $f_a$.

Different $\nu$-orbits can be in one **unramified twist class** $C$. Use any one representative $\tau_C$ and write $d_C=\dim\tau_C$. A single $B_{\tau_C,k}$ reads the row on **every** orbit in that class. It has no signal on other classes. Indeed a nonzero $\operatorname{Hom}_I$ between two irreducibles has a Frobenius eigenvector, giving an unramified twist isomorphism. This also proves that every indecomposable probe of the allowed kind can see only one class at one length. Apply the same orbit and interval decomposition to that probe and take the dual of its starting type.

## 3. The exact fixed price

For class $C$ let $K_C$ be the greatest distance $b-a>0$ in any of its orbits with
\[
 f_a,f_b\ge1,\qquad f_i\ge2\quad(a<i<b).
\]
Use zero if there is no such interval. A fixed sufficient panel must contain, in its indecomposable summands, **one test for each pair** $(C,k)$ with $1\le k\le K_C$. Taking exactly those summands as separate probes suffices. Consequently
\[
 \min\sum\dim B=\sum_C d_C\,\frac{K_C(K_C+1)}2,\qquad
 \min\max\dim B=\max_C d_C K_C\le\lfloor n/2\rfloor
\]
with zero price if nothing is hidden.

**Sufficiency.** Longer paths either have zero at an endpoint or have an interior cut at dimension zero or one. At such a cut $c$,
$r(a,b)=r(a,c)r(c,b)$, since two nonzero maps through a one-dimensional space compose nontrivially. Induction gives every rank. An interval giving $K_C>0$ uses at least $2K_Cd_C$ dimensions.

**Necessity.** For any required $k$, translate the grades to fit the following two barcodes inside the available dimensions.
\[
 \{[0,k-1],[1,k]\}\quad\text{and}\quad
 \{[0,k],[1,k-1]\}.
\]
Omit the empty interval when $k=1$. Fill all unused dimensions identically with singletons. The ranks agree on **every path except $[0,k]$**. In particular all inverse factors at every other length and on all other twist classes agree, even for arbitrarily large probes without this summand. A direct sum multiplies the observed polynomials. This proves the private obstruction and the total and maximum lower bounds. Taking $d=1$, $k=\lfloor n/2\rfloor$ with one extra singleton for odd $n$ gives sharpness. The lower bound on the largest dimension persists for adaptive strategies.

**Packing.** If the price is the number of separate experiments, combine the required summands. One can twist each by an unramified character to make all possible nonzero Frobenius spectra disjoint between summands. The finite supersets are known from the whole Weil action and the field is infinite. Divide the resulting polynomial into those known spectral groups. Thus with rank cap $b$ the optimal fixed number of experiments equals the minimum number of bins of capacity $b$ holding the items of sizes $d_C k$. The lower bound follows by decomposing an arbitrary panel and deleting duplicate and irrelevant summands. This assumes arbitrary unramified twists and exact coefficient access. An evaluation at just one $X$, a fixed list of allowed twists or a bit price on coefficients gives a different problem.

## 4. Feedback at width two

Take one orbit of characters with profile $(1,2,\ldots,2,1)$, $K$ arrows, $n=2K$. For $K=1$ the price is one. For $K\ge2$ the optimal **worst-case total rank** with feedback is $K+1$. Two rounds suffice if probes can be combined in a round.

First pay one for all individual arrow ranks. Split the arrows at each zero. Within a nonzero run all rank-two arrows are isomorphisms. Record the positions of rank-one arrows. For consecutive rank-one arrows at $a<b$ in this list, the remaining unknown bit says whether the path including both, with intervening isomorphisms, is nonzero. Any path involving at least one rank-one arrow has rank one exactly when all its consecutive bits survive. This follows by writing each rank-one map as vector times covector. Intervening isomorphisms only modify the intervening scalar pairings.

Two consecutive gaps $a<b<c$ cost **one length**. Take $m=\max(b-a,c-b)$. The row of length $m+1$ includes the path of arrows $[a,a+m]$ and also $[c-m,c]$. The former contains just the first pair and the latter just the second pair among these three. Thus one measurement reads both bits. The price is at most $(b-a)+(c-b)$ since both gaps are positive. Group gaps in successive pairs, allowing the last position of one pair of gaps to start the next. If one gap remains, pay its length plus one. On a run of $s$ arrows the gaps sum to at most $s-1$, so total additional rank is at most $s$. Repeated lengths across runs need only be read once. The second round depends only on the first answer.

For the matching lower bound follow the transcript of $A=\{[0,K-1],[1,K]\}$. The switched barcode of §3 forces a length-$K$ summand on this transcript. The all-singleton barcode on the same dimensions has the same probes as $A$ at every length at least $K$, since $N^K=0$ on both. It forces a further summand of smaller length. Any adaptive strategy correct on all three clients must pay at least $K+1$ on $A$. At $K=7$, for example, the fixed-price lower bound is 28 while the adaptive optimum is 8.

This returns a precise design principle to the shared-decision line. A query that is individually necessary in a fixed panel can be discarded after the first response identifies the cuts. Necessity for a pair of histories and simultaneous necessity on a single adaptive path require separate arguments.

## 5. Checks and limits

Run `python3 -B -m composition.lvii_pilot.gln monodromy`. Tests enumerate interval multisets in order. Matrix kernels are computed by elimination on integer columns of the tensor differential, without the interval formula.

* For every positive consecutive profile up to total dimension eight, all 4,883 modules reconstruct. Each of 440 necessary class/length obligations has a collision upon deletion. There are 693 direct matrix checks in dimensions through six. Another 126 include both switched clients at each $k$ through nine and tensor lengths through $k+2$.
* For the feedback family, exact minimax over all query partitions of the interval multisets through $K=7$ recovers the predicted worst-case rank. The numbers of candidates are 2, 5, 18, 65, 235, 850 and 3,075. The data also record the optimal depth with a **single length** per query, which can exceed the two packed rounds.
* These finite checks concern consecutively graded characters. The general representation argument, unramified twisting and rank-cost claims above are separate mathematical deductions. No comparison functor to an automorphic realization was used. The rank profile of a general persistence module records a chosen direction of time. A branched diagram can have inequivalent configurations with the same path ranks. Extending these prices to such a diagram needs an additional simultaneous incidence invariant.
