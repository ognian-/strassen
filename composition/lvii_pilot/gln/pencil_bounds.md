# How many distinct labels can escape detection?

[Finite twist model, notation and first obstruction](pencil.md) · [Lean comparison](separation.md) · [Examples](pencil.py) · [Replay](../../../artifacts/campaign57_pilot/gln_pencil.json)

Two questions have different answers. How small can the total number of objects be at a failure? How few labels can fail when the total is unrestricted? In both cases the observer has the packet at **every** twist. Only the hypotheses in the linked finite model are used.

## 1. When the ranks are forced

Assume $n\le p$ available labels, and initially allow $r_i(\ell)=|Y_{i,\ell}|$ to depend on the direction. Each rank is constant **modulo $p$** across directions. Consequently the ranks are fixed as ordinary integers under the local powers test. There is no fresh place here.

For $0\le k\le n-1$ consider the $k$th moment of the histogram of $\ell_*S_t$ in $\mathbb F_p$, counting every term as one at $k=0$. On one hand it is homogeneous of degree $k$ in $\ell$, at every $t$. On the other hand (1) of the finite model makes it a polynomial of degree at most $k$ in $t$, with top term
\[
 \sum_i r_i(\ell)(\ell A_i t)^k.
\]
The coefficients in $t$ are linear combinations of evaluations on the grid, since $k<p$. Thus they are homogeneous polynomials of degree $k$ in $\ell$. All relevant multinomials are units. Equivalently, we know that the sums of the tensors $r_i(\ell)(\ell A_i)^{\otimes k}$ have this property.

Fix $i$. Apply those sums to the polynomial in a covector $\xi$
\[
 \prod_{j\ne i}(\xi-\ell A_j)(h_j)
\]
where $h_j\in V$. Each total degree is $n-1$, counting the explicit factors in $\ell$. All terms except $i$ vanish. Therefore $r_i(\ell)\prod_{j\ne i}\ell((A_i-A_j)h_j)$ is a homogeneous polynomial of degree $n-1$ in $\ell$. The vectors inside the product can be chosen independently and arbitrarily by invertibility.

Take $\ell=\ell_0+s\ell_1$ with independent endpoints. Choose $k$ of those factors to restrict to $s$ and the others to one. For each $0\le k\le n-2$, the polynomial for $s^k r_i(\ell)$ has degree at most $n-2$ since it vanishes at the point at infinity. If $r_i(\ell)$ had positive degree $d$ on the affine line, taking $k=n-1-d$ would produce degree $n-1<p$, a contradiction. This connects any two independent forms. Parallel readings and repeats agree modulo $p$ by separation of the nonzero histogram frequencies. With $n=1$ the totals suffice.

There is a related statement for the power sums $b_s(\ell)=\sum_{y\in Y_{i,\ell}}y^s$ when $s+n-1<p$. Use moments of orders $s+k$ and take the degree-$k$ term in $t$, dividing by $\binom{s+k}{k}$. Then $b_s$ times any product of $n-1$ linear forms agrees with a homogeneous polynomial of degree $s+n-1$. In particular on an affine line as above $b_s$ has degree at most $s$. Indeed for $n\ge2$ its degree is initially at most $s+n-2$. If larger than $s$ multiply by $s_{\rm line}^{s+n-1-\deg b_s}$ and use the same point at infinity. For $n=1$ read off the moment at zero. Thus when $n<p$ a singleton label already gives a linear function of the direction. Its homogeneity and affinity on each independent pair force additivity, hence a point.

At $n=p+1$ even mass one need not fix the ranks, by the [variable-label example](pencil.md). This is why the distinction matters for the order of quantifiers in the comparison.

## 2. Bounded label count constrains the fractional residues

Now assume fixed ranks, $2\le n\le p$. Set $a_i=\min v_i$, $f_i=v_i-a_i$. The trajectory bound gives
\[
 \sum_y f_i(y)=r_i-qa_i\le M.                               \tag{3}
\]
Apply $n-1$ differences to the packet as a function of $x,t$, one along $(A_j z_j,z_j)$ for each $j\ne i$. Each difference kills its own summand. On the surviving $i$th summand the steps $(A_j-A_i)z_j$ are arbitrary. All such differences of $f_i$ are therefore integral.

Here are two consequences. First $h_i=p f_i$ is integral. Indeed, work modulo integers and descend from order $n-2$ through positive orders. For a difference $D$ of order $k\ge1$ choose one of its steps $u$. Its sum along $p$ translates by $u$ vanishes by telescoping. Newton expansion along $u$ gives
\[
 0=pD+\sum_{j=1}^{n-2-k}\binom p{j+1}\Delta_u^jD\quad\bmod\mathbb Z .
\]
Every displayed binomial is divisible by $p$ and the higher differences are already killed by $p$. This proves the assertion for first differences. Use $f_i=0$ somewhere, or constancy modulo integers when $n=2$. Second, $h_i\bmod p$ is a polynomial of total degree at most $n-2$. All its differences of order $n-1$ vanish, so forward differences in the coordinate directions give zero coefficients at all larger degrees in the reduced binomial basis.

If $h_i$ is nonzero modulo $p$, its top homogeneous part is nonzero at some direction. Its restriction to every parallel line there is nonzero and of degree at most $p-2$. Hence on every such line $h_i$ has positive sum divisible by $p$. Equation (3) then implies $M\ge m=p^{r-1}$.

## 3. Two exact thresholds

**With the local powers test, $r\ge3$ and $n\le p$, every packet assembles.** Section 1 fixes the ranks. We have $M\le p(p-1)<m$. Hence every $f_i$ is integral. The sum of the minima is integral and below one since $M<q$. To see that it is nonnegative, fix a trajectory achieving one minimum. The other supports together can eliminate at most $(n-1)M<q$ twists by (3). At a remaining twist all summands have their minimum, proving the assertion. Thus $\sum_i a_i=0$. A positive minimum would contribute rank at least $q/m=p$, so all minima are zero.

**Allow larger but fixed nonzero ranks.** For $r\ge3$ and $2\le n\le p$, or for $r\ge2$ and $n=2$, the least total mass at which assembly can fail is
\[
 L+n-2,\qquad L=r(p-1)+1.
\]
This holds for any given admissible shifts.

The needed [affine blocking bound of Brouwer and Schrijver](https://ir.cwi.nl/pub/9858/9858D.pdf) has a short proof. Translate a set meeting every hyperplane so that it contains zero. The polynomial $\prod_{x\ne0\text{ in the set}}(1-\ell x)$ on the dual represents the indicator of zero. Its reduced polynomial is $\prod_j(1-\ell_j^{p-1})$ of degree $r(p-1)$. Reduction cannot increase degree. Thus the set has at least $L$ points. A multiset meeting every hyperplane at least $k$ times has size at least $L+k-1$ by deleting any $k-1$ copies.

For two labels the two inputs range independently. Fixing one at its minimum shows the shifted functions $f_i$ are nonnegative integers. If $M<L\le q$, the sum of minima is an integer in $[0,1)$, hence zero. For $r\ge3,\ n\le p$ and $M<L+n-2$, use $L+n-2\le m$ and the proof in the preceding paragraph to get these same conclusions, without a rank restriction.

Set $b_i=ma_i\in\mathbb Z$. A negative $b_i=-k_i$ implies $f_i$ meets every hyperplane with multiplicity at least $k_i$ since its unshifted histogram is nonnegative. It costs at least $L+k_i-1$ points. The number of positive $b_i$ is at most the sum of those $k_i$, and each zero $b_i$ costs at least one point. Adding gives
\[
 M=\sum_i\sum_y f_i(y)\ \ge\ n+(L-2)\#\{i:b_i<0\}.
\]
Thus failure below the bound is impossible. At equality take $f$ the indicator of the union of the coordinate axes and $v_1=f-1/m$, $v_2=1/m$ pointwise. Add $n-2$ point labels. Every hyperplane meets the axes and the two constants cancel at all twists. The first inverse is negative off the axes. This example spends rank $p$ on the second label, so it fails the local powers test.

## 4. How few labels suffice for a planar failure?

Here impose the local powers test and allow arbitrary mass. If $2\le n\le p$, put $k_i=-p a_i$. These are integers in $[0,n-2]$. Indeed a positive minimum costs rank $p$ and $p k_i\le M-r_i\le(n-1)(p-1)$. If $h_i\bmod p$ has positive degree $d$, take the direction of §2. Some parallel line has zero unshifted mass because $r_i<p$. Its sum of $h_i$ is $p k_i$, and each residue occurs at most $d$ times. Filling the cheapest residues first gives, for $b=\lfloor p/d\rfloor$,
\[
 pk_i\ \ge\ d b(b-1)/2+b(p-db)\ \ge\ p(p-d)/(2d).
\]
In particular $p\le(n-2)(2n-3)$. If this bound fails all $h_i\bmod p$ are zero since they vanish at a minimum. Then the $f_i$ are integral, so $\sum k_i$ is divisible by $p$. It is smaller than $p$ by $\sum k_i\le n(n-2)$, hence zero. Thus this same bound is necessary for any failure with $2\le n\le p$.

Here are upper bounds using $A_i=iI$. Use coordinates $(x,y)$ and twist $(t,u)$.

* For $p\ge3$ take all $p$ labels. Put points at $(0,b)$ for $b\in\{0,i\}$ without repetition in each label and add $(\mathbf1_{x=1}-\mathbf1_{x=0})/p$. The only nonzero change to a directional profile is the unit moved from row zero to row one. For $t\ne0$ the corrections cancel. At $t=0$ they subtract one at every point of row zero, covered by the points because one of $u,u+1$ is nonzero and $i$ varies freely. This gives mass $2p-1$ with ranks one and two.
* For $p\ge5$ take the $p-1$ nonzero labels. Write $g_i=\delta_0-\delta_1-\delta_{-i}+\delta_{1-i}$ and $B_i=\{0,i-1\}$ with an extra $-1$ if $i=-1$. Use $v_i=g_i(x)/p$ plus points $(1,b)$ for $b\in B_i$ and $(-i,b)$ for $b\in B_{-i}$, counting multiplicities. Each rank is four and the row profiles absorb the negative corrections. In the auxiliary $(x,t)$ plane,
\[
 \sum_{i\ne0}g_i(x-it)/p=(\delta_0-\delta_1)(x)(\delta_0-\delta_1)(t)
\]
by projection onto $x-it$ and zero marginals on the two omitted axes. The two negative cells are covered because $\bigcup_{i\ne0}(B_i+iu)=\mathbb F_p$ for every $u$, and likewise with $B_{-i}$. For $u,u+1\ne0$ the two affine lists omit different values. At $u=0,-1$ the extra element fills the gap. In both constructions an unoccupied point of a negative row in an individual label gives the obstruction.

Together with the binary pencil these give exact minima **3, 3 and 4 labels at $p=2,3,5$**. At the smaller total mass $p+1$ with fixed ranks the answer is always $p+1$ labels. The unrestricted planar minimum for larger primes remains open in this analysis.

The [script](pencil.py) builds the packets, checks projection of every twist, reconstructs the signed tables and checks the full trajectory sums. It includes all six and all 24 bijections of image and kernel directions at $p=2,3$, examples through $p=11$, bounded-label failures with the rank cap relaxed, and positive controls. [Tests](../../../test_composition57_gln_pencil.py) corrupt the packets and shifts separately.
