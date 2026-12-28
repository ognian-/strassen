# Buying one calibration bit for several decisions

[Predictions](fiftysix/decision_plan.md) · [Threshold and pricing code](fiftysix/paidshift.py) · [Thresholds and bank census](../artifacts/campaign56/paidshift.json) · [Independent checks](../test_composition56_paidshift.py)

A single sign read costs one bit on the eleven-point comparison with uncertainty $[-1/4,1/4]$. At unit tolerance it saves one bit for every internal report and two for simultaneous reports. Its **net** saving over $h$ uses is therefore $h-1$ and $2h-1$ respectively. On the common reader installation a bit naming the bank can first buy a new frontier point at three uses and improve total cost only at eleven.

## One shared displacement

Retain the [two and three position support comparisons](campaign55_onecomparison.md). After the original endpoint substitutions, the two readings are grid indices $i,j$ and the comparison uses $i$ against $j+\delta$. Wrong strict signs cost their distance. Range IV and the two-site comparison use exactly this rule. The other five regimes with one controlling observer retain their direct messages and equality conventions. A calibration service can publicly test a threshold of the **common** $\delta$ at price $D$, including either choice of endpoint closure. Each job purchases its own locations. Charge fixed-width books separately per job and keep the sign report to the installer explicit. The installers set magnitudes after the decisions. No observation of $\delta$ reaches the next controller except the purchased calibrations. This includes simultaneous decisions made before any actual endpoints arrive. Each pair of nominal indices can occur for every shift.

For shift interval $I$ including any one-point endpoint, take the smallest and largest shifts $l,u$ in its closure. Charge the [LV comparison price](campaign55_onecomparison.md#all-uniform-grids-with-a-bounded-shift) $c(I)$ in bits. Its simultaneous and internal-then-final alphabet sizes are
$$
 (q,p),\qquad (q,1+[p>1]),\quad
 W=\lfloor r+l\rfloor+\lfloor r-u\rfloor+2,
$$
$$
 q=\lceil n/W\rceil,\quad p=q+[n-(q-1)W>1+\max(\lfloor r+l\rfloor,\lfloor r-u\rfloor)] .
$$
Take the price infinite at $W=0$. Closure is valid by continuity of wrong-sign loss for each fixed decision. Fixed-width charge is the sum of the two rounded-up logarithms. An earlier installer cannot infer a narrower shift from nominal reports.

For arbitrary tolerance $r\ge0$ and $I\subseteq[-1,1]$ use every integer crossing of $r\pm\delta$ as a singleton and one midpoint in each open component. Compute on these ordered points. With $h$ jobs still undecided the optimum is
$$
 F_h(I)=\min\left(hc(I),\;
 \min_{I=I_1\sqcup I_2}\left[D+\max(F_h(I_1),F_h(I_2))\right]\right).
$$
Use nonempty ordered splits. Every genuine tree restricts to the finite points. Conversely take each open component with its midpoint. The pair of integer thresholds is constant over the component, so the same comparison classes and decisions work there. The interval boundaries are available as tests. The archive records endpoints of the finite lists at each leaf.

Calibration can always go first. If some comparisons precede the next calibration they supply no information about the shift. Follow their most expensive admissible nominal choices. The rest of the policy still has to work on the whole interval. Move its calibration tree to the beginning. Earlier comparisons can now run at every leaf at weakly smaller price by interval containment. This proves the recursion even when tests may be delayed. If the true shift becomes public after the very first job, apply the one-job problem instead for compulsory protection of that job. For the remaining jobs use $c(\{\delta\})$ on the actual shift. For the symmetric quarter-spacing case, a worst shifted job after disclosure can be chosen on either sign. No repetition saving from a paid first calibration then survives.

### Exact changes on the eleven-point grid

Here $D=1$. A sign calibration splits at zero. At tolerance $r$ the worst fully known shift price equals the price on either half-interval. Indeed a shift just to the same side of each integer transition as the limiting floor that decreases has both limiting floors there. More explicitly write $r=k+t$ with $0\le t<1$. If $t<1/4$, choose $\delta=1/4$. For $1/4\le t<1$, $\delta=0$ realizes the floors of the positive half. Thus refining past the sign cannot improve its worst price. Where the raw and split costs differ they are as follows. Left endpoints are included.

| Tolerance | Internal bits per use, before and after | Simultaneous bits, before and after |
|---|---:|---:|
| $[0,1/4)$ | infeasible to 5 | infeasible to 8 |
| $[1,5/4)$ | 4 to 3 | 6 to 4 |
| $[3,13/4)$ | 2 to 2 | 3 to 2 |
| $[5,21/4)$ | 2 to 1 | 2 to 1 |
| $[10,41/4)$ | 1 to 0 | 1 to 0 |

All other tolerances have equal prices. Add one bit once for the split. At larger uncertainty $[-1,1]$, tolerance $1/2$ and four jobs the minimum is 18 internal or 26 simultaneous bits. To get the cheaper per-job price one needs three parts, cut at $-1/2,1/2$. Every single cut leaves a side containing either $[-1,0]$ or $[0,1]$ in its closure, which has $W=1$. The adverse branch now needs depth at least two or higher comparison fees.

## Return to a fixed reader installation

Use [all 156 LV bank pairs](campaign55_latebank.md), both codebook conventions with and without a stop, five or six dates and the old common-script padding. Keep one public static book. A group of $h$ identical controllers faces the same bank on independent truths and scripts. They use the same tree on each job. Under delayed disclosure every first question goes out before any answers return. The bank then becomes public. The new alternative is a single prepaid bit naming the bank before all questions. No cross-job coding or redesign from another job's answers is allowed.

Each bank has $m$ single-job scripts including every truth. For each LV pair of worst and aggregate bills $(a,b)$ the repeated delayed frontier scales to $(ha,hb)$ after dividing the new aggregate by $m^{h-1}$. Worst cases can repeat and each script appears $m^{h-1}$ times per position. Scale the corresponding early frontier to $(ha+1,hb+2m)$ with the same normalization. Take their nondominated union. This directly prices the earlier [physical trees](fiftyfive/latebank.py), including their distinct choices on competing receipts. Relative comparisons reduce to $h$ times integer differences against 1 and $2m$. Their outcomes are final by $h=2m+1$.

* With no stop the early bit never buys anything. With stop it first changes a frontier for **three** of 156 pairs at two five-date uses and **twelve** at two six-date uses. No single-job strict gain survives the fee.
* At five dates the paid bit never reduces the minimum peak. At six it strictly reduces that peak on twelve pairs from two uses onward. The first strict reduction in aggregate at six dates can be as late as **131** uses. In all four such cases a saving of one summed bit per copy must first repay 130 scripts' shares of the marker.
* On pair 80, masks 3 and 6, five dates with common scripts, $m=78$. Against delayed $(17,1976),(18,1915)$ the early alternative before fees is $(17,1900)$. At three jobs its charged price $(52,5856)$ first enters the frontier between $(51,5928)$ and $(54,5745)$. At eleven jobs it first beats the cheapest aggregate because $11\cdot15>156$. The two payment thresholds answer different questions.

This reverse test requires a common first date. If an earlier request reveals the bank before later requests are issued, the bit has to earn its price on that initial ambiguity. The sign calculation similarly depends on when endpoint disclosure becomes public. Both controls exclude free transfer of a future observation.
