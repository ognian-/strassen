# Can another hidden law defeat a tight first decision?

[Protocol and notation](campaign60_walkcells.md) · [LIX obstruction](campaign59_sixalarms.md) · [Terminal family](campaign60_walkcellstriple.md) · [Arithmetic](sixty/walkcellscontacts.py) · [Tiles](../artifacts/campaign60/walkcellscontacts.json)

The surviving six-class partition passes a stronger test than substituting a single changed law. **Freeze the entire first channel at any tight interior slope. Every hidden split of fv works with this very channel.** At both dates the bills can even be made strictly smaller except at the original split. The analogous five-value statement fails on an interval of exposed rates.

Take a price $\theta$ where the informed budget satisfies $(1-\theta)E+\theta L=\ln B(\theta)$. The [grid proof](campaign60_walkcells.md#separation-across-laws) excludes $0<\theta\le.6$ and $.9\le\theta<1$. The archive further excludes $[.88,.9]$ using the informed trial at the midpoint on each of ten intervals of width .002. Check log row-norm sums at both endpoints against $(\ln2.4506,\ln7)$, using the [LIX dual](campaign59_hiddenfv.md#where-an-interior-constraint-is-tight) for the actual budget comparison.

A tight law at such a slope has the unique critical ordinary and star masses $\mu^*$ and first channel described in LIX. Indeed equality in the trial bound requires equality of terminal distributions, including the private output of every letter. At that law optimality forces the full posteriors and the corresponding first split. These statements refer to tightness of a law under the displayed four-parent construction. The lower test below checks the extra physical actions too.

## A normalization that retains the binding equalities

Use units of the positive mass $u^*=v^*$. Put
\[
 g=1-r,\quad F=f^*/u^*=r^{-(1-\theta)/\theta},\quad
 Z=1/(2u^*),\quad t=v/u^*,\quad Y=y/u^* .
\]
Hold the first allocation fixed. The only variable terms in the two bills, in these units, are
\[
 e(t,Y)=h(Z-Y,g+Y)-h(Y,t-Y),\qquad
 l(t,Y)=h(t,1+F-t)-h(g,Y).
\]
We need each term at most its value at $(1,g)$. At that point
\[
 A=e_Y=\ln\frac{Z-g}{2r}=\frac{\theta}{1-\theta}\ln2,\quad
 l_Y=-\ln2,\quad e_t=\ln r,\quad l_t=\ln F .
\]
Thus one slope $\beta=\ln F/\ln2$ kills both first derivatives along the curve. This is the compensation mechanism. A straight line can still fail through curvature or hit the boundary $Y=t$ too early.

Write $d=t-1$ and choose
\[
                Y=g+\lambda d,\qquad \lambda=\beta-Qd .
\]
The coefficient $Q$ is allowed to change after the split is known. The [certificate](../artifacts/campaign60/walkcellscontacts.json) covers the price range by 98 intervals and the middle portions of the split ranges by 729 rectangles in total. The first entry of each tile is its right slope endpoint in units $10^{-5}$. The second is its starting $d$ in units $10^{-4}$. The remaining entries give successive right endpoints of $d$ at that scale and $100Q$. All common boundaries can use either valid choice.

Here are the continuous checks between endpoints. Use
\[
 \Phi(a,b,d)=\frac{b^2}{a}\int_0^1\frac{1-s}{1+sbd/a}\,ds .
\]
This is the Taylor remainder for $(a+bd)\ln(a+bd)$ after subtracting its constant and linear terms, divided by $d^2$. With $J=\Phi(g,\lambda,d)-\Phi(2g,\lambda,d)$, the two differences from the binding values divided by $d^2$ are exactly
\[
\begin{aligned}
 e:\quad &J+\Phi(r,1-\lambda,d)-\Phi(1,1,d)
            -\Phi(Z-g,\lambda,-d)-AQ,\\
 l:\quad &J-\Phi(1,1,d)-\Phi(F,1,-d)+Q\ln2 .
\end{aligned}
\]
These expressions extend at $d=0$. Each is strictly negative. To verify the signs, enclose the slope-dependent coefficients by outward intervals and round out further in units $10^{-8}$. For $b\ge0$, $\Phi$ increases in $b$ and decreases in $a,d$, directly by differentiating the integrand with its prefactor. Reverse signs of $b,d$ together when $b<0$. For a lower bound Jensen applied with probability weight $2(1-s)$ gives $3b^2/[2(3a+bd)]$. For an upper bound the full integrand is convex when $bd\ge0$ and concave when $bd\le0$. Use four equal intervals with trapezoids in the former case and midpoints in the latter. These remaining comparisons are integer inequalities. The same check requires $0<Y<t$ on all middle rectangles.

For $t$ below a tile's start in t units, take $Y=0$. Check $e(0,0)<e(1,g)$ at the lower bounds of $Z,g$. The difference decreases in each since its partial derivatives are $\ln((Z-g)/Z)$ and $\ln(4(1-g)/(Z-g))$ with $Z>4$. The late difference is maximal at the end of this small interval and decreases in $F$, so use the lower $F$ and upper $g$. For $t\ge1.42$ keep $Y$ from 1.42. Since $1+F\le2.84$, both bills decrease weakly. This proves the claim on the entire hidden interval.

## Returning the test to five values

Move b to a, e to d and v to f at the critical law. With five warnings this preserves the warning word law. The [posterior condition and ordered-prefix test](campaign59_sixalarms.md#testing-both-alternative-splits-on-the-real-movements) force the same first-side probabilities for every warning. On side one a and d must be separated. On side two u cannot share any parent with c,d,f. The anomalous $eu$ option has no e left. Subtract the critical-law identity for $I_2$. With unscaled masses, $z=1/2$, $q=a^*(2^\theta-1)/2$ and $x=(1-r)u^*$ the resulting lower excess is
\[
 h(a^*+b^*,q)-h(a^*,q)+2x\ln2-h(z-x,x)+h(u^*-x,x).
\]
It is positive throughout $[.60,.69]$. Thus whenever that support is active, zero common bits fail at five. This includes the early corner. The same lower expression is negative on $[.71,.88]$, so that particular obstruction does **not** extend to the terminal end. The [different three-law test](campaign60_walkcellstriple.md) was needed there. For certification, the first entropy difference decreases in a and increases in b and $q$. The rest increases in $u^*$ and decreases in $x$ because $4u^*<z$. This gives the two sign checks on 8 and 15 intervals. The transition between them is not used.

## What this rules out, and what it leaves

There is even a neighborhood of each of these visible contacts where all refinements can be handled without a message.

* At an interior contact, near the critical hidden coordinate the [LIX implicit-surface proof](campaign59_hiddenfv.md#the-local-calculation) supplies a common first channel in a box about the unique tight first channel. The box can be taken arbitrarily small. For a fixed sufficiently short hidden interval one can keep the strict curvature inequality on a larger first box, then shrink the first box if required. To justify that last choice, the critical first channel itself works at every point of the short interval at the central parameters. At the nearby laws the minimizers of the local test over that larger box for the central split converge to it by uniqueness. More explicitly, on a sufficiently short interval let $J(C,v)$ denote second cost with the terminal constraint solved as in LIX. For every nearby parameter minimize the maximum of $J$ on that interval over the larger first box. The LIX argument bounds the optimum by $E$. Any limit of these common first choices must serve the central split, and hence equal its unique first channel. On the compact complement of the short interval the strict choices proved above persist for nearby channel and budget parameters by continuity and a finite subcover. At endpoints retain a selected conditional fraction, using zero at $v=0$.
* At slope zero, tightness requires $E=\ln2$ and zero c mass. X and Z alone work locally because even without any merger the entropy near that face is close to at most $\ln7$ and the late budget is strictly larger.
* At slope one use the [terminal-forcing proof](campaign60_walkcellstriple.md#six-warnings-on-the-entire-terminal-forcing-family). Keep all u on the W side. The first channel has a strict early margin. For each v, if full $y=v$ works with strict early margin then that choice persists locally and its terminal price is always at most $\ln7$. Otherwise a slightly increased $y<v$ preserves the early margin and makes the late inequality strict when $u>0$. At $u=0$ the displayed family has $s=1$, and its construction uses full $y=v$ for every refinement. A finite subcover again suffices.

Thus any surviving failure at six has to arise from incompatible individually slack obligations. We have **not** proved that one cell suffices globally. The next test is a common obstruction search restricted to that remainder. For the four displayed parents it suffices to test triples of refinements. Indeed optimize $p,q$ at fixed $p+q$ by the [same split for all v](campaign59_sixalarms.md#a-smaller-test-for-the-remaining-six-warning-case). Feasible projected sets in $(p+q,x)$ are compact convex by linear projection of the feasible channel sets. Helly in two dimensions and compactness give the assertion. A failure there must still go back to all actual paths. The [retirement return](campaign60_walkcellsseats.md) supplies a genuine example of a pairwise test missing exactly this kind of three-way obstruction.
