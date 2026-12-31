# When does a change of observer preserve a decomposition?

31 December 2026 · Geometry of Context · Assessment during the LIX pause

[Preserved handoff](irreducibility_handoff.md) · [Adopted scope](irreducibility_scope.md) · [Exact checker](irreducibility_check.py) · [Observer, harmonic and arithmetic calculations](irreducibility_proofs.md) · [Study protocol](README.md) · [Current frontier](../campaign60_plan.md)

**Adopt generalized irreducibility as a question across the recurring lines. Lead with Jones.** Ask which intermediate configurations are legal, which vanish together, which relations the observation retains, and what happens when two controls must move together. The handoff supplies an unusually good test in which the operation table stays fixed. An observer must commute with three permanent left multiplications and four others weighted by $t_1,\ldots,t_4$. In characteristic different from two the dimension is
\[
             d(z)=1+\binom z2+[z=4],\qquad z=\#\{i:t_i=0\}.
\]
The scalar test changes at two zeros. A commuting nontrivial idempotent over the reals first appears at **four**. Over the complexes it appears at two. Even this one family has more than one legitimate transition.

The strongest transfers found in this assessment are specific maps, with recovery tests.

| Keep fixed | Intervention | Result |
|---|---|---|
| One Jones chart and its allowed returns | Read values, masks or the relation between the two failure modes | All proper marginals and the signed mean can agree while failure frequencies are $2/8$ and $3/8$. |
| Jones continuation zero set | Use two different ways of driving the same octonion observer | Both agree even on loops of the positive-$t$ complement. Only one preserves the defining ideal. |
| Four active sites among eight | Exchange one Jones reading for a commutant dimension on the **same four sites** | An exact 70-row certificate changes determinant $19$ to $-1$. The inverse is expensive in magnitude. |
| A signed loop with legal nonnegative inputs | Observe one more angular coordinate | Two windings miss a period. A product detects it with a factor two. A quadrant count recovers it integrally. |
| The four weighted multiplications | Keep the labelled relations, the separated signs or an integral implementation | The resulting costs are a 68-generator Fitting ideal, a factor four on 17 linked periods and a field-dependent product count. They have different units. |

These are deductions and finite checks for deciding scope. The campaign remains paused. There is no priority claim or formal proof certification.

## 1. One actual Jones chart, with four independent switches

Use the [fourteen equations](../residuals.py), the small supplied real point at $k=0$ and the two [LIV experiments](../campaign54_jones.md). In `almost(True)` replace $o$ by $\sqrt{4456449}$. Write $t,s,h,w\in[0,1/4]$ for **amplitudes** of labels $7,6,4,13$, distinct from similarly named inputs. Put
\[
 u=1+t,\quad q=(1+u^2(u^2-1))^2-1,\qquad H=\sqrt{1+4q}.
\]
Use the following simultaneous changes. Names on the left refer to inputs.
\[
\begin{aligned}
 n&=2-h,& d&=h/20,& y&=5-w,& v_{\rm in}&=y-n-1,\\
 f&=\sqrt{32(n+1)^2+1},& b&=(2-n)/n^2,& x&=1-s,& s_{\rm in}&=s/9,\\
 u_{\rm in}&=u,& c&=(H-1)/u+s .
\end{aligned}
\]
The changes separate by amplitude. A return sets any subset of the four amplitudes to zero and uses the same rules. All inputs are nonnegative. Substitution gives $Q_4=-2h,Q_6=s(2-s),Q_7=-t(2+t),Q_{13}=3w$. Nine other labels vanish identically. Since $n+4dy=2-hw/5$ and $x+cu=H+ts$, the sole unintended reading is
\[
 \boxed{-Q_{11}=ts(2H+ts)+q(t)hw(4/5-hw/25).}
\]
In particular $q'(0)=4$. Both monomials $ts,thw$ have positive unit multipliers. Reading the current value and then suppressing $s$ separates the terms. All subset returns generate precisely the same ideal of germs at the origin over characteristic zero,
\[
 J=(ts,thw)=(t)\cap(s,h)\cap(s,w).
\]
On the positive box the single value already tests simultaneous vanishing. Allow signs and the two terms can cancel. In the complex germ two equations are necessary by the height-two component, and sufficient. The quotient has the minimal resolution
\[
 0\longrightarrow R \xrightarrow{(hw,-s)^\top} R^2
   \xrightarrow{(ts,thw)} R\longrightarrow R/J\longrightarrow0.
\]
Indeed cancel $t$ and use coprimality. The defining equations use two and three labels, the **relation uses all four**. Resolution length, component height, and the number of labels in the first hidden interaction are distinct.

**Tying the controls.** Substitute $s=hw$ into the already installed readings. Ordinary substitution gives $(thw)$, with just one defining generator. The displayed complex retains $H_1=R'/(hw)$ on the difference of the two generators and $H_2=0$, where $R'$ has coordinates $t,h,w$. In contrast $w=h$ gives $(ts,th^2)$ and no positive homology, while retaining a nonreduced component. If the device is tied before any queries, suppressing $s$ alone at $hw\ne0$ is illegal. Use the actual disclosure date.

## 2. Two maps to the very same transition

The reduced ideal of the first jump in the handoff is $I=(abc,abd,acd,bcd)$ in four control coordinates. Compare
\[
 \Phi=(t,t,s,hw),\qquad \Psi=(1,1,ts,thw).
\]
Either map has at least two zero entries exactly on the Jones all-return zero set. Thus on the original box the **absence** of the jump detects the extra mask. But
\[
 \Phi^*I=K=(t^2s,t^2hw,tshw),\quad \sqrt K=J,\qquad \Psi^*I=J .
\]
On the arc $t=s=h=w=r$ the orders are three and two. The kernel of $R/K\to R/J$ is generated by $ts,thw$ with respective annihilators $(t,hw),(t,s)$ and zero intersection, by testing monomials. Both maps agree on the scalar test, yet at the origin $\Phi$ gives dimension eight and $\Psi$ gives two.

**A necessity result.** Every analytic or formal local substitution recovering $J$ as the pullback of this reduced ideal must use exactly two coordinates nonzero at the origin. With none, all generators have order at least three. Three units give the whole ring. With one unit the three remaining pair products generate $J$. Reducing modulo $t$, each product vanishes in a domain, so at least two remaining coordinates are $ta,tb$. Call the third $c$. Dividing the ideal by $t$ would give $(tab,ac,bc)=(s,hw)$. Its linear term requires $a$ or $b$ to be a unit since $c$ vanishes at zero. Modulo $t$ the left ideal is then principal, impossible for $(s,hw)$. With two units the other two coordinates must generate $J$. In polynomial coordinates a term of degree at least three is necessary since setting $s=0$ leaves $(thw)$. The map $\Psi$ attains this degree. This bound concerns the four substituted controls in the stated ambient ring.

The maps also demonstrate a limit of topological evidence. At $t>0$ the straight homotopy from $\Phi$ to $\Psi$ stays off the jump whenever $(s,hw)\ne(0,0)$, since the first two coordinates stay positive and the last two are rescaled together by a positive factor. Even the induced maps on ordered loops agree up to basepoint transport. The extension to the boundary retains more information.


## 3. The missing winding is physically accessible

On the original nonnegative amplitude box the complement at fixed $t>0$ contracts. A signed loop drawn there would be spurious. For a second experiment fix $0<t\le1/4$, allow $|s|,|h|,|w|\le1/4$ and change the base point. Keep the formulas for $y,v_{\rm in},b,f,u$ using the new $n$. Set
\[
 n=3/2-h+w/10,\qquad d=1/40+h/20,\qquad
 x=1/2-s,\quad s_{\rm in}=(1/2+s)/9,\quad c=(H-1/2)/u+s .
\]
Then $n\in[1.225,1.775]$, $d\ge1/80$, $c\ge3/20$, and all inputs remain nonnegative. Both identities giving $Q_{11}$ are unchanged. The other varying readings are now $2(n-2),1-x^2,1-u^2,3w$ at labels $4,6,7,13$. This is a different base setting with coordinated updates of $b,f$. We ask about the all-return zero locus of **11 alone**. Zeros of its current value by cancellation are allowed on a path if a return reveals the failure.

At fixed $t>0$ the forbidden set in $(s,h,w)$ is the union of two crossing axes $s=0,hw=0$. Its complement retracts radially to a sphere with four points removed. Equivalently the two contractible sides $s<0,s>0$ communicate through four contractible passages at $s=0$. Count net crossings toward $s>0$ by signs of $(h,w)$ in order $++,+-,-+,--$, giving $N=(a,b,c,-a-b-c)$. These are free integral cycle coordinates. Ordinary windings of $h+is$ and $w+is$ are $a+b$ and $a+c$. The third winding of $hw+is$ is $-b-c$. It is a coordinate winding up to orientation after **either** substitution in §2.

* The loop crossing forward at $++$, backward at $+-$, forward at $--$, backward at $-+$ has both ordinary windings zero. The product winding is two. Join successive passages inside the relevant open half of the box.
* The three rows have Smith factors $1,1,2$. Keeping only separate integral harmonic readings charges a factor two on the missing direction. Recording $N_{++}$ instead makes the three rows unimodular.
* Retaining the ordered sequence gives a free group on three generators after contracting a spanning edge. A commutator of two free generators defeats every additive reading. Use the [ordered Magnus test](../route_words.py) before interpreting a winding repair as a repair for future motion.

This realizes the same distinction between signed harmonic and incidence measurements as the 17-cycle calculation in the handoff, on a much smaller physical chart. It gives a direct test for the Ulam and braid lines. Carry the actual signs through the crossing before averaging, then test whether the same gate is available under the allowed centre changes.

## 4. A fourth-order signal produced by a relation

Fix one positive height for each active amplitude on the original box. Use bits $A,B,C,D$ for $t,s,h,w$. For fixed positive $\alpha,\beta$ from §1 the measurements are
\[
 -Q_{11}=\alpha AB+\beta ACD,\qquad
 F=[Q_{11}\ne0]=AB+ACD-ABCD.
\]
Compare uniform even and odd parity populations. All proper marginals agree. So do the means of **all fourteen signed readings**. The unwanted-mask probabilities are $2/8,3/8$ respectively. Even minus odd in mean $Q_{11}^2$ is $\alpha\beta/4$, also the difference for the sum of all fourteen squares. The four intended labelled masks together would disclose the whole state. The loss is at the population observer, before joint observations are taken.

Use the monomial resolution of §1 over the global polynomial ring $k[t,s,h,w]$ to specialize at each history. Its formula is exact there by the same coprimality argument. The germ alone would only describe a neighbourhood of zero. Its differential ranks are $[A(B+CD)>0]$ and $[B+CD>0]$. The mean homology vectors in degrees 0 to 2 are $(6,9,3)/8$ and $(5,8,3)/8$. The four-way distinction occurs in a length-two resolution. The octonion parity experiment has difference $(1+u)^4/8$ when the bits denote inactive directions. These two receivers can separate the same populations for different reasons.

**A reusable rule.** Let a monotone forbidden family have squarefree monomial ideal $M$ in labelled coordinates. Write $\beta_{i,S}$ for the multigraded Betti numbers of the **quotient** by $M$. The Boolean indicator of safety has coefficient $\sum_i(-1)^i\beta_{i,S}$ on the monomial indexed by $S$. To see this, multiply the multigraded Hilbert series by $\prod_i(1-X_i)$. A free resolution gives the alternating sum. Grouping allowed monomials by their support instead gives $\sum_{T\ {\rm safe}}\prod_{i\in T}X_i\prod_{j\notin T}(1-X_j)$. Evaluate on bits. Thus the relevant coefficient of failure is the negative of that alternating sum for a nonempty support. A relation can supply the top measurement or cancel another contribution. For a nonmonotone response, first justify a reduction to this setting.

**An exact price for compiling the Boolean observer.** Use ordered quadratic auxiliary definitions and quadratic polynomial readouts on bits, with no free threshold or later Boolean operation. The two separated masks $AB,ACD$ cost one auxiliary $CD$, necessary by multilinear degree. The union needs two over the integers. Use $T=CD,U=B+T-BT$ and read $AU$. Modulo two a single quadratic auxiliary squares to itself on the Boolean cube, so a quadratic readout using it has multilinear degree at most three. Over the rationals one suffices. Put $Y=AB+CD$ and read $AY-(Y^2-Y)/2$. The same dichotomy holds in a nonzero commutative ring according as two is invertible or belongs to some maximal ideal. In the latter case pass to the residue field. In characteristic two the cross terms in the square vanish, and the input bits are idempotent even if the coefficients lie in a larger field. This returns the [spiral seam argument](../campaign55_shelljoint.md) to a Jones observer. The price for an individual bit can exceed the price for a more informative pair.

The [LIX obstruction](../campaign59_hinges.md) concerns all-input polynomial identities and usage of shared coordinates. This Boolean lower bound does not exclude any further cubic flag or remove a quartic-use hypothesis. A prospective transfer would compute the relations of the surviving multiplier spaces on **both** charts before and after tying shared coefficients. A relation that disappears upon restriction to either chart individually is a candidate for a new obstruction. Require a necessary identity for an actual triangular implementation before eliminating a flag.


## 5. A direct return to the 20 coordinates and the pentagon

Let $g$ be a signed population on the $p$-subsets $S$ of $2p$ sites, with all $(p-1)$-marginals zero, as in the [Hodge and Collatz comparison](../campaign54_bridge.md#which-coordinate-does-an-offset-read). It annihilates every polynomial of degree less than $p$ in membership bits. Fix a $p$-subset $L$.

* For $p=4$, assign its four membership bits to the Jones amplitudes. For the octonion experiment use the same four bits as **inactivity** flags in the original four independent controls. This second wiring differs from $\Phi,\Psi$.
* For $p=3$, use those three bits with $A=1$ on Jones and one permanently inactive axis on the observer. The resulting 20 positions include both sides of each complementary pair.

Since the full monomial picks exactly $S=L$, the aggregate readings are
\[
 \sum_S g(S) F_L(S)=-g(L),\qquad
 \sum_S g(S)d_L(S)=g(L),\qquad
 \sum_S g(S)B_L(S)=4^{p-1}g(L).
\]
Here $B_L$ is the ordered Collatz affine offset with $L$ in the last half. In contrast each of the two Jones masks aggregated separately gives zero. Forming the union **before** averaging is essential. The [checker](irreducibility_check.py) tests all 20 and 70 positions against the five and fourteen [noncrossing diagram basis vectors](../campaign58_horizons.md#a-first-nonintegral-coordinate-receiver), respectively.

Hence the [LIX pentagon and triple](../campaign59_middle.md) with fifteen preinstalled positions and any one announced loss works equally for either scalar aggregate at $p=4$, with the same integral height one and optimality in that coordinate menu. The old offset would introduce a factor 64. This is a measurement of a signed difference of populations. It assumes access to each joint assignment before taking sums. No ability to obtain intersections from separately published totals is implied.

## 6. One physical substitution removes an integral obstruction

Now allow an arbitrary integer population on **all 70** four-subsets of eight sites, with no supplied total. The decision is integral linear recovery. Read each of the 70 four-site addresses once. A word $abcd$ gives the order of the four physical roles in §4. On state $S$ its Jones reading is
\[
 R_{abcd}(S)=[ab\subset S]+[acd\subset S]-[S=\{a,b,c,d\}].
\]
Its row sum is $15+5-1=19$. All such rows therefore lie in the index-19 lattice of integer vectors with coordinate sum divisible by 19. **No number of these readings can give an integral linear inverse.** This is a restriction on decoder coefficients. An exact rational inverse can still distinguish integer populations.

The [explicit ordered panel](irreducibility_check.py#L488) has determinant $19$. Thus its rows realize that entire lattice, with exactly one nonunit Smith entry. If the total is public, the extra all-ones row has sum 70 coprime to 19 and already suffices. Keep 69 roles fixed. At the same address $\{0,4,6,7\}$ replace word `6047` by the octonion reading
\[
                1+\binom{|S\cap\{0,4,6,7\}|}{2}+[S=\{0,4,6,7\}].
\]
Its sum is $161$. The new determinant is **$-1$**. Both lists visit every address once. One change is necessary and sufficient for this installation, and 70 scalar linear observations are necessary by rank. This is a specified external coupling between the two experiments. It costs a change of actual measurement, with no inference that the Jones equations internally perform octonionic multiplication.

The panel was found by numerical role exchanges, then certified by exact integer determinants and multiplication by the inverse. The first mixed certificate had maximum absolute inverse entry $8{,}087{,}139$. Changing the roles at $0345$ and $1345$ from `4305` and `4315` to `5304` and `5314` respectively lowers it to **76,321**, preserving both determinants. The final inverse has maximum absolute row sum $1{,}604{,}597$. This is a real sensitivity cost under uniform bounded additive error. No minimal height is claimed.

**A falsifiable next question.** A one-loss integral panel using only these two kinds of readings needs at least 72 rows. Otherwise all 70-row deletions of a 71-row panel would be invertible modulo two. Its unique binary relation must use every row. Each row has odd sum, contradicting a relation of odd length. At least two octonion rows are also necessary by reducing modulo 19. Can 72 work, and with what height? Compare the [fixed octonion installation](irreducibility_proofs.md#3-what-the-70-fixed-dimension-readings-cost), which instead permits resolution-degree-two supplements.

## 7. Recommended sequence and evidence boundary

1. **First test Jones, digits, Hodge, Collatz and circuit retention together.** Replay both population contracts independently. Keep the addresses and disclose the measurement type late. Compare 72-row repair with the 15-position primitive panel. Search for a small inverse, then test a changed role and a single missing report. Check the criterion in §4 on actual additional forbidden families with cancelling top terms.
2. **Next test the boundaries of the maps.** Compare $\Phi,\Psi$ with one, two or four controls hidden. Require a witness on an arc, an ordered path, and both settings of the control tie. Transfer the resulting failures to the shared-coefficient problem in [the next scope](../campaign60_plan.md). Keep the original variable and degree question in full.
3. **Run the independent countertests in the [companion](irreducibility_proofs.md).** They concern Fitting ideals and the braid fan, installed products, harmonic periods, triality, Gaussian apertures, smooth coefficients, and measured inverses. Use the integral versus real receiver as the first change of context. Test transport of operations before identifying the contexts.
4. **Preserve the recurring frontier.** Cross-reference this question in the six investigations. Carry the original aims, controls and omissions record forward. No recurring assignment has been replaced by this assessment.

Run `python -B -m composition.context.irreducibility_check` at the repository root with SymPy. The script checks symbolic identities, finite panels, aperture partitions, integral lattice calculations and graph certificates. The general derivations and proposed experiments have separate status. The assessment uses variations of supplied real settings, polynomial identities and finite measurement populations. It makes no claim on integer witnesses, an unrestricted auxiliary minimum, a universal notion of primality, or a common object for all contexts.
