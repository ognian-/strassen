# How many addresses can remain fixed?

[LV progression and matching basis](campaign55_ulamrank.md) · [Panel](fiftysix/splitdegree.py) · [Certificates](../artifacts/campaign56/splitdegree.json) · [Checks](../test_composition56_splitdegree.py) · [Actual shifts](campaign56_siteaddress.md) · [Wave conditioning](campaign56_sitespectrum.md)

**For $N=2m$ consecutive sites, recover the full middle primitive table from equal-sum coefficients after freely moving $r$ sites. The least $r$ is**
\[
             N-\log_2 N+O(\log\log N).
\]
This holds both over the rationals and for integral recovery. In particular the $m-2$ moves sufficient through ten sites stop sufficing at twelve. The proof uses a polynomial on the **unmoved** sites that records the ends of the pairs going over to the moved side.

The supplied lower marginals and the meaning of coefficient recovery are as in [LV](campaign55_ulamrank.md#criterion-on-arbitrary-sites). The integer conditioning here concerns the unknown signed primitive difference. Access to the coefficients of a full wave sweep is assumed. The finite complex instruments and admissible prime populations require independent checks.

## Exact prices in the small boards

| Sites | Unknowns | Best rank, one move | Two independent moves | One commonly shifted suffix | Fewest independently moved sites | Largest run left by moving a suffix independently |
|---|---:|---:|---:|---:|---:|---:|
|6|5|5|5|5|1|5|
|8|14|12|14|11|2|5|
|10|42|20|35|20|3|5|
|12|132|30|56|34|5|5|
|14|429|42|80|54|6|5|
|16|1430| | | |8|5|
|18|4862| | | |10|5|
|20|16796| | | |11|5|

The middle three columns are rational ranks, evaluated for every placement through fourteen sites up to reflection. The movement minima are sharp simultaneously over the integers and rationals. A tied suffix distinguishes only how many sites of the suffix were taken. The suffix in the last column uses separate labels on **each** moved site and the [LV five-site theorem](campaign55_ulamrank.md#sharp-threshold-when-only-a-final-segment-may-move).

## The projection on the remaining sites

Use formal variables $X_i$ on the $L=N-r$ unmoved sites at positions $P=(p_1,\ldots,p_L)$, and $Y_j$ on the other $r$. Independent labels by high binary weights mean exactly that we observe every coefficient of
\[
                  F(q^{p_1},\ldots,q^{p_L},Y)
\]
for a multilinear matching polynomial $F$ of degree $m$. No reassignment of the moved sites can separate terms still identified here.

For $0\le k\le L/2$ write $h=L-2k$ and $c(L,k)=\binom Lk-\binom L{k-1}$. On the first $L$ positions draw $k$ disjoint noncrossing pairs and leave $h$ endpoints that can be joined without crossings to a further $h$ terminal points. Use the polynomials
\[
             A(X)=\prod_{(i,j)}(X_i-X_j),\qquad
             B_{P,k}(A)=A(q^P)\prod_{i\text{ unpaired}}(1+zq^{p_i}).
\]
Read the latter as a matrix with columns indexed by these partial diagrams and rows by coefficients of $z^j q^a$. It extends linearly. One may equivalently substitute $X_i=q^{p_i}/(1+zq^{p_i})$ in $A$ and multiply by $\prod_i(1+zq^{p_i})$. Its coefficient of $z^j$ sums the terms formed by adjoining $j$ new indices to every monomial of $A$ before specialization. Complementing the chosen indices gives the coefficients at $h-j$ by reversing sums with sign $(-1)^k$, so the panel only needs $0\le j\le h/2$.

**Projection theorem.** The rational rank is
\[
           \sum_{\max(0,L-m)\le k\le L/2}
           c(r,(r-h)/2)\,\operatorname{rank} B_{P,k}.
\]
If every displayed $B_{P,k}$ has full column rank and all factors one, the full recovery has an integral left inverse. No assumption that the rational decomposition is unimodular is needed.

### Why these diagrams suffice in every characteristic

The degree-$k$ homogeneous multilinear polynomials invariant under a common formal translation are spanned by the partial diagrams just described. Here invariance is a polynomial identity, including in positive characteristic. Above half degree each coefficient vanishes by evaluating on the indicator of its subset, then translating by $-1$ to a vector with fewer than $k$ nonzero entries. Otherwise the coefficient of $X_L$ is translation-invariant of degree $k-1$ on $L-1$ slots. Inductively express it by diagrams there, and in each term pair the rightmost free slot with $L$ using the sign that produces this coefficient. What remains is invariant on $L-1$ slots and the induction continues. Independence follows from the distinct right-endpoint sets, closing the most recent open slot at every right endpoint. These are unit leading monomials in reverse variable order. The ballot count gives $c(L,k)$.

Suppose a nonzero $F$ disappears after specialization. Take its coefficients $A(X)$ of **highest** degree in $Y$, say $m-k$. Each is invariant by common translation in $X$, since translating all variables in $F$ preserves it, and lower $Y$-degrees cannot contribute to this coefficient. Thus $k\le L/2$ and $k\ge L-m$. For a matching, the substitution $x\mapsto x/(1+zx)$ on every variable divides the product by $\prod(1+zx)$ over all its sites. This identity persists for $F$. The change on the free $Y$ variables is invertible over the rational function field in $q,z$. Hence all these highest coefficients also disappear after the transformed substitution on the fixed slots alone. Equivalently $B_{P,k}(A)=0$. This proves injectivity whenever each such projection is injective over the field. Applying it over every prime field proves the integral assertion.

### Why the rank formula is exact

Over the rationals join a partial diagram $A$ on the left to a partial diagram $E$ on the right with the same $h$ unmatched slots. Average over all $h!$ ways to pair the remaining endpoints by factors $X_i-Y_j$. These polynomials belong to the full matching span by translation invariance. Their highest $Y$-parts are
\[
        (-1)^h A(X)E(Y)\prod_{j\text{ unpaired}}Y_j .
\]
The right factors are independent by complementing monomials. The distinct values of $h$ give distinct highest degrees. Counting the noncrossing diagrams across the cut proves this is a basis, since any two half-diagrams have a unique noncrossing completion.

After specialization, the average of the crossing factors is a sum of products of elementary symmetric polynomials of complementary degrees in the two free endpoint sets, with coefficients $(-1)^{h-j}/\binom hj$ for degree $j$ on the left. Thus every kernel vector of $B_{P,k}$ is lost on pairing with any $E$. Conversely choose a basis complementary to each of those kernels and use the highest-degree argument above. Independence of the right factors excludes any further loss. This gives the stated sum.

## The obstruction and its growth

For $k=\lfloor L/2\rfloor$, $h$ is zero or one and the entire test reduces to the $z^0$ coefficient. Its support is between the smallest and largest $k$-subset sums. Every polynomial contains $(1-q)^k$. If $\Delta$ is the difference of those extreme sums, this gives at most $\Delta-k+1$ degrees of freedom. For even $L$ the quotient after removing the initial monomial and this factor is reciprocal of formal degree $\Delta-k$, giving at most $1+\lfloor(\Delta-k)/2\rfloor$. The required rank is the Catalan number $C_{\lceil L/2\rceil}$. Even the weaker bound $\Delta\le k(N-k)$ therefore forces
\[
                  2^L=O(N L^{5/2}).
\]
Consequently $L\le\log_2 N+\tfrac52\log_2\log_2 N+O(1)$. Conversely leave zero and every power of two below $N$ in place. All sums at any fixed cardinality are distinct, including whether zero was selected. This attains $L=2+\lfloor\log_2(N-1)\rfloor$ even with an integral decoder. All other sites can be moved by distinct binary increments small enough to preserve order. This proves the claimed asymptotic. It leaves open whether the additive double logarithm is needed.

## Finite certificates

Failure on any subset of the unmoved positions remains a failure after leaving more positions fixed. Indeed the coefficient grouping with additional independently movable sites is finer. We enumerate possible fixed sets after translating to minimum zero and identifying reversals. These operations preserve coefficient rank. Starting at six fixed points, exclude by the span bound, by an already excluded one-point deletion, or by exact rank at $h=0,1$. For subsets of $0,\ldots,17$ the counts left at lengths 6, 7, 8, 9 are 3012, 5016, 1924, 0. Only two length-nine candidates require the final rank test. At length eight there is a single survivor on fourteen slots and none on twelve. For twenty slots the even span bound alone excludes ten fixed points, with at most 36 directions against 42 required.

Positive certificates check **every** $B_{P,k}$ by integer Hermite reduction. For twelve sites keep $0,1,2,3,4,7,8$. For fourteen through eighteen keep $0,1,2,3,4,7,12,13$. At twenty keep $0,1,2,3,7,11,14,17,19$. These tests are small. The final one uses at most 48 unknowns at a time in place of 16,796. In the reverse direction, one can now locate a failed degree and then demand a displaced site addressing that particular diagram. A stronger physical test would require the supporting prime records as well as a nonsingular coefficient projection on these larger boards.
