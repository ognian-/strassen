# LV · When a signed lag costs one bit and when it costs more

[Protocol](fiftyfive/motion_plan.md) · [Code](fiftyfive/motionmarks.py) · [All thresholds and outages](../artifacts/campaign55/motionmarks.json) · [Independent checks](../test_composition55_motionmarks.py)

The [5,984 triples](campaign54_tripleprobe.md) have a useful plateau. Restarting at the previous label with fixed compass, the sign of one missing lag lifts 4,220 classes to 5,472. Keeping its magnitude to two-unit bins **adds nothing**. The final unit of precision adds another 88 classes. Even all five historical winding probes together leave twenty unit-gap pairs at this last step.

On the [twelve-switch paths](campaign54_switchprice.md) an ordered product with a calibrated multiplier gives exactly one digit per switch. At a different multiplier, the same product takes **45 uniform bits** to tell all 4,096 schedules apart. The underlying spatial path and the number of real outputs have not changed.

## Triple readings and their prices

Fix the public outer labels, both spiral radii, energy and real lag. Write $d=\det(u,v)$ for the signed imaginary lag of the two consecutive steps. Compare absence, the ternary sign, and the values $\operatorname{sgn}(d)\lceil |d|/w\rceil$. Zero always has its own symbol when the lag is retained. The archive uses 0 for absence and 32 for sign because $|d|\le25$ throughout. Each cell below gives classes before and after the same five winding readings.

| Chart | Absent | Sign | 16 | 8 | 4 | 2 | 1 | Whole field |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 4811 / 5223 | 5018 / 5297 | 5034 / 5311 | 5218 / 5448 | 5452 / 5620 | 5682 / 5779 | 5776 / 5848 | 5956 |
| First centre | 4678 / 5617 | 5382 / 5770 | 5382 / 5770 | 5404 / 5780 | 5509 / 5811 | 5739 / 5916 | 5851 / 5944 | 5984 |
| Restart | 4220 / 5422 | 5472 / 5860 | 5472 / 5860 | 5472 / 5860 | 5472 / 5860 | 5472 / 5860 | 5560 / 5880 | 5880 |
| Inherited | 4399 / 5357 | 5318 / 5656 | 5318 / 5656 | 5318 / 5656 | 5318 / 5656 | 5322 / 5659 | 5474 / 5709 | 5920 |
| Line | 5088 / 5088 | 5088 / 5088 | 5088 / 5088 | 5088 / 5088 | 5088 / 5088 | 5088 / 5088 | 5088 / 5088 | 5088 |

The winding integral recovers $d$ as twice the signed area, so the final column is independent of lag precision. Counting all histories in the same class as one target is essential. On the restart chart even the whole field plus power leaves 104 unresolved pairs.

For each exact lag, taking a fixed-width rank in the entire lag alphabet costs 6, 5, 4, 4, 0 bits in table order. Conditioning on the public data and the two retained measurements lowers the worst prices to 3, 2, 2, 2, 0. For the sign alone the corresponding conditional prices are 2, 2, 1, 1, 0. The archive includes sums over uniform marked inputs. These are digital widths with shared lookup tables. A physical scalar read with arbitrary additive error of magnitude at most $\epsilon$ admits exact lag reconstruction on every nonlinear chart precisely for $\epsilon<1/2$, even given all five windings. Integrality suffices. For necessity the following middle-label pairs have the same other data and windings and differ by one in $d$.

| Chart | Outer labels | Middle alternatives | Number of such unit-gap pairs with five probes |
| --- | --- | --- | ---: |
| Original | 1, 9 | 6, 7 | 123 |
| First centre | 1, 9 | 6, 7 | 34 |
| Restart | 1, 19 | 11, 16 | 20 |
| Inherited | 1, 13 | 3, 4 | 50 |

The threshold persists at every larger label bound since these examples persist. The line needs no lag. The large gains from sign alone do not guarantee additive-error tolerance.

**Lost sensors.** To reproduce the partition achieved by all five LIV probes at a given precision, check all 32 masks. For one publicly reported copy loss test multiplicities in $\{0,1,2\}^5$. More than two copies cannot improve this guarantee. The archive gives unassisted and five-assisted class counts followed by the counts for loss of sites 1 through 5 in their original order, plus all minimum intact masks and one optimal robust design.

* Original and restart require five sites or ten copies at every precision.
* First centre requires five through width eight, then four, three and three. The first three suffice at width two and at unit width.
* Inherited requires five without the lag, four from sign through width two and three at unit width. At unit width use sites 2 and 3 together with either 4 or 5. Loss of 1, 4 or 5 individually then leaves the all-five partition intact.
* Robust costs are twice those intact sizes here. The line costs zero. An external report of the lost copy or of no loss takes up to four additional fixed bits over ten devices.

## Twelve actual switch blocks

Use the original square path for each of the $2^{12}$ parent choices. A four-step block has horizontal increments $(1,1+s,1-s,1)$ and vertical increments $(0,2,-2,0)$ where $s=\pm1$. The ordered open path has 48 steps. Full power gives 2,080 classes, of which 2,016 are pairs related by negative reversal. Circular open-step power gives 118 classes with a largest of 96. All figures below separate the whole set or just the full-power partners as explicitly indicated. Conditioning on an already supplied full-power class is distinct from transmitting that class, which takes twelve fixed bits by rank.

* **Winding.** Closing by a chord, at the twelve inherited points $2W_j+1=s_j$. Twelve binary answers recover everything. With the full-power side data a fixed panel of six is optimal, or one answer after disclosure. A remote block call takes four address bits. For one lost copy double the installed panel and send up to five more status bits on 24 devices.
* **Directed spatial flow.** The count of the actual edge $(4j+1,0)\to(4j+3,2)$ is $(1+s_j)/2$. The same local tariffs hold. These edges are addressed in space even without a clock. A list of unlocated individual velocity frequencies instead retains only the number of positive signs, hence 13 possible values.
* **Paid phase.** With the start marked, form $J=\sum_j2^{\min(j,11-j)}(x_{4j+2}-4j-2)$. This uses twelve dated horizontal samples. There are 127 even values from $-126$ to 126, price seven bits by rank. On partners the two values are opposite and at least four apart. A single sign bit suffices with the class known and additive error strictly below two units. The tie at two is real. This requires a calibrated clock or coordinates aligning the origin. A phase index among 48 candidate starts costs six bits if the alignment must be explicitly transmitted. A known unique closing chord supplies a start for free.
* **Line control.** Along the literal line the parent differences telescope. All spatial observations and transports on the resulting increments have one value. Recovering the history needs twelve external bits.


## Ordered transport and the effect of gain

Apply the actual step matrices
$$
 M_B(v)=\begin{pmatrix} B&\mathrm{Re}\,v\\0&1\end{pmatrix}
$$
to $(0,1)$, earliest first on the open path. Thus $h\leftarrow Bh+\mathrm{Re}\,v$. Two step orders differing by an adjacent exchange change the off-diagonal entry by $(B-1)$ times the horizontal difference, amplified by all later gains. At $B=1$ all orders collapse. For $B>1$ let $t=B^4$ and $U=\sum_{j=0}^{k-1}t^j$. The final first coordinate is exactly
$$
 h=(B^3+2B+1)U+2(B^2-B)A_t,\qquad
 A_t=\sum_{j=0}^{k-1} t^{k-1-j}(1+s_j)/2 .
$$
This follows by applying the four successive matrices in each block. It supplies both an exact encoder and inverse. At $B=\sqrt[4]2$ the offset-corrected and scaled observation $A_2$ is the binary rank of the switch word, giving all schedules in $k$ bits. Implementation can track four integer coefficients modulo $B^4-2$, since the coefficient of $B^2$ equals $2A_2$. At $B=2$ the digits lie in base 16. The same number of possible ranks is spread much further apart in scale.

For even $k$, the negative-reversal partner difference of $A_2$ is a binary sum with palindromic coefficients in $\{-1,0,1\}$. If the outermost nonzero coefficient is at distance $j$ from either end, its pair outweighs all possible interior cancellation by $3\cdot2^j$. Choosing both endpoints positive and all interior coefficients negative achieves three. Thus the exact partner gap is three, even though taking the first $k/2$ digits as a fixed winding panel also separates all partners. For base 16 the minimum comes from the central pair, $17\cdot16^{k/2-1}$. A farther-out leading digit already outweighs the sum of all lesser places by more than this. The measured partner gap at $k=12$ is 17,825,792.

For comparison use the [prescribed one-angle power](campaign55_ulamsigns.md#a-single-prescribed-angle-for-all-schedules) on the same velocities followed by the closing chord. Set $z=(1+4i)/(1-4i)$, $P=|\sum v_j z^j|^2$. Normalize $A_t$ by $1+\sum_{j=0}^{11}t^j$ and $P$ by $(11k)^2$, a public upper bound from the path length. Compute the power numerator exactly with denominator $17^{48}$. Each normalized reading $y$ lies in $[0,1)$. Compare the least $b$ with exact bins $\lfloor 2^b y\rfloor$ sufficient, and the least $b$ permitting arbitrary additive errors of magnitude at most $2^{-b}$. For the latter the minimum gap must strictly exceed $2^{1-b}$.

| Reading | Bin bits all | Bin bits partners | Error bits all | Error bits partners |
| --- | ---: | ---: | ---: | ---: |
| Ordered product, $B=2$ | 45 | 21 | 46 | 22 |
| Ordered product, $B=\sqrt[4]2$ | 12 | 6 | 14 | 12 |
| One marked chord power | 25 | 14 | 27 | 16 |

Exact bins can work even when two values are very close across a boundary. This explains the six-bit discrepancy between the partner prices for the calibrated product. The power measurement pays for neither a free coefficient table nor a free arbitrary phase. Here all phases are prescribed by one common rule. The experiment charges numerical readout, keeping gain and phase calibration exact. It does not claim that a real instrument with uncertain gains attains these prices.

**Return test.** The spatial detector of an elevated edge gives one bit. Inserting that bit into the ordered recurrence predicts the precise transported coordinate, which the code independently computes from all 48 steps, with no parent labels in the recurrence. In reverse the first six bits of the calibrated normalized transport reproduce a sufficient fixed winding panel, verified on every actual full-power partner. Changing the multiplier or dropping the compass breaks that identification. A next test is to require stability under a specified gain error at each step and ask when an intermediate spatial remeasurement first reduces the worst precision bill. The product encodes order using amplification. Its twelve-bit result lies outside the bounded unit-phase family and therefore does not close the single-power precision gap.

