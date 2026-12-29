# A finite budget for the same crossing

[GLn review](../../campaign57_gln.md) · [Lean definition in the clone](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/PlanarCrossing/Defs.lean#L11-L39) · [Network certificates](crossings.py) · [Data](../../../artifacts/campaign57_pilot/gln_crossings.json) · [Lean lemmas](OneRay.lean)

The method in `gln` starts with a lower bound for a four-site gadget. Our finite question asks what it costs **before** the signed approximate operation in that proof. There are two exact answers and a measurable obstruction to extending them.

## The model and the prices

Let $N=2^k$, $k\ge1$. On cyclically ordered sites $A,B,C,D$ use the array
\[
        X(a,b',c,d)=[a=c][b'=d],\qquad 0\le a,b',c,d<N.
\]
Use the six internal indices $AB,BC,CD,DA,AC,BD$. Each corner contributes a Boolean predicate of its external letter and its three incident indices. Sum the product of those predicates over the indices. Thus the array $F$ counts accepting assignments, exactly `Seed.IsSquare`.

Fix an integer $0\le b\le k$. Each diagonal alphabet has size at most $2^b$. The two opposite sides $AB,CD$ have size at most $2^{\theta k+b}$ and the other two at most $2^{(1-\theta)k+b}$ for some real $0\le\theta\le1$. This is precisely `IsThin` with $\delta=b/k$. The parameter may be chosen afresh for every summand. Allow a nonnegative real combination of at most $2^c$ such arrays, for an integer $c\ge0$. The coefficient selects a summand globally.

**The least $c$ giving exact equality to $X$ is**
\[
      c_*(k,b)=\max\{0,\ k+(k\bmod 2)-4b,\ [k=4b\text{ and }b\text{ odd}]\}.
\]
It is attained by a sum with all coefficients one. This prices a whole number of bits for the term alphabet. The minimum cardinality between successive powers of two is a separate question.

* With the same budget for the menu as for either diagonal, the least $b$ is $\lceil(k+(k\bmod2))/5\rceil$.
* With one square the least $b$ is $\lceil k/4\rceil+[k\equiv4\bmod8]$.
* The same results hold for signed exact sums when every term admits the **same weaker cut**, for example if every $\theta\le1/2$. Our construction uses a common $\theta$.

| Input bits $k$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 12 | 16 | 20 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Shared budget $b$ | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 3 | 4 | 4 |
| One square $b$ | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 3 | 3 | 4 | 4 | 5 |

## Two cuts, then a common witness

The flattenings $AB\mid CD$ and $AD\mid CB$ both give an identity matrix of size $D=N^2$ for the target. For a square the ranks are at most the products of the four crossing alphabet sizes, by summing first over the two remaining internal indices. At least one rank is at most
\[
             R=2^{2b}\lfloor 2^{k/2+b}\rfloor^2.
\]
Each positively weighted term must be supported on the target support. Its rank on **either** cut is then just the size of its support. Covering gives $2^cR\ge D$. For a common weak cut the same inequality follows by rank subadditivity with any signs. This forces $c\ge k-4b$, strictly when $k$ is odd.

There is one more obstruction. Suppose $k=4b$ and $c=0$. Even a scalar multiple of a single square must use all capacities on both cuts. Write $h=2^b$ and $s=2^{3b}$, so $N=hs$. Necessarily $\theta=1/2$, all side sizes equal $s$ and both diagonal sizes equal $h$. Label the sides $i,j,u,l$ in cyclic order and the diagonals $p,w$.

1. For a fixed cut assignment $(l,j,p,w)$ the support on the two halves is a rectangle contained in the diagonal. Thus it contains at most one matching external pair. There are $s^2 h^2=D$ assignments and $D$ demands, so every assignment is used, each for a different demand. This holds also on the other cut $(i,u,p,w)$. Two realizations of one external demand would agree on both cuts and hence on all six indices. **Every demand has a unique internal witness.**
2. Fix $p,w$ and ignore external labels temporarily. Let $A_p(l,i),B_w(i,j),C_p(j,u),D_w(u,l)$ be the zero-one support matrices at the four sites after this projection. Consecutive products are all $J$. For example for any $l,j$ there is exactly one $i$ joining them, because any left realization can be combined with a right realization and the resulting witness is unique. This argument uses positivity of the original gate counts.
3. Associativity gives $A_pJ=JC_p$ and $C_pJ=JA_p$. Every row and column of $A_p,C_p$ therefore has the same degree $\rho_p$. The other two matrices have common degree $\sigma_w$. Multiplying row sums gives $\rho_p\sigma_w=s$ for every $p,w$, so both degrees are constant, say $\rho,\sigma$. Each supported edge at a site fixes its external letter uniquely. Indeed it can be extended using a positive row sum at the next site and the matching opposite half. Two letters could not both match that half.
4. Fix $p$. For each possible common letter $x$ of $A,C$, let $I_x$ be the set of $i$ appearing with it at $A$ and $U_x$ the analogous set of $u$ at $C$. Both sums of set sizes are at most $s\rho$. Let $m_x$ count the demands realizing $x$ at this $p$. Then $m_x\le N$ and $m_x\le h|I_x||U_x|$ by the second cut. Consequently
   \[
   hs^2=\sum_x m_x\le\sqrt{Nh}\sum_x\sqrt{|I_x||U_x|}
      \le\sqrt{Nh}\,s\rho .
   \]
   This gives $\rho\ge\sqrt s$. Rotate the argument to obtain $\sigma\ge\sqrt s$. Since $\rho\sigma=s$, both equal $\sqrt s$. This is impossible for odd $b$.

The proof uses the same witness on both cuts, a condition lost by pricing their ranks separately. It sharpens the cut check on an actual counting tensor. The [four-site extraction](../../campaign56_twohalves.md) uses signed local maps and a different support condition.

## Explicit routing attains the bound

Put $z=k-b$, $c=c_*(k,b)$. Send $b$ bits of each request along its own diagonal. The term number supplies $i$ further bits at $A,C$ and $c-i$ at $B,D$, with each quantity in $[0,z]$. Let $x=z-i$, $y=z-c+i$. Split each remaining request between its two length-two routes. Send $\lceil x/2\rceil$ via $B$ and the rest via $D$. Send $\lceil y/2\rceil$ via $A$ and the rest via $C$.

The four loads in bits, starting with $AB$, are
\[
 (a+e,\ a+y-e,\ x-a+y-e,\ x-a+e),\qquad
 a=\lceil x/2\rceil,\quad e=\lceil y/2\rceil .
\]
The two opposite maxima add to $x+y+[x\text{ or }y\text{ odd}]$. This is at most $k+2b$ when $c+4b>k$. At equality, $k$ is even. Choose $i,c-i$ both of the parity of $z$. This is possible since $c\le z$, $c$ is even, and $c=0$ with odd $z$ is precisely the excluded case. For instance start with $i=c$ and decrease it by one if the parity is wrong. The maxima again fit. Each is at most $k+b$, so a real $\theta$ assigns enough capacity to both. The algorithm chooses the smallest feasible $\theta$.

Test equality of passing bits at intermediate sites, and test the received, diagonal and selected bits against the external letter at each endpoint. Each external bit pair lies on its own connected equality path. Thus each matching demand has one term and one accepted assignment. No mismatched demand is accepted.

The program checks the prices and side capacities for every $1\le k\le128$ and every $b$. It verifies the equality components for all budgets through 16 and additional larger cases. It constructs and joins the four actual Boolean tables for small cases, including all 65,536 matching demands when $k=8,b=2$.

## What signed cancellation must pay

Group a signed sum into $U,V$ by the cheaper cut of each summand. Write $r,t$ for any upper bounds on their respective cheap-cut ranks, so one may take $r+t\le 2^cR$. These groups may each contain further signed cancellations. Put $\rho=\|U+V-X\|_F$. If $r+t>0$ then
\[
       -2\langle U,V\rangle\ \ge\
       \frac{(D-N\rho)_+^2}{r+t}-(N+\rho)^2 .
\]
Indeed the trace against $X$ on either cut is bounded above by the square root of the rank times the Frobenius norm. Project the identity onto the column space and use Cauchy–Schwarz. Therefore
\[
 D-N\rho\le\langle X,U+V\rangle
      \le\sqrt r\|U\|_F+\sqrt t\|V\|_F .
\]
Apply Cauchy–Schwarz once more and expand $\|U+V\|_F^2$. The [Lean arithmetic check](OneRay.lean) isolates the last step at $\rho=0$. The matrix trace estimate is proved here on paper.

**Equality occurs.** For binary letters and $b=0$, take
\[
 U=(b'-a)(d-c),\qquad V=[a=d][b'=c].
\]
Then $X=U+V$, both cheap-cut ranks equal one, both squared norms are four and the inner product is $-2$. To implement $U$, let $P,Q$ indicate the pairs $01,10$. Use $2P\otimes P+2Q\otimes Q-(P+Q)\otimes(P+Q)$ on $AB,CD$. Each pair predicate uses at most two labels on its own edge. $V$ uses the other two edges. The equality uses **group** ranks. It does not show a saving in the number of terms.

## The gap to the full Lean statement

In `gln`, `Near` means a real-span approximation in the entrywise norm. The outer `nearSpan ℚ` takes a rational span of *integer* arrays so approximated. If $X=\sum_i z_i Z_i$ is such a representation and $B_i$ are the respective approximants, use $U+V=\sum_i z_i B_i$ above. Now $\rho\le N\epsilon\sum_i|z_i|$. A small entrywise tolerance alone gives no uniform control of this last sum.

For one nonzero integer generator $F$ the extra operation disappears whenever $2\epsilon\|F\|_\infty<1$. Every two-by-two minor of $(Z,F)$ has absolute value below one, hence is zero. This statement is formalized in [OneRay.lean](OneRay.lean) for the actual `Seed.nearSpan`. A zero generator with $\epsilon<1$ supplies only zero. The same proof with minors of order $r+1$ works for $r$ independent generators of height at most $H$ when $(r+1)!\epsilon H^r<1$, by subtracting the approximant from the last column first. For thin squares $H\le 2^{2k+6b}$ by counting all internal assignments. With exponentially many generators this elementary determinant condition can require much more precision than the Lean model allows.

The full [statement](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/PlanarCrossing/Defs.lean#L29-L39) negates a construction required for **every** $\delta>0$, **every** constant $C$ and **all sufficiently large** $k$, with at most $2^{\delta k}$ independently shaped squares and tolerance $2^{-Ck}$. The finite results isolate why the signed and outer operations matter. They leave the sharp joint threshold for those operations open.

### The crossing-to-cost step

The separate [Lean application](CrossingCost.lean) supplies the actual obstruction `GaussianFoundations.Seed.claim` to [the constructor of the family](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/CostComplexityMeasures/Main.lean). It gives `Nonempty (Cost.ComplexityMeasureFamily K)` for every field of characteristic zero. The local run used the compiled imports and printed the axioms of the obstruction, the constructor and the application. Each lists `propext`, `Classical.choice` and `Quot.sound`. A family produced by this result still needs a proof of compatibility with any proposed new network operations. Our finite price calculations are independent of this existence argument.
