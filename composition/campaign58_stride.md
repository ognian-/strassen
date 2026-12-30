# LVIII · How much of the tree must a search cross?

[Power balances and local gradient checks](../test_composition58_stride.py) · [Oracle and family](campaign58_encounters.md) · [One candidate and its two charges](campaign58_encounters.md#3-the-conditional-encounter-estimate) · [Recursive entrance search](campaign58_encounters.md#8-recovering-a-suffix-recursively)

A short search need never reach many early children. We can discard those children in a lower bound too. The useful freedom is **how many late children to keep at each scale**. Retain four times the leading power, then visit only widely spaced leaves of this reduced list. The total required progress and the number of free leaves per step both increase by the same factor. At a deeper node the spacing is still the one chosen at the root. This makes its probability charge decrease geometrically with depth.

## Result and assumptions

Take the exact public construction of [Encounters §§1–3](campaign58_encounters.md) at $d=7$ and $\beta=1$. The first-order oracle returns the value and gradient. Giving just the gradient also suffices for the upper bound below. These are counts of adaptive exact real queries with a cap on **every** run. The performance target is probability at least one half of gradient norm strictly below $\varepsilon$, averaged over a fresh random channel and the algorithm's independent seed. The time partition, scales and law are public. The channel draws are hidden until the [separate announcement experiment](campaign58_stride.md#public-groups-of-radii). We allow measurable operations on the replies.

At every distinct primitive address take an independent uniform interval draw on $[1,2]$ and transverse vector $T U_5$ with $U_5$ uniform in the unit five-ball, $0\le T\le1$, all independent. The fixed sign and scale at each address act on the entire vector. A child's exit displacement is the same draw in the child and in the parent. Use
\[
 b=11/14,\qquad h=b+14^{-3},\qquad \gamma=b(1-h),\qquad
 u_c=\frac{1-h}{h},\qquad
 u_*=\frac{5(1-h)}{6\gamma-h}=\frac{20545}{4272}.
\]
Suppose the radius law satisfies $\Pr(T\le t)\asymp t^u$ near zero, with $0\le u<u_*$. This includes an atom at zero when $u=0$. Set
\[
 r=\begin{cases}
 \gamma(1+u)&0\le u\le u_c,\\
 \dfrac{6\gamma u}{5(1-h)+uh}&u_c\le u<u_*,
 \end{cases}
 \qquad k=(1-h)r.
\]
Then the distributional query complexity is
\[
                   \boxed{\Theta(S^r)=\Theta(\varepsilon^{-2r})}.
\]
The lower bound uses only $\Pr(T\le t)=O(t^u)$. The upper uses only the reverse inequality. Constants may depend on the fixed law and exponent, on the family's fixed stopping threshold $S_0$ and on its normalization. All sufficiently large $S_0$ work. As usual the duration tends to infinity with $S_0$ fixed. The original fresh clock at $u=3$ thus gives $r=58113/65842$ and **accuracy exponent $58113/32921$**. At pure equality $u=u_*$ the matching cost is $\Theta(S/(\log\log S)^{5/u_*-1})$. For larger powers the linear estimate in [Encounters §6](campaign58_encounters.md#6-a-converse-with-the-same-dividing-power) applies.

For $u_c\le u\le u_*$ extend $r$ by $r(u_*)=1$ and set $a'=(1-h)r/u$. Then
\[
              ua'=k,\qquad 6\gamma-5a'=hr,\qquad
              r+(5-u)a'=6\gamma .
\]
In this range $0<a'\le\gamma$. The second identity pays for a single entrance grid and the third pays for the union over possible starting positions of a hidden scan. At $u_c$ the two formulas for $r$ agree at $\gamma/h$. Below this crossover the grid need only cover a bounded number of transverse cells. Then $hr\le\gamma$ and a child costs at most the price of an axial sweep.

## A shorter progress rule

Use the chronological leaves in the [paper's partition](https://arxiv.org/pdf/2612.39689v1). Fix before the run a suffix of the children of each retained internal node, always including its last child. Use the root, recurse through those suffixes alone and call the resulting leaves **selected**. The first selected leaf need not be the first actual leaf. The last selected leaf is the last actual leaf. All oracle replies still use the entire physical tree.

Divide the ordered selected leaves into consecutive blocks of $d_0$ entries, possibly fewer in the final block. Scan the queries, then the output, stopping if the list has been exhausted. The pointer starts at the first uncounted selected leaf. At each ancestor let $i$ be the child containing this pointer.

1. For a stage hit at a later child $l>i$, advance through the last selected leaf of **child $l$**. This shortens rule 1 of the paper, which would take all remaining leaves of the node.
2. On a connection hit at child $i$ advance through its last selected leaf.
3. Otherwise descend to $i$ if the time belongs to that child interval. If it does not, or at a leaf, advance by one selected leaf.

After that advance round up through the end of the block containing the last counted leaf. Thus only block starts are possible pointers. Use the same half-open times, the same hits and the same extension of the last root gap as in [Encounters §3](campaign58_encounters.md#3-the-conditional-encounter-estimate). The final successful output has $t>S$ in the well of that last gap. It therefore still exhausts the list under the shorter rule, by rule 1 if necessary, otherwise rule 2. At sufficiently large $S$ the root is internal.

Call the original interval counted by rule 1 a skip only when the node has at least $d_0$ selected leaves. For rule 2 require at least $d_0$ selected leaves in child $i$. Charge everything else, including all rounding, as ordinary progress. There are fewer than $2d_0$ ordinary leaves per scan. If $N$ leaves are selected and each is skipped with probability at most $1/4$, a cap of $q$ calls gives
\[
             \Pr(\text{success})\le\tfrac14+2d_0(q+1)/N.
\]
Indeed $N$ times the success indicator is bounded by the total number counted. Under this skip bound, success probability at least $1/2$ requires $q\ge N/(8d_0)-1$.


### Why the simulated candidate stays valid

Fix a block start $\ell$. Keep only the seed and primitive draws dated through the actual start time of $\ell$, including the discarded parts of the tree up to that date. As in [Appendix D.3](https://arxiv.org/pdf/2612.39689v1), simulate preceding scans until a scan would start at $\ell$. Use the actual hit and reply whenever all their dates are known. At a later stage $l$ the last necessary draw is the next entrance dated by the end of its outgoing gap, or the node exit dated by its end. At a current connection use that same convention with $l=i$. The terminal exit retains its finite date even when the test extends to infinity.

If that date is later than the start of $\ell$, a genuine hit would already count $\ell$. Indeed every leaf strictly following child $l$ starts at or after the date in question. This remains true for a scan inside an earlier subtree, since a leaf following the entire subtree starts after its end. Simulate a miss in this case. On a miss the known background and platforms give the exact value and gradient by the locality proof. Earlier stages, initial gaps, leaves and negative times have the unchanged simulations. Advance and round deterministically. On any run actually starting a scan at $\ell$, induction shows the simulation has agreed up to this point. Use a fixed default if the simulation never produces such a candidate.

Consequently, for a proposed pointer we can bound the **joint** event of reaching it and hitting by the probability of a hit at its candidate. We never condition on arrival. This argument works under any product distribution obtained by separately restricting selected radius draws. The simulation itself is a single fixed function of the seed and dated draws, independent of any subsequent change of measure. At a fixed node the candidate has at most one time-eligible later stage. Every later sibling of the child containing the pointer is selected because the rule retained a suffix with no holes.

## What one ancestor costs

Fix one selected target leaf and just one ancestor of duration $X$. Write $D=X^h$ and let $m$ be its number of retained children. Let $N_X$ be its selected leaf count, $N_D$ that of the child containing the target. Starts for a rule 1 skip lie in the node, so there are at most $N_X/d_0+1\le 2N_X/d_0$ when enabled. Rule 2 starts lie in that same child and there are at most $2N_D/d_0$ when enabled. When a rule is disabled its skip contribution is zero.

For $0<u\le u_*$ take a cutoff $\tau>0$ small enough that $\Pr(T>\tau)\ge1/2$. For this particular ancestor exclude radii at most $\tau$ on its $m$ retained entrance draws, their $m$ exit displacements and the terminal draw of the node. **Pay once** for this exclusion, at most $C m\tau^u$. A connection to the last exit is included. Conditioning on the remaining event preserves independence and the hidden conditional radius law. The candidate field may include earlier restricted draws, while each required future draw remains independent of that field. No exclusion at other ancestors is imposed in this calculation. At $u=0$ we avoid conditioning altogether.

For each required future draw the exponent-five ball constant is bounded by
\[
 K_X=\mathbb E[T^{-5}\mid T>\tau]\le C\tau^{u-5}
\]
by the integral estimate in [Encounters §6](campaign58_encounters.md#6-a-converse-with-the-same-dividing-power). This step uses the hidden radius. For a single later-stage candidate the cost is at most $C K_X X^{-6\gamma}$. At a connection it is at most $C K_X(X^{-6\gamma}+X^{-B})$, where
\[
                    B=b-\tfrac12+5(bh-\tfrac12).
\]
These are the two one-candidate estimates at transverse power five. The proof uses just one factor $K_X$ even on the moving portion of a gap. Since $N_D\le N_X$, the total skip probability at this ancestor is at most
\[
            C m\tau^u+
            C\frac{\tau^{u-5}}{d_0}
                \left(N_X X^{-6\gamma}+N_D X^{-B}\right).            \tag{1}
\]
All constants here are independent of the depth and of $S$. No independence between different ancestor charges is needed.


## A constant-factor lower bound below the threshold

The tree has $L$ internal levels with durations $X_j=S^{h^j}$, $0\le j<L$. Its common leaf duration $Y=X_L$ lies in $[S_0,S_0^{1/h})$. At every retained internal node take
\[
             m(X)=\lfloor4 X^k\rfloor,\qquad
             d_0=\lceil K\,4^L\rceil .
\]
The stride $d_0$ is fixed **once at the root**. Since $k<1-h$, the suffix fits into the $\lfloor X/(X^h+16X^b)\rfloor$ children at every scale for sufficiently large $S_0$.

At depth $j$ the selected leaf count satisfies
\[
  \tfrac12\,4^{L-j}(X_j/Y)^r\le
       N_{X_j}=\prod_{i=j}^{L-1}m(X_i)
       \le 4^{L-j}(X_j/Y)^r .
\]
The unfloored powers telescope because $k=(1-h)r$. The relative losses from floors sum to at most $\frac14\sum_i X_i^{-k}$, uniformly less than $1/2$ by increasing $S_0$. Thus $N/d_0\gtrsim S^r$ for fixed $S_0,K$. At depth $j$ we also have the upper bounds
\[
       N_X/d_0\le K^{-1}4^{-j}X^r,\qquad
       N_D/d_0\le K^{-1}4^{-j}X^{hr}.
\]
It is this last geometric discount that would disappear if the stride were restarted on entry to a child.

### Stage hits

For $u_c\le u<u_*$ choose $\tau=c(5/4)^{-j}X^{-a'}$. Retain in (1) only the exclusion and the stage terms. This bounds skips by rule 1 because the omitted term arises only from rule 2. The exclusion is at most $C c^u(5/4)^{-ju}$ by $k=ua'$. By $r-6\gamma+(5-u)a'=0$ the remaining term is at most
\[
          \frac{C c^{u-5}}{K}
          \left(\frac{(5/4)^{5-u}}4\right)^j .
\]
Both series are summable because $u_c>0$ and $(5/4)^5<4$.

For $0\le u\le u_c$ omit the exclusion altogether. The unconditional concentration of the transverse law on a ball of radius $t\le1$ is at most $C t^u$. Indeed the contribution of $T\le t$ is at most $C t^u$. On $2^it<T\le2^{i+1}t$ it is at most $C 2^{-5i}(2^{i+1}t)^u$ by the scaled volume bound. Sum over $i\ge0$. This proof includes $u=0$, when even the trivial bound one suffices. The stage estimate at this power is at most $C(W/R)^{1+u}=C'X^{-r}$. At zero power the argument simply bounds each transverse event by one, keeping the interval coordinate. Hence the charge for all possible starts at this ancestor is at most $C'4^{-j}/K$.

### Connection hits

At a target leaf only the connection from the particular child $i$ containing it can skip it. The two fresh operands are $V_i$ and $u_{i+1}$. It suffices to exclude small radii on **only those two draws**, even though the number of retained children is unbounded. For any $0<u<u_*$ use a separate cutoff $\sigma=c X^{-1/100}$ for this calculation. Exclusion costs at most $C c^u X^{-u/100}$. Under the complementary product law the two required draws have concentration constant at most $\sigma^{-5}$ at power five. The charge is at most
\[
       C c^u X^{-u/100}
       +\frac{C c^{-5}}{K}4^{-j}
          X^{hr+5/100}(X^{-6\gamma}+X^{-B}).
\]
The first term sums by the geometric duration estimate. In the second term $hr+5/100\le h+5/100<\min(6\gamma,B)$, so the geometric discount suffices. At $u=0$ use the unconditional connection estimate $C(X^{-\gamma}+X^{1/2-b})$ obtained by dropping the transverse restrictions. It suffices since $hr=h\gamma<\min(\gamma,b-1/2)$.

Choose $c$ small first where needed, then $K$ large so that the sum of stage and connection charges is at most $1/4$. The counting inequality now gives $\Omega(S^r)$, including for the stronger value-and-gradient oracle.

## The exact loss at the critical radius power

Suppose $\Pr(T\le t)=O(t^{u_*})$. Here $u=u_*$, $r=1$ and the extra factor four no longer fits. Keep all children. By the partition count, $N\asymp S$, $N_X\le X$ and $N_D\le D$. For $L\ge1$ put
\[
          \omega=\frac{5-u}{u},\qquad
          d_0=\lceil K L^\omega\rceil,\qquad
          \tau=c L^{-1/u}X^{-a'} .
\]
For each target leaf the probability of an exclusion at any particular ancestor is at most $C c^u/L$, since $m\le X^{1-h}$ and $ua'=1-h$. Thus all skips on excluded events together have expected size at most $C c^u N$.

For the other skips **sum by candidate**. Let $G_j$ denote the no-exclusion event at ancestor $j$ of a proposed start $\ell$. Let $I_{j,1}$ and $I_{j,2}$ be the indicators that the simulated candidate time is respectively in a later stage or in the current child's outgoing gap at that ancestor. These indicators belong to the dated field. Across the entire chain they satisfy
\[
                   \sum_{j,s} I_{j,s}\le1 .
\]
Indeed at either eligible time the candidate is outside the current child, so no deeper ancestor on that chain can be eligible. The candidate itself has been constructed independently of the chosen ancestor and the cutoff.

Let $H_{j,s}$ count selected leaves skipped by the actual scan from $\ell$ at $j$ under rule $s$, with zero if the scan is absent or does something else. Conditional on $G_j$, a hit of type 1 can skip at most $X$ leaves, one of type 2 at most $D$. Apply the one-candidate estimate conditional on the dated field, retaining the time indicators. After averaging and restoring $\Pr(G_j)$ this gives
\[
 \begin{split}
 \mathbb E[\mathbf1_{G_j} H_{j,1}]
     &\le C\tau^{u-5} X^{1-6\gamma}
                         \mathbb E[\mathbf1_{G_j} I_{j,1}],\\
 \mathbb E[\mathbf1_{G_j} H_{j,2}]
     &\le C\tau^{u-5} X^h(X^{-6\gamma}+X^{-B})
                         \mathbb E[\mathbf1_{G_j} I_{j,2}].
 \end{split}
\]
Each prefactor is at most $C c^{u-5}L^\omega$ because $1-6\gamma+(5-u)a'=0$ and $B-h>6\gamma-1$. Both right sides now use the original probability measure. Dropping $\mathbf1_{G_j}$ there and summing the indicators costs at most one. This is the step that saves an entire factor $L$.

There are at most $\lceil N/d_0\rceil\le 2N/d_0$ candidate positions for large $S$. The total expected skip count is therefore at most
\[
                    \left(Cc^u+2Cc^{u-5}/K\right)N .
\]
Choose $c$ small and then $K$ large to obtain $N/4$. The progress inequality needed only this expectation. Since $L\asymp\log\log S$, the lower bound is
\[
                    \Omega\left(\frac{S}{(\log\log S)^{5/u_*-1}}\right).
\]
For $\Pr(T\le t)\asymp t^{u_*}$ this matches the varying-radius recursive search in [Encounters](campaign58_encounters.md). The improvement over linear cost in $S$ is multiplicative. The accuracy power remains two.


## Gradients alone suffice

Keep the recursion, backwards order of trials, fallback to the initial gap, and expected-cost argument of [Encounters §8](campaign58_encounters.md#8-recovering-a-suffix-recursively). For the critical variant use its smaller grid at each remaining depth. We replace just the two local readings. These replacements cost constant factors, work for every channel and use no function values. Work in unscaled coordinates, undoing the public query and gradient factors. Write $U(A,Z)=A-(A-Z)_+^3/A^2$ and $\lambda=\partial_A U$, $\nu=\partial_Z U$. Then $0<\lambda\le1$ and $\nu\ge0$. Use $\chi$ for the quintic cutoff.

Use only gap readings on the bounded base levels. At all points below every platform on the path through the current node is full and flat. Indeed the entrance grid stays within $4R$ of the node entrance, since the normalized transverse box parameter is at most one, the longitudinal range ends at $2R$ and the shift is at most $W/4$. The start of a gap is also within $4R$. At the parent the platform width for this node is $20R$, and adding the smoothing term costs at most $R$. Inductively the distance to the next coarser entrance stays within four times its scale since the intervening displacement is at most three times that scale and the next finer scale is less than a quarter of it. All times are inside those ancestor intervals.

### A clock reading and two radial directions

Let $a_i$ be the absolute start of a tested child, $U_i$ its unknown absolute entrance, $P_i$ its platform height and $d=\sqrt{D+\|z-U_i\|^2}$. Query at $t=a_i-5W/4$ on the unshifted box grid, keeping the correct signed longitudinal range. The center is already stationary at $U_i$. Any preceding sibling has opposite sign in its longitudinal coordinate and its platform is absent at these points. Only the incoming child can have a varying platform. It satisfies
\[
  \Pi_i=P_i\chi(3/4-d/W),\qquad
  \partial_t\Pi_i=(P_i/W)\chi'(3/4-d/W).
\]
Here the displayed second equality evaluates the time derivative of the original platform at the query time. Its incoming time penalty lies in the linear region of the smoothed positive part.

We obtain the exact test
\[
                       \partial_t g_S<1\quad\Longleftrightarrow\quad d<3W/4 .
\]
On that open ball $\partial_t\Pi_i>0$ since $d>0$, and $\partial_t g_S=-1+\lambda(2-\partial_t\Pi_i)<1$. Outside, including equality, the well is absent because $d\ge3W/4$ forces $\|z-U_i\|>4w(X)$. The time derivative then equals one.

On a hit the corrected spatial gradient
\[
                \nabla_z g_S-\nabla_z d_S(z)/512
              =\left(\frac{\lambda P_i\chi'(3/4-d/W)}{Wd}
                        +2\nu\right)(z-U_i)
\]
has a strictly positive scalar coefficient. A zero result identifies the entrance directly. Otherwise it gives a line through the entrance. Ask once more at a transverse displacement of length $W/8$ perpendicular to that line, at time $a_i-W$. Use any fixed measurable choice of perpendicular, available in the five transverse coordinates. The new smoothed distance is less than $7W/8$ by the Lipschitz bound. At this time the cutoff argument is $1-d_{\rm new}/W$, again strictly between zero and one. The new direction gives a second line, distinct and intersecting the first at exactly $U_i$.

Each qualifying entrance is found because the unshifted nearest grid point is at most $\sqrt6\,W/8$ away and $\sqrt D\le W/20$. No trial depends on any child's own displacement or internal draws. Thus the original success probabilities used as lower bounds in the upper algorithm still apply.

### A gap clock without values

Let $z_0$ be the known start of a gap ending at $T_e$. Query at $z=z_0$ on $[T_e-G,T_e-2W]$. Any outgoing child platform is full, because its exit displacement has norm at most $3D^b$, and there is no incoming contribution. Here $A>1$ is known, $\partial_t A=2$ and $\nabla_z A=0$. Let $\lambda_0$ be $\lambda$ computed at $(A,1)$. While the center waits the time derivative is exactly $-1+2\lambda_0$. After departure it is strictly greater. Indeed $Z>1$, $\partial_t Z\ge0$ as the center moves monotonically away, and $\lambda$ increases strictly with $Z$ up to the plateau at $A$, where it remains strictly above $\lambda_0$.

Bisect to width $1/100$ and use the departed endpoint. As in the value test, the displacement norm $q=\|C(t)-z_0\|$ satisfies $0<q\le63/100$. At that endpoint the corrected spatial gradient is
\[
                 6\left(1-\frac{1+q^2}{A}\right)^2(z_0-C(t)).
\]
Its norm increases strictly with $q$ up to $q^2=(A-1)/5$, beyond our interval by the uniform depth bound. Hence both the displacement norm and direction are known. With $\theta$ the absolute longitudinal displacement, recover
\[
           L_e=P_X^{-1}(\theta)+P_X(T_e-t-2W),\qquad
           z_{\rm end}=z_0+(L_e/\theta)(C(t)-z_0).
\]
Only the strictly positive branch of the smoothed positive part is inverted. This covers the initial gap, a leaf and the terminal gap as well. After learning the final root exit the same public formula beyond the root supplies a stationary output to the required tolerance.

## Public groups of radii

Change the contract to [Encounters §7](campaign58_encounters.md#7-what-changes-if-the-radius-is-shared-or-disclosed). Each label carries a radius with the original-clock law $\Pr(T\le t)\asymp t^3$. The grouping is fixed independently of the draws. At a node of duration $X$ at most $C_0 X^\nu$ distinct labels occur on its immediate entrances, their exit displacements and its terminal draw, including inherited labels. Reveal every label and radius before the first query. All interval coordinates and all unit-ball vectors remain independent of each other and of that disclosure.

The question is the **strongest lower bound uniform over these groupings**. Each row gives that lower bound and the order attained by one explicit choice of grouping. There can be harder groupings under the same upper limit. In particular a single shared label is allowed throughout. Constants in lower bounds may depend on $C_0$. Upper examples use a fixed admissible constant.

Put
\[
  \nu_*=\frac{3(6\gamma-1)}5,\qquad
  \nu_0=\frac{18\gamma(1-h)}{3+5(1-h)},\qquad \eta=\min(\nu,\nu_0).
\]
Here $0<\nu_*<\nu_0<1-h$. The sharp orders are

| Local growth exponent | Uniform lower bound attained by an example |
|---|---|
| $0\le \nu<\nu_*$ | $S$ |
| $\nu=\nu_*$ | $S/(\log\log S)^{5/3}$ |
| $\nu>\nu_*$ | $S^{6\gamma-5\eta/3}$ |

The first row follows from the earlier argument and general descent. At and above $\nu_0$ the exponent is $18\gamma/(3+5(1-h))=58113/78169$. It applies in particular to the law with a different independent radius at every address and all radii announced. Its order differs from both the hidden independent and shared-radius versions of the same original clock.

### Necessity

Include the announcement in each candidate's dated field. Conditional on it, the interval coordinates and unit balls are still fresh where required. For radii above $\tau$ the concentration constant is at most $\tau^{-5}$. The count of labels suffices for the union bound on the excluded event, without requiring the labels to be mutually independent.

At $\nu=\nu_*$ use all leaves, $\tau=c L^{-1/3} X^{-\nu_*/3}$, $d_0=\lceil K L^{5/3}\rceil$. At each target and ancestor the excluded probability is at most $C X^{\nu_*}\tau^3=C c^3/L$. For one candidate the sum of expected skips, each restricted to the good event of its own ancestor, is at most $C c^{-5}L^{5/3}$. Indeed the time indicators are disjoint as before, and the prefactors are bounded by
\[
 C\tau^{-5}\left(X^{1-6\gamma}+X^{h-B}\right)
 \le C' c^{-5} L^{5/3},
\]
since $5\nu_*/3=6\gamma-1<B-h$. Summing over the block starts, a small $c$ followed by a large $K$ gives the lower bound.

For $\nu>\nu_*$ write $r=6\gamma-5\eta/3$ and $k=(1-h)r$. Then $r<1$, $k\ge\eta$ and $\min(\nu,k)=\eta$. Take the suffixes and spacing from the constant-factor proof, $m=\lfloor4X^k\rfloor$ and $d_0=\lceil K4^L\rceil$. The number of labels relevant to rule 1 is at most
\[
             \min(C_0 X^\nu,2m+1)\le C X^\eta.
\]
At depth $j$ choose $\tau=c(5/4)^{-j}X^{-\eta/3}$. The exclusion costs at most $C c^3(5/4)^{-3j}$. The surviving stage charge for a given target is bounded by
\[
 C K^{-1}4^{-j}X^{r-6\gamma}\tau^{-5}
   = C K^{-1} c^{-5} ((5/4)^5/4)^j.
\]
The two-label connection calculation still works with exponent three on the excluded probability and the conditional constant $\sigma^{-5}$ on its complement. All three sums converge with the required small total after choosing $c,K$.

### Realizing the bounds

For $\nu>\nu_*$ give independent labels to the last $m=\lfloor X^\eta/4\rfloor$ entrances at each sufficiently large node. Use one extra shared label for every other address, including terminal draws. This meets the local bound. The same algorithm also works when *all* draws have independent labels, using only the designated subset. This fully independent example itself meets the label cap when $\nu\ge1-h$. Read the minimum $T_{\min}$ among the designated labels, grid just that child at normalized radius $T_{\min}$ and then process its suffix. This grid covers its entrance with certainty. Since
\[
   \Pr(T_{\min}>t)\le\exp(-c_1m t^3),\quad 0<t\le1,
   \qquad
   \mathbb E T_{\min}^5=O(m^{-5/3}),
\]
the mean grid bill is $O(X^\gamma+X^{6\gamma}m^{-5/3})=O(X^r)$. The moment estimate follows by integrating the tail against $5t^4\,dt$. At most $m\le X^k/4$ children are processed. Use only the node's designated labels to select its suffix. Thus the decision to enter any child is independent of that child's own designated labels. Costs of gap readings are bounded uniformly in all labels. The same contracting recurrence as in [Encounters §8](campaign58_encounters.md#8-recovering-a-suffix-recursively) gives $O(S^r)$.

For $\nu=\nu_*$ use the same assignment with $\eta=\nu_*$. At a node with $j$ internal levels remaining, select the minimum only if it is at most $A j^{-1/3}X^{-\nu_*/3}$, with constant $A$ fixed large. For all sufficiently large $j$ this event has probability between $c_2 A^3/j$ and $c_3 A^3/j$ by independence and the two tail inequalities. On failure skip the grid, read the initial gap and process all children. On success process at most half the children, since $m=o(n)$. The single grid used on success costs at most
\[
        C\bigl(X^\gamma+A^5 j^{-5/3} X^{6\gamma-5\nu_*/3}\bigr)
             = O_A(X j^{-5/3}).
\]
Thus the mean grid charge **including the chance of purchase** is $O_A(X j^{-8/3})$. The $O(n(1+\log X))$ cost of gap readings fits this bound at large $j$. For any fixed $K'>5/3$ choose $A$ large so the expected fraction of children processed is at most $1-K'/j$ at all sufficiently large $j$. If $B_j$ bounds the mean cost divided by $X$, this gives
\[
             B_j\le (1-K'/j)B_{j-1}+C_A j^{-8/3}.
\]
Full traversal covers the bounded initial levels. The product bound of the critical recursion gives $B_j=O(j^{-5/3})$. As in the other upper bounds, the run can be capped at four times the proved expected-cost bound for distributional success at least $3/4$.


## Limits

The proof concerns the exact channel family under the stated distributional success convention. The public-group bound is uniform and attained by particular examples. Classifying each individual grouping or a partial disclosure remains open. The query algorithm assumes exact comparisons, scalar inverse maps and the public normalization. No numerical stability or finite precision guarantee follows. The mathematical checks here are direct deductions from the local formulas and the chronological simulation. No large tree was generated or timed.
