# LX · How many messages before the first physical swap?

[Forecast](sixty/walkcells.md) · [LIX rates and installations](campaign59_calendar.md) · [The earlier finite bound](campaign59_hiddenfv.md) · [Arithmetic](sixty/walkcells.py) · [Certificates](../artifacts/campaign60/walkcells.json) · [Tests](../test_composition60_walkcells.py)

**Thirty-two fixed bits suffice at five warnings. One cell fails at both ends of the informed frontier.** A single numerical grid works for the entire region. This is a uniform bound, still very far from a sharp size. An obstruction at the terminal end needs genuine three-way compatibility testing. On the surviving six-way partition, **no** common message is needed on any visible fiber containing an individually tight law, and the same holds in a neighborhood. Unexposed fibers with strict individual slack remain a real question.

| Where | Cells at five warnings | At six |
|---|---:|---|
| Least terminal rate at early base 2 | $2$ to $2^{32}$ | One on all tight fibers |
| Least early rate at terminal base 7 | $2$ to $2^{32}$ | One on all tight fibers. On the terminal-forcing family alone, the sharp early base is between 2.44822 and 2.44823 |
| One grid adequate throughout | $2$ to $2^{32}$ | At most $2^{16}$ |
| Particular three-law terminal test | Exactly 2, every pair works | One with the extra local distinction |

* [The three-law test and the sharp six-way control](campaign60_walkcellstriple.md) use the ordered movements, including the $eu$ exception.
* [All refinements at active slopes](campaign60_walkcellscontacts.md) gives an explicit quadratic correction after disclosure, and a positive interval of additional five-way exclusions.
* [Return to the 148 games](campaign60_walkcellsseats.md) finds an actual linear observation whose every pair of indistinguishable requests can share a seat but an entire fiber cannot. Exactly three nonlinear messages cover all games after the first seat can be followed by full disclosure. Two minimum-rank observers can have different transmission prices.

## The contract

Keep the [original height, inversion cap, shortest integral repair, 31 losses and forwarding](campaign59_calendar.md#physical-order-first) at end 3. Count distinct histories at swaps one, two and five with subexponential factors free. The first operator knows all local warnings and one common cell of the two hidden empirical frequencies. It knows the requested rates. A second operator knows the entire loss list after the first swap. The warning alphabet here is the specified $ab,c,de,fv,u$ on the eight indispensable letters. With six values split $a,b$. The early and terminal budgets $E,L$ below are **natural logs** of exponential bases. The first base stays two. We make no claim of a sharp finite-board count, or of uniqueness of the warning alphabet for a *single* requested corner.

Use $h(t_1,\ldots,t_j)=(\sum t_i)\ln(\sum t_i)-\sum t_i\ln t_i$ continuously at zero. Write $a,b,c,d,m,u$ for masses with $d$ the total on de, $m=f+v$. Plan de evenly, expanding both actual children on every de position. The hidden coordinates are $a,v$ at fixed $a+b,c,d,m,u$. The four legal second actions are X and Y after 4, Z and W after 11. Only W merges the two star letters $u,v$. A first channel sends masses $p$ of c and $q$ of de to 4, and $x$ of u to 11. All ab take 4, all fv take 11. At the second date send mass $y$ of v to W. With $z=c-p+d-q+m$, the [reoptimized bills](campaign59_sixalarms.md#a-smaller-test-for-the-remaining-six-warning-case) are
\[
\begin{aligned}
 I_0&=h(1-z-x,z+x)-h(p,c-p)-h(q,d-q)-h(x,u-x),\\
 I_2&=I_0+h(a,q)+h(z-y,x+y)-h(y,v-y),\\
 I_3&=h(a,b,c,d,m,u)+d\ln2+h(v,f)-h(x,y).
\end{aligned}
\]
Every flexible first-side letter uses X to Y ratio $a:q$ after disclosure. This minimizes $I_2$. We also use the unreoptimized trial ratio at first.

## Separation across laws

Fix a visible law and a finite list of refinements in one cell. Seek one common first channel with separate legal second channels meeting both bounds for *each* law. These are linear restrictions on full conditional probability tables. By convexity of mutual information in a channel, the upward closure of attainable bills is closed convex. It suffices to beat every nonnegative linear test
\[
 \sum_i \rho_i [(1-\theta_i)I_{2i}+\theta_i I_{3i}]
 \ \le\ (1-\theta)E+\theta L,\qquad
 \rho_i\ge0,\quad\sum_i\rho_i=1,\quad
 0\le\theta_i\le1,\quad \theta=\sum_i\rho_i\theta_i .
\]
This test permits **different** prices at each refinement. It cannot be reduced to the known informed support inequalities without an argument. Once all finite lists work, compactness of the first-channel set gives the result even for infinite lists.

At the mean slope use the [LIX trial](campaign59_calendar.md#all-exponential-rates) with its $k,r,B(\theta)$. Its first channel is common, $p=c/2,\ q=d(1-k)/(2-k),\ x=(1-r)u$. Use ratio $k:(1-k)$ and $y=(1-r)v$ in each law. At either extreme slope take limits. Define $\Delta=I_3-I_2$. Since a child is determined by the letter and parent, $\Delta$ is child entropy conditional on parent. Replacing the varying slope by its mean costs at most
\[
 \sum_i\rho_i(\theta_i-\theta)\Delta_i
 \ \le\ \theta(1-\theta)\operatorname{osc}\Delta .
\]
Indeed the total positive mass of the signed weights is at most $\theta(1-\theta)$. For the common trial, each law at this mean slope costs at most $\ln B$. In addition, the average saves at least $\theta D$, where $D$ is the divergence of terminal outputs at the mean input law from the trial output prior of LIX. This is the dropped terminal divergence and convexity. At an interior mean slope in $[.6,.9]$ this prior is the trial output at the critical law $\mu^*$ of the support calculation.

Choose a closed square of side $\delta=2^{-16}$. Input total variation within it is at most $2\delta$. Split two joint output laws into common and residual parts. Conditioning on the part flag changes a conditional entropy by at most the flag entropy, and every parent has at most five children. Hence
\[
 \operatorname{osc}\Delta\le h(2\delta,1-2\delta)+2\delta\ln5<.0004.
\]
At $\theta\le.6$ there is budget slack at least $.0005\theta$ over $\ln B$. At $\theta\ge.9$ the slack is at least $.0005(1-\theta)$. For the low side, the dual at $22/35$ and $E\ge\ln2$ give at least the budget interpolation of $(\ln2,\ln7.4969)$. The high side uses $109/125$, $L\ge\ln7$ and $(\ln2.4506,\ln7)$. The [slope check](sixty/walkcells.py) reuses the LIX rational allocations on 14 intervals and verifies the stronger upper comparison with the indicated slack subtracted. Convexity of log row-norm sums in the slope makes endpoint comparisons sufficient. This handles the exterior, including prices exactly zero or one.

## Concentrating the remaining tests

On $[.6,.9]$ the checked bounds at $\mu^*$ are
\[
 .14<a^*<.18,\quad .133<b^*=f^*<.148,\quad .078<u^*=v^*<.120,
 \quad .69<k<.80,\quad .005<r<.74,\quad (1-\theta)/r<20.
\]
For an ordinary letter, $D$ dominates its binary divergence, since its indicator is available at the terminal output. For either star letter it dominates $r$ times its binary divergence. To see the latter, mark all private star outputs, mark ordinary outputs independently with probability $r$ and erase W. The mark is independent of the input and the letter is known when marked.

If $D\ge .0002$, the saved $\theta D$ already covers the change of price. Otherwise by binary Pinsker each ordinary mass at the mean is within .01 of its critical value. Now use the trial derivatives, with X,Y,Z standing for their output masses,
\[
 \Delta_a=\ln(b/a)-(1-k)\ln(Y/X)-h(k,1-k),\qquad
 \Delta_v=\ln(f/Z)+r\ln(Z/(rv)).
\]
The first has magnitude below 2.4 since $a,b,f\in[.12,.20]$, $X\ge a$ and $Y\ge(1-k)b$. The second changes $\Delta$ by at most $2.6\delta$ over the whole v interval. Its negative term costs at most $\delta\ln(1/.12)$. For $r>.1$ we have $v>.046$ by the marked Pinsker bound, so the positive term is below 2.6. For smaller $r$ integrate from zero to bound the positive contribution by $.1\delta(1+\ln(1/(.1\delta)))$. The two terms have opposite signs throughout. Thus $5.2\delta$ is a safe oscillation bound.

It remains only to treat $D<5.2\delta(1-\theta)$. Ordinary mean deviations are below .004. Star mean deviations are below .025. Indeed, divide by $r$ and use the binary divergence at deviation .025, at least $.025^2/(2\cdot .15)$ by the second derivative on the intervening segment. The latter exceeds $104\delta$. Monotonicity then excludes greater deviations. If $D<10^{-7}$, the same arguments give ordinary deviations below .002 and star deviations below .003. The bounds include the averaged law. Enlarge them by $\delta$ to contain the segments to every refinement.

## Change the second action to remove the varying price

Keep the trial first channel. Reoptimize the first-side X,Y split at the mean and throughout the square. At its mean law use $y=(1-r)\bar v$. For every other refinement follow the straight segment from the mean and choose $y$ to keep $\Delta$ **constant**. Write $n=v-y$, $G=\ln((z-y)/n)$, $\tau=\ln(1+x/y)/G$. Since $\Delta_y=-G$, the implicit derivative is
\[
 dy=\alpha\,da+\beta\,dv,\qquad
 \alpha=\ln(b/(a+q))/G,\qquad\beta=\ln(f/n)/G .
\]
The curvature of either bill along this surface is
\[
\begin{aligned}
 d^2J={}&-(1/a+1/b)da^2-(1/f+1/v)dv^2
       +\frac{x}{y(x+y)}dy^2\\
   &+\tau\left[(1/b+1/(a+q))da^2+dv^2/f+
         (dv-dy)^2/n-dy^2/(z-y)\right].
\end{aligned}
\]
Here the final line follows by differentiating the constraint a second time. Freezing $y$ in the curvature computation would miss it.

The outward interval calculation verifies each assertion below for every slope in the retained interval and all indicated coordinate differences from $\mu^*$, additionally allowing $|y-(1-r)v|\le\delta$.

| Ordinary radius | Star radius | Slope intervals | Curvature upper bound as a quadratic form |
|---:|---:|---:|---|
| .0041 | .0255 | 15 | $100\,\mathrm{Id}$ |
| .0021 | .0035 | 27 | Negative definite |

Both checks give positive $x,y,n,z-y-n$ and $|\alpha|+|\beta-(1-r)|<1$. Thus along the segment the deviation of $y$ from the trial line stays strictly below $\delta$ by integration. This justifies existence up to the other end without assuming the implicit solutions continue. In the interval arithmetic $q^*=a^*(2^\theta-1)/2$, $z^*=1/2$. Allow twice the ordinary radius times $(1-k)/(2-k)$ on $q$ and four ordinary plus one star radius on $z$. The identical interval used for $u$ and $v$ allows their independent variation in every operation.

The varying-price term now vanishes. Averaging the Taylor bounds cancels the linear terms. When $D<10^{-7}$ there is no positive remainder. Otherwise the remainder is at most $100\delta^2<.6\cdot10^{-7}\le\theta D$. At the mean law the X,Y reoptimization could only lower the original trial cost. This proves every separation inequality.

Send the two 16-bit bin numbers, including 1 in the last bin. The [LIX conditional type construction](campaign59_hiddenfv.md#a-finite-message-independent-of-the-number-of-boards) now applies unchanged. Round within visible classes before disclosure, then refine inside the already fixed cells. The deterministic sides of ab and fv preserve their later counts. The cost of the grid and the polynomial overhead vanish in the per-board logs. With six warnings only the v index is needed. The claim is about information and existence of controllers. A fast finite-block implementation is separate.

The new step from the [retirement calculation](campaign60_walkcellsseats.md) is to ask for a decision valid under **all** later price tests, even when the tests at individual refinements differ. In the reverse direction, one can test cost differences after moving a physical action while holding the surcharge bit fixed. A nonlinear grouping of the measurements can require more first messages than a different grouping of exactly the same rank.

### Replay

For each of `walkcells`, `walkcellstriple`, `walkcellscontacts` and `walkcellsseats` run `python -B -m composition.sixty.MODULE --out PATH` replacing the two capitals. The seats program uses a C++20 compiler for the two small prefix games. Run `python -B -m unittest test_composition60_walkcells` for the independent checks.
