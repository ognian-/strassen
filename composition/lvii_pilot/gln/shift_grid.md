# Buying orientation with imaginary translations

[Analytic measurement](automorphic.md) · [Real versus complex traces](real_traces.md) · [Circle returns](angles.md) · [Code](shift_grid.py) · [Archive](../../../artifacts/campaign57_pilot/gln_shift_grid.json)

A norm phase gives a way to restore a complex jump when the apparatus returns just its real part. There is a sharp tradeoff between the number of copies installed against erasure and the number of powers that a **single** design can measure stably.

## First fix the timing of the choices

Translate $X(s)$ to $X(s+i\tau)$ in [(1)](automorphic.md#the-resolvent-on-the-line-and-away-from-it). The weight in the zero sum changes. The **local jump** at $h$ nevertheless changes exactly to $e^{-i\tau h}J_X(h)$ by the Euler expansion. This statement concerns an imaginary shift, corresponding to a unitary norm twist where available. It does not identify the two full waves by modulation.

For an arbitrary complex scalar jump one real measurement is insufficient. With $e$ erasures, $e+2$ tests suffice **simultaneously** at all log-integers $h=\log n>0$. Use the shifts $j\pi/\log(3/2)$ for $0\le j\le e+1$. Any two corresponding real linear forms are independent since $\log n/\log(3/2)$ is irrational. A rational value would imply a positive power of $3/2$ integral. The lower bound charges only the two coordinates of the arbitrary unknown at a single date. Eigensystem constraints can change that task.

Independence gives no uniform conditioning for all powers of even one prime. For any finite choice the simultaneous returns of all phase differences come arbitrarily close to zero. To see this, put consecutive multiples of the phase vector into a grid of small boxes in a torus and take a difference between two in one box. Exact returns can be repeated.

## After disclosing $p$, before disclosing the power or the losses

Now take $s=e+2$ shifts to withstand any $e$ losses. Fix one rational prime $p$ and a maximum exponent $D\ge1$. Write $x_j=\tau_j\log p/\pi\bmod1$. The absolute determinant at $p^a$ of a surviving pair of real measurement rows is $|\sin(\pi a(x_j-x_i))|$. The least singular value is $\sqrt{1-|\cos(\pi a(x_j-x_i))|}$. Both objectives increase with the same minimum spacing
\[
  \Delta(s,D)=\max_{x\in(\mathbf R/\mathbf Z)^s}
       \min_{\substack{i<j\\1\le a\le D}}\|a(x_j-x_i)\|_{\mathbf R/\mathbf Z}.
\]
It concerns errors in the recovered jumps, before any Newton recurrence. Set $M=\max(s,D+1)$ and
\[
 K=\min\{k\ge M:\ k\nmid ab \text{ for all } 1\le a\le D,\ 1\le b<s\}.
\]
The condition is symmetric in $s,D+1$. The search terminates since $(s-1)D+1$ works.

**Exact results.**

* Always $1/K\le\Delta\le1/M$. If $K>M$ there is a gap all the way to $1/(M+1)$, meaning $\Delta\le1/(M+1)$.
* Thus $\Delta=1/K$ whenever $K\le M+1$, including all $s\le3$ or $D\le2$. For two shifts the optimum is $\sin(\pi/(D+1))$ in absolute determinant. For three and $D\ge2$ take the first odd denominator at least $M$.
* The [finite certificate](../../../artifacts/campaign57_pilot/gln_shift_grid.json) gives $\Delta=1/K$ for **every** $2\le s\le64$ and $1\le D\le63$, over arbitrary real shifts. In particular $(s,D)=(4,7)$ and $(8,3)$ both require denominator 11 in the optimum. The formula outside the proven cases is a conjecture. The proposed optimizer always takes $x_j=j/K$ starting at zero.

The first lower bound follows immediately from those angles. The two upper bounds giving $1/M$ are circle packing of the $s$ shifts, and circle packing of $0,x,\ldots,Dx$ for any single difference $x$.

### Why there is a gap

Assume a spacing strictly above $1/(M+1)$ is possible.

**If $M=s$**, a failure of the $K$ test at $M$ gives a divisor $g$ of $s$ in $[2,D]$ by taking $\gcd(s,a)$ for an offending product. Order the shifts around the circle. Every arc of $s/g$ successive gaps has length $u>s/(g(s+1))$. Since $\|gu\|>1/(s+1)$ this forces $u>1/g$. The average of all such arcs is exactly $1/g$, impossible.

**If $M=D+1>s$**, take any difference $z$ in $(0,1)$ and its surrounding Farey neighbours $a/b<c/d$ of order $D$. They have $bc-ad=1$ and $b+d>D$. These facts follow inductively from adjacent fractions $0/1,1/1$ by inserting their mediants. Between an adjacent pair of determinant one every reduced fraction is a positive integral combination of the two numerator-denominator columns, so the first insertion has denominator $b+d$.
Writing $\epsilon=1/(M+1)$, we need $bz-a>\epsilon$ and $c-dz>\epsilon$. Combining gives $1>(b+d)\epsilon$, hence $b+d=M$. The possible differences lie within $1/[M(M+1)]$ of the reduced mediant $(a+c)/M$ since the distances from the mediant to the two allowed endpoints are $(1/M-\epsilon)/b$ and $(1/M-\epsilon)/d$.

Round the differences to these mediants. They must be consistent modulo one around every triangle because the sum of the three errors is strictly less than $1/M$. Thus the shifts round relative to the first shift to $s$ residues modulo $M$, all pairwise differences units. For every prime $\ell\mid M$ this forces $s\le\ell$. Consequently every $1\le b<s$ is a unit modulo $M$, and $M\nmid ab$ when $1\le a\le D$. In both cases the assumed spacing implies $K=M$.

### How the continuous certificate works

To rule out spacing strictly above $1/K$ consider an ordered pair difference in a Farey interval as above. The exact allowed interval is
\[
 \left(\frac{a+1/K}{b},\,\frac{c-1/K}{d}\right),\qquad b+d<K .
\]
Necessity follows from the endpoints. Every other fraction with denominator at most $D$ lies outside the Farey interval. For a fraction on the left, its denominator times the distance from $z$ is at least $bz-a$ or $c-dz$ in the following precise sense. Express its numerator-denominator column in the unimodular endpoint basis. On the left the first coefficient is a positive integer and the second nonpositive. The linear residual is therefore at least $bz-a$. The right case is symmetric. This proves sufficiency even with unreduced fractions.

After multiplying distances by $K\operatorname{lcm}(1,\ldots,D)$, all interval endpoints are integers. No rounding of the variables is performed. Sort the shifts, translate the first to zero, and retain every strict inequality on each difference. Initially use just cyclic gap bounds. Each branch adds a pair of inequalities from one of the surviving intervals. Transitive path bounds close by shortest distances. A directed cycle of nonpositive cost contradicts strict feasibility. Conversely, when every cycle has positive cost a sufficiently small common slack on all edges leaves no negative cycle and ordinary shortest distances give a realization. Equivalently a feasible new interval must overlap the current open interval for that difference. Adding both edges preserves positive cycles if it overlaps, since a simple cycle using both is their two-cycle. The routine stops with an error on any surviving complete branch.

For narrow intervals one can first put all differences from the origin into distinct intervals. Two of them cannot share an interval of width at most $1/K$. Retain each increasing selection whose pairwise difference intervals intersect the allowed union. This clique filter is only a necessary condition. Coupled constraints are still needed, for example at $(6,23)$. [Independent controls](../../../test_composition57_gln_shift_grid.py) check each update against a full shortest-path computation, the intervals against rational samples, and strict feasibility after weakening the proposed bound.

Finally, increasing $s$ or $D$ can only reduce the optimum. If one immediate predecessor has the same $K$ its upper bound suffices. This leaves only the corners in the archive after using the two elementary bounds. Of 3,969 pairs in the table, the two elementary bounds settle 1,086 and 934 respectively. Monotonicity carries another 1,919. Only 30 require interval checks. It also checks the symbolic identity [(1)](automorphic.md#the-resolvent-on-the-line-and-away-from-it) and a degree-nine instance of [(4)](automorphic.md#which-local-information-survives) with residue degrees one, two and three and a repeated eigenvalue.
