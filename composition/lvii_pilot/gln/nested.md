# When integral twist readings admit actual lists

[Newton and Smith factors](newton.md) · [Reading one label](one_variable.md) · [The tensor condition that comes next](boundary.md) · [Checker](nested.py) · [Record](../../../artifacts/campaign57_pilot/gln_nested.json)

An unramified character rotates the eigenvalues on restriction to a cyclic group of order $m$. In a product with $r$ marked slots, collect the eigenvalues with exactly $a$ marks into the list $X_a$. A free orbit can be numbered by $\mathbb Z/m$. In each orbit the observed histograms are
\[
             Y_k=\sum_{a=0}^r T^{ak} X_a,\qquad
             (T v)(t)=v(t-1),\qquad 0\le k\le r.
\]
We use all these readings. The recurrence in the [preceding note](newton.md) makes any further power redundant. The results here concern grouped lists. Requiring them to be products of the same original factors imposes additional conditions.

**A criterion with prescribed ranks.** Suppose some signed integral table gives the readings and the required size of each list, and some nonnegative rational table does so too. Then a nonnegative integer table is guaranteed for every such input **if and only if at most one distinct prime dividing $m$ is at most $r$**. Total ranks over any finite number of free orbits are allowed. The first failure has $m=6$, $r=3$ and ranks $(3,6,6,5)$. All its readings are nonnegative integers. Doubling suffices, and every odd multiple fails. Forgetting the ranks always permits rounding when $r\le4$.

There are two separate obstructions. [Smith factors](newton.md) already test for signed integrality. Here even passing that test can leave a positivity obstruction. In particular supplying ranks to an observer can make a proposed reconstruction impossible.

## What changes can remain invisible?

Fix a signed integral solution $X$. Write another as $X+\Delta$. On the frequency of a character of exact order $d\mid m$, invisibility of $\Delta$ is equivalent to
\[
   \sum_{a\equiv u\bmod d}\widehat{\Delta_a}(\chi)=0
                   \qquad\text{for each row class }u.
\]
Indeed the different rotations on that frequency give distinct powers of a primitive $d$-th root on the occupied classes. The first as many readings as classes give an invertible Vandermonde system. For $d>r$ there is no freedom at that frequency. If ranks are given we also require $\sum_{o,t}\Delta_{o,a}(t)=0$ for every row $a$, summing over orbits $o$.

## An integer construction when the divisors are nested

The case $r=0$ is immediate. Suppose the divisors of $m$ not exceeding $r$ form a chain
\[
                 1=d_0\mid d_1\mid\cdots\mid d_s.
\]
This is exactly the stated prime condition. Use the partitions of the rows $0,\ldots,r$ and the times $t$ into residue classes modulo $d_l$ at level $l$, separately for each orbit. At level $s+1$ take all individual rows and individual times. The column blocks at each level have equal size.

For a child row class $A'$ at level $l+1$, its correction sum $\sum_{a\in A'}\Delta_a(t)$ is constant throughout each **parent** column block $B$ of level $l$. Only frequencies of orders dividing $d_l$ can survive that sum. Higher chain orders cancel because $A'$ is a union of classes for each of those orders, and orders above $r$ vanish already. At the root the total correction across all rows is zero at each time. Conversely these conditions suffice. For $d_l>1$ the parent period $d_{l-1}$ kills its order in each level-$l$ row sum. The last step bounds the period of each individual row, and the total handles order one.

Let $L(A,B)$ be the following integers on matching levels of the two partitions in an orbit. At the leaves use $L(\{a\},\{t\})=-X_a(t)$. Recursively form
\[
    H(A',B)=\max_{B'\ {\rm child\ of}\ B} L(A',B'),\qquad
    L(A,B)=\sum_{A'\ {\rm child\ of}\ A} H(A',B).
\]
Each incoming correction sum $s(A,B)$ must be at least $L(A,B)$. A child row's share of that incoming amount must work on every child column at once. In particular some nonnegative rational solution forces $L\le0$ at the root of every orbit.

**Free sizes.** These root inequalities suffice. Start with zero incoming sum at each root. Allocate at least $H$ to every child row, distributing the surplus arbitrarily. Reuse its allocation on every child column before descending. This produces integer corrections down to the leaves.

**Prescribed total sizes.** At each row class $A$ allocate simultaneously over all parent columns $B$, including their orbit labels. Use unknowns $u(A',B)$ with
\[
 u(A',B)\ge H(A',B),\quad
 \sum_{A'}u(A',B)=s(A,B),\quad
 \sum_B u(A',B)=0.
\]
The last equation follows from the required zero rank corrections and equal column sizes. Subtract the lower bounds. The row margins $-\sum_B H(A',B)$ are nonnegative by the rational witness, independently of any choices made above. The column margins $s(A,B)-L(A,B)$ are nonnegative by construction. The two totals agree since incoming sums add to zero across columns, first at the roots and subsequently by the zero row sums and the common number of children of every column. These are complete rectangular transportation tables. Match remaining row and column units greedily to obtain integral entries. Restore the lower bounds and copy the allocation to all child columns. The last allocation gives a table of nonnegative integers with the required ranks. This argument also gives a feasibility test using $X$ alone, by checking the root and row inequalities.

## How positivity fails at the first two primes

Suppose $p<q$ are the two smallest distinct prime divisors of $m$ and $q\le r$. Take one orbit. Activate four rows $0,p,q-p,q$. All other rows have prescribed rank zero. Write $i=t\bmod p$, $j=t\bmod q$, $c_i=1_{i=0}$. Take the following signed integer table.
\[
 X_p=X_{q-p}=1,\qquad
 (X_0,X_q)=
 \begin{cases}
     (-c_i,c_i)&j=0,\\
     (1,1)&j\ne0 .
 \end{cases}
\]
Choose its row sums as ranks. In every nonnegative solution the inactive rows are zero. On the active ones the only possible correction has the form
\[
 \Delta_p=U_i,\quad \Delta_{q-p}=-V_i,\quad
 \Delta_0=W_j-U_i,\quad \Delta_q=V_i-W_j
\]
where $U,V,W$ each have sum zero. Indeed a nonzero frequency needs a collision of active rows modulo its order. The differences apart from $p,q$ have absolute values $q-p,|q-2p|$, both smaller than $q$ and prime to $p$, hence prime to $m$. The two pairs at order $p$ and the single pair at order $q$ force exactly these equations. The prescribed ranks kill the constant terms.

Scale the readings and ranks by a positive integer $b$ and correct from $bX$. At every time with $j=0$, nonnegativity requires
\[
                  U_i+bc_i\le W_0\le V_i+bc_i.
\]
Every $i$ occurs. Summing gives $pW_0=b$. For an integer solution $U_i$ is integral from row $p$, and then $W_0$ is integral from row zero. Thus $p\mid b$. Conversely at unit scale choose
\[
            U_i=V_i=1/p-c_i,\qquad W_0=1/p,\quad W_1=-1/p
\]
and all further $W_j=0$. Substitution gives nonnegative rational entries throughout, so in particular the observed signed table has nonnegative readings. Multiplication by $p$ makes this witness integral. This proves the claimed failure for every excluded period and number of slots. With free ranks, adding one to row zero and subtracting one from row $p$ already works. To enforce any positive number of occupied orbits, pad each further orbit with a single entry in row zero at time zero. Readings zero and one there force all mass to remain at time zero and in rows divisible by $m$. Among active rows only zero qualifies, so even aggregate ranks leave the obstruction intact.

## A control with no ranks

For $r\le3$ only the case $r=3$, $6\mid m$ is left outside the chain argument. Take $p=2,q=3$. The displayed four-row description still holds with unrestricted $U,V,W$, since their three constant parts span all four constant corrections with total zero. The only inequalities on them are bounds on $U_i,-V_i,W_j-U_i,V_i-W_j$ with integer right sides. Simultaneously flooring $U,V,W$ respects each such difference inequality. Thus every rational nonnegative solution with a signed integer baseline rounds to a nonnegative integer solution in this case as well.

At $r=4$ the only additional case is again $6\mid m$. Put $z=t\bmod\gcd(m,4)$. On rows $0,\ldots,4$ the invisible correction has the form
\[
  (U_z-V_j,\ A_i-B_j,\ C_i,\ V_j-A_i,\ B_j-U_z-C_i)
\]
for unrestricted arrays with $i=t\bmod2$, $j=t\bmod3$. This follows from the same frequency test. At order four only rows zero and four meet. Order three pairs zero with three and one with four. Order two groups the even and odd rows. The constant parts span all total-zero constants because the available differences connect the five rows. Lower each $C_i$ to $\max_{t\equiv i\bmod 2} -X_2(t)$, preserving row two's inequality and helping row four. Every remaining condition is a difference inequality with integer bounds. Flooring the other four arrays simultaneously works.

The obstruction comes from the rank equations and the incidence of simultaneous positivity constraints. This is a question about compatibility of local lists in the [twist argument](client/README.md). It does not assert that a signed counterexample occurs as the spectrum of an automorphic representation.

## Replay

The [independent check](nested.py) compares the construction with exhaustive positive lists at six small parameter settings. Of 6,392 bounded signed inputs with nonnegative readings, 540 are repaired by forgetting **nonnegative** prescribed ranks. A separate column-by-column enumeration using the six rotations and all four ranks visits 298 nodes and finds no solution in the first failing example. The [archive](../../../artifacts/campaign57_pilot/gln_nested.json) includes the signed input, its doubled positive realization, the readings, and seven further periods. In particular the existence proof does not depend on a floating-point feasibility test.
