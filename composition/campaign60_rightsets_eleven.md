# A return invisible on every proper set of readings

[Forecast](sixty/rightsets_eleven.md) · [Literal gates and counts](sixty/rightsets_eleven.py) · [Integer certificates](../artifacts/campaign60/rightsets_eleven.json) · [Checks](../test_composition60_rightsets_eleven.py) · [Installed observers](campaign60_rightsets.md)

The [anonymous eleven-cycle exclusion](campaign60_horizons_returns.md#closing-the-next-two-anonymous-intervals) concerns **feasibility**. Here we retain the actual three-variable gates, all original choices of point, and the complete unaggregated answers. Two interventions give different conclusions.

* In the anonymous diagram each individual gate is indispensable against a larger supplied prime in the tested range. Deleting any one leaves exactly one solution per starting point on the prime layer. The loss is the missing incidence, even if every surviving variable is required to remain in its original layer.
* With a terminal point correlated externally to the starting point on a higher layer, the **entire joint distribution of the signed residuals** agrees under changes of the calibration on **every proper subset of the gates**. At a fixed start the full vector determines the calibration. The Boolean equalities have a pure interaction of order seventeen at 317 and eighteen at 383. At 641 two legitimate eleven-cycle implementations give orders nineteen and twenty.

## The physical diagrams

On the supplied cyclic group write $E_d$ for elements of exact additive order $d$. Take a variable $x_0$ in the selected first-return layer. A gate has three distinct incident variables and says $u+v=w$. A signed difference $w=u-v$ is drawn $w+v=u$. At every doubling introduce a fresh point by adding a fresh zero leaf to the old one, then add the old point and its copy. Each displayed program has $b$ additions, $d$ doublings, $m=b+d$ actual gates, $m+1$ main points including the terminal and $d$ separate zero leaves. The connected bipartite graph has $3m$ edges and $2m+1+d$ vertices, so it costs **exactly $b$**. No computation identifies equal-valued variables at different ports.

| Prime | Successive values in the first physical implementation | Cycles | Gates |
|---:|---|---:|---:|
| 317 | 1,2,3,5,10,20,40,80,160,320,317 | 10 | 17 |
| 383 | 1,2,3,6,12,24,48,96,192,384,383 | 10 | 18 |
| 571 | 1,2,4,5,9,18,36,72,144,288,576,571 | 11 | 19 |
| 577 | 1,2,4,8,16,32,64,128,256,512,576,577 | 11 | 20 |
| 641 | 1,2,3,5,10,20,40,80,160,320,640,641 | 11 | 19 |
| 643 | 1,2,3,5,10,20,40,80,160,320,640,643 | 11 | 19 |
| 769 | 1,2,3,6,12,24,48,96,192,384,768,769 | 11 | 20 |

The calculation also expands 179 and 181, and 281,283,293. For independent routes to 383 double through 256, add 128, then subtract 1. For 577 start $1,2,4,8,9$, double to 576, then add 1. For 641 and 769 double through 512, then add 128 or 256 and finally 1. In particular the 641 realization using $512+128+1$ needs one more physical equality than the realization through 5. All these witnesses use the same [anonymous grammar](lvii_pilot/loops.md). The eleven-cycle witnesses above 561 require at least eleven by the ten-cycle odd bound 513 and absolute bound 1,024 on nonzero minors, with the [simultaneous nonzero argument](campaign57_gap.md#from-ranks-to-prescriptions). The negative axes 563 and 569 require the sharper eleven-cycle argument in the linked study.

## One or two missing equations

Number the main points in production order through $x_m=z$. Write $r_i$ for the actual new point minus the value required by gate $i$, with the sign adjusted when a difference was drawn in reverse. The complete integer relation is

\[
 x_k=c_k x_0+\sum_{i\le k}G_{ki} r_i,\qquad
 z=p x_0+\sum_{i=1}^{m}\lambda_i r_i,
 \qquad \lambda_i=G_{mi}.
\]

The response $G_{ki}$ counts signed paths with multiplicity, including both paths through a doubling. It can be measured by a unit pulse at the corresponding gate. Take the square coefficient matrix on $x_0,\ldots,x_{m-1}$ with the terminal externally prescribed. Its absolute determinant is $p$. Deleting the starting column and any row $i$ gives absolute determinant $|\lambda_i|$, since the remaining system is triangular if the residual is treated as an input variable. Both the actual minor determinants and the responses are checked independently. In every expanded example $0<\lambda_i<p$.

Supply the $q^h$ clock with its first-return **top** layer for all $m$ interior points and with $z\in E_{q^{h-1}}$, $h\ge1$. Smaller layers are the same comparison on the corresponding subgroup by rescaling. Write $N_q(h)=q^{h-1}(q-1)$ and $N_q(0)=1$. Full satisfaction requires $z=p x_0$. On $q=p$ the exact original count is $N_q(h)$, including all possible starts. On other prime axes it is zero. On the origin alone the unique solution is the all-zero assignment.

If gate $j$ is omitted, its residual is now forced to $(z-px_0)/\lambda_j$. At $q=p$ all other points remain on the top layer because the change is zero modulo $q$. On the other supplied axes the explicit test is
\[
              c_k\lambda_j-pG_{kj}\ne0\pmod q
              \quad(0\le k<m).
\]
This holds for every row and every control in the archive. Thus on either side the number with one gate missing is exactly $N_q(h)N_q(h-1)$, **one for each independent pair of prescribed points**. The first loss at $h=1$ makes a false axis feasible without adding solutions on the true one. At larger heights the true count also changes.

With both $i$ and $j$ absent let $t=r_i/x_0$ modulo $q$. Exclude the zeros of the following affine functions of $t$, retaining each distinct forbidden point only once.
\[
 (c_k\lambda_j-pG_{kj})+
 (G_{ki}\lambda_j-G_{kj}\lambda_i)t,\qquad 0\le k<m .
\]
If $f_{ij}$ distinct values are forbidden, the exact count is
\[
 N_q(h)N_q(h-1)q^{h-1}(q-f_{ij}).
\]
For each $x_0,z$ the free residual has $q^{h-1}$ lifts per surviving residue. The last residual is forced with unit coefficient. The entire vector of $f_{ij}$ agrees on the tested axes for a fixed program. The ten-cycle programs are compared with 307,311,313,383,571, and the eleven-cycle programs with 563,569,641,769, omitting repeats of the target itself. A pulse comparison on the smaller 3,5,7 programs is also checked by literal enumeration at each prime and at 11.

The histograms are informative even before comparing the actual order of gates. At 317 the frequencies for $f=1,2,3,4,5$ are $37,51,29,13,6$. At 383 they are $45,65,36,7,0$. The alternative 383 program has exactly the same histogram. The 641 comparison instead changes it from $45,66,38,15,7$ to $48,76,52,14,0$.

This stability has a structural reason. On a prime field the forbidden points are precisely the projective kernels of the coordinate forms in the two-dimensional solution space, apart from the one already excluded by $x_0\ne0$. Proportionality of two such forms is decided by ranks after setting their two columns to zero. Every single removed gate breaks a cycle, since the two operands are already joined through the starting variable, and copy gates belong to the cycles of their doublings. Thus each proper submatrix omitting a gate has the lower cycle budget. At the high axes displayed in the table no rank changes are possible by the earlier bounds. At 179 and 181 use the [complete nine-cycle test](campaign58_orients.md). This also gives a compact polynomial for any proper simultaneous equality request $J$ on these axes. Let $A$ be the square coefficient matrix above. The total on the free interior points, for a given terminal, is
\[
 q^{(h-1)(m-|J|)}
 \sum_{K\subseteq\{0,\ldots,m-1\}}
 (-1)^{m-|K|}\, q^{|K|-\operatorname{rank} A_{J,K}}.
\]
The sum enforces all the nonzero coordinates modulo $q$. The row system has full row rank, so each solution has the indicated number of lifts for any fixed terminal zero modulo $q$. Multiplying by $N_q(h-1)$ restores the terminal choices. The ranks in the polynomial agree across axes. Its evaluations need not agree. The coefficients therefore have a sharper interpretation than raw agreement of the yes/no observations.

## A pure higher incidence after restoring orientation

Keep $q=p$ and $h\ge2$. As an **external intervention**, set $z=s p x_0$ with $s$ a unit modulo $M=p^{h-1}$. This correlates two supplied points. The intervention is stronger than asking for an anonymous terminal layer. The observer sees residuals of the actual $m$ ternary gates. This gives no extra angle reading, generator order or direct access to the value of the external mark.

At fixed $x_0$, let the $m-1$ internal choices vary independently over all units. To change $s$ to $s'$ while preserving any proper collection of the signed readings, choose one omitted index $j$ and add
\[
              (s'-s)p x_0/\lambda_j
\]
to that residual alone. This is a multiple of $p$. Reconstruct in order. All changes to internal points are multiples of $p$, preserving every original first-return layer. The reverse translation is the inverse. **Every raw multiplicity** on the observed coordinates agrees, including the values of the detectable failures. With the full vector,
\[
             \lambda\cdot r=(s-1)p x_0\pmod {p^h}
\]
separates all units $s$ as soon as the start is supplied.

Even if each reading is reduced to an equality bit, the sign pair $s=1,-1$ is detected at order exactly $m$. Let $B_s(D)$ be the number of assignments with failure set exactly $D$. At a fixed start the number achieving all equalities is one versus zero. Equality of all proper marginal counts gives by inversion
\[
                  B_1(D)-B_{-1}(D)=(-1)^{|D|}.
\]
All $N_p(h)$ starts together multiply this by $N_p(h)$. The number of samples in the population is $N_p(h)^m$, the positive part of the unnormalized difference has mass $N_p(h)2^{m-1}$, and the total variation distance after normalization is $(2/N_p(h))^{m-1}$. The strength of a single normalized contrast can therefore be small despite **perfect** separation by the full signed residual vector. Appending a redundant equation $x_0+0=t$ on a new point gives a zero response to the terminal. Erasing that reading leaves the old distinction intact, so the nonzero response assumption matters.

### A second axis can erase even the top contrast

Place the three-gate program for 3 on the supplied 45-clock, with starting point 1. Its coordinates on the 9 and 5 subclocks are independently generated. Set the terminal of the 9-coordinate to 3 or 6. First require a zero terminal on 5. The 5-coordinate cannot satisfy every gate. A joint equality requires both coordinates, so the two Boolean observations agree on every proper set by the translation above, and they agree on the full all-success count zero as well. Inverting the counts gives identical exact distributions **even with all three readings**.

Change only the 5-terminal to 3, restoring one joint completion for the positive orientation. In binary failure-mask order, direct enumeration on the perimeter gives

| 5-terminal | 9-terminal | Full 576 outcomes by failure mask |
|---|---|---|
|0|3 or 6|0,1,1,22,1,7,22,522|
|3|3|1,0,0,23,0,8,23,521|
|3|6|0,1,1,22,1,7,22,522|

The code also convolves the original multiplicities from the two clocks by union of their failure masks. Raw residuals on the 9-coordinate still work in the first comparison. Taking only the conjunction erases the signal.

## Rerouting the inside of a diagram

The equality of the paired omission spectra on the two 383 routes, two 577 routes and two 769 routes admits a stronger explanation. **Every joint histogram of first-return layers of the gate residuals agrees after corresponding the gate names**, even if every gate is observed. In contrast exactly two raw residuals suffice for different distributions without access to the starting point. With that point fixed even one suffices. This comparison varies program order. The pure order-$m$ interaction above fixes that order and varies the terminal mark.

Write $D$ for a doubled point using an equality copy. Write $G$ for $2^j+1$ times a point by $j$ doublings and then adding the original. These stand for gadgets on fixed incidences even on assignments failing some of their gates. In the following rows permute $G$ past $k$ copies of $D$, keeping a separate last signed gate $x_{m-1}+d x_0=z$.

| Prime | $j$ | $k$ | $d$ | Gates |
|---|---:|---:|---:|---:|
|383|1|7|−1|18|
|577|3|6|+1|20|
|769|1|8|+1|20|

Fix any required tuple of residual **layers** on one gadget. For fixed top-layer input $x$ and output $y$, let $K(x,y)$ count all internal assignments giving those layers. Multiplication by a common unit is a bijection on each layer of the supplied cyclic group. Homogeneity gives $K(ax,ay)=K(x,y)$. Since the top layer is a torsor for the unit group, the kernel has the form $f(y/x)$. Summing the original intermediate point with all its choices multiplies these kernels by convolution. This is commutative because the unit group is abelian. Hence $G$ can be moved through the entire doubled chain while carrying the requested gate labels. This argument works for each pair of endpoints, so the final gate and terminal mark are untouched. It preserves all multiplicities without dividing by the size of any orbit.

Here is the first failure if the observer can retain signed coordinates. Let $u$ be the raw residual of the first **copy in $G$**, and $v=z-x_{m-1}-d x_0$ that of the final gate. Take $z=s p x_0$ with $h\ge2$ or $z=0$ at height one. Sample all $m$ top-layer points with their original multiplicity. For a known start the value $u=-x_0$ is impossible when $G$ is first. It is possible when $G$ is last, since its input is then a free internal point and the copy can differ by any prescribed unit. Without the start every individual residual has the same distribution in both orders. The operands and output of each internal gate are distinct freely varying points or a prescribed zero. At the final gate the coefficient of $x_0$ is a unit.

Put $N=N_p(h)$ and $C=(p-2)p^{h-1}$. On one common draw, the pair $(u,v)=(1,d)$ occurs
\[
             C N^{m-3}\quad\text{versus}\quad C^2 N^{m-4}
\]
times. In the first ordering the two required outputs are units exactly when the same starting residue $-1$ is avoided. In the second the two excluded residues apply to independent points. The unlabelled observer can even use just the **relative** predicate that $u$ has top order and $v-du$ lies in the next smaller subgroup. Its probability drops from $(p-2)/(p-1)^2$ to $(p-2)^2/(p-1)^3$. This test is invariant under a common change of generator. Separate layer readings of the two residuals cannot reproduce it. This is a distinction of distributions. A single random draw need not determine the order.

The archive checks the transported gate incidences and every corresponding pair of omission counts, using exact raw pair multiplicities at heights one through four. On the smaller 5- and 7-clocks it exhausts both orders of the six-gate diagrams for $3\cdot2-1$ and $3\cdot2+1$. The two six-gate Boolean histograms and every single-residual histogram tie. Their raw pair histograms and the first-copy distribution conditioned on $x_0=1$ differ. An independent return to the [matrix ordering experiment](campaign60_rightsets_matrix.md) is to condition one crossing on a retained common right label, then permute complete blocks while leaving that choice unobserved. Commutation after summing intermediate points predicts the failure of any observer built only from separate unaddressed block counts.

## The exact observation order can rise with precision

The response argument extends to feedback and nonunit response. Let $A$ be an $m$-by-$m$ integer matrix on the $m$ supplied points $x=(x_0,\ldots,x_{m-1})$. Take residuals $r=Ax+t z$, with an integer attachment vector $t$. Assume $|\det A|=p$. Choose the signed first adjugate row $\lambda$ so that
\[
                 \lambda A=-p e_0^{\mathsf T},
                 \qquad c=\lambda t\not\equiv0\pmod p.
\]
Here $\lambda_j$ up to sign is the minor deleting row $j$ and the starting column. Fix a unit $x_0$, take all other points independently on the full unit layer modulo $p^h$ and keep the calibrated terminal $z=s p x_0$. For distinct unit marks $s,s'$ modulo $p^{h-1}$, let $v$ be the exponent of $p$ in $s'-s$.

**A subset of signed residuals has different population laws for the two marks exactly when it contains**
\[
                    J_v=\{j:\ p^{v+1}\nmid\lambda_j\}.
\]
In particular there is a unique minimum set. The family of these sets grows with the precision of the distinction being requested.

For necessity suppose $j\in J_v$ is omitted. Removing that row and the fixed starting column leaves a matrix of determinant valuation at most $v$. Compensate for the change in all other readings by solving the square system for the interior shift with right hand side $-t_{\hat j}(s'-s) p x_0$. The adjugate formula gives an integral vector at $p$ divisible by $p$. Reduce that vector modulo $p^h$. Translation is a bijection on the original unit choices and restores all the required readings.

For sufficiency let $L$ be $\lambda$ with entries outside $J_v$ put to zero. Read the character
\[
             \exp\big(2\pi i Lr/p^{v+2}\big).
\]
Each free interior point has coefficient divisible by $p^{v+1}$ because $\lambda A$ vanishes there. Averaging over that point gives 1 or $-1/(p-1)$ by summing the nontrivial $p$th roots of unity. The full mean is nonzero. Its ratio under the change in mark is $\exp(2\pi i (Lt)(s'-s)x_0/p^{v+1})$, a nontrivial $p$th root since $Lt\equiv c$ modulo $p$. This proves a population distinction using only $J_v$. It does not assert disjoint supports.

### Recovering the mark with certainty

For odd $p$ there is a second, usually stronger, criterion. The observed outputs have **disjoint supports exactly when every member of $J_{v+1}$ is retained**. This time one more precision digit matters, even though no extra digit is purchased in the raw readings.

If those readings are present, compute $\lambda r$ modulo $p^{v+2}$. Every missing term vanishes. The two values differ since $\lambda r=(cs-1)p x_0$. Conversely, if $j\in J_{v+1}$ is missing then its minor has valuation at most $v+1$. The compensation formula above gives an integral shift, possibly nonzero modulo $p$. Each coordinate can nevertheless be a difference of two units. Avoid zero and the negative of that shift among the $p$ available residues. Choose those old points independently, obtaining a common draw on **all** the retained readings. Thus losing even one required coordinate prevents certain decoding. To decode all possible marks with certainty it suffices and is necessary to retain $J_{h-1}$, the support of the response modulo the full clock.

There is also a sharp probability formula if only one reading $j$ is removed with $\operatorname{ord}_p\lambda_j=v+1$. Solve once for the compensation shift. If $b$ of its coordinates are nonzero modulo $p$, the common fraction of the two populations is
\[
                          \left(\frac{p-2}{p-1}\right)^b.
\]
Indeed any two compensations agree modulo $p$, by multiplying the difference equation by the reduced matrix's adjugate and using $v+1<h$. Translation by the chosen one pairs all draws for which both endpoints stay on the unit layer. Every remaining old draw lacks a partner, and each shifted nonzero coordinate permits exactly $p-2$ residues out of the original $p-1$. This counts multiplicities even when the map to the remaining readings is many-to-one.

### A strict jump on four physical gates

On a 27-clock take $x_0=1$, $z=3s$ and three freely varying units $w,y,b$. Give zero leaves to the two copies. The four signed residuals are
\[
            w-x_0,\quad y+b-w,\quad b-y,\quad z-w-y .
\]
Here the second and third gates constrain the same two unknowns in a loop. The response is $(3,1,-1,2)$ with $c=2$. Among $18^3=5,832$ draws per mark, changing $s=1$ to $2$ changes precisely the projections containing the last three gates. Changing $1$ to $4$ requires all four. The calculation enumerates all sixteen projections, preserving every draw.

For the comparison with 2, the last three readings alone have **729 draws of common mass**, even though their distributions differ. Compensation on those readings requires changes of $1,1$ modulo nine on $y,b$ and $2$ modulo nine on $w$. The old units stay admissible exactly at residues $1,1,2$ modulo three, respectively. All $9^3$ corresponding draws match bijectively and all others fail. The total variation distance on these readings is $7/8$. The four readings separate the marks with certainty.

This test also limits the topological interpretation. Replace one input $u$ of a gate with unit response by a fresh copy $u+0=u'$ on the same layer, used there alone. The extra gate and two new points add three vertices and three edges, leaving the cycle budget unchanged. One substitution of $u'=u+r'$ in the old equation shows the new coefficient is the old gate's response up to sign, and the original determinant is preserved up to sign. This increases the order by one. Repeating on 317 therefore realizes arbitrary physical orders from seventeen up at ten cycles. The order belongs to the **purchased observations**. A topology question invariant under subdivision would first have to decide which measurements are contracted with a wire. Conversely the [charged-source problem](campaign60_rightsets_service.md) can test this distinction by preserving a host transition through a subdivision and charging the new measurement separately.

## Paying to recover the start

Keep all signed residuals and ask for the full unit $s$. If the known start is lost, the observer computes $a=(\lambda\cdot r)/p$ modulo $M$. The relation is $a=(s-1)x_0$. A sender knows the start and wants to disclose exactly enough information. A fixed alphabet is priced by its number of possible messages.

**Before** the residual vector arrives, $\varphi(M)$ messages suffice by sending $x_0$ modulo $M$. For $p\ge5$ every two different unit classes $u,v$ need distinct messages. Choose $a$ nonzero modulo $p$ avoiding $-u,-v$ there. Then $1+a/u$ and $1+a/v$ are distinct allowed units. They can occur with the identical full vector by placing $pa/\lambda_j$ at just one index and zeros elsewhere. The same reconstruction argument ensures all labels remain units.

**After** seeing the vector, the exact required size is $(p-2)p^{h-2}$. For a unit $a$, every unit $s$ with $s-1$ a unit occurs at one common vector by the same construction. There are exactly this many. For a nonzero $a$ of valuation $k>0$ the difference $s-1$ must have valuation $k$, allowing only $(p-1)p^{h-2-k}$ choices. Zero leaves just one. The sender can compute the correct candidate and send its index in this list. Thus the price drops even with no change of the purchased gate stock.

For $p=3,h=2$ both prices are one, since a nonzero $a$ forces $s=2$. For $p=3,h>2$ two starts differing modulo three may instead use $a=3$, giving distinct feasible units. This restores the full early alphabet. Integer bit lengths round each price separately. At 5 and height three this saves one bit by changing 20 messages to 15.

The first saving at 317 occurs at height 14, from 109 to 108 bits. At 383 it occurs only at height 1,054, from 9,037 to 9,036 bits. For 571,577,641,643,769 the first saving heights are respectively 90,204,547,716,168. These thresholds use integer bit lengths through the first unequal pair. No floating approximations or frequency extrapolations enter them.

### Returning to installations

Suppose all $m$ individual residuals are required and backup calls can sum at most $t$ specified residuals each. One announced silence is allowed anywhere in the combined installation. The minimum number of **additional** tests is $\lceil m/t\rceil$. If a gate is covered by none of them, erasing it leaves only functions of a proper projection. Conversely divide the gates into blocks of size at most $t$ and install their sums. A lost sum is harmless and a lost gate is recovered from the rest of its block. If the erased address arrives before the backup is chosen, one call suffices. The sum is an explicit additional instrument. It has no free interpretation as a primitive anonymous gate. For a two-position backup the two 641 programs therefore need ten additional installations apiece. At width nineteen they need one and two, respectively.

This gives the [window test](campaign60_rightsets_windows.md) a family in which **every** uncovered coordinate is fatal. Conversely try the restriction to actual window supports on this incidence experiment, and test the rounding jump of the early and late sender in the [client selector](campaign60_rightsets_witness.md) before considering a numerical alphabet cost to be a saved bit.

### One installed order for every damage level

Return to certain decoding between two marks on an odd clock, including the feedback experiment. Require every original gate reading. Add sums of pairs of signed residuals with distinct supports. A physical reply from either stock may be damaged. Allow up to $c$ announced silences and up to $u$ arbitrary wrong values, with $e=c+2u$. Write $n=|J_{v+1}|\ge2$. For $0\le e<n$ the exact minimum number of **additional** tests is
\[
                           \left\lceil en/2\right\rceil.
\]
One order of the additions attains this simultaneously at every damage level. The order never discards an installation.

Every essential gate has a pair of legal assignments with different marks differing only there. If fewer than $e$ extra readings touch it, the two full reply lists differ in at most $e$ places. Silence up to $c$ of the disagreements. Split the remaining at most $2u$ disagreements between the two histories. Both can now supply a common transcript. This adversary applies to any choice of functions on the extra supports. Thus the added pairs must have degree at least $e$ on every essential vertex.

Conversely, purchase a simple graph on the essential vertices with that minimum degree. For a fixed vertex, take its own reading and the estimates obtained from incident sums minus the neighbour's own reading. For this vertex all these estimation procedures have disjoint physical tests. At most $c$ estimates are unavailable and at most $u$ are wrong. A strict majority of the available estimates agrees with the true reading. This works at all vertices on the very same replies. It recovers the full essential support, sufficient by the precision criterion. In particular at 317 and 383, nine added tests suffice for one silence. One wrong reading requires seventeen and eighteen additions, respectively. On the four-gate feedback example even the comparison detectable in distribution with three readings must protect all four for certain recovery.

Here is an explicit nested order.

* If $n$ is even, use the points of $\mathbb Z/(n-1)$ and one extra point. At each centre $i$ take its pair with the extra point, then the pairs $i-j,i+j$ for $1\le j<n/2$. These perfect matchings exhaust every edge once since finite pairs have a unique midpoint.
* If $n=2k+1$, use the points of $\mathbb Z/(2k)$ and one extra point. For $i=0,\ldots,k-1$ take the cycle
  \[
   i,\ i-1,\ i+1,\ i-2,\ i+2,\ \ldots,\ i-(k-1),\ i+(k-1),\ i-k,\ \infty,\ i .
  \]
  Finite endpoint sums are $2i-1$ or $2i$ modulo $2k$. These are disjoint across cycles and the two edges at infinity exhaust the remaining pairs. This is the Walecki decomposition. In each cycle purchase the even-numbered edges first, numbering from zero. They cover every point once and $i$ twice. Then take the remaining matching, covering every point except $i$. Thus the compulsory surplus at odd prices never falls twice on one point.

The recorded edge lists include every stage up to the complete graph, where the minimum degree reaches $n-1$. When every gate is essential the requirement $e\ge n$ is impossible with distinct pairs. Restricting to the legal physical supports in the [144-window installation](campaign60_rightsets_windows.md) is a direct next test. In the reverse direction, one can charge the residual observer for one untrusted origin before applying this local majority. Protection at an endpoint shared by several estimates would destroy the disjointness argument.
