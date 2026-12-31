# LX · The price of merging two physical loss cases

[Observation experiments](campaign60_observations.md) · [LIX physical derivation](campaign59_calendar.md#the-first-excess-in-exponential-scale) · [Physical paths](../artifacts/campaign59/calendar.json) · [Prospective comparison](sixty/observations.md#joint-6--three-physical-design-tests)

## The physical seven at both transitions

In the end-3 experiment, take joint noncausal coding of independent boards at their own optimal repairs. Use the actual 31 loss positions and integral continuations, retaining inversion cap 13 and the early two-swap boundary. The eight obligatory losses at rows $3,6,10,11,15,28,9,22$ have [four maximal parent menus](campaign59_calendar.md#physical-order-first). In order $a,b,c,d,e,f,u,v$ the first three have distinct children $X=abcu,\ Y=bcdeu,\ Z=cdefv$. The fourth, W, has one shared child for $u,v$. Every compressed protocol lifts to the installed paths and every physical parent can be enlarged to one of these four menus. The first swap count stays at its minimum $2^n$. The experiment in which the first sender cannot see its own loss has different laws.

Let $E$ be the number of early histories, $L=7^n+b$ the number of leaves. Allow rate $R$ bits per copy for $E$ and minimize the rate $S(R)$ of $\max(1,b)$. Rates allow subexponential factors as in LIX. Write $R_*$ for the least early rate with final base seven, with $2.4506<2^{R_*}<2.4507$.

* At $R=R_*$ **the excess itself still has base seven**, although $b/7^n\to0$ is possible. Any exponential saving in the relative excess requires a strictly larger early rate.
* At the other end the rate jumps. As $R$ approaches $\log_2 3$ from below, the least excess base tends to $3(1+\sqrt2)^{2/3}$. Exactly at $\log_2 3$ the excess can be zero.
* Between the endpoints the entire rate is a one-variable calculation. It needs no optimization over priors on losses or over conditional channels.

### Two support functions and one cutoff

All logs below are binary. Merge $u,v$ into a star, let $p$ be any merged law and write $K(p)$ for the minimum early information when all stars must use W. For a law $\mu$ refining $p$, let $P$ denote the parent, $D$ the whole leaf history including $P$, and $X_0$ the individual request. Write

$$
\begin{aligned}
 U(q)&=\max_p \{H(p)+qK(p)\},\\
 V(q)&=\max_\mu\ \min_{\text{legal channel}}
       \{I(X_0;D)+qI(X_0;P)\}.
\end{aligned}
$$

For $q>0$ put $\theta=1/(1+q),\ w=1-\theta$ and

$$
 A=(1+2^\theta)^{1/\theta},\quad D_0=2^{1/\theta},\quad
 G=A+D_0+1,\quad t=\min(D_0/(D_0+G),2^{-1/w}).
$$

Then

$$
 U(q)=\theta^{-1}\log(1+G^\theta),\qquad
 V(q)=\theta^{-1}\log\big[G^\theta(1-t)^w+2t^w\big].
$$

Both equal $\log 7$ at zero by continuity.

For $1\le R<\log 3$ take a minimizing slope $h\ge0$ of $U(q)-qR$, with $h=0$ if $R\le U'(0^+)$. The answer is

$$
 \boxed{ S(R)=\max\left\{U(h)-hR,\ \sup_{q\ge h}(V(q)-qR)\right\}. }
$$

For the **total** leaf exponent one would instead maximize $V(q)-qR$ without a cutoff. The cutoff is the mathematical effect of charging only excess history.

### Derivation on this installation

For fixed merged law the early cost is

$$K(p)=\min_\pi \sum_i p_i\log(1/\Pi_i),$$

where $\pi$ is a parent law and $\Pi_i$ its mass on parents available to $i$. Indeed early mutual information minimizes expected relative entropy over trial parent laws, and conditioning a trial law on the allowed set minimizes each summand. In particular $K$ is concave, and continuous by its original finite channel definition. Maximizing entropy plus the weighted price has upper bound $\log\sum_i\Pi_i^{-q}$ for any fixed trial. Minimize this bound. Set $\pi_W=s$, take the conditional probabilities of X and Z given ordinary service to be $x,z$. The six ordinary available masses divided by $1-s$ are

$$x,\quad1-z,\quad1,\quad1-x,\quad1-x,\quad z.$$

Their inverse $q$-powers sum to at least $G$, attained at $x=1/(1+2^\theta),z=1/2$. Minimize $s^{-q}+(1-s)^{-q}G$ at $s=1/(1+G^\theta)$. This gives the asserted $U$. For equality take $p_i$ proportional to $\Pi_i^{-q}$ at this solution. The gradient of $\sum_i p_i\log(1/\Pi_i)$ on the simplex there is proportional to the gradient just minimized. Convexity therefore gives equality in the early cost as well. This optimizer is unique in $p$ by strict concavity of entropy. It varies continuously up to the uniform law at zero. Thus $U'(q)=K(p_q)$ by bounding difference quotients with the two maximizing laws. Its right derivative starts at the [uniform price](campaign59_calendar.md#the-first-excess-in-exponential-scale), with base $2.41319\ldots$, and tends to $\log 3$. The latter is the maximum of $K$, forced by uniform $a,f,\ast$ and attained as an upper bound by three deterministic menus.

For $V$ the upper bound follows from the actual allocation of [LIX](campaign59_calendar.md#all-exponential-rates). For the reverse, use its weights $z_i$ and put $\mu_i=z_i/\sum_j z_j$. In an ordinary parent the final child fixes the request and $\sum z_i^{1/w}\le1$ there. Thus $w H(X_0\mid P=p)\le-\mathbb E[\log z_{X_0}\mid P=p]$. In W the late conditional entropy is the same as the early one and $\sum z_i\le1$. Therefore

$$ wH(X_0\mid P)+\theta H(X_0\mid D)\le-\mathbb E\log z_{X_0}.$$

Subtract from $H(\mu)$ and divide by $\theta$. This proves the claimed support function on the exact eight losses.

### Why the cutoff is exact

Use the LIX excess theorem, which takes the supremum of the constrained late cost only on refinements with $K(p)>R$. For each refinement, convexity and compactness of the channel information upper image express that constrained cost as the supremum over $q\ge0$ of the inner minimum defining $V$, minus $qR$. The image means the achievable information pairs plus the positive quadrant. A point strictly below the constrained optimum separates by a nonnegative normal. Its late component is positive since X and Z alone permit early information at most one. This handles $R=1$ as well.

By the derivative description, $M=U(h)-hR$ is exactly the maximum of $H(p)$ on $K(p)\ge R$. The strict region $K(p)>R$ gives the same supremum by mixing toward uniform $a,f,\ast$. The late history determines the merged request, giving $S(R)\ge M$.

At any prior the merged strategy has objective $H(p)+q(K(p)-R)$ after subtracting the budget. It uses W on stars and depends on no hidden refinement. For $K(p)>R$ and $q\le h$ this is at most $M$. For $K(p)\le R$ and $q\ge h$ it is also at most $M$. Hence no smaller slope in the bad region can improve on $M$, and a larger slope beating $M$ in the unrestricted problem necessarily comes from the bad region. This proves both inequalities. The proof transfers to other installations having deterministic merged symbols at the leaf and the same conditional independence property of a merged policy.

### Endpoint consequences

The total leaf support has a positive maximizing contact at $R_*$. Indeed $\sup_{q>0}(V(q)-\log 7)/q=R_*$ by the LIX rate region. The quotient tends at zero to the uniform merged price, strictly smaller, since $U-V$ is exponentially small in $1/q$ there. At infinity use $V(q)\le 3+q$ by serving through X and Z with at most eight terminal letters. So a maximizing $q_*>0$ exists. A law attaining this contact cannot have $K(p)\le R_*$. Otherwise the merged strategy bounds the objective after subtracting $q_*R_*$ by $H(p)\le\log 7$, with equality only at the uniform law and $K(p)=R_*$. The uniform law has strictly lower early cost. The contact therefore gives $S(R_*)=\log 7$. In particular the vanishing-relative construction in LIX cannot have a fixed exponential margin there. The same contact gives the quantitative lower bound $\log 7-q_*(R-R_*)$ while its maximizing law still has $K(p)>R$.

As $R\uparrow\log 3$, $h\to\infty$. The maximizing $p_q$ has every letter present at any finite $q$, hence $K(p_q)<\log 3$ by giving equal mass to X, Z and W and using the flexible letter $c$. The remaining supremum above $h$ is eventually negative by $V(q)\le3+q$. Finally

$$ U(q)=q\log 3+\log 3+\tfrac23\log(1+\sqrt2)+o(1). $$

Indeed $G/2^{1/\theta}\to1+\sqrt2$. Convexity makes $U(q)-q\log 3$ nonincreasing to the displayed constant. Taking the infimum against $R$ gives that same limit by testing each fixed slope and then sending it to infinity. At $\log 3$ the [installed X,Z,W solution](campaign59_calendar.md#small-boards-and-the-first-extra-message) gives exactly $7^n$. This proves the discontinuity.


## Pappus · a sharper excess and a limit on the local method

[Old 1/465 bound and construction](campaign59_slack.md) · [Local checker](sixty/observations_design_pappus.py) · [Exact weights and installed slices](../artifacts/campaign60/observations_design_pappus.json)

Keep the 18 compulsory line requests, the original radius partition and all 84 parent purchases. At early rate at most one bit the asymptotic relative excess above $6^n$ must be **strictly greater than $1/252$**. Conversely a one-coordinate weighted entropy proof using only the mean slice budget cannot force more than $1/251$. The latter is a barrier for the method. Producing a physical campaign of rate one and that excess remains open. The actual upper construction still has $L\le2\cdot6^n-4^n$.

### Why the extra distinction helps

Normalize every price below by a million. On a $3,3,0$ parent (occupancies of the six **free** sites), price each available radius pair at $r=152815$ and each exceptional line at $d=9234$. On a $2,2,2$ parent use $s=90909$ throughout.

On a $3,2,1$ parent join the sole site on the last radius to the missing site on the middle radius by their exceptional line. Its third site is **distinguished on the full radius**. Split the seven available exceptional requests by both tests.

| Request on $3,2,1$ | Count | Price |
|---|---:|---:|
| Pair on the full radius | 3 | $r$ |
| Other available pair | 1 | $b=5023$ |
| Through singleton and distinguished site | 1 | $a=100482$ |
| Other through singleton | 2 | $A=126697$ |
| Through distinguished site only | 2 | $f=50932$ |
| Through neither | 2 | $F=40394$ |

Each parent's normalized sum is at most one. For clarity all products below use the displayed integer prices. Fix all other requests, retain every leaf serving them, and assign each of the 18 remaining requests to one serving leaf. Let $m$ be the number of retained leaves.

At six the [partition theorem](campaign58_reverse.md#the-nine-site-comparison) requires three R and three T omissions. The R omissions serve three radius pairs apiece. A T on the middle parent type serves the pattern $aAf$ or $A^2F$. On the last type it serves three requests at $s$. Thus the product of charged prices is at least

$$G=r^9\min(aAf,A^2F,s^3)^3.$$

At seven at most six omissions can be M (meet exactly two radii), since seven M serve at most seven radius pairs. Let $j$ be the number of M on the $3,3,0$ parents. Only those leaves can give exceptional price $d$. At most $6-j$ pairs can get a price ($b$ or $s$) below $r$. With $y=\min(2j,9)$ and $h=\max(0,9-y-(6-j))$, a lower bound is

$$ C_j=r^{3+j}b^{6-j}d^y f^{2h}F^{9-y-2h}. $$

If all $6-j$ low pairs are used, the six M and one R exhaust the budget. At least $h$ of those low-pair M must serve two exceptional lines apiece, and each such pair costs at least $f^2$. The local checker enumerates every possible physical omission to verify this, including the two different singleton roles. Having fewer than $y$ cheap exceptional requests only increases the bound. If even one of the $6-j$ slots uses a higher pair price or has to be replaced by an $r$ elsewhere, the gain is at least $s/b$, which exceeds $(f/F)^6$ and pays for removing all those double-line constraints since $h\le3$.

Write $C=\min_j C_j$. At $m\ge8$ the trivial $(bd)^9$ already suffices since $(bd)^9G\ge C^2$. All slice products therefore exceed or equal $G(C/G)^{m-6}$. The checker compares integer powers for

$$ 9^{18\cdot252}G^{246}C^6>10^{6\cdot18\cdot252}. $$

Take independent uniform requests. A leaf serves at most three lines per coordinate, so $\mathbb E m\le6(1+\eta)$ at $L\le(1+\eta)6^n$. Given the parent word, the conditional entropy of one coordinate is bounded by the negative expected log of its normalized price, by the relative entropy inequality. Sum these upper bounds on conditional entropies and subtract from $n\log_2 18$. At $\eta=1/252$ the displayed power inequality gives $\log_2 E/n>1$ by a fixed positive margin. Continuity excludes a neighbourhood as well.

### A nearly matching obstruction to this proof

Allow even a separate positive price per parent and served request, normalized to sum at most one within each parent. Suppose the only information used to lower-bound expected log price is the local assignments allowed on each slice and the mean of $m$. We can feed that proof the following **mixture** of locally valid slices.

Take 245 six-partitions and six seven-covers. Assign one actual parent to every omission. For six-partitions use 106 of the 735 R occurrences under $3,3,0$, the rest under $3,2,1$. Use 417 T occurrences of the pattern $aAf$ and the others $A^2F$. For seven-covers take the omissions

$$ adb,\ age,\ dgh,\ bed,\ bhf,\ eha,\ cfi . $$

Each of the first six gets its own radius pair. Give the first three both exceptional lines apiece. Give the next three respectively $def,bfg,afh$. The last gets all three remaining pairs. In three covers put the first two M under $3,3,0$, in the others the first three. Place the other M under $3,2,1$, attaining $bff$ when both exceptions are served and $bF$ otherwise. Place the last R on the full radius of a $3,2,1$ chart. The archive gives each choice of actual free sites.

Randomly apply one of the 108 incidence permutations preserving the radius partition, uniformly. The checker verifies transitivity on each listed request class within parent type, except that pairs on the intact radius of $3,2,1$ can split. They are always assigned as a whole triple here, giving uniform weight among them anyway. In class order $r,d$ then $r,b,a,A,f,F$ the counts and multiplicities per parent are

$$ c=(333,30,1905,21,417,1053,423,336),\qquad k=(6,9,3,1,1,2,2,2). $$

Write $u_i=363$ for the first two entries and $4155$ for the others. Even the best normalized prices on this mixture have geometric mean strictly below $1/9$. Indeed maximizing average log price sets each price to $c_i/(k_i u_i)$ by relative entropy. The integer check gives $\prod_i(9 c_i)^{c_i}<\prod_i(k_i u_i)^{c_i}$. The average slice count is $6(1+1/251)$. Thus this method alone cannot exclude that excess. The next comparison needs two-coordinate consistency, or a dependence between the positions of expensive slices and the parent identifiers. Nothing here assumes the adversarial mixture glues to a global controller.


## Three triangles · can an installed eight retain its price?

[Prior interval](campaign59_interior.md) · [Private checker](sixty/observations_design_triangle.py) · [Cases](../artifacts/campaign60/observations_design_triangle.json)

Here a parent purchases a pair on each board, and each child buys one more site there. Serve all $9^3$ combinations of the [nine compulsory requests](campaign59_triangles.md#experiment). A purchase serves a line when at least two of that line's sites are still free. We retain the early rule even for a request with several possible final answers.

### A consequence of withdrawal

Call a ninth parent optional when deleting it still covers every first-date requirement. This is equivalent to some eight-parent subinstallation covering the whole first date. On a given parent deletion we allow **every** second-date choice to change, subject to the actual surviving first purchases. A bill of 49 on nine parents would require all nine to be essential. In particular it cannot be obtained by retaining any of the original 34 eight-parent designs and adding one more purchase. A bill of 50 on such a design would require exactly three children at the new parent.

The [LIX classification](campaign59_triangles.md#three-copies-at-their-least-early-size) gives the 34 designs up to independent permutations preserving the lines and permutations of the boards. For any two different parents in one of them some coordinate uses opposite members of one of
$$
              (ab,cd),\quad(ad,be),\quad(bd,af).
$$
This property is checked on every representative. For each member use only requests served by that member and missed by its opposite. Products of such requests at a parent are private among the old eight. For a first member use the three exclusive letters. Its children can meet any pair but never all three. For a second member just use its two exclusive spokes. Its children can meet one at a time. For example $ab$ gives $cd,ce,cf$, and $cd$ gives $be,af$ after dropping the extra long request. These are necessary tests on the original obligations, even if a different ninth purchase serves several of them.

For $i$ first members group the three axes so that $i$ ternary coordinates precede the binary ones. Let $D_i(M)$ count the fewest products of two-element and one-element sets, respectively, covering the remaining points $M$. Peel the least point and try every box through it. The initial local prices are $8,8,6,5$ for $i=0,1,2,3$ and sum to 55 on each old eight. The projection of **any** external child onto this private grid fits inside a single such box, by the physical response table. Hence one external child can lower any given private bill by at most one.

All $20^3$ individual outside children leave aggregate price at least 51, before paying for the child. Even crediting an outside parent with *all* its replies at once leaves price at least 47, by checking its covered rectangle over all $15^3$ choices. This already rules out a 50-leaf solution with four children there, or a 49-leaf solution with three.

For two children consider the exact savings $g_p$ at each old parent if the whole outside purchase is granted. Retain a possible outside purchase only if $\sum_p g_p\ge7$. To reach 50 with just two outside children needs savings at least seven. If the total grant is eight, allow a single lost unit anywhere. For each $p$ make two bit sets of ordered pairs of actual outside children, satisfying the required saving at $p$ in full or missing it by at most one. For each pair, subtract the union of its two rectangles from the full private grid and call $D_i$. Intersect the sets over all $p$, carrying the one-unit loss at its first occurrence. Of 4,510 cases on the 34 cores, **none** admits such a pair. This reduction uses a single physical pair of children for the entire game. Separate best choices for eight residuals could not give this exclusion.


### Fifty is attainable

**The unrestricted interval at nine narrows from 49–51 to 49–50. The optional price is exactly 50.** Use the second old eight-parent chart under the LIX ordering. Add $(ad,bd,af)$ and the following three children.

| New parent | Three complete histories |
|---|---|
| $ad,bd,af$ | $(ade,bde,adf)$, $(adf,bde,abf)$, $(adf,bdf,adf)$ |

The [explicit schedule](sixty/observations_design_triangle.py) keeps the eight original parents with child counts $4,5,5,7,5,7,7,7$. Those 47 children are chosen afresh. To find the schedule, split each old price into subprices by fixing the compulsory binary spokes. Different tuples of those spokes cannot share a child. For each such tuple list all minimum ways to cover its remaining ternary grid and restore every physical purchase realizing those choices. Choose one option per tuple subject to the 729 shared requirements. The resulting schedule is verified directly with no solver dependency. In particular it uses the long lines and every real prefix. A separate [test](../test_composition60_observations_design.py) goes back to all $64^3$ requests. This distinction between what can remain installed at the first date and what must be rewritten at the second was essential to finding the improvement.

### Returning the recognition test to 10 through 22

There is a universal constraint on the location of a saving. Consider $L=27+b$ irredundant leaves and $E$ parents. Fix an axis. Let $D$ count its all-side letters (purchase $abd$). Let $J$ count its other nonregular letters. A regular letter serves a spoke, a side and a long line. Every letter counted by $J$ serves at most one short request. For each short request $x$ on the axis let $L_x$ and $E_x$ count the leaves and their actual parents serving it. The [exact two-board trade](campaign59_triangles.md#the-full-two-copy-frontier) implies $L_x-E_x\le 2(L_x-9)$. Indeed $E_x$ is no smaller than the number of distinct projected parents.

Within each parent set aside the $J$ letters. Every pair of remaining letters shares a short request. For two regular purchases this follows by checking their two common sites, and the all-side purchase shares a side with every regular one. Link any one to all the others and charge each edge to one common short request. Each request can pay at most the number of its leaves in that parent minus one, with zero if absent. This proves

$$
 L-E\le J+\sum_{x\ \mathrm{short}}(L_x-E_x)
 \le J+2(2L+D-J-54)=4b+2D-J.
$$

At least 27 distinct leaves must each serve an all-spoke tuple. No $D$ letter can do this. If $b\ge2$ then on some axis $D\le b-1$. Otherwise the same $b$ leaves would be all-side on every axis and hence duplicates. In particular 29 leaves require at least 19 parents. Retaining the letters on short slices will [raise this to 23](#closing-the-reverse-question-at-29), sharp and equivalent to the following improvements at budgets 15–22. Together with LIX these give the following bounds on the minimum number of leaves.

| Parents | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| At least | 49 | 38 | 36 | 34 | 33 | 31 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 |
| At most | 50 | 49 | 48 | 45 | 41 | 40 | 39 | 38 | 37 | 36 | 35 | 34 | 33 | 32 |

The exceptional LIX bill-39 configuration has no optional purchase, so the new 49-leaf obstruction does not apply to it. A next test is to require nine essential parents, enumerate their small binary-spoke subprices before committing to a global counter, and reject any domain without simultaneous long-line coverage. At 19 parents and 29 leaves the last inequality forces an axis with $D=1$ and $J=0$ and exact equality in every short slice there. This rigidity motivates the slice test below. For reference, budgets 23, 24 have optimum 29. At 25, 26 the optimum is 28, and from 27 on it is 27.


## A second comparison at 29 · irregular letters really do save parents

[Local counts and regular installation](../artifacts/campaign60/observations_design_regular.json) · [Checker](sixty/observations_design_regular.py)

Suppose only the six letters in the [two regular partitions](campaign59_triangles.md#what-a-single-extra-leaf-buys) are allowed. The least early purchase count with at most 29 leaves is **25**, attained with 29. Thus using both spare leaves for regular letters still cannot improve on the old unrestricted 28-leaf price. The LIX solution at 23 gets a strict benefit from its two exceptional entries $bce,aef$.

For an upper witness follow the [LIX two-switch construction](campaign59_interior.md#two-switches-at-once). At each special origin keep $u,v$ and take as the other two letters the remaining members of the regular row partition after removing the unique row among $u,v$. These cover the whole local square. The same two line replacements apply and the two pairs of savings persist, one on each compatible column choice at each of the two origins. Give the other two letters their own parents. On $2k+1$ boards this gives $3^{2k+1}+2$ leaves and at most $3^{2k+1}+2-2^{k+1}$ parents. The replay gives 25 and 237 for $k=1,2$.

### Decomposing excess, without assuming independent switches

Write the requests as a three-by-three array in which each regular letter serves a row or column. Compatible distinct letters cross at one of two allowed cells along either line. On $n$ boards consider the tensor $T$ of service multiplicities minus one for a regular installation of exactly $3^n+2$ leaves. It is nonnegative, has sum $2\cdot3^n$ and each one-axis fiber is a row function plus a column function. On any axis the number serving an individual request is $r_i+c_j\ge3^{n-1}$, with $\sum r+\sum c=3^n+2$. Subtract the minimum from each of $r,c$. The two minima must sum to $3^{n-1}$ by these inequalities. Thus at most two lines support any excess on that axis.

**The excess tensor is a sum of two regular product boxes**, with repetition allowed. Indeed every nonnegative integral row-plus-column function is a sum of lines by subtracting a row minimum and shifting it into the column coefficients. Every line contained in the union of two lines is one of them. Hence, on our first axis, the only possible lines are the two just identified. Their coefficients are recovered by evaluating a cell unique to each, even if the two cross. Each remaining coefficient tensor inherits all other fiber conditions and support restrictions by evaluation. Iterate. Mass forces exactly two boxes $B_1,B_2$.

This transfers to arbitrary letters **off** a single regular axis when that axis has two distinct parallel excess lines. For example take excess on rows 1 and 2. Replace every row-2 leaf by a copy of the row-3 leaves with this coordinate changed to row 2. Coverage is preserved, since the column contributions in the two rows agree. The number drops by one. Every pair of children under one parent has an intersecting request on each axis after enlarging any deficient letters to full three-request letters under that same parent. The enlargement is available by checking the four extensions of each physical purchase. Thus a pair grouped in the original installation must use the same excess row or an allowed crossing on that row. Any group is charged to just one row, since the two rows are incompatible. The replacement preserves all groups charged to row 1 and the other replacement preserves all groups charged to row 2. On three boards the [one-extra price](campaign59_triangles.md#what-a-single-extra-leaf-buys) allows at most three savings each. Even with irregular letters elsewhere this case needs **at least 23 parents**.

### Why at most four regular savings

Return to three regular axes and distinct leaves, since a repeated one reduces to the old 28-leaf bound. For each box use its eight binary tuples formed from the two compatible crossings along each line. Charge each leaf the number of cells it meets in the **union** of these binary grids. All charges are nonnegative integers.

Any two leaves sharing an early parent intersect on a product of crossing points and full lines. Their intersection is contained wholly in one excess box. Otherwise each box could account for at most a third of it. Relative to that box the two leaves fix disjoint sets of binary coordinates of sizes $a,b$, with $a+b\le3$. Hence they cost at least $2^{3-a}+2^{3-b}\ge6$. At equality the two sizes must be one and two. Every group under a common parent has a common tuple, because each axis uses at most two distinct letters there and these must cross. No group can exceed three by the excess decomposition.

If the boxes are disjoint, or cross on any disallowed cell, the binary grids are disjoint and each has mass 16. There is no triple in either case. Indeed at each varying coordinate of a triple the common point is a compatible crossing and at each unanimous coordinate the full line must lie in both boxes. Assign each pair to the box containing its intersection. At most two pairs fit in each grid.

Otherwise suppose the boxes differ on $k$ axes, all by compatible crossings. Their grids share $2^{3-k}$ cells with multiplicity three. The total price available is $32-2^{3-k}$. Each triple costs at least $12,16,16,15$ for $k=0,1,2,3$ respectively. Here is the full small calculation. At any coordinate with a minority letter, mark which one of the three children uses it. Denote the sets of such coordinates by $S_1,S_2,S_3$. For the two boxes let $A,B$ indicate using the minority line relative to the majority. We have $A\triangle B$ equal to the $k$ differing axes. For each $S_i$, at least one of $A,B$ avoids $S_i$, since the other two leaves intersect on the majority lines along $S_i$ and their intersection is contained in one box. In particular every unanimous or nondiffering axis uses the majority line in both boxes. Count a leaf's union price by inclusion and exclusion,
$$ 2^{3-|S_i\triangle A|}+2^{3-|S_i\triangle B|}-2^{3-|A\cup B\cup S_i|}. $$
One may mark an arbitrary minority even on unanimous axes for a lower bound. Keep both boxes on their original line there. This can only drop coverage and the avoidance tests still hold. Try all $3^3$ minority choices and $2^3$ choices of $A$, discarding coincident children and failed avoidances. The archived minima above follow.

For $k=0,1$ there is less than 30 and each saving costs at least six. For $k=2,3$ any five savings would require five pairs, with at most $k-2$ spare units. A pair of cost six fixes one and two coordinates as shown above. A leaf meeting a common cell can have that price contribution with **no** additional cost on the other grid only if it fixes none of the $k$ varying coordinates. Indeed on a varying fixed coordinate it uses the other box's full line and hence sees another point there. At $k=2$ only one leaf per pair can avoid those two coordinates, allowing at most five incidences with the common cells. Six are required. At $k=3$ each of the three required incidences with the common cell contributes at least one extra unit unless one leaf has no fixed coordinate. That leaf alone would cost eight, already exceeding the slack after paying for its partner. A singleton outside a pair also pays at least one for each such incidence. This excludes five in the last case and proves the regular price.


## Resolving more of the unrestricted interval at 29

**At least 22 parents are necessary.** This improves the short-request bound 19 by retaining the type of the two remaining boards *on each nearly tight slice*. We use the [one-extra proof](campaign59_triangles.md#why-the-savings-cannot-grow-freely) in small dimensions. Here are precisely its consequences.

* In a two-board cover of nine leaves every letter is regular and no savings are possible. At ten leaves there are at most two savings. If the ten are irredundant, at most one axis has any irregular letter. In a redundant ten, all irregular occurrences are confined to the same removable leaf. There can be at most one saving in that case, since deleting the leaf leaves nine which cannot be paired.
* On three boards a 28-leaf cover needs at least 25 parents.

We may enlarge deficient one-request letters under their actual purchases to three-request ones, retaining the early group of every leaf. Each parent has four extensions. Direct inspection shows an enlargement always exists, and **every two** three-request extensions of any common parent intersect in at least one request. These are the only local compatibility facts needed besides regular crossings. If a global leaf is now redundant, use the 28-leaf result at once. Assume irredundancy.

Write $s=29-E$ for savings. On a given axis let $d_x=L_x-9$ for each request. When $d_x=0$ every leaf serving $x$ is regular on the other two axes. Thus a leaf irregular elsewhere must project entirely into the positive cells of $d$. When $d_x=1$ and the remaining boards both have irregular letters there, the ten-leaf result loses at least one unit from the nominal allowance of $2d_x$ for that slice. We exclude $s\ge8$.

### A regular axis

With even one regular axis the excess on it consists of two lines of the regular array, by the minimum subtraction above. Every pair under a common parent intersects, so their shared requests on this axis all have positive excess. Distinct parallel excess lines cost at most six savings by the two replacements above. If the two lines cross at a long request, the two letters are incompatible. Replace the exceptional row by an ordinary row as before. This leaves the excess column unchanged. Every saving must belong to a group using either the exceptional row or the exceptional column. Neither a full other line nor a crossing outside both can have positive excess. The two letters cannot be in one group. Thus both contributions are bounded by three, by replacing the other one.

There remain coincident lines or a crossing at a short request. Summing over the six short requests gives at most eight. Attaining eight forces equality throughout. Any repeated letter within one group would contribute an extra short agreement, since both its short requests repeat. Thus all nonsingleton groups are pairs of different compatible letters. Each consumes exactly one short crossing.

* For a doubled row, at each of its allowed crossings $d_x=2$ obliges four pairings. The row would need at least eight copies and the crossing column at least four, contradicting $L_x=11$ there.
* For a row and column crossing at a short request there must be four pairs there and two at each of the other two short crossings on these lines. Each of the two central letters would need six copies. Again only eleven are available in total.

### No regular axis

Let $D,M,N,Q$ count letters serving respectively all sides, a side and two long lines, a spoke and two long lines, or all long lines. The other letters are regular. With the sharper count for $Q$ the earlier short estimate reads

$$
 \sum_{\text{spokes}}d_x=2-D-M-Q,\quad
 \sum_{\text{sides}}d_x=2+2D-N-Q,\quad
 s\le 8+2D-M-N-3Q .
$$

Since every axis is irregular, $s\ge8$ forces $D\ge1$ throughout. Some axis has exactly one such letter. Indeed 27 leaves must have a spoke on every axis. If each axis has two all-side letters there are two identical all-side leaves. On an axis with $D=1$ we have $Q=0,\ M+N\le2,\ M\le1$.

**Why no axis can have just one irregular letter.** That letter would be all-side. Its requests form the diagonal of the regular array after a permutation. Place the 28 remaining row and column counts in vectors $r,c$. The matrix $Y_{ij}=r_i+c_j-9$ has sum three, is nonnegative off the diagonal and is at least minus one on it.

If it has a negative entry $Y_{aa}=-1$, each other row and column must increase by at least one relative to row and column $a$. The sum forces each increase to be exactly one. Adding the diagonal leaves $d$ supported in a two-by-two subarray. Neither a full line nor the entire diagonal can project there, contradicting an irregular leaf elsewhere.

If $Y$ is nonnegative, it is one full line. Now fix any two requests on the other axes. Subtract one from the coverage provided by just the 28 regular-on-this-axis leaves. The result on this fiber is another row-plus-column function. A negative entry would have to be on the diagonal, forcing positive entries on the two opposite off-diagonal cells in the complementary two-by-two subarray. They cannot both lie on the single line. This contradicts zero total excess outside that line and the diagonal. Every fiber is therefore covered without the all-side leaf, contradicting irredundancy.

**Two or more irregular letters per axis.** Keep our axis with $D=1$. If $M=1$, all spoke excess vanishes. All irregular occurrences on either other axis must therefore be on the two no-spoke leaves. Both other axes are irregular on **both** those leaves. On each side the all-side leaf now forces positive excess. Since side excess sums to at most four, at least two sides have excess one. Each loses at least one unit in its two-board bound, so $s\le9-N-2<8$.

If $M=0$, then $N\ge1$. There is precisely one excess spoke, with $d_x=1$. Apart from the all-side leaf, every leaf with an irregularity elsewhere must use this spoke. Thus both other axes are irregular in its ten-leaf slice. This is possible only on the same removable leaf. It follows that the all-side leaf is also irregular on both remaining axes. Again every side has positive excess. Their sum is $4-N\le3$, forcing three one-unit losses or immediate impossibility. This closes the lower bound.


## Closing the reverse question at 29

**Exactly 23 parents are necessary and sufficient for 29 leaves.** The [LIX installation](campaign59_interior.md#two-switches-at-once) attains it. Here we exclude the last possible saving $s=7$. The proof uses the same grouping of physical leaves throughout. In the numerical step we work on just two of the three boards and retain the third as local constraints.

[Subpartitions and support tests](sixty/observations_design_reverse.py) · [Local search](sixty/observations_design_reverse.cpp) · [All orbit counts](../artifacts/campaign60/observations_design_reverse.json)

### All three axes irregular

Here is a useful correction to the [forecast](sixty/observations.md#the-last-reverse-case-at-22). In a two-board cover of ten with two actual savings, a sole irregular letter is possible. For example take a regular row partition on one axis. On two of those rows use any regular partition on the other axis. On the third row use $(acd,adf)$ and $(abe,bce)$, grouped as shown, with $bce$ the only irregular letter. In any such cover the exceptional leaf **must take part in a saving**. Indeed in this case LIX gives a regular exceptional line on one board. At each of the two allowed crossings there, the other board has the same indispensable four-letter cover. There is at most one compatible regular-regular pair among those letters. Every regular-regular saving must meet one of these two crossings. The participating two letters have total mass two on the uniform measure of the crossings, and each saving costs at least $1+1/2$. This gives at most one regular-regular saving. This is the one-coordinate binary test from the [one-extra proof](campaign59_triangles.md#why-the-savings-cannot-grow-freely).

Use the array of requests
$$
 \begin{pmatrix} 5&8&1\\ 2&4&6\\ 7&0&3\end{pmatrix},
$$
numbered from zero in [the displayed order](sixty/observations_design_triangle.py). The regular letters are the three rows and three columns. Write $D$ also for the set of diagonal entries $345$. Here and below a string of request indices denotes a set.

**If an axis has no all-side letter**, the short bound forces it to have just one irregular letter, of type $M$ or $N$. Call its leaf $U$, its requests $H$ and its sole short request $x$. Equality is required throughout the short bound. In particular every ten-leaf short slice has two savings. Also no other leaf of the same parent can use $x$. Otherwise $U$ is covered by the agreement count on $x$ and the extra unit granted for setting it aside is unnecessary.

In the $M$ case all other leaves use a spoke. There is only one unit of spoke excess. Hence irregularity on either other axis outside $U$ must be in the same ten-leaf spoke slice. That slice cannot have both axes irregular. For $N$ use the same argument on the sides. Thus at least one of the other axes has its sole irregularity on $U$. In particular $d$ is positive throughout $H$. Removing $U$ in the count leaves a nonnegative row-plus-column function $d-1_H$ of sum three, the indicator of one line $G$.

If $x\in G$, every row-plus-column function supported on $H\cup G$ is a multiple of $1_G$. To see this, join the three row vertices to the three column vertices at the forced zeros. Values there identify row coefficients with negated column coefficients. There are exactly two components, one the isolated vertex of $G$. The [component check](sixty/observations_design_reverse.py) tests both lines through $x$ for every $H$. Fix the other two requests and subtract one from the coverage excluding $U$. This function vanishes outside $H\cup G$ by the exact nine-leaf slices. Its coefficient on $G$ is nonnegative by a cell outside $H$. This makes $U$ redundant. Thus $x\notin G$ and $d_x=1$. The slice at $x$ now has a sole irregular letter carried by $U$. It cannot save twice without using $U$, a contradiction.

**There is an all-side letter on each axis.** The argument above against a sole all-side letter still applies. Take an axis with $D=1$. We have $M+Q\le1$ and $M+N+3Q\le3$.

* If $Q=1$ the spoke excess vanishes. All irregular occurrences on the remaining axes are confined to the two no-spoke leaves. Both axes must be irregular on both. All three sides have positive excess, of sum three, so each costs one unit from the short bound seven.
* With $M=Q=0$ we need $N\ge1$. As in the previous argument the one excess spoke forces both other axes irregular on the all-side leaf. The side excess sum is at most three. This costs three units from a bound of at most nine.
* With $M=1$ all irregular occurrences elsewhere are again on the two no-spoke leaves. Both other axes must be irregular on each. Side excess of sum $4-N$ forces at least $2+N$ one-unit losses from $9-N$. Thus $N=0$.

Each other axis now has exactly two irregular letters. If both were all-side, the 27 remaining leaves there would have row-plus-column count minus nine of sum zero, nonnegative off the diagonal. A diagonal entry $-t<0$ would force increases of at least $t$ in each of two rows and two columns, giving sum at least $3t$. Thus this function vanishes and excess is confined to the diagonal. On each fiber the discrepancy excluding both leaves is supported on the diagonal, impossible unless zero since its complementary graph is connected. This again makes a leaf redundant. Applying the same three cases to each axis leaves just one possibility.

**The two exceptional leaves are the same two on every axis.** On each they use $D$ and an $M$, possibly interchanged. All three sides have positive excess and the two long units are forced onto the two long requests of $M$. Hence $d$ vanishes outside $D\cup M$. From the 27 regular leaves form their coverage function minus one on the three boards. Every one-axis fiber is a row-plus-column function supported on $D\cup M$. For $M=578$ all such functions are multiples of
$$
 \begin{pmatrix}0&1&0\\0&1&0\\-1&0&-1\end{pmatrix}.
$$
For each of the three possible $M$ the zero graph has two components and either nonzero sign gives a negative entry exclusive to $D$ and one exclusive to $M$, checked by the same component test. Therefore any nonzero fiber needs **both** exceptional leaves available on the other two axes. Applying this on all three axes confines any discrepancy to the product of their three singleton intersections $D\cap M$. A row-plus-column function cannot have singleton support. Thus there is no discrepancy and both exceptional leaves were redundant.

### At least one regular axis

Two distinct parallel excess lines or a disallowed crossing already force $s\le6$. For a doubled line or allowed crossing we have eight short units available. Each group uses at most two different letters on this axis, since two distinct compatible letters must cross. An additional copy of a letter in a group charges two short agreements for just one saving. Thus there is at most one repetition globally. Every nonsingleton group is a pair or a triple with just one repeated letter. Only an exceptional line can repeat, since its full support must have positive excess.

On the regular axis label the exceptional row $P$, and in the crossed case the exceptional column $Q$. Call the remaining rows and columns ordinary. At each ordinary row crossed with an ordinary column, the other two boards have an exact tiling by nine regular boxes. In particular the ordinary rows all tile the same subset $A$ by $p$ boxes, since any one ordinary column tiles its complement $B$. Each ordinary column thus tiles $B$ by $9-p$. Different ordinary lines may use different tilings.

The $P$ layer must cover $A$, using $p+1$ boxes in the crossed case or $p+2$ boxes in the doubled case. In the crossed case $Q$ must cover $B$ with $10-p$ boxes. Each such cover must be irredundant **on its own required part**. Indeed together the two parts suffice even at the central crossing. Removal of a locally redundant box would contradict global irredundancy.

* In the crossed case the only available short crossings are the central $P,Q$ with capacity four, the crossing of $P$ with one ordinary column and the crossing of $Q$ with one ordinary row, each of capacity two. With no repetition this requires at least three central and at least one of each outer pairing. With one repetition all eight units are spent and it consumes one central and one outer unit, again leaving at least three central and at least one of each outer pairing. Thus both exceptional layers have at least four members and each has a tile compatible with a tile of an ordinary layer on the other part. Interchange the orientations if needed, so $p=3,4$.
* For a doubled $P$, it can pair only with the two ordinary columns at its short crossings. They have capacity four each. Seven savings need at least seven $P$ leaves and at least six ordinary leaves. Hence $5\le p\le6$. At $p=5$ every $P$ leaf needs an ordinary partner, possibly shared in a triple. A detached repetition plus six ordinary pairs would use eight $P$ leaves. At $p=6$ at least six $P$ leaves need an ordinary partner.

### The remaining finite check

There are just 28 two-board tilings of nine regular boxes. One axis must use a single orientation. Indeed suppose both orientations occur on the first. On fixing any first request the three second letters form a partition, all rows or all columns. The numbers of leaves attached to each first row are equal, and likewise for each first column, by the sum-three condition at every crossing. Both numbers are positive. Each row therefore ties every column to its own second orientation. This proves the claim. Choose the uniform axis, its orientation and the other orientation independently on each of its three lines. Remove duplicates and collect every subset of each tiling.

There are 8,930 different regions $A$. We may identify regions under independent permutations of the three opposite site pairs preserving the sides, and interchange of the two boards. The [generator](sixty/observations_design_reverse.py) applies these permutations to the purchased sites themselves. There are 140 orbits, with the following active ones.

| $p$ | Orbits | Exceptional choices before ordinary tilings | Cases with ordinary tilings | Seven savings |
|---:|---:|---:|---:|---:|
| 3 | 23 | 81,094 | 172,252 | 0 |
| 4 | 39 | 137,670 | 197,093 | 0 |
| 5 | 39 | 0 | 0 | 0 |
| 6 | 23 | 20 | 20 | 0 |

For a part with $b$ spare boxes enumerate all its minimal covers with $b$ extras from the $17^2$ full choices. Pick a remaining target cell. Try every available box serving it, excluding all earlier alternatives at that cell in the descendants of the chosen box. For a box newly covering $j$ cells subtract $9-j$ from the initial allowance $9b$. Each box compatible with an ordinary tile of the other part must spend at least one unit because they intersect. Prune when even the remaining allowance cannot buy the required number of such boxes. Require an exclusive target cell for each selected box at the end.

For each choice include both applicable ordinary layers, with their tilings chosen independently. On the resulting at most 20 leaves [the grouping search](sixty/observations_design_reverse.cpp) chooses a remaining vertex, tries leaving it alone, pairing it or making a triple. Test both other axes for at least two common purchased sites in each pair. Require the exact short budgets above, consuming two agreements for the repeated line and one for the crossing in a triple. Testing triples only pairwise relaxes the common-parent condition. Remaining savings $h$ require at least $2h-1$ remaining leaves, or $2h$ if the repetition is spent. All 369,365 cases fail even under this relaxation. The [archive](../artifacts/campaign60/observations_design_reverse.json) records per orbit the region mask, $p$, both tiling counts, both crossed repair counts, doubled repair count, grouping tests and cumulative cover search nodes.

Thus one more late history beyond the 28-leaf optimum buys exactly **two** fewer early parents, and only through irregular letters. The next test is a return to $30$ leaves. The same ordinary-layer argument extends if both orientations have an ordinary line, but three exceptional parallel lines can remove the common reference part altogether. A counterexample there would isolate the cost of losing the reference.
