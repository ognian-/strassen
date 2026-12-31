# LX · Reprice a whole polynomial graph before omitting any reading

[Forecast](sixty/calibrations.md#before-lowering-the-graph-degree) · [Calculation](sixty/calibrationsflags.py) · [Volumes and orders](../artifacts/campaign60/calibrationsflags.json) · [Checks](../test_composition60_calibrationsflags.py)

**Six further equal flags fail, including 14, 37 and 43 at both required omissions. At most 30 of the original 44 remain.** On the separate quartic question, the translation vanishes even with **independent** formal readouts. In particular removing the hypothesis of a shared quartic still leaves an obstruction that compares different rates of approach to the same chart.

Use only the supplied [Jones symbolic graph](campaign53_atlas.md) with the original input identities, fixed parameter and auxiliary constraints. As before a necessary test may relax integrality or nonnegativity. The charts test a graph on all inputs. There is no search for inputs satisfying the equations.

## Cubic cap, four coordinates

Use the [seven-axis projection and orders](campaign55_coflags.md#the-cubic-gap) on $a,d,e,l,r,u,y$ for the five readings $5,6,7,9,11$. Keep the shared triangular echelon basis of [LVI](campaign56_crossword.md). Replace **any** coordinate of substituted degree two by its own polynomial in the seven inputs. This is a legitimate defining equation of degree two on the same graph. Earlier coordinates are unchanged. Keep later coordinates as formal names in their original definitions. The same assigned leader and the entire list of later readings survive in each order. In particular the use of earlier terms to cancel a high power before obtaining a quadratic does not entitle the graph to a cubic degree allowance there.

The [integer volume bound](campaign53_atlas.md#integer-certificate-of-the-volume-tests) on the whole graph in the common scale six is now
\[
 6^7\prod_{i=1}^4\min(3,\deg P_i).
\]
Here the old products of degrees in the graph bound come from intersecting the triangular defining equations. The bound is valid for their actual degrees by the same argument. The volume under test includes $6$ times each input and installed leader, and **twice** the leaders of all five required readings. Run the exact placing triangulation for both priorities, keeping each successive volume. All the indicated cases have one directly priceable quadratic. The ceiling falls to $15,116,544$ from $22,674,816$.

| Indices, zero based | Whole volume | Already excluded |
|---|---:|---|
| 5, 14, 37, 40, 41, 43 | 22,277,376 | none |
| 36, 42 | 22,063,104 | both |
| 38 | 21,378,816 | yes |
| 39 | 21,378,816 and 22,277,376 | yes |

At the requested three flags the directly installed variable has leader $uy$. Its full quadratic, including all lower terms, can be carried unchanged regardless of the location of that pivot. This supersedes the proposed linear-factor normalization for those flags. It excludes **all** the surviving two-omission patterns $(5,11),(7,11)$ and multiplier degree sets $(1,2),(1,6),(2,6)$, as well as all higher omissions, without converting any necessary coefficient condition into a sufficiency claim.

Keep the [different deletion cap](campaign58_calibrations.md#the-price-of-a-quotient-direction) $6^7\,3^2\,5$ at indices 1 through 5. The proof here deletes **nothing**. It reaches 5 by installing its last quadratic directly, and takes no shortcut at 1 through 4. In particular it leaves the [index 34 coefficient argument](campaign59_hinges.md#index-34-fails-at-both-quotient-dimensions) in force on an entirely different list. The 30 remaining flags do not supply implementations.

## Independent readouts at the quartic boundary

Assume only two arbitrary polynomial charts $F,G$ and formal polynomials $J,Q,R$ in the seven inputs $a,e,r,n,d,u,y$ and these chart variables of degrees at most $5,4,10$. Impose the [three exact identities](campaign56_vanishing.md#contract-and-branch-bounds) after substitution. There is **no** common $H$ requirement in this section. The stronger exclusion at
$R=H^2\widetilde K+H C_{\le3}+B_{\le4}$ with $J_5=H_4M$ remains the [equality control](campaign59_hinges.md#excluding-the-two-normalized-quartic-shapes).

Use the [finite projection](campaign54_lifts.md#proof-using-every-branch) with independent directions
$(e_0-a_0,r_0,n_0,d_0-Y,u_0-Y,F,G)/t$.
Original inputs have subscripts or the capital $Y$. A polynomial in the inputs of growth at most $t^j$ on **all** branches has normalized limits integral over the direction ring. In particular a rational such limit is polynomial. A bounded input polynomial is constant. These facts use the actual monic projection, and a single favorable branch would be insufficient.

Recall the three cases from that projection.

* Large branches have $Y$ comparable with $t$ and $a_0^2-1=O(t^{-2})$ by reading 7.
* On type I we have $a_0/t\to a\ne0$, $x=e_0/t=O(t^{-1/4})$, and $Y\to c$ for one rational $c$. This type occurs.
* On type II, $a_0=O(\sqrt t)$ and $Y$ is bounded. Write $e=\lim e_0/t\ne0$. At a limiting value $Y_*$ put $T=Y_*-c$, $L=n+4dc$. A prime denotes restriction of a leading form at $a=y=0$. Then
\[
  S=\lim (a_0^2-1)/t=J'_5/e^4,\qquad
  u^8(L+4dT)^2=R'_{10}.
\]
In particular $R'_{10}|_{e=0}=u^8 L^2$. If $S=0$, then $a_0$ is bounded by the fifth equation, since its right side there is $O(t^4(1+|a_0|))$. If $T=0$, the nonzero derivative in the eleventh equation gives $Y-c=O(t^{-1/2})$ on that branch.

### Three powers force a slow type I branch

**Claim.** It is impossible that $Y-c=O(t^{-1})$ on all type I branches.

Indeed for each $k=1,2,3$ the polynomial
\[
  P_k=(a_0^2-1)(Y-c)^k
\]
is $O(t)$ globally. The exponents on I, II and large branches are bounded by $2-k,1,k-2$ respectively. Hence $ST,ST^2,ST^3$ are integral on II. Assume $S,T$ are nonzero.

First $T$ must be rational. For an irreducible quadratic its other root satisfies the same integrality. Near $e=0$ one of the roots tends to $-L/(2d)$ at the generic point of that divisor. The two roots are simple there. Thus $e^4\mid J'_5$ and $S$ is a linear polynomial. But the sum of the roots is $-L/(2d)$, with a genuine pole at $d=0$. Some root has a pole of order at least one, contradicting integrality of $ST^3$ there. This uses only the second and third powers and the same argument works if the first is omitted.

Now $ST,ST^2,ST^3$ are nonzero homogeneous linear polynomials. Since the square of the middle is the product of the other two, all are proportional by unique factorization. Thus $T$ is constant. On setting $e=0$, a nonzero constant cannot equal $-L/(2d)$ as an identity. This is a contradiction.

It follows that $S=0$ or $T=0$ on every type II branch, making $P_2$ bounded there by the estimates above. It is also bounded on I and all large branches. That is impossible for this nonconstant polynomial.

### Removing the translation

If $c\ne0$, one can reach exactly the forbidden hypothesis by the [transverse comparison](campaign56_vanishing.md#removing-the-translation), whose first part uses no shared quartic. To make the dependence explicit, put $D=8du^8L$ and $E_j=[e^j]R_{10}(e,0)$ where the other suppressed arguments remain free. At $e=y=0$ the seventh formal leading form equals $16r^2a^2 c^4$. Subtract that identity at the current normalized arguments. For $j=1,2,3$ in turn, if $E_i=0$ at the earlier positive indices, the eleventh equation gives
\[
  Y-c=(E_j/D)x^j+O(|x|^{j+1}+t^{-1}).
\]
Here the coefficient can be taken at the limit since $a_0/t$ differs by $O(x)$ from that limit. If $t|x|^j$ stays bounded we are done. Otherwise compare at order $x^j$ on an unbounded subsequence. The seventh equation gives
\[
 D [e^j]Q_4(e,0)=64r^2a^2 c^3 E_j .
\]
Thus $D$ divides $E_j$ and degree forces both sides zero. After three such steps $x^4=O(t^{-1})$ suffices. This proves **$c=0$ for arbitrary formal readouts** under the stated budgets.

### What survives at half order?

If $Y=O(t^{-1/2})$ on I, the same proof still gives integrality of $ST^2,ST^3$. If $ST\ne0$, their quotient gives $T$ as a ratio of two independent linear forms. Its denominator must divide $du^4$ by the rational square-root expression for $L+4dT$. Setting $e=0$ gives either zero or $-n/(2d)$. In the second case the numerator is nonzero at $e=0$, so $e^4\mid J'_5$ and the same pole argument applies. Thus the only nonzero alternative is
\[
  T=\kappa e/v,\qquad J'_5=\lambda e^2 v^3,\qquad v\in\{d,u\},
  \qquad\kappa\lambda\ne0.
\]
Indeed $ST^2$ is linear and its product by $T$ is linear too, forcing it proportional to $v$. The derivative on this same II chart must now return $[e]R'_{10}/(8du^8 n)=\kappa/v$. Conversely, if this alternative never occurs, $P_2$ is bounded on II and on large branches. Then at least one branch of I must have unbounded $P_2$. The exception describes a surviving test at the level of limiting identities.

### A second necessary condition at quarter order

Suppose $S_0=J_5|_{e=y=0}$ and $A=E_1/(8du^8n)$ are both nonzero. On I we have $t x^4\to S_0/a^2$ and $Y=Ax+O(x^2+t^{-1})$. The growth of $P_3$ on I, II and large branches is at most $t^{5/4},t,t$. The fourth power of the normalized limit on I is the rational integral element
\[
             a^2 S_0^3 A^{12}.
\]
There are no poles of $A$ except possibly at $u,d,n$. Hence $S_0 A^4$ is polynomial. The reduced denominator has degree at most one since $4\cdot2>5$. By homogeneity
\[
       A=\kappa/v,\qquad S_0=v^4 M,\qquad v\in\{u,d,n\}
\]
with $M$ linear. If $a\nmid M$, at least one II branch has $Y_*\ne0$. Indeed if all such limits vanished, suppress the large branches using the [same product as in LIX](campaign59_hinges.md#an-unavoidable-second-bounded-branch), $P_5(u_0d_0)^{12}$. Its growth exponent after discounting $24$ is at most $3/4$ on I, $-3/2$ on II and zero on large branches. The fourth power of the normalized limit on I has a pole at $a=0$ by the displayed formula, impossible.

At this nonzero II limit $e_0 P_3=O(t^2)$ globally. Hence $J'_5 T^3/e^3$ is integral. Now $J'_5|_{e=0}=v^4 M|_{a=0}\ne0$, so the root with nonzero value at $e=0$ is excluded, even as a conjugate. Write $T=N/(4du^4)$ for a homogeneous polynomial $N$ of degree five. Integrality requires
\[
             e^3d^3u^{12}\mid J'_5 N^3 .
\]
Equivalently $J'_5 T^3/e^3$ is a quadratic polynomial. Any irreducible divisor remaining in the numerator of $N/(edu^4)$ would occur there at least three times. Thus $N\mid edu^4$ up to scale and $e\mid N$. The two possibilities give $T=\kappa' e/w$ with $w=u$ or $d$. Comparing the first transverse derivative at $a=0$ returns $w=v$ and $\kappa'=\kappa$. **The $n$ pole is impossible in this case.** These conditions were obtained with independent leading forms. The next argument treats the case of $M$ proportional to $a$. The two other possible poles, vanishing leading multipliers and other approach rates remain open.

**Return test.** On the cubic problem, resize each formal degree only where an actual lower-degree definition can be given. On the independent charts try the next common input polynomial $v_0Y-\kappa e_0$. The forced cancellation at the two bounded charts predicts an extra half order on I and II. Conversely test whether eliminating a variable in the independent Jones observer problem preserves that joint rate. Agreement at one chart alone cannot justify a lower replacement charge.

### Removing the multiplier exception with a ninth power

In fact the preceding $a\nmid M$ hypothesis can be dropped both for the existence of the nonzero II limit and for the exclusion of the $n$ pole whenever $J'_5\ne0$.

For existence take $P_9(u_0d_0)^{32}$. On a large branch the eleventh equation and independence of the directions imply $u_0d_0=O(t^{7/4})$. Indeed at least one of $u_0,d_0$ has order $t$ since their difference does. If $d_0$ does then $u_0=O(t^{3/4})$, and if $u_0$ does then $d_0$ stays bounded. After discounting the added 64 powers of $t$, the large-branch exponent is at most $9-2-8=-1$. If all type II limits are zero then their exponent is at most $1-9/2$. On I the exponent is $2-9/4=-1/4$. Thus the fourth power of the latter normalized limit
\[
           (ud)^{128}\kappa^{36}M^9/a^{10}
\]
would be integral. Its pole at $a=0$ survives even $M\propto a$.

Assume $J'_5\ne0$. At the nonzero type II limit just proved, $J'_5T^3/e^3$ is integral by the earlier argument. If $T$ were quadratic irrational this would hold on both roots. A root with nonzero value at $e=0$ forces $e^3\mid J'_5$. But then $J'_5/e^3$ has degree two and cannot cancel the cube of a pole at $d=0$ forced by the sum of the roots. Thus $T$ is rational. The nonzero polynomial $J'_5(T/e)^3$ has degree two. In lowest terms the numerator of $T/e$ can only be constant. The denominator therefore has degree one and divides $edu^4$. Choosing $e$ would make $T$ constant, excluded by specialization at $e=0$. Hence $T=\kappa e/v$ with $v=d$ or $u$ by the same derivative comparison. In particular $v^3\mid J'_5$. A nonzero $T$ is now forced even when $J'_5$ vanishes identically, but its rationality in that case remains open.
