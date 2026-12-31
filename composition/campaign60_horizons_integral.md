# LX · Three ways a projected answer can be too cheap

[Horizon report](campaign60_horizons.md) · [Forecast](sixty/horizons.md) · [Archive](../artifacts/campaign60/horizons.json) · [Checks](../test_composition60_horizons.py)

## An exact second obstruction at rank four

Retain [the common CM lifts, physical signs and integer synthesis](campaign59_middle.md#a-criterion-for-arbitrary-lifts). The price is $2^p 2^{2k-r}d$, where $d$ is the smallest positive constant orbit sum of an integer-valued table with allowed Walsh support. Take $r=4$, so the translation space $G=T_0/H$ has three binary directions. Split $E/H=G\oplus Q$. For each of the seven nonzero characters $\rho$ of $G$, let $B_\rho\subset Q^*$ be its balanced extensions. At zero frequency on $G$ retain just the constant on $Q$ since the required sum is constant. Say the affine test passes if some linear $h:G^*\to Q^*$ has $h(\rho)\in\operatorname{aff} B_\rho$ throughout.

**When $\dim Q=2$ and the affine test passes**, the classification is exact.

* A full $B_\rho$ suffices for $d=1$.
* Otherwise $d=1$ exactly when some such $h$ misses the actual $B_\rho$ an **even** number of times. Every miss must be on a triple. If all witnesses miss oddly, $d=2$.
* One pairing suffices at the base price precisely when there is a linear choice with no misses.

For the pairing assertion, a pairing preserving all dimensions gives three independent functionals on the even translation space and hence a linear selection whose whole span is balanced. Conversely tag the legs with the three chosen balanced words. Every nonconstant binary combination has zero signed Walsh sum, and the total signed count is zero. Invert Walsh on the tags to get equal numbers of positive and negative legs at each tag. Pair within each tag. This proves both directions at the level of one full-dimensional pairing.

For the upper bound $d\le2$, restrict to any two-dimensional frequency subspace of $G^*$. Its three nonzero characters pass the [rank-three test](campaign59_middle.md#at-effective-rank-three-affine-spans-are-exact). Pulling the integral table back to $G$ doubles the sum. For $d=1$ with an even number of misses, shear the $G$ coordinate linearly in $z\in Q$ to subtract $h$. Each missed set then consists of all three nonzero frequencies on $Q$. Put
\[
 W_\rho(z)=1-4[\rho\ \text{missed}][z=0],\qquad
 f(g,z)=\tfrac18\left(1+\sum_{\rho\ne0}(-1)^{\rho(g)}W_\rho(z)\right).
\]
Walsh support is allowed and the even number makes $f$ integral. A full extension set can take one extra correction if the count is odd. This explains why two copies of the old exceptional triple cancel, although a single pairing can still fail. For example take exceptions at the first two coordinate characters, singletons $\{0\}$ everywhere else. The five singleton characters span all three coordinates, forcing the zero linear choice for a pairing. Removing either exception returns the doubled obstruction.

**Necessity without a full set.** For an integer table of sum one write $W_\rho(z)$ for the signed sum on $G$. Set $x(z)=\sum_g f(g,z)g$ on the binary space. Then
\[
                W_\rho(z)\equiv (-1)^{\rho(x(z))}\pmod4.
\]
Use any forbidden frequency of $B_\rho$. The vanishing coefficient says four signs sum to zero modulo four after modulation. An even number are negative, and the modulating character itself has even weight. Hence $\rho(x(z))$ has even weight on the four $z$ and is affine. This works for each $\rho$, so $x$ is affine in $z$. Translate $g$ by $x(z)$, which shifts each support by a linear choice $h(\rho)$. Now $W'_\rho=1+4u_\rho$ for integral $u_\rho$. Inversion at $g=0$ forces $\sum_\rho u_\rho(z)$ even at every $z$. Missing zero forces $\sum_z u_\rho(z)=-1$. Missing any nonzero frequency would force that same sum even, by the zero Walsh coefficient modulo two. Thus a miss occurs only on a triple, the inferred choice passes the affine test, and summing the evenness condition over $z$ gives an even number of misses. This proof includes why an affine test alone loses a factor.

The [enumeration](sixty/horizons_integral.py) normalizes one affine witness to zero. At each character the nine options are the zero singleton, three pairs through zero, four triples and the whole square. Of $9^7$ labelled normalized lists, **4,283,294** have a pairing, **240,912** attain the base price without one, and **258,763** double it. The program tracks all 64 possible linear choices and parity of misses by bit masks. These counts are neither counts modulo change of basis nor counts of physical boards. The [fourteen-leg board](campaign59_middle.md#fourteen-physical-legs-are-sharp-for-that-rank-four-pattern) realizes the single-exception case at price 4,096. More generally the signed multiplicity on a tag can be taken as the sum of all forbidden nonzero-$\rho$ characters. To ensure every tag occurs add one opposite-sign pair at every tag. Orthogonality gives the desired restrictions, and each binary column has even weight since a half-space sum of any character is even in dimension five. This realizes the extension patterns with no optimality claim about the number of legs.

**For arbitrary nuisance dimension**, a finite binary test for the second obstruction still works. Under affine compatibility the two-dimensional restriction gives $d\le2$. Begin with the integral columns of the allowed Walsh characters and the constant. As long as they are dependent modulo two choose a nonempty dependent subset and replace one of its columns by half its sum. All entries remain integral. The columns span the same rational subspace, the integer span increases and its index in the saturated lattice halves each time. At independence modulo two any integral vector of that rational space has coefficients with odd denominators in this basis. Otherwise clearing an even least common denominator would give another nontrivial binary dependence. Thus $d=1$ exactly when some resulting basis element has odd orbit sum, since the constant already gives eight. This reduces the test to an integral saturation at two. Only the two-bit case above gives the direct parity rule on the original extension sets.

### In three nuisance directions a nonlinear choice beats every affine one

The preceding affine condition is **not necessary** at rank four. In fact there are physical installations with the minimum price even though **no linear choice through the affine hulls exists**. Here is both a direct example and the more general test that found it.

Take $G=Q=\mathbf F_2^3$ with their standard coordinates. For each of the seven nonzero $r$ choose one bit $t_r$. Require the extensions
\[
                  B_r=\{u:u\cdot r=t_r\}.
\]
At $t_r=r_1r_2r_3$ a linear choice $u=h(r)$ would represent a cubic Boolean monomial by the quadratic $r\cdot h(r)$. This is impossible since a quadratic without constant term takes an even number of ones on these seven points. Instead put
\[
   x(z)=(z_2z_3,z_1z_3,z_1z_2),\qquad f(g,z)=[g=x(z)].
\]
The orbit sum is one. Translating $z$ by $r$ changes $r\cdot x(z)$ by precisely $r_1r_2r_3$. Thus the Walsh expansion of $(-1)^{r\cdot x(z)}$ has the required support. This is the derivative of the cubic along a line in the following precise sense. The vector $x$ is the gradient of its square-free polynomial representative, and its contraction with $r$ changes by the cubic evaluated on $r$.

More generally, any even-weight $t$ is a quadratic without constant term on these seven points, as the three linear and three square-free quadratic monomials are independent there. Thus exactly 64 of the assignments have a linear choice, each with eight choices. Every odd assignment is the displayed cubic plus such a quadratic. Add the corresponding linear correction to $x(z)$, transposing the matrix used for $h$. Consequently **all 128** attain the base price. The odd assignments pay twice as much if limited to one pairing. The upper bound for that restriction follows by pairing on the two-dimensional subspace $r_3=0$ after removing the linear correction.

These examples can be installed with **70 actual signed legs**. At the six-bit tag $(g,z)$ put signed multiplicity
\[
 n(g,z)=\tfrac14\sum_{r\ne0}\ \sum_{u\cdot r\ne t_r} (-1)^{r\cdot g+u\cdot z}.
\]
At $z=0$ it is seven at $g=0$ and minus one elsewhere. At other $z$ only $r=z$ contributes, with absolute multiplicity one. The total is zero and each of the six tag columns has even weight 32. The constant and tag columns are independent and span $H^\perp$. Orthogonality gives exactly the desired balanced characters. Use four odd base windings, one at the origin and one at each tag $(e_i,0)$, as in [the earlier construction](campaign59_middle.md#at-effective-rank-three-affine-spans-are-exact). Their three differences generate $G$ modulo $H$. Realize a basis of $H$ by changing one column in each further lift. An even change has even signed sum and adding two at a single coordinate when necessary makes it zero modulo four. Thus the induced odd character is fixed. Here $p=35,k=r_{\rm eff}=4$, and the price is $2^{39}$.

**Erase any one allowed extension from one row.** This is a restriction of the character menu, preserving every affine hull. In all 64 even cases the base price still works by a pairing. The freedom to add an alternating matrix to $h$ reaches all four elements in each specified row, so one can avoid the erasure. In all 64 odd cases the price **doubles**. Here is the lower bound.

For an integral answer with sum one use $x(z)=\sum_g g f(g,z)$ modulo two as above. In each row the congruence modulo four shows $r\cdot x(z)$ differs from a linear function by a function on the two-dimensional quotient $Q/\langle r\rangle$. Indeed demodulate by any member of $B_r$. The Walsh support then annihilates $r$. In particular $r\cdot x(z)$ has Boolean degree at most two and changes by $t_r$ along $r$. Its polar alternating form has $r$ in its kernel. On the damaged row its degree is at most one by the missing-coefficient argument above. Identify alternating forms on a three-space with vectors by contraction of a fixed volume form. Now the polar vector is linear in $r$ and lies in $\{0,r\}$ on each nonzero input. Such a map is zero or identity by applying it to pairwise sums. Its damaged row forces zero. Every scalar component of $x$ would then be affine, contradicting the odd parity of $t$. The upper bound two comes from any frequency plane avoiding the damaged row. This comparison keeps the normalized orbit sum as the price. It does not claim that deleting an external restriction physically removes a leg of the original lift.

### The exterior-square test

In fact let $Q$ have any dimension and let each nonempty $B_r$ have affine dimension at most two. The following is an exact decision for orbit sum one. If any $B_r$ is empty the answer is no since $W_r$ would have to be odd everywhere.

1. Choose $b_r\in B_r$ and put $L_r=\operatorname{span}(B_r+b_r)$. Seek a function $x:Q\to G$ of Boolean degree at most two. Require $r\cdot x(z)+b_r(z)$ to depend only on the quotient by $L_r^\perp$. On every row except a full affine plane require $r\cdot x$ affine. Call its linear part $h_r$. A **miss** means $h_r\notin B_r$. Such a miss occurs only on a triple.
2. A two-plane $L=\langle a,b\rangle$ defines $w(L)=a\wedge b$ independently of basis over the binary field. Require
\[
       \sum_{r\text{ missed}} w(L_r)
          \ \in\ \operatorname{span}
          \{w(L_r): B_r\text{ is a full affine plane}\}
           \quad\text{in }\bigwedge^2 Q^* .
\]
There is a unit answer exactly when both steps can be satisfied at once. In particular with no full row, $x$ is affine and the obstruction for each linear choice is a **sum of exterior classes**. Ordinary parity suffices on a single nuisance square.

For necessity take the moment $x$ and demodulate as in the damaged example. A proper triple gives an affine scalar by its missing coefficient, and a quotient of dimension at most one only gives affine functions. Translate $g$ by $x(z)$. Each resulting signed sum is $1+4u_r(z)$ and depends only on the stated quotient. The sum of the $u_r$ is even pointwise by inversion. Modulo two their polar forms must sum to zero. On a two-dimensional quotient the quadratic coefficient is exactly the parity of the sum of the four values. A triple missing the shifted zero forces this sum to be $-1$. A triple missing another member forces an even sum. The full planes are unconstrained. This proves the exterior condition.

For sufficiency use the missed planes and a subset of full planes whose wedges cancel. On each choose $u_r$ initially to be minus the indicator of $a(z)=b(z)=1$. Modulo two their sum has degree at most one and lies, up to a constant, in the span of their participating linear forms, since it is invariant on their common kernel. Distribute this residual affine function among those planes. Each modified four-value table still has odd weight and so admits an integral lift with sum exactly $-1$ by adjusting one entry by an even amount. Set the other $u_r$ to zero. Invert the Walsh sums $1+4u_r$ with the constant row one. Pointwise cancellation modulo two makes the result integral. Translate back by $x(z)$. A missed triple had zero mean before translation, all undisturbed rows used an actual allowed member, and modulation stays inside a full affine plane whenever step 1 allows a nonlinear function. This proves the claim without choosing bases for a large integer kernel.

For example, force $h=0$ by retaining only zero on the four frequencies outside the coordinate basis. In three nuisance directions, miss the nonzero triples on $\langle x,y\rangle,\langle x,z\rangle$. The price doubles despite two misses. Add the third plane $\langle x,y+z\rangle$ and the price returns to one despite three misses. The [independent calculation](sixty/horizons_planes.py) checks all 119 unordered lists of one to three planes with repetition, by actual integer saturation and direct synthesis on every success. Seven repeated pairs and seven distinct triples succeed. The [record](../artifacts/campaign60/horizons_planes.json) also contains the 128 normal-plane constructions, every original signed tag multiplicity for the representatives and the saturation checks before and after each of 28 individual deletions on the even and odd representatives.

### A physical four-loss stock

Use the [actual signed Catalan squares and the two earlier installed entrants](campaign59_middle.md#taking-the-test-back-to-signed-catalan-bins). Four losses can strike the square and those two entrants. The extra readings remain intact. Express each stock row in the old square coordinates modulo two. Use its relation as a parity check on the old addresses. Each of the original two checks includes its own entrant with coefficient one, further checks use neither. Include the empty sum, all singletons and all pairs of original address signatures. Their injectivity is exactly the absence of a kernel on any dropped four-set.

| Square | Fixed entrants | Necessary extra rows | Sufficient physical extra rows |
|---:|---|---:|---:|
|132|228, 234|12|18|
|429|486,474|15|25|
|1,430|746 and 1,750|19|32|

[The stock construction](sixty/horizons_integral.py) retains the earlier binary winners, adds rows in descending weight to a predetermined prefix length and then counts the remaining tied pairs. It buys the row separating most residual four-sets, breaking ties by physical index. It checks every empty, singleton and pair sum again at the end. Thus recovery holds simultaneously over the binary field on these three populations. The gap to the lower bounds is a question about physical row choices.

Switch the installation date. Instead of protecting every loss with spare rows, drop old rows 0 through 3 and replace them by the two fixed entrants and the first two extra rows in each of the first two stocks. Both repaired squares have full binary rank. Both have an actual null vector modulo **three** on which the full physical board does not vanish. The archive stores the vectors and validation against that board. This excludes integral recovery for these four replacements. It does not exclude it on the **larger** insurance stocks. Odd tests are logically separate from the preceding binary obstruction.

## Descending a product through every active leaf

Keep the binary edited multiplication contract $(D,g)=(4,1)$, the [common count equations, label order and alternating maps](campaign59_countspace.md) and the [oriented leaf quotient](fiftythree/tradeoff.py). At $p$ exterior deletions there are $p+1$ intact exterior two-by-two blocks, the two local blocks and $p$ remaining centers. Every product has one nonzero short mask $s$ and two long vectors $u,v$ of length $6+3p$. A single choice of its vectors must pass **all** the tests below.

Write $a,b,c,d$ for the center counts of types 0 through 3 and $z_j$ for short multiplicities. At edge 0 keep the exact two lists per composition from LIX. For edge 3 the same ledger eliminates to the following, with $x=z_{12},y=z_{14}$.
\[
\begin{aligned}
 z_1+z_8&=2(x-y)-2c,\quad z_2+z_4=4-2(x-y)+2c,\\
 z_3&=2+p-x,\qquad z_5=2+a+2c+d-x,\\
 z_7&=2-2x+y+a+2c+d,\qquad z_{10}=x+b-c,\\
 z_6+z_9+z_{11}+z_{13}+z_{15}&=2(x-y)+a+2b+d .
\end{aligned}
\]
Nonnegativity gives $0\le y\le x\le2+p$. Splitting each sum exhausts the integer choices. [The enumerator](sixty/horizons_meta.py) checks the original rational ledger on every list.

For each binary scalar $q$ and each rank-two alternating substitution $L_q$ apply it first to all short entries. At center $i$ project the observed left coordinates by the left kernel of the image of bit $i\oplus1$, and the right coordinates by the right kernel for bit $i\oplus2$. Intact blocks keep the whole space. Subtract the projected term of the **same** proposed $s,u,v$ from this target. The remaining matrix must have rank at most the price of all remaining terms, charging scalar and alternating costs before any leaf discount. This includes slacks one through three in the two-dimensional test.

Here is the small calculation used to test a complete set of second vectors. Write the matrix as $A$ and the subtraction as $UV^t$ with two auxiliary columns, even when projection has lowered their ranks. Put
\[
 I_U=\{x:Ux\in{\rm im}\,A\},\qquad
 I_V=\{y:Vy\in{\rm im}\,A^t\}.
\]
The rank change in characteristic two is
\[
 2-\dim I_U-\dim I_V+
 {\rm rk}\bigl[(y^t(I+V^tA^-U)x)_{y\in I_V,x\in I_U}\bigr],
\]
where the displayed entries are taken on bases. Eliminate the identity block of the bordered matrix with blocks $A,U,V^t,I$ to get the updated rank plus two. Alternatively eliminate the nonsingular part of $A$, pivot the two residual off-diagonal blocks of ranks $2-\dim I_U,2-\dim I_V$, and the displayed restriction remains. This proves the formula also for singular images. Simultaneous basis changes among the intact exterior blocks with contragredient changes on the second leg preserve every target. Hence only the five possible row spans of the exterior part of $u$ in the two-bit plane need representatives. The second vector is unrestricted. A direct subtraction test rechecks the survivors.

| Edge and centers | Lists | Scalar survivors | Alternating count survivors | Survive separate subtraction for each demanded label |
|---|---:|---:|---:|---:|
|0, all ten pairs|20|2|2|2|
|3, type 0|730|35|35|8|
|3, type 1|855|28|28|4|
|3, type 2|855|28|28|4|
|3, type 3|730|31|31|7|

Thus the prediction of universal exclusion by the alternating test fails. The edge-zero lists use types $0,3$ or $1,2$ exactly. The last column still allows each demanded label to choose its own trial slot independently of the others. In particular no decomposition follows. Contrast edge 3 without deletions, where all eleven lists fail one-slot subtraction. The [41-state path test](campaign59_countspace.md#a-finite-state-parity-test-at-arbitrary-length) on the original three projections keeps its signed recurrence $D_{n+3}=-64D_n$. The slot test refines this information at two specified boundary populations.

### A further test with the installed partial observations

[Original-probe replay](sixty/horizons_subtract.py) · [Records](../artifacts/campaign60/horizons_subtract.json)

Take the tight original probes with map indices 3, 4 and 5 in [the published list](fiftyfour/opposite.py), in every active orientation. Denote the two restrictions at a center by $R,C$ using row bases. If only rows $P$ were observed before restriction, the surviving rows are those combinations of $R$ belonging to the span of $P$. Compute them as $\ker((\ker P)R^t)R$ with kernels written in rows. Use the same rule for the right side with $Q^t$. Intact observations stay intact. For each probe compare the three resulting matrices representing $PG,GQ,PGQ$. Their ranks combine with signs $+,+,-$ to give the minimum completion rank. Check equality of its value on the target with the sum of the undescended slot charges. Subtract a candidate on all three observed matrices at once. Subadditivity of minimum completion rank forces a drop **exactly** equal to its undescended charge. A smaller drop would invalidate the remaining budget and a larger one would contradict the original tight price.

This extra test closes **both** boundary cases. At edge 0 with centers $(0,3)$, demanded mask 11 has 1,152 choices surviving the two earlier tests up to the stated change of basis. Probe 3 rejects 816 and probe 4 the other 336. For centers $(1,2)$, demanded mask 7 again has 1,152 choices. Probes 4,5,12,13 reject successively 240,608,192,112.

At edge 3 the first scan excludes 21 of the 23 lists. The stopping cap of 2,000 trials per mask leaves two lists with leaf type 3, both failing on every tested candidate at short mask 9 up to the cap. A [separate exhaustive run](sixty/horizons_last.py) uses the **entire** remaining two pools, beginning again from the common scalar and alternating tests. [The final records](../artifacts/campaign60/horizons_last.json) are

| $z_1,z_8$ | Candidates | Rejected by 4 | Then 5 | Then 32 | Survive |
|---|---:|---:|---:|---:|---:|
|0,2|3,549|22|3,111|416|0|
|1,1|3,097|46|2,755|296|0|

Thus for the specified one-edge problem, **edge 0 needs at least three exterior deletions and edge 3 needs at least two**. The first 2,000 alone would not have justified the second conclusion. Nothing in this argument asserts attainable rank at those new bounds.

### A finite reduction with no bound on the number of exteriors

The connection to the directed observer criterion is stronger than a shared use of binary masks. Fix any number $h$ of slots tested together. Demand at every count vector that each admissible selection of at most $h$ labels, repetitions charged against the multiplicities, admits vectors passing simultaneous subtraction on every subcollection of those slots. The finite scalar, alternating and original completion tests above then give a **Presburger condition on the count vector**. In particular the set of allowable deletion counts for this test alone is effectively ultimately periodic.

To prove this collect $m$ identical components of one type. They are exterior intact blocks with two-vector entries or equal type centers with scalar entries. Let $e$ be the corresponding 2 or 1. Stack the trial columns into an $m\times eh$ array and the trial covectors into another. Act by a common $A\in {\rm GL}_m$ on the first and by $A^{-t}$ on the second. Every target block family is an identity tensor a fixed block. Every observation, including those after the two leaf quotients and intersections of observed subspaces, is repeated identically on this family. Thus every rank in every subtraction test is unchanged.

Put the first array on at most $eh$ coordinates by row operations. An independent change of basis on the unused coordinates now puts the remaining projection of the second array on at most $eh$ more. Do this separately for all five repeatable types. There are just four local positions, at most $4h$ active intact blocks and at most $2h$ active centers **per type**. All further blocks contribute additively to the ranks since their slot entries vanish on both long legs. This last point matters for partial observations. Dropping a one-sided component need not preserve minimum completion rank.

Enumerate these bounded arrays and their actual occupied counts. The room conditions are linear in the given multiplicities. In every price comparison the remaining inactive copies contribute their separate known ranks multiplied by counts. Disjoin the finitely many admissible arrays for the fixed selected slots, and take the conjunction over the finitely many types of selections, conditional on their availability. Include the old linear ledger and project to $p$. This proves the claim without estimating its running time. It constrains a fixed number of demanded products at once. Allowing different selections to choose different vectors can still miss a global incompatibility.

### The next break in the flag tariff

Use [the 3,012 weighted tuples](campaign59_tariff.md#an-exact-boundary-for-the-two-flag-fees), fixing the cheap order to five passes and the same first question, rank zero at site 2 or 3. Permit two more flags, each a binary predicate at one passed site with fee $\beta$. A single ordinary probe always remains available. On a cell of weight $w$ a forced verdict costs zero, stopping to probe costs $w$, or a flag adds $\beta w$ to the sum of its children's costs. All seven bipartitions of the four ranks per site are used. Taking the lower convex envelope at each cell is exact since fees are nonnegative and common to all cells.

On the first question's negative branch the optimal pairs of total further flag weight and ordinary work are $(0,177200),(177200,172320),(349520,167616)$. Thus this installed strategy improves on no flags precisely when
\[
 187489\alpha<\max(10289,\ 15169-177200\beta,\ 19873-349520\beta).
\]
The extra segment begins below $49/1795$, just below $61/2215$. It beats the old **global** two-flag frontier there. It is not claimed to be the optimum over different three-flag opening questions. The earlier substitution of full ranks for binary replies still overcredits a flag, predicting a spurious improvement even at the old first break. The [two rational Jordan charts](campaign59_tariff.md#when-several-jordan-blocks-share-a-single-correction) still cost 18 in full but 7 and 10 upon individual restriction. The common issue is the operation that may be performed **after** the observation.

## Reusing an anchor when the hints are close

Use [the paired trits and physical destruction rule](campaign59_capsule.md#two-hints-and-one-physically-damaged-address). Write $h=b-a\ge1$ for the delay from stream choice to trusted-side hint. The old exact minimum $m+2a+b+1$ writes still holds whenever
\[
 \begin{cases}
  m-\lceil3a/2\rceil\ge2,&h=1,2,\\
  2m-3a\ge h+1,&h\ge3 .
 \end{cases}
\]
In particular the first available later date $b=a+1$ can suffice even for arbitrarily large $a$. The price lower bound has not changed. The arrival immediately before the permanent destruction and simultaneous report loss forces three writes, every other relevant trit through the hint two, and each later one at least one.

Store $u,v$ on one side and $u+v$ on the other, alternating the doubled side and beginning in the bank of size $m$. Use one final global $\sum(u-v)$ on the side of size $m+1$. Every two erasures are correctable, by the LIX argument. Discard the global checksum after destruction and stream choice. Choose the harmed pair as anchor, or any pair if the death hit a blank or the checksum. Let $t$ be its requested old trit. The new systematic symbols $x_j$ each take one position. In another slot accumulate
\[
                         t+x_1+\cdots+x_j .
\]
This maintains protection at every date. A further lost old report outside the anchor is harmless by the local triples. A lost anchor report is paid for by the new sum with all new systematics. A lost new systematic is recovered from the sum and the old anchor, still visible after just the permanent death.

Use two positions on the side opposite the death at $h=1$, and two there plus one on the dead side at $h=2$. At larger $h$ place at most $h-1$ on the dead side and $h$ opposite. Before destruction the two free counts are $m-\lceil3a/2\rceil,m-\lfloor3a/2\rfloor$. Releasing the checksum restores one position in the larger bank, except when it died. A death in a blank reduces the available count there by one. For $h\ge3$ the original free counts differ by at most one and sum to at least $h+1$. Thus at least one position on the dead side and two opposite remain, and at least $h+1$ in total. Clamping the two available counts to $h-1$ and $h$ respectively therefore still permits the placement.

After the side hint, each old pair besides the anchor needs at most one trusted address. Keep the requested systematic alone when it is trusted. Otherwise keep its entire available triple, of which at most one address is trusted. The same retention works for the anchor using the running sum if necessary. At $h=1$ when the trusted side is opposite the death, both new reports are trusted, so the anchor's requested trit can be recovered from them alone. This frees the anchor entirely. Counting the dead position against the trusted budget if appropriate leaves at least $m-b$ reliable slots for the remaining arrivals. The [ternary rank check](sixty/horizons_contact.py) exercises every death, every further erasure, both streams and both trusted sides on five panels, including consecutive dates. When $a=m$ the $2m$ unknown trits could have only $2m-1$ surviving reports and recovery is impossible. The two correction charts on the *same* raw input retain their [first-disagreement counts](campaign59_capsule.md#two-hints-and-one-physically-damaged-address) $486,162,54,18,6,2$, with one full agreement. This is a separate context bit.

## Damaging the contact measurement

Allow both reference corners $\mu=\pm(1+\epsilon)$ with $\epsilon\in\{0,\eta\}$ in [the joined frame](campaign59_capsule.md#a-moving-contact-with-exactly-the-same-overlap). For $\ell$ off multiples of five the designated marked eigenvalue at position $x$ is
\[
 \lambda_\mu(x)=8\sin^2(\ell\pi/5)
                 \frac{|x-\mu|^{2d}}{1+|x-\mu|^{2d}} .
\]
The single-point forecast fails. At $x=0$ this calibrated scalar distinguishes displacement independently of the corner. At $x=1/2$ it distinguishes all four cases for $0<\eta<1/4$. Four repeated readings are necessary and sufficient under one wrong and one erased scalar, by minimum distance four. The request here names the branch of the joint reading. An unordered list of eigenvalues need not name that branch.

Positive heat instead averages over the whole joined interval. It is identical at reflected corners. Put $T=\tau\eta^{-2d}$ for fixed $\tau>0$. With the common trace and coordinate scale removed, divide the marked integral by $\eta$. At the endpoint or after displacement the limits are respectively
\[
 F_0(\tau),F_1(\tau),\qquad
 F_a(\tau)=\int_a^\infty \exp(-8\sin^2(\ell\pi/5)\tau w^{2d})\,dw .
\]
Indeed substitute $|x-\mu|=\eta w$. On the finite scaled interval the exponent is bounded above by a negative constant times $w^{2d}$, giving dominated convergence. The other marked branch is exponentially small. The common off-mark contribution before division is $O(\eta^d)$ by the off-five clock. The numerical quadrature checks $d=2,3$ and $\ell=1,2$ on both sides of $\tau=1$. The ratio $F_1/F_0$ strictly decreases, since scaling removes the common prefactor and increases just the lower limit in the numerator.

With unknown common positive gain, one wrong scalar and one erasure, **five distinct fixed crossover times suffice** for the displacement decision for all sufficiently small $\eta$. At two distinct times the two limiting response vectors are not proportional, and the same is true of the exact vectors for small $\eta$. Thus among five reported coordinates any two hypotheses with different displacement can coincide on at most one. Conversely with four, choose the gain under one hypothesis to agree at one time. Distance at most three cannot correct the damage. This lower bound concerns unrestricted positive gains and fixed scalar times. Known gain needs four. A gain bounded away from zero allows additional error of order $\eta$ with sufficiently small constant by the positive minimum angular separation on the finite set of two-time projections. Time choices whose ratios approach one need fresh conditioning bounds.

The longer off-five clock after fixed displacement has positive-heat exponent $1/2$, compared with $1/(2d)$ before displacement. On multiples of five both marks are identities and the moving kernel is removed from positive heat. The remaining exponent $1/4$ cannot distinguish the two charts. Neither clock identifies the reflected corner without a spatial reading.
