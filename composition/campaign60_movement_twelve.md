# Twelve gaps always clear the physical condition at 572

[Movement](campaign60_movement.md) · [Prediction log](sixty/movement.md) · [Exact placement theorem](campaign60_movement_lift.md) · [Independent check](../test_composition60_movement_support.py)

**Any distance-valid family with at most twelve gaps in each path admits one common placement.** This includes $12,12$ in the two-path case and all fourteen three-path shapes with maximum at most twelve. The surprising case is a whole 285 on twelve gaps. The cheapest proof comes from the triples that would have to live **on the other paths**.

Recall the two ways a physical placement can fail once all positive distances are distinct. A 285 run incident to an end needs at least twelve gaps. Simultaneous 285 and 286 runs overlap without containment by the [window argument](campaign60_movement_forest.md#a-joint-obstruction-on-every-original-palette). Their union therefore needs at least thirteen gaps. This leaves only the possibility of a whole path of span 285 on twelve gaps. It cannot be the only long path, which would have 23 gaps.

## The other triples

[Exact complement search](sixty/movement_twelve.py) · [All 134 paths](../artifacts/campaign60/movement_twelve.json)

Use the prescribed adjacent sums $D$ and the endpoint and interior gap labels $E,I$. Let $H$ be the sum of singleton widths. For a path of span $s$ with at least three gaps, endpoint labels $u,v$ and first and last adjacent payments $a,b$, the triple sums $T_i$ satisfy

$$
\sum_i T_i=3s-u-v-a-b.
$$

At each end the formula subtracts two copies of the terminal label and one copy of the next label. At three gaps it subtracts two copies of the shared middle label, correctly leaving one. These triple sums are distinct integers greater than 33 outside $D$.

### Three long paths

Write $H=44+\delta$, with $0\le\delta\le2$. A whole 285 on twelve gaps leaves thirteen gaps of total $240-\delta$ on two paths. Their four end labels sum to at least $42-\delta$ because together with the eight singletons these are twelve distinct labels whose sum is at least 78. Their four incident payments cost at least $34+35+36+37=142$. Their nine triples therefore total at most

$$
3(240-\delta)-(42-\delta)-142=536-2\delta.
$$

But the cheapest nine distances above 33 outside $D$ cost at least $538$. Indeed $D$ has at most two excess units above $34,\ldots,55$, so $56+\cdots+64=540$ can fall by at most two. This contradiction disposes of all nine palettes.

### Two long paths

Write $H=54+\delta$. The other path $Y$ has twelve gaps and span $s=231-\delta$. Its endpoint labels $u<v$ cost at least $21-\delta$ by counting the two ends and nine singleton labels. Its endpoint payments have sum at least 69. Its ten triples cost at most $603-2\delta$.

The cheapest ten available triple costs are exactly the ten numbers in $[34,65]\setminus D$. Their total is $605-J$ where $J$ is the excess on $D$ and $J\le7-\delta$. For the last bound, moving the singleton labels right of their initial nine positions costs at least the increase $\delta$ in their sum in the [degree inversion budget](campaign56_tailguard.md#the-forced-palettes). The spare amount is at most $5-3\delta$.

Fix the two endpoint labels and first charge just 69 for the two distinct endpoint payments. Among the 375 palettes, only 101 permit any nonnegative remainder. The counts at spare amounts $0,1,\ldots,5$ are $80,77,54,55,26,15$. Every actual choice of payments $a,b$ uses some of that remainder. Enumerate the sets of ten allowed triple values of exact total $3s-u-v-a-b$. None can cost more than $65+5$ because the ninth and cheaper terms cannot undercut their separate minima.

There is one more charge before any ordering. Partition the ten values into groups of sizes $4,3,3$ by the starting index of the triple modulo three.

| Starts | Required total |
|---|---:|
| $1,4,7,10$ | $s$ |
| $2,5,8$ | $s-u-b$ |
| $3,6,9$ | $s-a-v$ |

The first group tiles the entire path. The second misses the first label and the last two. The third misses the first two and the last. Starting from the labels $u,a-u$, each selected next triple fixes the next label by subtraction. Require the exact remaining interior inventory, no repeated adjacency, every payment in $D$ and the prescribed last two labels $b-v,v$. Then check **all** longer distances on $Y$ for collisions, including with as yet unpaid members of $D$.

| Stage | Surviving choices |
|---|---:|
| Palette and endpoint labels | 307 |
| Also both endpoint payments and two distinct inner neighbors | 2,051 |
| Also the set of ten triple values | 3,084 |
| Also the three tiling groups | 25,953 |
| Ordered words through triple and adjacency tests | 835 |
| Distinct full distances on $Y$ | 134 |

For each $Y$ the two endpoint labels of the original path are now known, as are the ten remaining interior labels and eleven unpaid adjacent sums. Start at its smaller endpoint. At every extension use one of these sums, insert a remaining interior label, and forbid any newly made longer distance among $1,\ldots,33$, the entire $D$ or any previously paid longer distance on either path. Before even reaching six gaps every choice fails.

| Start on the putative 285 path | One gap | Two | Three | Four | Five | Six | Seven |
|---|---:|---:|---:|---:|---:|---:|---:|
| Smaller end | 134 | 271 | 200 | 140 | 24 | 0 | 0 |
| Larger end, separate replay | 134 | 366 | 350 | 240 | 44 | 7 | 0 |

Orientation changes the survival of the prefix. Either orientation gives the same complete exclusion. The reverse test starts from the 134 archived complements and recomputes distances as differences of occupied sites. This proves the claimed lift at twelve without a full twelve-by-twelve search.

## How much of a longer path can be forgotten?

For a distance-valid path of $k\ge13$ gaps the whole physical test uses only its span $s$ and the **outer $k-12$ gaps on each end**. An exposed 285 leaves at most $k-12$ gaps on its other side. The same argument applies to a 286 touching an end. A strictly internal 286 uses at least eleven gaps and leaves at least one gap on each side, hence at most $k-12$ per side. These lower bounds are the [end and interior bounds](campaign59_jacobiforest.md#exactly-which-windows-can-force-a-cut-failure).

Form the two lists of omitted end sums including zero. A 285 at an end needs the opposite list to contain $s-285$. A 286 needs two omissions adding to $s-286$, one from each list. Require a nonempty retained interval in each test. A whole span of 285 remains the separate immediate veto. At seventeen gaps the middle seven labels are therefore irrelevant once the distance condition and total are known. At eighteen gaps the middle six disappear.

Two small cases are particularly simple. In addition to a whole span of 285, failure occurs exactly as follows.

* At thirteen gaps the endpoint labels are $u,u+1$ and the span is $286+u$.
* At fourteen gaps the same criterion applies, **or** the first and last adjacent payments are $p,p+1$ and the span is $286+p$.

To prove this choose the orientation starting with the 285 run. The two runs cannot nest. Cancel the common omitted suffix. The part omitted on the left by the 286 run has sum one less than the part still omitted on the right by the 285 run. At thirteen both parts have one gap. At fourteen each has one or two. One versus two would require the first gap to be at least 33 since a two-gap sum is at least 34. Two versus one is impossible for the same layer reason. Two versus two gives the adjacent-payment test. For one versus one, a common omitted suffix of one more gap would make the last adjacent payment equal to the sum of the two end labels plus one. This is at most 33. Indeed a fourteen-gap path occurs only at two or three long paths, where the two highest end labels start at $12,13$ or $13,14$ and their sum can increase by at most the respective inversion budget seven or two. A common suffix therefore cannot occur. The converse follows by deleting the corresponding single gaps or pairs.

### A paid distinction at fourteen

On three-path palette zero, compare the two local paths

$$
\begin{aligned}
&(9,29,17,27,22,31,16,32,19,33,24,26,28,11),\\
&(9,33,19,32,16,31,26,28,22,27,17,24,29,11).
\end{aligned}
$$

Both use the same gap labels, have the same endpoints $9,11$ and span 324. Each has 105 distinct distances. Its one-gap labels have the correct degrees, all thirteen payments are in the same prescribed $D$ and the longer distances avoid $D$ and the range through 33. Ten of the thirteen payments even agree. The first path has end payments $38,39$, so deleting them separately gives 286 and 285. The second has $42,40$. Neither contact survives. Thus the endpoints and total alone miss an operationally decisive distinction in the local test. These are individual legal paths. Neither is offered with a continuation on the remaining labels.

[Minimum change test](sixty/movement_rims.py) · [Twenty neighboring charge lists](../artifacts/campaign60/movement_rims.json)

**Changing three payments is optimal for this first path.** Keep its gap labels, its two endpoints and the ambient palette. Ask for any locally legal reordering that avoids the two contacts. The total of its thirteen payments is fixed by twice the span less the two end labels. Keeping twelve would therefore keep all thirteen. Keeping eleven replaces two with two of the same total. This permits exactly nineteen different replacement lists, besides the unchanged list.

Start at gap 9 and take each remaining interior gap whose sum with the previous gap uses one remaining payment. Reserve 11 for the final position and require it still has a possible neighbor. On these twenty lists there are 286 complete orders satisfying the adjacency requirements. In 277 the end payments avoid the pair $38,39$. Every one of those 277 violates the longer distance tests. Even the unchanged list admits four such failed attempts. The [reverse replay](../test_composition60_movement_support.py) starts at 11 and tests the actual distances in every order. Thus the prediction that eleven common payments could suffice fails. The displayed pair attains ten.

## Weighted tests for the longer overlapping runs

[Support calculation](sixty/movement_support.py) · [Every window and shape](../artifacts/campaign60/movement_support.json)

For each of the [earlier surviving window choices](campaign60_movement_forest.md#a-joint-obstruction-on-every-original-palette), write $P,O,Q$ for the prefix-only, shared and second-only parts. Their sums are $x,285-x,x+1$. The sum of the union is $286+x$. We want the simultaneous equalities to be impossible, since they would be a physical obstruction.

Enforce the length of the union against some path length in an actual shape, every long path having at least three gaps. Try the cases where the union ends the path and where it stops internally. For one long path, attach the remaining suffix $R$ if any. For two long paths and a terminal union, attach the other entire path as $R$ with a break at the join. In both cases its sum is the total of all long paths minus $286+x$.

Choose weights in $\{-1,0,1\}$ on these three or four pieces up to overall sign, and include $(1,2,1)$ extended by zero as needed. Repeat each weight on every gap in that piece. Call these coefficients $w_i$. For any edge coefficients $p_i$, zero on breaks and external boundaries, we have

$$
2\sum_i w_i g_i =
\sum_i p_i(g_i+g_{i+1}) + \sum_i (2w_i-p_{i-1}-p_i)g_i.
$$

The left side is a known affine function of **one integer $x$**. On the right, separate the coefficients on endpoint labels, interior labels and adjacent payments. Pad with zeros for every unrepresented item. The smallest possible value for each list pairs decreasing coefficients with increasing labels. The largest uses increasing coefficients as well. This follows by swapping inverted pairs. Intersect the resulting integer intervals, keeping the zero-slope inequalities too.

First take $p=0$. Next, between two coefficients with the same strict sign take that sign times the smaller magnitude. Finally try twice these payments on the alternate edges, then on the other parity, using zero elsewhere. These tests allow independently optimized rearrangements, so a failed inequality is conclusive but compatible extrema may be unrealizable.

For each remaining $x$, take all contiguous concatenations of whole pieces without crossing a break. Require all these values distinct. A one-gap segment uses a label of its assigned kind. A two-gap segment must be in $D$. Longer segments are above 33 and outside $D$. Apply the triple identity to each segment of length at least three, using the cheapest available triple values and the cheapest endpoint charges in the actual label classes.

Finally charge the residual paths together, including the suffix after the second run. These have total span $S-286-x$ for $S$ the sum of all long-path gaps. A remaining one-gap suffix pays its last label three times in the identity and has no triples. A two-gap suffix charges its two labels once each and the single adjacent payment twice. Longer suffixes charge one interior and one end label and two distinct payments. For all these charges use the least possible total by rearrangement, with the largest multiplicities on the cheapest labels. Require enough for the remaining distinct triples. Suffix lengths zero, one, two and at least three suffice as four cases, since longer suffixes have the same charges and the total remaining gap count is known.

| Long paths | Previous joint | Path length | Labels | Edges | Alternating | Distinct layers | Triple sums | Residual triples |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 87,984 | 87,984 | 85,391 | 78,481 | 71,335 | 68,780 | 65,063 | 65,063 |
| 2 | 28,675 | 25,808 | 25,649 | 24,819 | 22,901 | 21,816 | 21,222 | 20,334 |
| 3 | 562 | 403 | 388 | 386 | 341 | 323 | 291 | 278 |

The count falls from **117,221 to 85,675**. Each unit is still a palette and the two run lengths and overlap length, allowing any eligible active path. The earlier guard started with 147,468 such possibilities. The extra residual charge removes 888 and 13 at two and three paths. At one path it adds nothing, since every remaining suffix was already tested as a piece.

The 41 unordered shapes before exclusions give 5,025 combinations with their palettes. Remove the 30 shapes at the excluded three-path index eight, the other eight cases of $3,3,19$ and two more of $3,4,18$. Of the 4,985 remaining combinations, at least **487** have automatic lift for every possible distance solution. They are the 375 at $12,12$ and $14\cdot8$ across the shorter three-path shapes. The longer cases still permit at least one of the obstruction types under these relaxations. In particular at $11,13$ the simultaneous obstruction survives on 332 palettes, while the separate whole-span test allows all 375.

For the separate whole-285 channel beyond twelve, the only possible lengths are thirteen and fourteen. The archive retains the individual subset-sum tests on the interior labels and on the two alternate payment lists and their union. Those tests grant independent allocations. A surviving possibility gives no claim that a path exists. Each shape row gives the sorted lengths, the number of palettes still allowing a whole span and a simultaneous window respectively, the number automatically clear of both, then the number outside the complete distance exclusions and how many of those clear both guards.

The new step for future search is to charge compulsory triples across a **complement**, even before extending the first path. Try the same operation on a noncritical proposed pair of short paths. In reverse test whether the shortest legal starts of a complementary path supply a smaller separating observation than all four-gap starts on the [reservation board](campaign60_movement_forest.md#what-the-long-path-remembers).
