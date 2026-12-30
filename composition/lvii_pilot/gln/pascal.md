# The complete Lucas matrix and a nested schedule of witnesses

[Assessment](../../campaign57_gln.md) · [Lean criterion](Pascal.lean) · [Calculation](pascal.py) · [Certificates](../../../artifacts/campaign57_pilot/gln_pascal.json) · [Campaign XI carry measurements](../../campaign11_math.md#recovery-with-uncertain-observations)

A useful common object is the **actual matrix** in [`check_lucas`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Varieties/Pascal/Lucas.lean#L81-L118). The upstream lemma gives an entrywise divisibility bound. We can characterize vanishing, reduce all local Smith factors to three normal forms, and in the binomial cases read them off a nested sequence of rows selected by digit coincidences. This last result lets us keep every earlier witness as we increase the size of the minor. The scheduling proof is also a way to turn inclusion–exclusion on residue classes into a search method.

## The exact operator

Take $q\ge p\ge1$, $m=nq$. Write $R_{b,k}$ for the remainder on division by $(X-b)^k$. Coefficients throughout can be in a commutative ring with unit. With a finite mark $b$, the `spread`, `lucas`, `check` product, applied from right to left, has column $(r,s)$ with $0\le r<n,\ 0\le s<q$
\[
        R_{b,K}\left(X^s\left[(1-R_{b,k})X^r\right]\!(X^p)\right).
\]
There are $m$ output rows in the ordinary monomial basis. No coefficient needed here is lost. Before division the degree is at most $p(n-1)+q-1<m$, and remainder cannot raise the degree.

If $n\le k$ every column is zero. Otherwise the **whole product vanishes** precisely when
\[
                        (X-b)^K\mid (X^p-b)^k.                 \tag{1}
\]
Indeed the inside difference always contributes the second factor on expansion. Conversely take as input $(X-b)^k$ at $s=0$. Even column $(k,0)$ by itself gives the witness, since $X^k-(X-b)^k$ has degree less than $k$. The [local Lean addition](Pascal.lean) uses the source definitions and the linear combination proof, and includes the case $K>m$. For a bound modulo $p^\ell$ take the coefficient ring $\mathbb Z/p^\ell$.

The mark `none` is a different branch. The inner difference retains $r<\min(n,k)$ and the outer check keeps degrees $\ge K$. If $a=\min(n,k)>0$ the elementary divisors are units, with multiplicity $\max(0,p(a-1)+q-K)$. The intervals $[pr,pr+q-1]$ overlap or abut. Repetitions create repeated coordinate vectors. For $a=0$ the rank is zero.

### Reduction at all minor sizes

Put $t=X-b$, $g(t)=(b+t)^p-b$, $D=p(n-1-k)+q$ and $M=\min(K,D+pk)$. In the finite branch $n>k$, discard padding and take
\[
              f=g^k,\qquad
              [\,t^i f\bmod t^M\,]_{0\le i<D}.              \tag{2}
\]
This gives exactly the original determinantal ideals. The quotients of $X^r$ by $(X-b)^k$ for $k\le r<n$ form a monic triangular system in degrees $0,\ldots,n-k-1$. After substitution and multiplication by $X^s$ the resulting span contains every $X^i$ with $0\le i<D$. All spans are equal over $\mathbb Z$, since the changes of basis are unit triangular and the index intervals abut or overlap. Repeated inputs can be discarded. The output change to $t$ is also unimodular.

**The first $j$ columns generate the ideal of all $j$-minors.** Here and below this means we use every choice of $j$ rows with those fixed columns. For arbitrary $c_1<\cdots<c_j$, the coefficients of
\[
  \det(t_i^{c_a})_{i,a=1}^j\prod_i f(t_i)
       \pmod{t_1^M,\ldots,t_j^M}
\]
are precisely the corresponding minors with the row indices in the indicated order, including zeros for repeated indices. The alternant has every $t_l-t_i$ for $i<l$ as a factor over $\mathbb Z$. These are distinct prime elements. Their product is the initial alternant, hence the remaining factor is integral. Taking coefficients after multiplication gives the claim over every coefficient ring, even with nilpotents. In particular at any prime, (2) retains the first $\min(D,M)$ valuations from the **square** multiplication matrix of size $M$. Zeros are padded as needed. This takes care of the tall case where a nonlinear change of variable need not respect the first $D$ columns.

## Normal forms at a prime

Now $p$ is prime, $b$ is an integer and $h=v_p(b^p-b)$, with $v_p(0)=\infty$. Work in $\mathbb Z_p[[t]]$ truncated modulo $t^M$. All coordinate changes with constant zero and unit linear coefficient preserve this filtration. Multiplication by a unit is invertible. Make the square reduction first.

* **$b=0$.** Multiplication by $t^{pk}$ is a shift.
* **$p\mid b\ne0$ or $h=1$.** We have $g=t^p+p^h V(t)$ with $V(0)$ a unit. In the first case $h=v_p(b)$ and the intermediate binomial terms are divisible by $p^h$. Use $z=t^p/V(t)$. The terms $t^r z^i$ with $0\le r<p$, $r+pi<M$ are a triangular basis with unit diagonal entries up to units. After removing $V^k$ the action is multiplication by $(z+p^h)^k$ in the separate chains indexed by $r$. Each chain length is the number of its admissible $i$.
* **$p\nmid b$ and $h=\infty$.** Remove the shift $t^k$ and replace $M$ by $\max(0,M-k)$. Now $g/t=t^{p-1}+pV(t)$ with $V(0)$ a unit. Use the same construction at stride $p-1$, height one.
* **$p\nmid b$ and $2\le h<\infty$.** Up to an invertible coordinate and a unit, the model is
\[
                           (z^p+p z+p^h)^k .                 \tag{3}
\]
This still needs a calculation for each $h,k,M$. The position $b$ itself has disappeared.

Here is a proof of (3) including the prime two. Scale $t=bv$ and remove $b^p$. We must compare $(1+v)^p-c$ where $c=b^{1-p}$ has $v_p(c-1)=h$. Let $B(v)=(1+v)^p-1$. There is an invertible integral series $\phi=v+O(v^2)$ satisfying
\[
                         \phi(B(v))=\phi(v)^p+p\phi(v).
\]
At step $d\ge2$ the new coefficient has multiplier $p^d-p$. The old discrepancy vanishes modulo $p$ by Frobenius, so the coefficient exists in $\mathbb Z_p$. The inverse is integral by recursion too. Set $c'=1+\phi^{-1}(-p^h)$. This has the same height as $c$. At each precision $\ell>h$ there is a positive integer $u$ prime to $p$ with $c^u=c'\bmod p^\ell$. Indeed $v_p(c^{p^r}-1)=h+r$ by the binomial theorem, so $c$ generates the $p^{\ell-h}$ residues congruent to one modulo $p^h$. Equal height forces the exponent to be a unit. Substitute $w=(1+v)^u-1$. Then $(1+w)^p-c'$ is $(1+v)^p-c$ times a unit by the difference of powers. Finally apply $\phi$ to $B(w)$ and $c'-1$. Its divided difference is a unit since both arguments lie in the maximal ideal $(p,v)$. With $z=\phi(w)$ this gives $z^p+p z+p^h$. The argument at every finite precision determines all elementary divisors. For $\ell\le h$ use $c\equiv1$ directly and the shift case. For $p\mid b$ with $h\ge\ell$ one can use the zero mark at that precision.

### Exact cutoff and the necessity of cancellation checks

For finite $b$, $n>k$ and $\ell\ge1$, the largest $K$ giving zero modulo $p^\ell$ is the least degree with a nonzero coefficient in $g^k$ modulo that power. This index is unchanged by the invertible coordinate and unit operations. Put
\[
       J(h)=\max\{j:0\le j\le k,\ hj+v_p\binom{k}{j}<\ell\}.
\]
For $b=0$ the cutoff is $pk$. In the unshifted binomial case it is $p(k-J(h))$. In the shifted one it is $pk-(p-1)J(1)$. The coefficients in the binomial model start at different degrees, and the first surviving one has a unit as the leading factor after extracting the indicated power of $p$. In (3) take the **sum** at each degree before testing. For $p=2,b=5,k=3,\ell=3$ we have $g=20+10t+t^2$. The terms at degree four of $g^3$ are $60$ and $300$, each of valuation two. Their sum has valuation three. The first nonzero degree modulo eight is five.

For $p=q=3,n=5,k=4,\ell=2$ the upstream sufficient cutoff is six. At the marks $2,1,0$ the exact values are $9,10,12$. For $k=3,b=2$ the value is nine because the first binomial carry is now present. These are local improvements. [Line congruence](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Varieties/Pascal/LineCongruence.lean#L137-L151) and [the limiting argument](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Varieties/Pascal/LargePlaceTypeLimit.lean#L182-L209) impose further simultaneous conditions. A gain at one mark alone need not improve their common scale.

## All binomial factors by a nested set of witnesses

Let $B$ be the size-$m$ multiplication matrix for $(z+p^h)^k$ in one chain. Start with $S_0=\{0,\ldots,k-1\}$. Define the cost of a $k$-set
\[
 E(S)=h\left(\sum_{x\in S}x-\binom{k}{2}\right)
   +\sum_{e\ge1}\sum_{a\bmod p^e}
             \binom{\#\{x\in S:x\equiv a\bmod p^e\}}{2}
   -\sum_{i=0}^{k-1}v_p(i!).
\]
The sum is finite for a set of distinct integers. It counts every unordered pair once for each common initial segment of the digits read from least significant to most significant.

**Minor formula.** If the first $j$ columns use rows $R\subset\{0,\ldots,\min(m,k+j)-1\}$ with $|R|=j$, take their complement $S$ in $\{0,\ldots,k+j-1\}$. The determinant has valuation $E(S)$. Larger row indices give a zero row. To see the formula, first extract powers of $p^h$ by expansion of the determinant. Each nonzero permutation term has total exponent $kj-\sum R+\binom{j}{2}=\sum S-\binom{k}{2}$. The remaining matrix is a minor of
\[
     U_{r,l}=\binom{k}{r-l},\qquad 0\le r<k+j,\quad 0\le l<j.
\]
A matrix annihilating $U$ is $W_{i,r}=(-1)^r\binom{r}{i}$, $0\le i<k$, by the $k$-th finite difference of a polynomial of degree less than $k$. The first $j$ rows of $U$ have determinant one. The last $k$ columns of $W$ have determinant of magnitude one by Vandermonde on consecutive integers. On normalizing those blocks to identities we have $\binom{I}{C}$ and $(-C\ I)$. Expanding in the identity columns or rows gives equality of the absolute complementary minors. On $S$ the Vandermonde formula gives
\[
               |\det W_S|=\frac{\prod_{u<v\in S}(v-u)}
                                    {\prod_{i=0}^{k-1}i!}.
\]
Taking valuations proves the claim. The first-column result therefore gives the $j$-th determinantal valuation as the minimum cost of a $k$-set containing the forced tail $[m,k+j)$.

**One replacement suffices.** At size $j$ put $x=k+j-1$. If $x<m$, keep $S$ and append row $x$. Otherwise choose $a\in S$ with $a<m$ minimizing
\[
              h(x-a)+\sum_{y\in S\setminus\{a\}}
                   \big(v_p(x-y)-v_p(a-y)\big).
\]
Replace $a$ by $x$ and append row $a$. The price at each step is the corresponding Smith valuation, zero in the first case. This gives a nested sequence of optimal minors with fixed initial columns.

For the proof use the tree of residue classes down to a level separating the entire finite ground set. Compare the old optimum $S$ with a new optimum $T$ containing $x$. Starting at $x$, ascend through nodes whose $T$-count exceeds their $S$-count. The root has equal counts. At the first ancestor with nonpositive difference, some other child has negative difference. Descend through such children to a leaf $a\in S\setminus T$. Interchanging $x$ and $a$ between the sets cannot raise $E(S)+E(T)$. Each affected node moves one selection from its larger count to its smaller count, and the linear terms cancel. The forced old tail is in both sets. Thus $a<m$, the altered $T$ is feasible for the old problem and the altered $S$ for the new problem. Optimality forces equality. This proves the single replacement rule, including ties. When $x<m$ the initial set is still feasible with cost zero, which is already minimal by integrality. The initial cost for $j=0$ is also zero.

A first example has $p=2,m=3,k=7,h=1$. The row sequence is $2,0,1$ with prices $5,8,8$. The bottom two rows give cost fourteen at size two. Rows $2,0$ give thirteen. A row selected by the digit interactions changes the best witness even in this three-row example.

## What the observer learns

The histogram in [Campaign XI](../../campaign11_math.md#recovery-with-uncertain-observations) charges each $c_j=v_p\binom{k}{j}$ without its address. In the unshifted case the successive cutoffs as $\ell$ increases give exactly the strict right-to-left minima of $hj+c_j$, with their addresses and values. Equal values select the larger index. This is a different observation of an indexed cost sequence. For example $[0,1,0]$ and $[0,0,1]$ have equal histograms and give different records at height one. These are comparison arrays, with only the first a binomial valuation row for $p=2$.

For a real binomial row $k\ge1$ **the least positive integral height at which every index appears** is
\[
             h_{\min}=1+\max\left(0,\lfloor\log_p k\rfloor-v_p(k+1)\right).
\]
Indeed the successive drops $c_{j-1}-c_j=v_p(j)-v_p(k+1-j)$ have positive maximum exactly when $e=\lfloor\log_p k\rfloor>v_p(k+1)$, attained at $j=p^e$. Otherwise there is no positive drop. Strict increase of $hj+c_j$ is necessary and sufficient. Marks $b=p^h$ realize every such height. In particular at the binary rows 16 and 31 the minimum heights are five and one. The row number itself mathematically determines all entries. The content of the claim is visibility through this particular family of observations.

### Checks and remaining scope

[The replay](pascal.py) constructs ordinary monomial matrices by division, checks all visible elementary divisors by modular elimination and independently checks the rectangular and square models. It exhausts the small row choices for the binomial schedule. The [tests](../../../test_composition57_gln_pascal.py) include a zero input, the infinite mark, a cancellation and the first nonconsecutive minor. The binomial proof gives all sizes. The trinomial reduction gives a finite exact calculation at each precision. A closed formula for the optimal rows of (3) and an estimate of the change in the simultaneous place comparison remain separate questions. The Lean criterion covers (1). The later normal forms and schedules are proved here on paper.
