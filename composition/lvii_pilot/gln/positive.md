# When do integral profiles have a common positive lift?

[Langlands setting](separation.md) · [Twisted application](pencil.md) · [Integer incidence basis](affine.md) · [Check](positive.py) · [Data](../../../artifacts/campaign57_pilot/gln_positive.json)

The old [projective family of Boolean partitions](flags.md) observes one linear coordinate at a time. Any pair of different directions in a plane gives a complete joint address. Yet even if **all the individual histograms** count whole objects, there need be no integer table with those histograms. The threshold is sharp, and joint observations change it exponentially.

Let $p$ be prime, $V=\mathbb F_p^r$. A projection sums weights in each fibre. Dimension $d$ means observing **all** surjections to $\mathbb F_p^d$. Use ordinary nonnegative integer entries for integral profiles. Everything here is finite. We assume no existence theorem for automorphic representations.

## 1. The mass threshold for an existing nonnegative table

If a nonnegative real table $v$ of total mass $M$ has integral $d$-dimensional projections and $M<p^d$, then $v$ is integral. This is sharp for $d<r$. The uniform weight $p^{d-r}$ has mass $p^d$ and reads one on every fibre. For a nonintegral table of integer mass $M>0$, some quotient of dimension at most $1+\lfloor\log_p M\rfloor$ detects it.

Suppose otherwise and take a least-dimensional quotient $U$ on which the induced weights $u$ are nonintegral. Its dimension $k$ exceeds $d$. Every affine line sum and every affine plane sum is an integer by minimality, including the total. Summing the $p+1$ line sums through $x$ in a plane counts that plane plus $p u(x)$. Thus $p u$ is integral and its nonzero reduction $f$ modulo $p$ has zero sum on all lines.

In the unique polynomial for $f$ with each degree at most $p-1$, the **total degree is at most $p-2$**. Indeed $\sum_{t\in\mathbb F_p}f(x+th)$ vanishes identically, including $h=0$. It is reduced in the separate variables $x,h$. For a term $c_m x^m$ of degree at least $p-1$, take $a\le m$ with $|a|=p-1$. The coefficient of $x^{m-a}h^a$ is $-c_m\prod_j\binom{m_j}{a_j}$. No other term contributes and all these binomials are units. Hence $c_m=0$.

Each parallel class has $p^{k-1}>M$ lines, so integrality and positivity give an empty line in each direction $h$. The polynomial vanishes along it. Its top homogeneous part evaluated at $h$ is the leading coefficient of the restriction in the line parameter and must vanish, since its degree is below $p$. Varying $h$ contradicts the nonzero reduced polynomial, including the constant case. This proof uses only the allowed projections and their coarsenings.

## 2. When only histograms are given

Write $N_j=(p^j-1)/(p-1)$. Choose one functional $\ell$ per projective direction, and a histogram $m_\ell$ of total $M$ for each. The unique signed table is
\[
 p^{r-1}v(x)=W(x)=\sum_{[\ell]}m_\ell(\ell x)-M N_{r-1}. \tag{1}
\]
Indeed two distinct points agree in $N_{r-1}$ directions. Conversely, summing (1) over one fibre returns its specified mass because all nonparallel fibres meet it in equal sizes. For $r=1$ the formula is just a relabeling. Rescalings must use the corresponding permutations of the bins.

For each two-dimensional subspace $\Pi$ of the dual consider the quotient $V/\Pi^\perp$ with numerator
\[
 W_\Pi(x)=\sum_{[\ell]\in\mathbb P(\Pi)}m_\ell(\ell x)-M.
\]
It has signed weights $W_\Pi/p$. At $M\le p$ **nonnegative plane quotients force a nonnegative global table**. At a given $x$, if all terms are positive then $W(x)\ge N_r-MN_{r-1}\ge1$. Otherwise take a direction $z$ with zero value there. The exact equality
\[
 W(x)=\sum_{\Pi\ni z}W_\Pi(x)
\]
holds since every other direction occurs once and $N_{r-1}$ planes pass through $z$. Consequently at $M<p$ these plane tests already give the unique integral solution. This requires a common histogram for every direction in each plane. A different coupling for each pair would miss the requirement.

The relaxation to real nonnegative plane tables fails already at $M=p+1$, $r\ge3$. Take $m_\ell(b)=1+\mathbf1_{b=b_\ell}$ with every $b_\ell\ne0$. All $W_\Pi$ are nonnegative, whereas $W(0)=1-N_{r-1}<0$. This particular counterexample concerns nonnegative plane tables, with integrality imposed only on single coordinates.

There is also a useful general test. If the signed table has integral nonnegative projections of dimension $d\ge2$ and $M\le p^{d-1}$, it is nonnegative, hence integral by §1. If $v(x)<0$, average the masses of all codimension-$(d-1)$ flats through $x$. A point other than $x$ is included with frequency $(p^{r-d+1}-1)/(p^r-1)<p^{1-d}$. The average is below one, hence some such flat $H$ has mass zero. The sum of the masses of all hyperplanes in $H$ through $x$ equals $N_{\dim H-1}v(H)+p^{\dim H-1}v(x)<0$, contradicting the rank-$d$ readings.

## 3. Complete boundary test at $M=p$

In each plane quotient, for each direction mark the empty lines, and put $a-1$ positive tokens on a line of mass $a>1$. Tokens and empties balance in that direction. Let $D_\Pi$ count its empty lines over the whole plane. Then $W_\Pi(x)$ is one plus the incident positive tokens minus the number of empty lines through $x$.

* **Existence.** Along each empty line, its intersections with other nonparallel empty lines must agree, as a multiset of points, with its intersections with the nonparallel positive tokens. This follows from zero mass at every point of the line. Conversely it gives $W_\Pi=0$ there, and elsewhere $W_\Pi\ge1$. Apply §2.
* **Integrality.** Given existence, the table is nonintegral precisely if some plane has $D_\Pi\le p-2$. In a nonintegral plane $W_\Pi\bmod p$ is a nonzero polynomial of degree at most $p-2$ by §1. Every empty line gives a distinct linear factor, by an affine coordinate substitution and the degree bound. In an integral plane there are $p$ points counted with repetitions. Each pair lies together on at least one line, so
\[
 \binom p2\le\sum_L\binom{m_L}2\le(p/2)D_\Pi.
\]
Thus $D_\Pi\ge p-1$. Nonintegrality anywhere is already visible on a plane by §1.
* **Maximum denominator.** For $r\ge2$ let $D$ count the empty hyperplanes in the original data. The common denominator of $v$ is $p^{r-1}$ exactly when $D\le p-2$. In one direction of proof, $W\bmod p$ is nonzero and has zero line sums. Indeed the projection onto the quotient by any line has denominator dividing $p^{r-2}$ by (1). The degree and empty-factor arguments still apply. In the converse direction $0\le W\le1+D<p$ everywhere and it is positive somewhere.

For example, on $\mathbb F_p^2$, $p\ge5$, mark $x=0,y=0,x+y=1$ empty and put one token on each of $x=1,y=1,x+y=0$. The intersections match on each empty line. This supplies a nonintegral example with three exceptional directions. All weights of every nonintegral example at mass $p$ are below one, since subtracting a whole point would reduce to §1.

## 4. Missing directions

Here assume an existing nonnegative $v$. An imputed histogram is subject to the same lifting requirement as the original ones.

When $M<p$ one missing direction in a dual plane is harmless. Choose an empty line of a known direction. It crosses every line in the missing family, and nonnegativity forces zero weight at the crossing. Formula (1) on the plane then gives the missing entries as integers.

With two missing directions the same conclusion holds if $M<p-1$. Use coordinates $x,y$ for their unknown profiles $a(x),b(y)$. A known direction has two distinct empty parallels $y=\alpha x+c_i$, with $\alpha\ne0$. At each crossing $a(x)+b(\alpha x+c_i)$ is integral. Hence $b\bmod1$ is invariant under a nonzero translation, and is constant since $p$ is prime. The fractional parts cancel those of $a$. The plane numerator is thus integral. Its line sums modulo $p$ are constant within each parallel family, including the missing ones. The coefficient argument of §1, now applied to positive degrees in $x$ in the line sum, bounds its degree by $p-1$. At least $2(p-1)$ known empty lines force the polynomial to vanish. Thus the plane table is integral.

This is sharp on the plane. Put half a unit at every nonzero point on either coordinate axis. At mass $p-1$ each form with both coefficients nonzero sees one at every nonzero value and zero at zero. The two coordinate readings are nonintegral.

For $r\ge2$ any $N_{r-1}$ omissions at $M<p$, or $2N_{r-1}$ at $M<p-1$, can be completed in this sense. Through a missing direction there are $N_{r-1}$ projective lines partitioning all other directions. Some such line has at most zero or one **other** missing direction respectively. Iterate. These are sufficient counts in higher dimension. This argument proves integrality for an existing table. It does not assert uniqueness from partial data.

## 5. Checks

The [independent enumeration](positive.py) starts from directional histograms, including inconsistent ones. Among all 2,187 arrays on the binary three-space at mass two it finds 51 positive solutions. Of those, 36 are integral, 14 have denominator two and one has denominator four. Among 10,000 arrays in the ternary plane at mass three there are 165 integral and 25 positive nonintegral solutions. Every listed case was also projected back to its input histograms. The [small tests](../../../test_composition57_gln_positive.py) check signed inversion and the rescaling of the dual plane coordinates independently.
