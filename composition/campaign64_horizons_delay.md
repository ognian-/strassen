# LXIV · Which deadlines survive the loss of a date?

[Forecast](campaign64_horizons_predictions.md) · [Integral constructions](sixtyfour/horizons_delay.py) · [Signed trades and literal words](../artifacts/campaign64/horizons_delay.json) · [Previous formula](campaign63_horizons_delay.md)

## One suffix bit can suffice

Three menus have four charts each. Distinct menus must be at distance at least $d$ already on the $n$ prefix columns. Within a menu the same distance is due on the complete record. The suffix price at **$d=9$, $n=17$ is one**, with the same conclusion after any number of steps adding six to $d$ and eleven to $n$. This corrects the odd $R=1$ exclusion in LXIII. The issue is independent of the earlier singleton-cut correction. Two rows of equal full weight parity from different groups require a distance of at least $d+1$ on the whole record, but the extra disagreement may already come from the suffix. Charging it to the prefix double counts it.

The [old variation bound](campaign63_horizons_delay.md#lower-bounds-and-the-last-single-bit) gives $s\ge R=d+1-3(n-\lceil3d/2\rceil)=1$ on this progression. For the upper bound split the charts in each menu into two pairs with a single suffix bit. Design these **prefix** distances.

* Between the first group and the other two use $d$.
* Within either of the latter two groups, when suffix bits differ use $d-1$.
* Everywhere else off the diagonal use $d+1$.

Each row sum is $6n$ at $n=(11d+3)/6$. Number consecutive groups of four from row zero, with the low bit of each column marking row zero. At nine use suffix mask 2730 and prefix
\[
 245,250,438,636,1257,1836,462,669,843,993,1083,1671,1746,1944,819,1638,1365.
\]
Direct pair distances certify the seed. It was found by restricting a search to cyclic chart relabelling and exchange of the last two groups. Add punctured arrays of order twelve to the prefix. This covers **all odd $R=1$ instances from nine up**. Thus on the full stated range $d\ge7$ in LXIII replace $[R=1]$ by $[R=1,\ d\text{ even}]$.

The small residual $d=3,n=6$ still needs two. Suppose one suffix column suffices. Prefix distances are at least two, and distance-two edges stay within a group of four and must be bipartite by suffix value. Take $b$ words of either prefix parity, and $e$ edges among them. Their distance-one neighborhoods have $6b-2e$ vertices on the other parity, because each shared neighbor belongs to exactly two words. These avoid the $12-b$ prefix words there. Hence $5b-20\le2e\le2b$. Each parity has six words. To have at least five edges on each parity requires a square and a separate edge, since components are bipartite of size at most four. The 26 neighbors of the six thus leave exactly the six opposite words.

Normalize one square to $00/11$ independently in the first two pairs of coordinates and $00$ in the last. Indeed its opposite vertices are at distance four and the two intermediate points divide those differences into complementary pairs. The remaining edge on this parity must be at distance at least four from that square. Thus both points have odd first and second pairs and last pair $11$. By symmetry take $(01,01,11),(10,01,11)$. The opposite words are now forced. They include $(00,10,11),(11,10,11)$ and $(01,10,01)$, forming a forbidden triangle of distance two. The [old small construction](sixtythree/horizons_menu.py) still supplies two.

At $d=3$ the distance prescription above does have an integral realization with **signed** column multiplicities. This first led to a larger witness $(459,842,1)$, retained in the archive. The general conversion below is what permits a uniform five-menu result.

### The integral trade

On $2N$ rows let $\delta_S$ denote the distance vector of a binary column supported on $S$, with $|S|=N$. A prescribed distance matrix with every row sum $nN$ is an **integer** combination of $n$ such cuts if the following parity start is possible. Take any $n$ columns with the prescribed distance parity. Subtract their distances and divide by two to obtain an integer edge weighting $X$ on the complete graph, of zero sum at every vertex.

For any distinct $i,j,k,l$ the alternating square $ij+kl-il-kj$ is a legal signed correction. Twice that square is
\[
  \delta_{S+i+l}+\delta_{S+k+j}-\delta_{S+i+j}-\delta_{S+k+l},
\]
using a common disjoint set $S$ of size $N-2$. Hold the last two rows $k,l$ fixed and remove every edge not incident to either. Then $kl$ has zero weight. The remaining two stars have opposite weights and zero sum, so using one ordinary row as a reference removes all remaining edges by the same squares. These operations preserve the total number of columns.

To start with the two parity classes prescribed above, take two balanced columns whose symmetric difference is the smaller class. Include half of that class in each and use the same positions outside it. To change the number of columns by an odd number without changing parity take three columns assigning the even three-bit words equally often. Fill the rest by identical pairs. Both populations here, twelve and twenty, permit these choices.

For a negative coefficient, add a copy of the punctured signed array of order $2N$, permuting its rows so its first column is the deficient balanced cut. This increases the distance by $N$ everywhere and adds $2N-1$ columns. Every negative coefficient can be cleared this way and all previously nonnegative ones stay nonnegative. In the actual construction use the nonzero squares mod 11 or 19 for the [existing arrays](sixtyone/horizons_prices.py). Their columns and pair distances are rechecked directly. The assigned terminal bit stays fixed. This is the reverse use of a signed relaxation. Here cancellation gives **positive** physical realizations on the same sharp price line after changing the distance, even though testing the first few positive boards cannot prove the price law.

## Five menus with all four chart rows

Allow arbitrary Boolean columns, including singleton cuts. Write
\[
 D=d+[d\text{ odd}]=2m,\qquad
 n'=n+[d\text{ odd}],\qquad Y=3n'-5D,\qquad R=19m-5n'.
\]
For every $d\ge23000$ the exact price at **every** deadline is
\[
 Y<0:\ \text{impossible},\qquad
 Y\ge0:\quad s=\max(0,R)+[R=1,\ d\text{ even}].
\]
The cutoff is conservative. The proof gives many smaller exact cases, including all the nonnegative concatenations specified below. In particular with $R=1$ the parity correction at large distance goes the other way from the former assumption that one suffix entry always fails.

### Lower prices and the distance-six test

One representative per group gives ten cross pairs and at most six disagreements per column. For odd distance at least four pairs have equal weight parity. Thus $6n\ge10d+4[d\text{ odd}]$, exactly $Y\ge0$. On all twenty rows each prefix column gives at most 100 disagreements. Count the suffix only on the within-menu pairs, at most 20 per column. At odd distance across groups we have at least $4\cdot16$ extra disagreements **on the prefix itself**, averaging the representative argument. Inside the five groups at least ten extra disagreements are required on the whole record. Thus
\[
                   100n+20s\ \ge\ 190d+74[d\text{ odd}].
\]
Rounding gives $s\ge R$. At even distance equality forces every cross prefix distance and every within-group full distance to equal $d$, and every suffix column to be balanced in every group. The prefix row parities then agree, so a single suffix column cannot attain equality.

There is a second diagnostic which survives singleton cuts. Suppose that at even distance the corresponding variation bound is attained for three or four groups. All cross prefix distances and all within-group full distances equal $2m$ and the suffix columns are balanced within each group. Transform the four signed rows of each group by the four Walsh characters divided by four. The three nonconstant contrasts are mutually orthogonal on the full word with squared norms $m$. On deleting the suffix they stay orthogonal, of squared norms $\lambda_i=m-c_i$, where $c_i$ counts suffix uses of chart type $i$. They are orthogonal to all group means and all contrasts of other groups by equidistance. In the prefix the group means have Gram matrix with constant nonzero diagonal and constant off-diagonal, rank at least the number of groups minus one in the two cases below.

* At four groups, $d=6,n=10,s=5$, the three norms per group sum to four. At least two are positive since each is at most three. The required dimension is at least $8+3=11$.
* At three groups, $d=6,n=10,s=3$, their sum is six. They have the same parity. Indeed the full equidistant distances imply equal singleton counts on the four charts, by subtracting sums on opposite pairs. Each singleton column contributes $1/4$ to every squared norm, and every balanced column contributes one to exactly one. Taking the inner product of each prefix contrast with a fixed row of another group gives zero. The singleton contribution is a half-sum of signs whose parity is the same for the three contrasts, since any two differ on two equal-size singleton classes. Hence the balanced counts also have the same parity. All norms must then be even, necessarily $(2,2,2)$. This requires dimension $9+2=11$.

So both old distance-six exceptions survive, at suffixes **six and four** respectively, using the [existing attainments](campaign61_horizons_delay.md). In the second calculation this replaces the enumeration of exceptional partitions. The corrected distance-ten delay-two suffix of four also stays unchanged.

### A singleton seed for the early side

In the $(Y,R)$ plane the following exact constructions for even distance suffice for the early region.

| $d$ | $n$ | $s$ | $Y$ | $R$ |
|---:|---:|---:|---:|---:|
|6|10|7|0|7|
|10|19|0|7|0|
|58|97|66|1|66|

For the first seed use five pairs of positions, one per menu. Within its own pair give menu $i$ a balanced chart sign and its negative. On pair $j\ne i$ repeat the quadratic character of $i-j$ mod five. Two menus differ twice on the three other pairs before repetition by the order-five character sum. Their own pairs contribute one disagreement each. Complete each balanced chart type to three uses. The second seed is the full signed array of order twenty.

For the third seed take one central group and four others indexed by the two-bit vectors. Number these vectors 0 to 3. Use signs $h_c(x)=(-1)^{c\cdot x}$ on the four charts. The first sixteen columns are indexed by $j,k$ from 0 to 3. In the centre use plus except on chart $j$. In group $j$ use plus except on chart $k$. Give group $j\mathbin{\mathrm{xor}}2$ constant plus and the others minus. Thus each column has ten pluses. This part uses genuine **one-to-three** splits.

* For each $c=1,2,3$ set $a_c=3+4h_c(2)$. Use $|a_c|$ columns with $h_c$ on the centre and the constant $\operatorname{sign}(a_c)h_c(i)$ on group $i$.
* For each noncentral $j$ and each $c$, use three opposite pairs on group $j$, reading $h_c,-h_c$. For both signs, the centre and group $j+1\bmod4$ are constant plus and the rest minus.
* Use the 66 suffix positions to give the centre the three type counts $(18,24,24)$ and each other group $(22,22,22)$.

The archive checks all 190 distances directly. For instance the first sixteen columns give each centre chart against another row a constant part minus one and a contrast part $-\sum_c a_c h_c(x)h_c(i)$. The nine central columns cancel it exactly. The later opposite pairs give the residual minus eighteen, hence cross distance 58. Singleton splitting has changed the attainable date by **one** in the $Y$ coordinate.

For $R\ge396$ let $r=Y\bmod7$. Use $r$ singleton seeds, $(Y-r)/7$ full seeds and $(R-66r)/7$ earliest seeds. Integrality follows from $5Y+3R=7m$. Concatenate prefixes and suffixes separately. For odd distance puncture one prefix position of the distance-$D$ construction. Its suffix length remains optimal by the odd lower bound.

### Filling every later deadline

For even $d$ and any $s=2,\ldots,8$, first choose a small even distance with $19m-s$ divisible by five. On each menu take an identical suffix of $s$ balanced cuts having even pair distances, using repeated pairs and, for odd $s$, one copy of each chart type. Prescribe prefix distances $d$ across groups and $d$ minus those suffix distances inside. Every row sum is $19d-2s=10n$. Use the integral trade with an even parity start. Clearing negative coefficients adds $(10,19)$ to $(d,n)$ each time and leaves $R=s$. The cases $R=0$ and $R<0$ require only an ordinary code at the first sufficient prefix $n=\lceil19m/5\rceil$. Use $s=0$ and add $10n-19d$ to a fixed perfect matching of distances to balance row sums. For even distance with $R=1$ use $s=2$ and the same adjustment $10n-19d+2s$ at the intended $n$. These adjustments are even and nonnegative. Pad later ordinary deadlines freely.

For odd distance with $R=1$ use the same two-class construction as at twelve rows, now two groups against three. In the class of two give every pair $d+1$, across the classes give $d$, in the class of three give $d+1$ except for pairs in a common group differing on the final bit, given $d-1$. Each row sum is $10n$ at $n=(19d+7)/10$. Trades start at $d=7$. Clearing them preserves this formula. Every other odd case uses the punctured even construction.

Finally for $2\le R<396$ remove earliest seeds until $2\le R\le8$. This costs at most 56 increments of six. In the archive the largest necessary starting distance on any of the listed progressions is at most 22,538. Thus 23,000 suffices before stripping. The residue mod ten is forced by $R$ since $19m=R+5n'$, and adding full seeds gives all later distances on the same progression. This proves the claimed all-delay law. The unresolved small-distance range is finite and the first upper sizes from the integral trade are not asserted minimal.

## A missing column whose location is concealed

[Ordered deletion replay](sixtyfour/horizons_checks.py) · [Earlier words under actual damage](../artifacts/campaign64/horizons_checks.json)

Keep the deadline marker. A column can go missing, with the position inside its phase unlabelled. A decoder comparing rival histories must allow *different* deletion positions. Within a phase, two records of different lengths are distinguishable. Use Hamming distance $d$ on the retained equal-length records, including the no-loss case. The four charts still have to be distinguishable only on the complete record. Compare damage anywhere with damage restricted to the prefix. This is a physical ordering assumption, since silently relabelling coordinates between histories would change the experiment.

Write $D=d+1$. The first feasible three-menu deadline is exactly
\[
       n_0=\lceil 3D/2\rceil+[D\text{ even}].
\]
For every **even** $d=2m\ge2$ the exact suffix price at this deadline is
\[
 s=\begin{cases}
     3m+3&\text{one hidden loss anywhere},\\
     3m&\text{one hidden loss only in the prefix}.
   \end{cases}
\]
In particular at distance ten and the very same prefix **17**, the old clean price four becomes **18**, or 15 with the suffix protected. Disclosing a lost position instead would give the clean distance-eleven problem with a vulnerable suffix, price **12**. The clean distance-ten installation itself already allows cross-prefix distance two after a hidden deletion. Thus the price of an unlabelled loss here exceeds just demanding one more disagreement.

### Why some prefix must be constant across its charts

Each cross pair needs ordinary distance at least $D$, since a common differing coordinate can be deleted. Call a pair tight if its ordinary distance is exactly $D$. Pick representatives of the three menus. Suppose every column is nonmonochromatic and at least two pairs are tight. Each tight pair is coordinatewise comparable. Indeed opposite mismatch directions in adjacent columns would cost two disagreements by deleting different coordinates. Between consecutive mismatches, the two rows agree. The common value must be constant on such a stretch. If it changed, the third row would change oppositely because no column is monochromatic. One of its two comparisons is tight and would fail on that adjacent change. Across a constant stretch separating opposite directions one can again lose two disagreements. Delete the exceptional bit on each side so both shortened stretches agree. This proves comparability.

At prefix length $\lceil3D/2\rceil$, if $D=2m$ every triple has three tight pairs, no monochrome column and each row is the minority exactly $m$ times. Comparability would make the three rows a chain, preventing the middle row from ever being the minority. This proves the extra prefix charge. If $D=2m+1$, every triple has distances $D,D,D+1$, no monochrome column and minority counts $m+1,m+1,m$. The common row of the two tight pairs has minority count $m$. It must be an extreme row, since a middle row could never be the minority. Fix the two others. This row is forced opposite wherever the other two agree, and at least one such position exists. Its orientation as minimum or maximum is therefore fixed, which also forces all remaining bits.

To check that some **whole menu** is forced, note that each column can vary in at most one group, the two others being constant and opposite. Otherwise some choices yield a monochromatic triple. Changing one group therefore redistributes the two other minority counts, leaving its own count fixed. Each count has range at most one and is the sum of functions of the individual rows. Two different groups cannot both make nonconstant redistributions. They would vary a common count independently, giving range at least two. Freeze the one group that can cause any redistribution, or one of the larger-count groups if there is none. The group with count $m$ is now fixed as a role and all four of its possible rows are forced as above. The four choices in that group must be identified entirely in the suffix.

### Sharp suffix payment

For hidden deletions on four standalone words at target $2m$ the ordinary distance must be at least $2m+1$. Thus at least $3m+2$ columns are necessary by summing six distances and adding the two parity surcharges. At equality every column is balanced. The three balanced partitions occur $m,m+1,m+1$ times. Only the two row pairs agreeing on the least frequent type have any slack. At a transition between two different types one pair necessarily switches from 01 to 10 or conversely. This pair agrees on the **third** type. Hence transitions involving the least frequent type are impossible, a contradiction. Repeating each type $m+1$ times works. On a pair the mismatches occupy two constant blocks. Shifting by one inside a deletion interval can cost at most one disagreement per mismatching block, since its interior aligned with itself is intact. With a protected suffix use $m$ copies of each type, which is optimal by the ordinary pair sum.

For either parity an attaining menu prefix is
\[
        1^{a+b}0^c,\qquad 0^a1^{b+c},\qquad 0^{a+b+c},
\quad a=\lceil d/2\rceil+1,\ b=\lceil d/2\rceil,\ c=d+2-a .
\]
Against zero one deletion removes at most one disagreement. On the first two rows the two constant mismatch blocks again lose at most two. This proves deadline sufficiency. It also shows why the old distance-six comparison cannot be applied after a position is silently lost. At six the anonymous deadline is eleven with vulnerable suffix twelve. The clean three-menu code at eleven already finishes without a suffix.

### Later anonymous deadlines

Here is an exact finite recurrence for any remaining instance. It preserves the actual order and permits singleton cuts. For each pair track its ordinary distance and the minimum distance with one unlabelled deletion on each word, separately in each phase. For strings $u,v$ let $w_i=u_i\mathbin{\mathrm{xor}}v_i$. The maximum loss from deleting $u_i,v_j$ with $i\le j$ is
\[
       \max_j\left(w_j+\max_{i\le j}\sum_{k=i}^{j-1}(2w_k-1)[u_{k+1}\ne u_k]\right).
\]
This follows by comparing $u_{k+1}$ to $v_k$ in the shifted interval. Apply it again with words reversed in role. Maintain the inner maximum by adding the last increment then taking the maximum with zero. Keep the last column, both maxima, the greatest loss so far and the ordinary count. Start at the empty string and retain one representative per equal state after each column. Append all binary columns, including both orientations. Never quotient by independent column complements.

At the deadline keep prefixes passing the hidden cross tests. For each within-menu pair require both the shortened prefix plus intact suffix distance and the intact prefix plus shortened suffix distance to reach $d$. Test a shortened phase only if it exists and is vulnerable. The least feasible suffix length can be found separately inside each group since the cross obligations were already discharged. Stop at $\lceil3(d+2)/2\rceil$ by the same repeated three-type construction with multiplicities $\lfloor(d+2)/2\rfloor,\lceil(d+2)/2\rceil,\lceil(d+2)/2\rceil$. This is a finite decision formula. A short closed price law at every anonymous delay and the full odd-distance suffix formula remain open. The replay compares explicit deletions on the old distance-nine, ten and eleven boards and the new earliest installations through sixteen.

## Reversing the deletion test on the lag rectangle

[Earlier length and sign conventions](campaign63_horizons_delay.md#two-entire-odd-pairs-can-be-absent-even-with-a-genuine-rectangle) · [Both signs and sparse controls](../artifacts/campaign64/horizons_checks.json)

At dyadic length $n\ge16$ write $h=n/2$ and delete **all** odd lags in $D=\{\pm u,\pm u+h\}$ for odd $u$. Delete zero and the even lags equal to two modulo four as before. This removes every choice of starting pair on actual rectangles. **Both signs still give the full table**, even on sparse inputs. Thus the earlier nonantipodal theorem now covers every two distinct opposite pairs together with this case. The length-thirty inverse and the collision at eight stay as in the earlier comparison.

Take the same $a_{i+n}=\epsilon a_i$, $M_j(i)=a_i a_{i+j}$ and $C(j,k,t)=\sum_i M_j(i)M_k(i+t)$, with even lengths. After the old re-pairing the only missing translations on $j,k\ne0$ have $t,t+k\in D\cap(D+j)$. For $j=h$ this set is $D$. Otherwise a nonempty intersection is an antipodal pair and $k=h$. Indeed modulo $h$ the two points $\pm u$ have distinct nonzero ordered differences since $h\nmid4u$. Thus one of the two lengths is always $h$. Neither length can be four. One can exchange the roles by reversing the translation.

* At positive terminal $M_h$ has period $h$. For $j\ne h$ the two missing values coincide. If $j=k=h$ all four coincide by periodicity and evenness of autocorrelation. Subtract the known terms from the product of the two marginal sums and divide by two or four.
* At negative terminal $M_h(i+h)=-M_h(i)$. The missing terms cancel in the marginal. However **the length-four row is forced to have every odd Fourier mode**. Otherwise the integer polynomial of $M_4$ vanishes at a primitive $n$th root and is divisible by $1+X^h$, forcing period $h$. Since $M_4(i+h)/M_4(i)=M_h(i+4)/M_h(i)$ this would give $M_h$ period four, impossible. Write a hat for the transform in the translation coordinate. Every odd-frequency value of $\widehat C(h,k)$ is determined by
\[
          \widehat C(h,k)\widehat C(4,4)=
                      \widehat C(h,4)\widehat C(4,k).
\]
All even frequencies of the desired row are zero. No division at a missing mode is needed.

This last identity also handles a stronger reversed test in the negative sector. Delete the **whole** set of translations for every $(h,k)$ in any chosen strip, even $k=h$, retaining the length-four comparisons and their reversals. The whole missing strip is restored without appealing to a single translation there. The replay tests the identity by integer cyclic convolutions on every even $k$ at sixteen and thirty-two. At positive terminal it verifies each missing marginal sum. The two versions show why a zero aggregate may require keeping a different length, and conversely why insisting on a nonvanishing full spectrum is excessive. The [four paid triple designs](campaign61_horizons_cyclic.md#the-labels-can-disappear-entirely-with-unknown-gain) still have their 544 electronic comparisons. Dropping $\pm1$ disables all four. No new ownership schedule is used, so neither the 224 exclusions nor the independent 38 to 42 cost interval changes.
