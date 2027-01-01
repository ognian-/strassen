# A fixed joint count changes the reserve at two clients

[Forecast](campaign64_rightsets_predictions.md) · [Earlier physical reserve](campaign63_rightsets_reserve.md) · [Test](sixtyfour/rightsets_joint.py) · [Joint examples and regular attendance](../artifacts/campaign64/rightsets_joint.json)

Keep board 000, objective 2,645,120, its 51,768 clients, the eight masks and both tariffs. Tuple $8a+4j+2k+l$ has $A=[a=1]$. Also fix $w=\#\{j=1,l=0\}$. This fixes the entire $(j,l)$ table.

| | $l=0$ | $l=1$ |
|---|---:|---:|
| $j=0$ | $21004-w$ | $4044+w$ |
| $j=1$ | $w$ | $26720-w$ |

Here $0\le w\le21004$. Given feasible prescribed lower counts of total $m\le2337$, charge each physical client outside an ordinary losing union. Start with the number of prescribed clients outside each of the [eight eligible unions](campaign63_rightsets_reserve.md). Add the following charges before minimizing.

* For 1,3 add every still-unfilled position of cell $(1,0)$.
* For 3,4 and 3,6 add every still-unfilled position of cell $(0,0)$.
* All remaining corrections vanish.

**This corrected minimum is exact** and for every positive $w$ the reserve limit is sharp. At $w=0$ pair 1,3 covers the entire population and can realize the ordinary bit $j$ for every feasible prescription, without a mass limit.

For example prescribe tuples 0 and 13 once each at $w=1$. The old formula predicts zero by 1,3. The occupied joint cell $(1,0)$ forces an additional physical exception there and the new minimum is one. No single feasible prescribed tuple could change the price because 2,5 and 3,5 together cover all tuples and have no correction. A four-coordinate obstruction has appeared at two specified individuals.

## Why the correction suffices

The three corrections count entirely prohibited cells of the joint table, so they are lower bounds over and above the prescribed exceptions. The other union exclusions from LXII still apply because fixing more counts cannot lower their cost. In particular capacity excludes unlisted candidates costing under 2,021 apart from subsets and the pair forcing fifth parity. The two uncorrected unions 2,5 and 3,5 have disjoint complements, so the minimum is at most $m/2$.

For an attaining union, first seat every prescribed client, including its exceptions. Fix the residual $(j,l)$ cells. The remaining prohibitions concern **only** the independent $A$ and $k$ assignments.

* For 1,3 the whole missing cell is already charged. Both $A$ and $k$ are free. The $j=0,l=1$ overlap has size at least 4,044 before prescriptions. There is room to use both masks and break fifth parity.
* For 3,4 and 3,6 the $j=0,l=0$ cell is charged. On the remaining $j=1,l=0$ positions impose $k=1$ or $\neg A$, respectively. These demands are weaker than imposing the same condition on the whole residual $l=0$ group. Their slacks before prescriptions are at least 19,073 and 12,097. Reserve one overlap client at $j=1,l=1$ with the required condition. There are at least 5,716 positions before prescriptions.
* For 0,5 place all remaining $k=0$ inside $A$. For 1,4 place $k=1$ on $j=1$. For 1,6 place $\neg A$ on $j=1$. The slacks are 6,976, 13,357 and 6,381. These unions split by $A$ or $j$. Neither split can equal $l$ up to exchange after at most $m/2$ exceptions. The closest of the corresponding marginal differences is 2,337.
* For 2,5 impose $\neg A,k=1$ on $l=1$. For 3,5 impose both on $l=0$. Reserve an additional ordinary client with both conditions at the opposite $l$. Only 2,5 can lack the extra $\neg A$ position. As in LXIII that requires exactly 2,337 prescriptions all on $\neg A,l=0$. Then 1,6 covers them all and works with the prescribed joint table.

Each prescription can consume at most one unit of any relevant slack. The two requirements on the same trigger are independent, so assign both directly and complete their remaining counts freely. Finally distribute non-$A$ positions among the three prescribed values of $a$. The overlap permissions allow an ordinary bit differing from fifth parity, with nonempty classes.

For sharpness take $w>0$, set $t=\min(w-1,2337)$, and prescribe $t$ clients of type 4, $2337-t$ of type 0 and one of type 12. These fit the joint table. Among the eight corrected prices only 2,5 is zero. Indeed when $t=0$, types 0 and 12 already force this. When $t>0$, types 4 and 12 do. In that union all residual non-$A$ positions must be at $l=1$. All occupied non-$A$ positions with $l=0$ have $k=0$, so no common occupied type remains at which to break fifth parity. A single physical exception of type 12 works via 1,6.

Type charging still cannot be inferred by replacing every physical weight by one. In particular the [0,7 support](campaign63_rightsets_reserve.md) fixes its own joint table and has a realized one-type solution with at least four missed prescribed types on every listed union. The control with physical cost 7,737 and type cost one remains at its actual joint count. Conditioning on the joint count of a fixed population does not change it.

## The threshold under equal attendance

Events can repeat as separate physical appearances of the same pair. Keep the three horizons, the two timing conventions and all physical rival encoders. On six active games enumerate loopless regular multigraphs by assigning the remaining appearances of the least unfilled vertex to a nondecreasing list of larger neighbors and recursing on subsequent vertices. The projected tariff charges each missed distinct pair once. The physical tariff counts its appearances. Minimize each separately over the rival missed sets.

| Active degree | Graphs tested | Discrepancies |
|---:|---:|---:|
|1|15|0|
|2|130|0|
|3|760|0|
|4|3,355|283 or 347|
|5 with all active pairs|1|0|
|6 with all active pairs|15|2|

At four, 347 occurs with the earlier choice at horizons two and three, otherwise 283. All discrepancies cost one projected exception and two physical ones. A common construction doubles the six-cycle
$$
          22,48,137,172,89,135,22 .
$$
Thus the forecast at degree three fails. With every active pair required, add to the complete graph the perfect matching $(22,89),(48,135),(137,172)$. The price changes from two to three. Every mode admits exactly two such matchings.

The threshold **four** holds also when degree is prescribed on all eighteen games and inactive partners are allowed. A degree-three trial leaves at most nine active pair appearances on the six games. Every minimal missed set contains only active pair types, as in the [earlier support test](campaign63_rightsets_reserve.md). Below eight active appearances no discrepancy is possible. At nine, the active graph must itself be regular of degree three. The [independent degree test](../test_composition64_rightsets.py) checks all eight-edge active multisets with degrees at most three. It uses multiplicities at most two because any triple appearance could be reduced to two while preserving the discrepancy of projected one, contradicting the lower bound of eight. Projected two would require at least twelve. For attainment give each of the twelve inactive games a fixed inactive partner, repeated four times. Repeating six times extends the all-active-pairs control in the same way. If **all 153 pairs** are compulsory, degree seventeen is simple. Degree eighteen suffices by adding the displayed perfect matching and a disjoint matching on the remaining twelve.

### Hide the requested pair

At every positive active degree the decision must now serve at least the union of the six active games. The producer rebuilds the original terminal-cover predicates, testing both that union and all eighteen games. For count bins 13 and 15, mask 887 has common singleton commands $1,4,8,16$ on one side and $64$ on the other. Mask 1011 has $128$ and $64$. Bins 49 and 51 reverse the sides. After three losses a single domain declared before seeing the bin therefore works only for 1011, by protecting domain three containing sites 6 and 7. Waiting for the bin permits both masks. At loss 63, commands 128 and 512 on the low branch of 887 fail precisely on 172 and 137 respectively. The other available commands fail both. Repetition changes the prices under disclosure even though it preserves this hidden-client decision.

Both tests in this chapter preserve marginal counts. One joint cell is enough to change a minimum on two clients, whereas even equal attendance up through degree three prevents a discrepancy in the projected charge. The converse test of charging all fifteen active pairs retained its discrepancy only by adding a matching covering two different missed pairs. A [three-way obligation](campaign64_rightsets_marks.md) can ask for more than covering each rival separately.
