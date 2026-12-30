# Buying the order after seeing the unmarked list

[One mark](one_variable.md) · [Integral interpolation](newton.md) · [First returns](turns.md) · [Finite checks](adaptive.py)

What is the smallest return order we must be ready to buy, when the untwisted observation arrives first? The answer connects the first-return polygons, set unions, products, incidence and the Langlands twist argument. One slot gives a summatory totient. For more slots the exact answer is a weighted covering problem on an ordinary multiplication table.

## The question and answer

Fix $r\ge1$. There are $r+1$ possible mark counts $j=0,\dots,r$. The unknowns $X_j$ are arbitrary finite multisets of nonzero complex roots. First see their unmarked union with multiplicities, $U=\sum X_j$ of length $N$. Choose a character value $z$ of finite order $m$, paying for that **effective order**. Use
\[
              Y_k=\sum_{j=0}^r T_z^{kj} X_j,\quad k=1,\ldots,r.
\]
Here $T_z$ multiplies each entry by $z$. The chosen order must guarantee the endpoint list $X_r$ for every division of the given $U$. The other sizes are unrestricted. Asking instead for **all** the lists gives the very same worst-case price. This is the grouped-list model in the [integral interpolation experiment](newton.md). The bound need not be sharp on products constrained to come from independent slots, or when the ranks are supplied. It is not a claim about a minimal global character conductor.

Call an order blocked if two such divisions of $U$ give the same readings but different required answers. For $K\ge1$, let
\[
 B_r(K)=\min_D\sum_{d\in D}\varphi(d),\qquad
 \{1,\ldots,K\}\subseteq\{1,\ldots,r\}\,D ,
\]
where $D\subseteq\{1,\ldots,K\}$ is closed under divisors, the product is the ordinary set of products, and $\varphi(1)=1$. Set $B_r(0)=0$.

**Theorem.** The minimum length of an unmarked list blocking *all* orders $1,\ldots,K$ is $B_r(K)$. Hence the worst minimum effective order is
\[
                1+\max\{K:B_r(K)\le N\}.
\]
It does not matter which primitive root of each order is supplied. The result holds also for $N=0$ with one as the least positive order.

### The polygons attaining the bound

Use the union $\bigcup_{d\in D}\mu_d$ of the centered regular polygons, **one copy per distinct root**. The first-return layers, roots of exact order $d$, have sizes $\varphi(d)$ and are disjoint. Since $D$ is closed under divisors, the cost is exactly the length of this union.

Write $m=h d$ with $1\le h\le r$ and $d\in D$. Move $\mu_d$ as a whole from level $r$ to level $r-h$ and leave all other entries unchanged. The relative rotation $z^h$ permutes this polygon, so the two assignments agree on every reading and differ at the endpoint. Pad with arbitrary common entries if needed. The witness used against one order need not be used against another.

### Why offset polygons, signed cancellations and larger multiplicities cannot do better

Take a blocking list. Put $L=\operatorname{lcm}(1,\ldots,K)$. Within each $\mu_L$-orbit meeting the support of $U$, choose an origin and identify the orbit with $\mu_L$. Take the union $S$ of the resulting supports. It has size at most $N$. For each $m$ one can restrict a witnessing difference of assignments to just one orbit where the required target differs. All rotations preserve that orbit. Thus $S$ supports a nonzero difference vector for that $m$.

More precisely, let $f$ be a nonzero component of the difference, at label $j$. For endpoint recovery use $j=r$. On taking Fourier coefficients at a character $\chi$ of $\mu_L$, the equations at $k=0,\ldots,r$ have nodes $\chi(z)^a$ for $0\le a\le r$. Group equal nodes. The Vandermonde matrix on the resulting distinct nodes has independent columns. Therefore $\widehat f(\chi)$ can be nonzero only if $\chi(z)^j$ collides with some other node, hence $\chi(z)^h=1$ for some $1\le h\le r$. In particular
\[
            f\in\sum_{1\le h\le r} \operatorname{Inv}
                  (\mu_{m/\gcd(m,h)}),
\]
where $\operatorname{Inv}(H)$ consists of functions invariant under translation by $H$. This is a linear span. A function in it need not itself be invariant under any one of the indicated groups.

Use the product of prime-power coordinates of $\mu_L$. In one coordinate of size $p^a$, order the elements so that the initial $p^e$ elements form the subgroup of order $p^e$ for every $0\le e\le a$. Replace every fibre of $S$ in this coordinate by the initial segment of the same size. This operation preserves cardinality and is independent of $m$.

Here is the key claim about compressing the **support of a sum**. Suppose $f\ne0$ belongs to a sum of spaces indexed by candidate subgroups $H$ and vanishes off the current support. Write each space as $V_{e(H)}\otimes W_H$, where $V_e$ means constant on cosets of the local subgroup of size $p^e$ and $W_H$ imposes the other coordinates' invariances. Choose the largest $e$ for which $f$ is constant on every such local coset. If $e<a$, subtract two slices within one coset of size $p^{e+1}$ so as to obtain a nonzero function $v$ of the remaining coordinates. All terms with $e(H)>e$ cancel. If $e=a$, take any nonzero slice. In both cases
\[
                 0\ne v\in\sum_{e(H)\le e} W_H.
\]
Where $v$ is nonzero at least one original slice was nonzero, hence at least $p^e$ elements were in the corresponding support fibre. After compression the support contains the initial $p^e$ elements times the support of $v$.

Repeat on the remaining coordinates with the surviving candidates. Compression in the next coordinate is monotone under inclusion, so the previously obtained rectangular part persists with its remaining support compressed. At the end at least one candidate survives. Its entire centered subgroup is contained in the compressed $S$. This proof works simultaneously for the different witnesses of all $m$ because the support operations are the same for every witness.

Let $D$ consist of the $d\le K$ for which the centered $\mu_d$ lies in that final support. It is closed under divisors. For each $m\le K$ it contains $m/\gcd(m,h)$ for some $1\le h\le r$, exactly the required multiplication-table cover. Its distinct first-return layers use at most $|S|$ points. This proves the matching bound. It also shows $K\le rN$ whenever $K$ consecutive orders are blocked, so the displayed maximum is finite.

### An instructive failure of a simpler argument

At $m=6,r=4$ on a single orbit let $f$ be the indicator of the even exponents minus the indicator of exponents divisible by three. Its support is $\{2,3,4\}$. Take differences $(f,f,0,-f,-f)$ across the five lists. The coefficients sum to zero separately on each residue class of indices modulo two and separately modulo three. Therefore the respective two periodic parts cancel on every reading. Taking the positive and negative parts gives two actual assignments with two copies of each supported element. Their endpoint lists differ, yet this support contains **no** full translate of $\mu_2,\mu_3$ or $\mu_6$. The centered cover is optimal after compression. It is not a recognition test for every uncompressed list.

## Exact solutions for one, two and three slots

Let $\Phi(x)=\sum_{d\le x}\varphi(d)$. For one slot the possible differences are constant on full orbits. This gives another proof of $B_1(K)=\Phi(K)$. For two slots all odd $d\le K$ are forced. So is every $d\le K/2$, by the demand at $2d$ and downward closure. Together they suffice.

For three slots start with
\[
  D_*=\{d\le K:(d,6)=1\}
       \ \cup\ \{d\le K/2:3\nmid d\}
       \ \cup\ \{d\le K/3\}.
\]
Remove **exactly** the multiples of six in $(K/6,2K/9]$. The resulting set is optimal. In particular at $K=27$ we remove the layer of order six. The layers of orders four and nine already cover the demands at twelve and eighteen. The optimum is 128 vertices.

Here is a proof. In $D_*$ the largest permitted divisor from $\{1,2,3\}$ of each demand always works. Every $d\le K/6$ is forced by the demand $6d$. Integers coprime to six are forced by themselves, the other $d\le K/2$ coprime to three by $2d$, and odd multiples of three up to $K/3$ by $3d$.

One may restrict the search to subsets of $D_*$. First remove all multiples of two or three greater than $K/2$ in decreasing order. Each such element can cover only itself and an appropriate proper divisor remains. For a multiple $d=3u$ in $(K/3,K/2]$, the only further demand is $2d$. Replace $d$ by $2u$, which costs no more since $\varphi(2u)\le\varphi(3u)$. Every proper divisor of $2u$ is at most $K/6$ and already forced. The original demand $d$ is covered via $u$. This leaves no elements outside $D_*$.

The only remaining possible deletions are multiples of six in $(K/6,K/3]$. Those above $2K/9$ are forced by $3d$, since $3d/2$ is a multiple of three above $K/3$. For the others, $2d$ is covered by $2d/3\le K/6$ and $3d$ by $3d/2\in(K/4,K/3]$, a retained multiple of three. The demand $d$ itself uses $d/2$. No larger multiple of a deleted $d$ belongs to $D_*$. This proves the formula.

| Unmarked length $N$ | 1 slot | 2 slots | 3 slots | 4 slots | 5 slots |
|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 3 | 4 | 5 | 6 |
| 6 | 5 | 5 | 7 | 7 | 7 |
| 18 | 8 | 9 | 11 | 11 | 11 |
| 36 | 11 | 13 | 13 | 16 | 17 |
| 132 | 21 | 24 | 28 | 29 | 31 |
| 216 | 27 | 31 | 35 | 37 | 41 |

Entries are the worst **minimum effective orders**, with the unmarked list disclosed before the choice. The reading count is $r+1$. The row labels simply choose lengths for comparison. No identification of the 132 Catalan states or the 216 Theory 150 columns with Satake lists is needed.

## Growth at fixed slot count

The first three worst minimum orders are asymptotic to
\[
             \frac{\pi}{\sqrt3}\sqrt N,\qquad
             \frac{2\pi}{3}\sqrt N,\qquad
             \frac{9\pi}{\sqrt{143}}\sqrt N
\]
respectively. The first is particularly useful in the one-summand experiment. Without disclosing the base, $N+1$ suffices for arbitrary decompositions and no smaller fixed order works uniformly. Seeing the base changes the exponent.

For details, write $\Phi_D(x)$ for the sum restricted to $n$ coprime to $D$. Then
\[
 \Phi_D(x)= \frac{3}{\pi^2} x^2\prod_{p\mid D}\frac p{p+1}
                   +O(2^{\omega(D)}x\log(2x))\qquad (x\ge1)
\]
where $\omega(D)$ counts distinct primes. Indeed expand $\varphi(n)=\sum_{ab=n}\mu(a)b$, sum $b$ coprime to $D$ by inclusion–exclusion with error $O(2^{\omega(D)}x/a)$, and complete the absolutely convergent series $\sum_{(a,D)=1}\mu(a)/a^2$. Apply this to the sets above. Relative to $3/\pi^2$, the three quadratic coefficients are $1,3/4,143/243$. For the last, the three pieces contribute $1/2+1/16+1/36$ and the deletion costs $(1/12)(4/81-1/36)$.

The same order of growth holds for every fixed $r$. We give an exact series for the constant to avoid assuming independence of the cover choices. Write $L_r=\operatorname{lcm}(1,\ldots,r)$, $R$ for the product of primes through $L_r$ and call a number smooth here if it uses only these primes. Let $F_r(x)$ be the cover minimum restricted to smooth demands and smooth layers through $x$, with the same divisor closure. Then
\[
 B_r(K)=\sum_{b\le K,\,(b,R)=1}\varphi(b)\,F_r(K/b).
\]
Indeed each integer has a unique decomposition $ab$, with $a$ smooth and $(b,R)=1$. All possible multipliers at most $r$ act in the $a$ component. Any layer $a\le x/L_r$ in a section is forced by the demand $L_ra$. Thus if $b$ properly divides $b'$ the entire section at $b'$ sits within the forced part at $b$, since $b'/b>L_r$. Divisor closure across sections is automatic. This proves both inequalities.

For the jumps $f_r(a)=F_r(a)-F_r(a-1)$ one has $0\le f_r(a)\le a$, by restriction and by adding the divisors of $a$. Only smooth indices can have nonzero jumps. Switching sums gives
\[
 B_r(K)=\sum_{a\le K} f_r(a)\Phi_R(K/a)
       \sim c_r K^2,\qquad
 c_r=\frac{3}{\pi^2}\prod_{p\mid R}\frac p{p+1}
                       \sum_{a\ge1}\frac{f_r(a)}{a^2}.
\]
Dominated convergence applies since the reciprocals of the smooth numbers sum to a finite Euler product. The worst minimum order is therefore asymptotic to $\sqrt{N/c_r}$.

## What changes as the number of slots grows?

The [joint analysis](buchstab.md) gives a uniform equivalent with Buchstab's delay equation for every growing number of slots. One consequence is $M_r(N)\sim\sqrt{r^2+N\log N}$ for $r\ge N^{1/4}$. It also explains why using only the ordinary prime count at smaller slot counts would miss a term.

The [finite checks](../../../artifacts/campaign57_pilot/gln_adaptive.json) include direct assignment collisions and all shorter lists up to rotation on the small joint clocks, searches over all subsets of possible return layers, and 360 comparisons of the three formulas with independent optimization. These are grouped-list counts. See [the single selected conjugate](one_variable.md) for what the corresponding local application assumes.
