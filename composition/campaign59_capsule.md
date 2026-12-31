# LIX · Address losses and common witnesses

[Forecast](fiftynine/capsule.md) · [Ledger](../artifacts/campaign59/capsule.json) · [Replay](fiftynine/capsule.py) · [Checks](../test_composition59_capsule.py) · [Protocol](context/README.md)

## Fourteen pairs with the base hidden

Keep the [six-axis contract](campaign56_threeedges.md) with **four** forest edges allowed. Singleton and four-set reports can each contain one wrong entry. **Any fourteen reliable pair reports suffice** even with an unknown positive base. The old [swap](campaign57_observations.md#retained-actions-and-a-fourth-forest-edge) explains the use of the four-set reports. Knowing every pair by itself would miss that swap. The optimum between the old lower bounds of three adaptive or five fixed and this bound remains open.

Write $L$ for the base, $D=I+C$ for the covariance instrument and $y_i=L D_{ii}$, $q_{ij}=L\det D_{ij}$ for the raw readings. Use the nonnegative gauge. Different components are uncorrelated. All correlations within one component and all partial correlations after conditioning on any other sensors in it are strictly positive by the [positive walk expansion](campaign56_threeedges.md#a-positive-expansion-at-every-component-size). In particular an inverse of a principal submatrix has nonpositive off-diagonals.

Suppose two explanations have $L'>L$. Four singleton reports agree on some $U$. At every reliable pair within $U$ its old correlation $x_{ij}$ is strictly larger than its new one since
\[
 x_{ij}^2=1-L q_{ij}/(y_i y_j).
\]
In particular $U$ lies in one old component by connectivity of the four-clique minus an edge. At least one of the two remaining vertices, say $v$, lies outside that component. Call the other $w$.

### A strict comparison on an intact four-set

On any triple of $U$ with reliable pairs the raw determinant strictly increases by [LVII](campaign57_observations.md#retained-actions-and-a-fourth-forest-edge). The same holds for all of $U$ if its six pairs are reliable. To see the extra step, condition on one sensor $a$. The residual covariance $F$ of the other three has fixed diagonal $q_{ia}/y_a$ and off-diagonal entries
\[
 F_{ij}=\sqrt{y_i y_j}\,(x_{ij}-x_{ia}x_{ja})/L .
\]
They decrease strictly by the [triple derivative](campaign56_threeedges.md#a-crossing-query-with-different-bases), valid by continuity also when the new endpoint splits. Concavity at the **new** endpoint gives
\[
 \log\det F \le \log\det F'+\operatorname{tr}((F')^{-1}(F-F'))\le\log\det F'
\]
with strict first inequality for distinct positive definite matrices. Multiply by $y_a$ after exponentiating. No sign hypothesis on the inverse along an interpolating four-point curve is needed.

### Two more comparisons

Write $P$ for any reliable triple in $U$. Take $z$ with **all three** reliable links into $P$, disconnected from $P$ in the new model. All old correlations into $P$ equal $c\ge0$ since $D'_{zz}=D_{zz}(1-c^2)$ by those links. Then $zP$ increases strictly. Indeed its old value is $T_P D_{zz}(1-c^2\mathbf1^\top G^{-1}\mathbf1)$ for the old correlation matrix $G$ on $P$ and old raw triple $T_P$. Here $\mathbf1^\top G^{-1}\mathbf1>1$ by the two-variable bound. The new value equals $T'_P D'_{zz}$.

There is also a comparison on $aijk$ when only $y_a$ is unchanged. Assume all six pairs available and $a$ disconnected from $i,j,k$ in the new model. Condition on $a$. The residual diagonals agree, while for every two other axes
\[
 F_{ij}^2-(F'_{ij})^2=D_{ii}D_{jj}
 \left((x_{ij}-x_{ia}x_{ja})^2-[(1-x_{ia}^2)(1-x_{ja}^2)-(1-x_{ij}^2)L/L']\right).
\]
Here the final factor $L/L'$ enters because $q_{ij}$ is common. If $i,j$ are unchanged as well, $1-x_{ia}^2=1-x_{ja}^2=L/L'$. If only $i$ is unchanged, substituting $L/L'=1-x_{ia}^2$ reduces the bracket to $(x_{ja}-x_{ia}x_{ij})^2$. Thus **when at least two of $i,j,k$ are unchanged**, every off-diagonal weakly decreases, strictly on the pair of unchanged axes in the original component. The same concavity argument forces a strict increase. The square identity is what allows one uncalibrated extra coordinate.

### Counting the forced differences

First, if five singleton values agree, some intact four-set among them has strictly increased. We need three. If the absent pair lies within these five, the sixth vertex is isolated at the lower base and has reliable links to all five. At the higher base it either remains disconnected from all five or connects to all five by the equality of the five ratios $q_{vi}/y_i$, impossible. Even just the triples in those five avoiding the missing pair give seven forced differences after adjoining this outside vertex. If the missing pair leaves those five, their five four-sets all increase. So take exactly four unchanged coordinates $U$.

1. If all links from $v$ to $U$ are available, in the new model $v$ is either connected to all of $U$ or disconnected from all. In the first case $w$ is isolated there. If all six pairs in $U$ are available, there are at least three forced differences from $wP$ when its crossings are complete. When a crossing $wu$ is missing, use the three pairs $s,t$ from $U$ avoiding $u$ in the next argument. It also covers a missing pair internal to $U$.
2. In that argument $vw$ is reliable, $v$ is now attached, and $w$ now isolated. The original $w$ must have been attached, since otherwise $D'_{ww}=D_{ww}$ but $D'_{vv}>D_{vv}$ and $q_{vw}$ could not agree. Use the [LVII swap formula](campaign57_observations.md#retained-actions-and-a-fourth-forest-edge) on each reliable $vwst$. With $A=D'_{ww}/D_{ww}$, $B=D_{vv}/D'_{vv}$, one has $A/L=B/L'$ and the normalized raw determinant is $2(A/L)z-z^2$ with $z=(1-x_{st})/L$. It strictly increases since $z<z'<B/L'$. At least three such sets are available.
3. If all links from $v$ are available into $U$ and $v$ remains disconnected, all $vP$ increase. Only a missing internal pair could leave just two of them. In that case $vw$ is available too. If $w$ is now outside $U$, all $wP$ increase. Otherwise $v$ is now isolated and the old $w$ must have been in the component of $U$. Indeed disconnection there would imply $D'_{ww}\ge D_{ww}$ from its links to $U$, impossible by $q_{vw}$. Consequently $v$ was isolated in both models, forcing $y'_w=y_w$, already excluded.
4. The remaining missing pair is $vu$ for $u\in U$. Put $P=U\setminus\{u\}$. The reading on $U$ increases. If $v$ stays disconnected from $P$, then $vP$ increases. If $w$ is disconnected from $P$ as well, $wP$ increases. Otherwise $v$ is disconnected from $w$ at the new base. The preceding $q_{vw}$ argument again gives the fifth common singleton. If instead $v$ joins $P$, they form a block. When $w$ is outside it use the three $vwst$ as in step 2. When $w$ joins it, $u$ must be isolated. Apply the square identity at $u$ to the three sets $uwst$, taking $s,t$ in $P$. They all increase.

In the disconnected alternatives above, disconnection of $w$ from only part of $U$ when $v$ remains outside it causes no loophole. If $w$ connects to even one axis of $U$ then $vw$ is disconnected, and the argument with $q_{vw}$ uses only that link. This contradicts the allowance of at most two differences. With the base recovered apply [the fixed-base fourteen-pair proof](campaign58_observations.md#singletons-and-reliable-pairs).

## Several vertices on the same supply

Use the [unit-deficit graph](campaign58_observations.md#a-star-criterion-at-exhausted-supply). Each ordinary client fails at positive integral excess and each edge fails at nonnegative sum of the two excesses. All vertices have an active ordinary client. First require a different private witness for each vertex and edge and **no failures at every spare subset**, for any prescribed number of spares.

There is an exact test. Inject the vertices and edges into $q$-subsets as $T_v,P_{uv}$. At a nonisolated vertex choose nonempty $A_v\subseteq T_v$ and $B_v\subseteq T_v^c$. Let $Z_v$ be its full rectangle of single exchanges $A_v$ for $B_v$. Require

* $Z_u\cap Z_v=\{P_{uv}\}$ on an edge, and neither top belongs to the opposite rectangle.
* Draw an arrow $u\to v$ if $uv$ is an edge and $T_v$ is obtained from $T_u$ by **two** exchanges using only $A_u,B_u$. This directed graph has no directed cycle.

Indeed a unique ordinary maximum $T_v$ has positive excess $c_v$. At every incident edge's private witness both excesses must be zero. Thus every zero is a second-best single exchange, giving the rectangle exactly. Every eligible exchange loses precisely $c_v$. In particular two together leave excess $-c_v$, requiring $c_u>c_v$ on each displayed arrow $u\to v$ by evaluating the edge at $T_v$.

Conversely choose positive integral $c_v$ in $[n,2n)$ decreasing along arrows for $n$ vertices. Give $A_v$ weight zero, other selected sites $5n$, $B_v$ weight $-c_v$, remaining sites $-5n$. Set cap to the selected sum minus $c_v$. For isolated vertices take empty cheap groups. A subset using $k$ allowed exchanges has excess $(1-k)c_v$. Three or more cover the full range of opposing positive charges. Every other exchange costs at least $5n$. The only failures are exactly the indicated private clients. A uniform positive price shift with the corresponding cap shift is harmless. This proves necessity and sufficiency, with arbitrary inactive subsets. For a single centre this amounts to matching distinct leaf maxima next to their edge cells **outside the entire centre rectangle**, including the unused corners. The archive checks six versus seven leaves at $(6,2)$ and ten at $(7,2)$, a path through four active vertices, and an actual $2$-against-$1$ inequality at two disjoint maxima.

### Two extra witnesses can beat the degree bound

Allow unused subsets to repeat a failure. The rule changes. On ten sites, $q=2$, **21 leaves are sharp**. Twenty-two fail by [the exhausted degree bound](campaign57_observations.md#a-finite-supply-obstruction-to-the-graph-formula). Give three sites weight 2, the other seven weight $-2$, centre cap zero. There are three centre failures, 21 zero cells and 21 negative cells. Number the three high sites $0,1,2$ and the low sites cyclically modulo seven. The leaf for high $i$, low $j$ has cap fourteen and site weights $10,5,4$ at low $j$, low $j+i+1$, high $i$, zero elsewhere. Its one positive pair is the corresponding low chord, and the zero pair is the required cross pair. Every undirected low chord occurs once. This pays for all 43 private obligations with exactly two repeated failures and exceeds the old single-maximum degree 16.

In the opposite direction, each lift of the [three prepaid permissions](campaign55_triplegate.md) must still name which pair can be lost. With uniform three-way demand, two first histories force one pair of root names to share a commitment, so the cheapest wrong early choice has strictly positive loss even under the count-rich construction. Specifically if each message requests its incident two permissions and a bank prepays two, two distinct messages jointly need all three. With two messages prepay the two most expensive pairs on the merged block. Missing the third costs one on one of those demands, the exact worst premium given the old losses $1,48,18$. Three messages remove it. This is a commitment price for separate optima and does not assert a circuit-sharing rule.

## Boolean axes after a plateau

On the [two axes](campaign58_geometry.md#a-two-axis-boolean-calculation), assume a **single common** mixed value $h$ in a nontrivial finite abelian group. The raw grid, with arbitrary one-axis offsets, has
\[
             F_{ij}=a_i+b_j+[i>0][j>0]h.
\]
There are $b,c$ active rows and columns. Keep $(0,0)$ reliable and count every other raw cell. The distance between different values of $h$ is **$\min(b,c)$**. Pair distinct rows with distinct columns and compute the mixed difference on each corresponding rectangle. They intersect only at the protected corner, so each needs a change. Shifting every active row or every active column by the opposite increment of $h$ realizes the bound. Thus $s$ announced losses and $e$ unknown errors are correctable exactly when $s+2e<\min(b,c)$. Majority among intact rectangles attains this. To disprove a larger guarantee, erase and divide a minimum difference into two allowed sets of errors.

If the corner is also unprotected, two different $h$ can disagree there alone. This was a useful implementation check when a first version allowed the reference value to change for free. A common repair certified by many rectangles can depend on one physical address. For arbitrary mixed values the quotient still has $bc$ independent labels. Hiding one mixed label gives the original individual ambiguity, since the one-cell section realizes any change. In particular with one mixed address missing one cannot even certify that a common repair exists if $bc>1$ and the surviving answers agree.

Insert the order-four block of the [finite two-arrow complex](campaign56_quotients.md#what-changes-if-we-forget-which-side-supplied-the-defect). Use $h=(1,0)$ or $(1,2)$ at level two. Their common-axis profiles have the same normalized lengths. Through level three the shear $y\mapsto y+2^{3-j}x$ interchanges the markings at level two, respecting both arrows. The image from level four to two picks out the first summand. Thus at level four an intact rectangle recognizes which of the two alternatives lies in that image, even though lengths stop growing at level two. At level three **no number of copies** removes the shear, even with no damage. Conversely after level four, one unspecified error away from the trusted corner costs three disjoint rectangles, achieved on the $3\times3$ active grid. A second pair of independent answers cannot substitute for the third. This is an integral complex with explicit maps, without any conclusion about existence of an arithmetic realization.

## Two hints and one physically damaged address

Keep the [ternary schedule](campaign58_horizons.md#unequal-dates-for-the-two-branch-hints) of $m$ pairs and $2m+1$ slots. After pair $a\ge1$ permanently destroy one named slot just **before** the stream choice. Require the current answer to survive an additional erasure of a report even at this instant. Then reveal the stream for all later writes. The erasure-side signal arrives after pair $b\ge 2a+2$ with $b\le m$. Writes are scheduled independently of the trit values. Exact minimum
\[
                         m+2a+b+1 .
\]
Until date $b$ each needed new trit forces two writes, since the report from a lone write could disappear at once. The last trit before destruction forces **three** for the same reason with two missing addresses. After date $b$ one write per relevant arrival is still necessary. This gives the bound.

For each of the first $a$ pairs $u,v$, store $u,v,u+v$, updating the last slot each time. At the final arrival add one common checksum $\sum (u-v)$. This code corrects every two erasures. Two affected groups each retain two of their own entries. In one affected group the checksum supplies the other independent form, also when the group's only surviving term is its sum, since $2\ne0$ in the field. The global checksum can be lost with any single data entry. Put the initial $3a+1$ positions in the two sides with occupancies at most $b-1,b$. After destruction, remaining occupied or dead slots have counts at most $b,b+1$. On the requested stream put the next $b-a$ symbols and a running checksum in fresh slots within those caps. This fits because
\[
              (3a+1)+1+(b-a+1)\le 2b+1.
\]
At either side announcement at least $m-b$ trusted slots remain. The no-damage control costs one less. At $a=m$ immediate survival of both losses is impossible by cardinality. Intermediate dates remain open.

The two actual [correction charts](fiftyseven/horizons_branch.py) are prefix bijections. On the *same* raw tail, the counts by first unequal trit at positions 1 through 6 are $486,162,54,18,6,2$, leaving just one complete agreement. One context bit before the first unequal reply decides which correction to give. A late message cannot repair an already required unequal answer. This compares a hidden conversion of the same raw input with the independent-stream storage price above.

At the [six exceptional slope installations](campaign58_horizons.md#destroying-a-slope-bank-slot), let the sender know only the ordinal of the physical loss and the writer know the installed chart. Simultaneously preserving all six adaptive prices costs **five messages**. On orders 22, 25, 62, 87 and 101, an optimum retains four of five, one mask omitting each site. A single answer can cover only one destroyed ordinal. Order 108 admits the masks 10,18,24,26, with a choice avoiding each ordinal. Hence one common five-letter protocol exists even though the last chart alone admits three messages. Two independent binary announcements with the chart concealed cannot suffice. Waiting until after the retained positions are chosen costs one write in the worst case.

## Two physical losses with an adaptive choice of generator

[Old envelope](campaign57_supply.md) · [Named records and fixed upper bounds](campaign58_horizons.md#two-specific-requests-on-the-same-population) · [Full enumeration through 815](../artifacts/campaign57/allbank.json)

The fixed stocks **853 per side** for the generator or the late axis, **928 per side** when all 22 axes are offered, remain sharp **even if a different generator can be chosen after each pair of losses**. These are alternative requests against one physical stock of labelled necklaces. The lower bound needs only tests with both losses concentrated on one orbit, repeated separately on each side.

Use the 113-row matrix $A$ of the two reflected presentations, $v$ the old congruence generator in 22 coordinates, and $f_i$ the largest absolute fixed-axis request at pair $i$. For a generator $y=Au$, its class up to sign is the unique $k\in\{1,2,4,5,8,10\}$ with $u\equiv kv\bmod21$ after the sign choice. Let $m_{ki}$ be the least absolute residue of $(Akv)_i$. For each of the 63 possible nonempty sets $S$ of classes actually used, set
\[
 t_i=\max(f_i,\min_{k\in S}m_{ki}),\qquad
 b_i=\max(t_i+2[t_i>0],\max_{k\in S}m_{ki}).
\]
Each side must carry at least $b_i$. Every generator ever used fits before the losses. When $t_i>0$ the two losses can remove two records at this position, or all if fewer exist. This still has to support a positive request there.

The following bound brings a priori larger charges back within the old exact enumeration. Denote the trial cap by $B$ and excess by $e=B-\sum_i b_i$. Reject negative excess. For a required generator with class minima $m_i$, the actual inventory charge on each side is at least $\sum_i\max(b_i,|y_i|)$. At coordinates with $|y_i|=m_i$ some of that inventory is unavailable for $\|y\|_1$. Changing the residue representative to a larger absolute value raises it to at least $21-m_i$, consuming at least $d_i=\max(0,21-m_i-b_i)$ excess there. Therefore
\[
 \|y\|_1\le B-\sum_i(b_i-m_i)
       +\max_{\sum_{i\in J}d_i\le e}\sum_{i\in J}(b_i-m_i).
\]
The final maximum is an ordinary zero-one knapsack. It overcredits a change that only partly frees the compulsory inventory, which preserves the direction of the bound.

For both caps 852 and 927 every class set either loses a required class under a certified bound at most 815 or has **every** required class bounded by 815. Check the 57 old representatives against their congruences, costs and the inventory floor. Only the following nonempty rosters survive that first screen. Entries number representatives from zero in the old enumeration. Tighten the floor by replacing class minima with the true coordinatewise absolute demands before testing the two losses.

| Roster | Late axis | All axes |
|---|---:|---:|
|0|853|928|
|2|892|964|
|0 and 2|898|969|
|1|866|942|

Each entry is a **lower bound** on the needed inventory, already above the trial cap. The first is attained against arbitrary two losses by the fixed 665 choice. Rechecking actual availability in both physical presentations gives minimum margins at $q+7$ of $7,3,2,3$ on the four bands, and $7,2,2,3$ with all axes. There is no assumption of independent availability between signs, nor of free replacement from a neighbouring orbit. The price of one more destruction survives adaptation. A proof using one roster's absolute demands from the outset would have assumed this conclusion.

## A moving contact with exactly the same overlap

Take the [joined octonionic differential](campaign58_movement.md#the-joined-octonionic-differential). Use both copies of the moving plane, the old off-mark clocks of orders $r_1=3,r_2=2$, and the same marked interval $I=[1/4,3/8]$ for both loops. Keep one marked axis $i$ and rotate the second about $k$ to $ci+sj$ with
\[
 x=16v-5,\quad u=(x-\mu)^d,\quad c=(1-u^2)/(1+u^2),\quad s=2u/(1+u^2)
\]
for integer $d>1$. Move the chart from $\mu=1$ to $1+\eta$ for $0<\eta<1/4$. Each single loop keeps its complete spectrum. Both overlap lengths are $1/8$, and the ambient trace is $8t$ throughout. Even a measured common change of frame must preserve the relative angle, so these chart choices are inequivalent.

Off multiples of five the two squared singular values on a marked plane are $4\sin^2(\ell\pi/5)(1\pm c)$. The one with the minus sign behaves as $|x-\mu|^{2d}$ there, with positive comparison constants uniform over the displayed shift. The other is bounded below. At the endpoint itself the contact is one-sided and of measure zero. At positive displacement the marked spectrum is gapped at order $\eta^d$ in singular value. The moving kernel trace stays zero. On multiples of five both marks are identities and the moving kernel trace is $4t/8$ under either chart.

Consequently the **positive heat** exponents are $1/(2d)$ before displacement and $1/2$ after displacement off multiples of five. On multiples both have exponent $1/4$ from the smaller off-mark order. The crossover is quantitative. At heat time $T\ge1$ the smaller marked term is comparable, with fixed rescaling of $T$, to
\[
       T^{-1/(2d)}\int_{\eta T^{1/(2d)}}^{(2+\eta)T^{1/(2d)}} e^{-w^{2d}}\,dw.
\]
It retains its old order until $T$ reaches order $\eta^{-2d}$. Farther out its contribution decays exponentially at fixed displacement. In particular with $d=2$ both initial heat exponents agree, yet the moved chart separates them. A single bit saying whether the contact is still in the overlap gives the asymptotic decision in this two-chart family. No number of repetitions of the two marginal spectra, even with exact intersection length and kernel trace, gives that bit. A joint observation at $x=1$ does. This is a timing issue for finite heat data as well as a distinction between separate and shared frames.
