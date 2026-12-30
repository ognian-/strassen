# When the number of probe choices depends on the shape of the input

[Hecke observation model](menus.md) · [Wire obstruction](socle.md) · [Finite constructions](norms.py) · [Reproduction data](../../../artifacts/campaign57_pilot/gln_norms.json)

Suppose two lists of characters have six entries in total and we observe the unmarked product of their orbit sums on a cofinite split set. A menu of possible second readings is installed in advance. We are allowed to select just one of these after learning the first result. For the [disjointness rule](menus.md#statement), even the distribution of the six entries between the two lists can change the price.

| Group of the extension | Ranks $1,5$ | Ranks $2,4$ | Ranks $3,3$ |
|---|---:|---:|---:|
| $C_{36}$ | 7 | 7 | 7 |
| $C_2^2\times C_3^2$ | 7 | 7 | **8** |

Both rows have the same number of siblings. These are counts of choices for **one** second reading. They apply equally to a prescribed cell isolated from its rivals and to all cells mutually isolated. They use independent input entries in a conjugation-stable subgroup of the unitary characters containing the finite-order characters, with probes from the same subgroup. Repetitions are permitted. A decoder which makes use of overlaps has a different optimization problem.

## The exact formula

Let $G$ be a finite abelian group. Assume every Sylow subgroup needs at most two generators. Let $p_1<\cdots<p_d$ be the primes at which it needs exactly two. The exponents of the cyclic factors are immaterial. For input ranks $a_j$ put $S=\sum_j a_j$, $A=\max_j a_j$ and $K=S-A$. For $d\le1$ the price is $1+S$ by the scalar argument. For $d\ge2$ put
\[
  B(t)=\min\left\{\sum_i(p_i+1)u_i :
   u_i\in\mathbb Z_{\ge0},\quad \sum_i u_i-\max_i u_i\ge t\right\}.
\]
The sharp price is
\[
 \boxed{1+S+t_*,\qquad
 t_*=\max\{t\in\mathbb Z_{\ge0}:B(t)\le S+t,\quad B(t)\le2(K+t)\}.}
\]
In particular for exactly two primes $p,q$ the excess over $1+S$ is
\[
  \min\left(\left\lfloor S/(p+q+1)\right\rfloor,
            \left\lfloor 2K/(p+q)\right\rfloor\right).
\]
Thus at primes two and three, ranks $5,7$ cost 15. Adding a third plane at five allows 13 failures with ranks $5,6$ and a price of 14. Removing that last plane lowers this price to 13.

The proof below is a project deduction. It combines independent ramified character tags, the generator obstruction from integral wire recovery, a forest in the incidence graph of the largest slot, and a signed graph realizing integral norm relations. The sign of a single transport around a cycle changes the construction.

### Evaluating the bound

Put $C_j=\sum_{i=1}^{j+1}(p_i+1)$ for $1\le j<d$. The minimum is the cheapest partition of $t$ into parts $j$ of costs $C_j$. Sort $u_i$ decreasingly, which only helps the cost. Each horizontal level of width $j+1$ contributes $j$ to $\sum u_i-\max u_i$. Remove singleton levels. Shorten levels to remove surplus. Conversely stack any such partition.

For $t>0$ one need only try two possible numbers of parts. Choose $j_0$ minimizing $C_j/j$. For a fixed number $n$ of parts, the increasing first differences make the balanced partition optimal, with part sizes $\lfloor t/n\rfloor,\lceil t/n\rceil$. For the linear interpolation $C(x)$ this costs $n C(t/n)$. The sign of the derivative of $C(x)/x$ between $j$ and $j+1$ is the sign of $j(p_{j+2}+1)-C_j$, increasing with $j$. Thus the feasible floor and ceiling of $t/j_0$ suffice.

If $p_1=2$ then $C_j>C_{j-1}+C_1$ for $j\ge3$. A part of size two saves one exactly when $d\ge3$ and $p_3=p_2+2$. Then $B(t)=tC_1-\lfloor t/2\rfloor$, otherwise $B(t)=tC_1$. With only two primes use the latter.

## Upper bound on failures

Take the simultaneous independent [tags](menus.md#the-global-argument) for all $p_i$. If $b=S+t$ choices fail, choose the witness entries and a changed coordinate in each failure before evaluating any tag. For every $p_i$ the same matrix $D$ over $\mathbb Z[G]$ then admits
\[
          D Z=\operatorname{diag}(g_l-h_l)_{l=1}^b
                         \quad\text{over }\mathbb F_{p_i}[G].
\]
Here $D$ has $S$ columns. Every row on a given slot is either zero, the difference of two conjugations on one entry, or two oppositely signed group elements on different entries. This last possibility is important when an observer can exploit the entire list.

**Use the largest slot first.** On its $A$ entries join the two distinct entries of the last kind by an edge. A nonzero row involving just one entry also touches its component. Each row touches at most one component. For a component let $c,r$ count its vertices and touched rows. In components with $r>c$ mark the $c-1$ rows of a fixed spanning tree. In the rest mark all touched rows. Write $F$ for the disjoint set of marked rows, $\delta=\sum(c-r)_+$. Then
\[
                |F|\ge 2A-b-2\delta.
\]
Indeed $c-1\ge 2c-r$ in the first case, and $r=2c-r-2(c-r)$ in the second.

Restrict to tag columns outside $F$. All marked equations have zero right-hand side. On each marked tree one endpoint coefficient is a signed group unit, so solve for all vertices through one root and the $K$ entries of the other slots. All components of the second kind can be discarded since they touch no unmarked rows. These substitutions give a new diagonal factorization with
\[
  b'=b-|F|,\qquad S'=K+\#\{r>c\},\qquad b'-S'=t+\delta,
  \qquad b'\le\min(b,\,2(b-A+\delta)).
\]
Thus a row using two different entries in the same slot cannot evade the bound.

**Choose the coefficient ring after the witnesses.** Assign each remaining ratio $h_l^{-1}g_l$ with a nontrivial projection to a noncyclic Sylow subgroup to one such prime $p_i$. Label it by the unique order-$p_i$ line in the cyclic group generated by this projection. The lines lie in $V_i=G[p_i]\simeq\mathbb F_{p_i}^2$. A ratio supported only at cyclic factors can be assigned anywhere. Let $u_i$ be the least assigned count on any of the $p_i+1$ lines.

Use a scalar truncated ring of characteristic $p_s$ as in [the scalar construction](socle.md#scalar-quaternionic-and-dihedral-examples), faithful on the $p_s$-part. For every other noncyclic Sylow subgroup take a character into constants with kernel on $V_i$ equal to a least-used line. It extends to the full Sylow subgroup by taking the needed prime-power roots on cyclic generators in a sufficiently large finite field. Use faithful constants for the remaining cyclic factors. Outside the selected classes, every ratio survives. Survival of an order-$p_i$ power suffices, and different primary components have coprime orders.

Every nonzero diagonal scalar supplies its whole socle. The [wire count](menus.md#the-global-argument) gives $b'-\sum_{i\ne s}u_i\le S'$ for each $s$. Hence
\[
   \sum u_i-\max u_i\ge t+\delta,\qquad
   B(t+\delta)\le\sum_i(p_i+1)u_i\le b'.
\]
Decrementing a positive coordinate saves at least three while losing at most one unit of the constraint. Therefore $B(t+\delta)\ge B(t)+3\delta$. Substitution gives both claimed bounds on $B(t)$. A menu with one more row than the maximal failure count always leaves a good choice.

## A construction against any shorter menu

Write $R=\mathbb Z[G]$ and $N_L=\sum_{g\in L}g$. On an order-$p$ plane $V$, incidence gives
\[
     \sum_{L\subset V,\ \dim L=1} N_L-N_V=p\,1 .
\]
The identity occurs $p+1$ times before subtraction, every other point once. Also $N_V$ lies in every $(N_L)$ by coset partition.

Consider a signed incidence matrix $H$, rows edges and columns individual input entries. Each edge has one or two endpoints with coefficients $1$ or $-1$. A grounded endpoint has no column. Require that the endpoints with columns belong to different slots. Give edge $l$ a line $L_l$ and choose a generator $g_l$. It suffices that
\[
              [\,H\mid\operatorname{diag}(N_{L_l})\,]
\]
have an integral right inverse over $R$. Indeed we can then choose $Z$ such that $HZ-I$ has row $l$ divisible by $N_{L_l}$. Thus $\operatorname{diag}(g_l-1)HZ=\operatorname{diag}(g_l-1)$.

For an arbitrary installed menu and a desired cell change one probe coordinate of that cell in row $l$ by $g_l$. Let $\eta_l$ be the original desired conjugate of this probe. In additive character notation set the input variables to $Z\eta$. This uses only products, inverses and conjugations. The quantity $(g_l-1)(HZ\eta)_l$ is a difference of two entries of the first measurement. At each endpoint use its two conjugations in the order specified by its sign. Keep all other slots identical. The equality with $(g_l-1)\eta_l$ forces an overlap even if this mark difference is zero.

**The first example.** For two planes at $p,q$, take an oriented path through $p+q+1$ input variables, with both exterior endpoints grounded at the same dummy. Label its edges by all $p+q+2$ lines once each. The image of $H$ is the zero-sum submodule on edges. The norm identity and Bézout give a vector $w$ with $w_l\in(N_{L_l})$ and $\sum w_l=1$. The columns of $I-w\mathbf1^\top$ lie in the incidence image. At $p=2,q=3$ this defeats all seven choices with six entries alternating between two lists.

**Uniform test for the larger blocks.** Check full row rank over every residue field of $R$ at a maximal ideal. Then the maximal minors generate the unit ideal, giving an integral right inverse by adjugates. For every plane at a prime $p$ different from the residue characteristic, the image of $V$ lies in the cyclic group of $p$th roots of unity of the field. Thus at least one line maps to one. Its norm is $p\ne0$, so delete every row with that label by using its own norm column as a pivot. There is at most one exceptional prime. The residual incidence tests follow.

### Realizing a part of size $j$

Use the first $m=j+1$ primes. A block will have $C_j$ edges and $C_j-j$ variables. Call the two vertex colours red and blue. Colours are assigned to variables only.

* **Only odd primes.** Make one cycle of length $p_i+1$ per plane, labelling the edges by the distinct lines. Attach each cycle after the first at exactly one existing vertex. Give each cycle one sign reversal, so that one row uses equal endpoint signs. After the norm deletions every cycle except possibly one is cut. Leaf elimination gives unit pivots. A remaining unbalanced cycle has determinant $\pm2$ by solving around it and getting $2x=0$. Such a cycle only survives in odd characteristic. In characteristic two all cycles are cut. This proves full row rank. Without the sign reversal an uncut cycle would have determinant zero. Each cycle has even length, and each attachment can identify a vertex of either colour. Every red count from $C_j/2-j$ to $C_j/2$ occurs.
* **Including two.** Only $j=1,2$ are needed. Take $m$ paths from a grounded dummy to one terminal, lengths $p_i+1$. Every path uses the lines of its plane once each. At most one remains uncut. The resulting forest has independent incidence rows with the single dummy column omitted. For the larger red count take the terminal blue. The even paths start at the dummy through red to blue, alternating to the terminal. The length-three path has internal colours blue then red. This gives $(C_j-1)/2$ red vertices, an excess of $j-1$ over blue. Exchanging colours realizes the other extreme of the single block.

**Pairing the odd-sized blocks.** For two blocks containing two, independent colour choices can lose one vertex by rounding. Identify their dummy endpoints, keep the two terminals, and replace the two length-three paths by a tree. The new branching vertex and the two terminals are blue. Three two-edge arms run from the branching vertex to the dummy and the terminals, each with a red midpoint. Assign the three order-two lines to the three unordered pairs of arms. Each line occurs once on each of its two arms. This preserves the number of variables and gains one red vertex.

In characteristic two all the unchanged even paths are cut, leaving this tree and hanging paths. Otherwise a surviving norm for some order-two line cuts two distinct arms. At most one whole even path per block can remain. Between the three old endpoints the arm tree now connects no two. Reattaching the intact paths makes no cycle. Forest incidence again gives full row rank.

The paired construction has colour advantage $j_1+j_2$ or its negative. Independent unpaired orientations give all intermediate values of the same parity, since $j_i=1$ or $2$. Pair off blocks and leave at most one singleton. Adding the resulting intervals, with $B=B(t)$ and $V=B-t$, gives every red count in $[V-\lfloor B/2\rfloor,\lfloor B/2\rfloor]$. The odd-prime construction already gives this interval.

### Fitting any list of slots

Write $h=\lfloor B/2\rfloor$ and $k=V-h$. We have $V\le S$, $h\ge k$ and $K\ge k$. Trim the available counts to $V$ entries with no slot exceeding $h$. If a largest slot exceeds $h$, take $h$ there and $k$ from the others. Otherwise any trimming works.

If any subset of the counts lies in $[k,h]$, choose those two colour totals. Place each whole slot on one side. Otherwise all counts are strictly below $k$. Use the extreme bipartition with $h$ red and $k$ blue. Fill red greedily, splitting a single slot with $x$ entries there and $y$ blue. We have $x+y<k$.

For this extreme arrangement attach the cycles in each odd-prime block at one common blue vertex. Each block after removal of its dummy is connected, each red vertex has at most two blue neighbors, and red is at least as numerous as blue. Order its red vertices so that each after the first shares a neighbor with an earlier one. This is possible by connectedness. The first $x$ touch at most $x+1$ blue vertices. A completed block touches at most as many blue vertices as it has red, so the bound persists under concatenation. Give the split slot these $x$ red vertices and $y$ untouched blue vertices. Assign all other slots on their respective sides. Every edge now uses distinct slots.

The blocks defeat $B$ rows. Give each spare entry its own failed row by the [one-entry construction](menus.md#the-global-argument). This defeats $B+S-V=S+t$. With $t=0$ use just the one-entry construction. Shorter menus can be padded before applying the construction. This proves sharpness.

## How far does the plane argument extend?

For an arbitrary finite abelian group the lower constructions still use just a plane at each noncyclic prime. For the converse replace lines as inactive sets by hyperplanes in $V_i=G[p_i]$ of dimension $r_i$. Let $u_i$ be the minimum number of assigned points in a hyperplane, with multiplicities. Here the points are order-$p_i$ subgroups, and the hyperplane itself has dimension $r_i-1$. Activating its complement in the scalar representation and eliminating the forest still gives $\sum u_i-\max u_i\ge t+\delta$.

If $u_i\le p_i$, a minimizing hyperplane contains a codimension-two flat of the ambient space avoiding all occupied points in it. Indeed each occupied point excludes a proper hyperplane of the dual of the minimizing hyperplane. At most $p_i$ proper hyperplanes cannot cover that dual by counting sizes and the common zero. All $p_i+1$ hyperplanes through the flat have disjoint occupied sets. Hence the assigned count $b'_i$ is at least $(p_i+1)u_i$. For rank two this holds for every $u_i$. In arbitrary rank at least two, averaging over hyperplanes gives
\[
 b'_i\ \ge\ \left\lceil\frac{p_i^{r_i}-1}{p_i^{r_i-1}-1}u_i\right\rceil
       \ \ge\ p_i u_i+\mathbf1_{u_i>0}.
\]

Let $P$ be the smallest prime at which the rank is at least three. **Both upper inequalities in the plane formula remain necessary for every $t\le P$.** Indeed keep a maximum coordinate $u_s$, reduce the others to $0\le v_i\le u_i$ summing to $t$, and set $v_s=\max_{i\ne s}v_i$. Then $v_i\le t$ and $\sum(u_i-v_i)\ge\delta+(u_s-v_s)$. Where the pencil estimate applies we have $b'_i\ge(p_i+1)v_i+2(u_i-v_i)$. For higher rank with $u_i>p_i$ the averaging estimate leaves a difference of at least $(p_i-2)(u_i-v_i)+1-v_i$ from this target. It is nonnegative unless $v_i=p_i=t$, and even then at least $-1$. At most one prime is exceptional, and then $u_s-v_s\ge1$. Thus $b'\ge B(t)+2\delta$, as required. In particular, if the plane formula predicts $t_*<P$ it remains sharp. Take any $S+t_*+1$ failures to exclude a larger obstruction.

For larger $t$, replacing $(p_i+1)u_i$ by the rounded averaging estimate gives a valid necessary test because every increment costs at least two. The [first projective example](fano.md) shows how the improvement can be realized. At primes two and three a change from rank two to rank three at two already matters for sixteen input entries.

## Transfer back to the recurring work

The very same incidence edges work in opposite directions. A unit-pivot forest charges an attempted saving from switching entries within one slot. Conversely, cutting labelled edges and taking cyclic norms makes every integral discrepancy solvable. The wire socle detects how many choices survive in one characteristic, and the marked cycle relations explain why no single characteristic sees all failures. The [transported-frame question](../../campaign57_readloop.md) appears as the difference between $\pm 2$ and zero in a signed determinant. These finite computations price a rule for discerning conjugation labels. They make no assertion about cuspidal transfer beyond the character model.
