# The price of moving a wave observation by one integer

[Third band](campaign62_waves.md) · [Count and installation](sixtytwo/waves_prices.py) · [Inventory](../artifacts/campaign62/waves_prices.json) · [Independent checks](../test_composition62_waves.py)

The two origins see the same number of labels. Moving from one to the other costs the same number of extra linear measurements either way. Yet **the extra point costs differ by sixteen**. Here the unknown is an arbitrary real field on the union of the two bands. The prior information is the complete signed output at one origin, without the fitted coefficients or any of the original labels. The requested output is the signed field at the other origin. A point purchase gives one exact field value at one absolute label. For the linear comparison a purchase gives an arbitrary linear functional. All prices are exact worst cases and permit adaptive queries.

| Earlier reading | New reading | Additional linear | Additional points |
|---|---|---:|---:|
| Origin 1 | Origin 2 | 43,640 | **44,081** |
| Origin 2 | Origin 1 | 43,640 | **44,065** |

The answer changes if the **points themselves** were stored. Retaining every nonmidpoint of the first observation costs 1,377,840 and leaves just **81** additional purchases in either direction. Acquiring all fitted coefficients by external linear messages costs 5,288 separately and 5,385 jointly. Purchasing actual endpoints for the two different interpolants instead costs 5,280 separately and 5,369 jointly.

## Where the distinctions live

On the third band a cell is the list of labels in one of 88 arcs in one fixed residue modulo 30. At the second origin the arc loses its first label and gains a last label. Of 2,640 cells exactly 2,472 stay identical. On each of the 80 noncentral arcs one cell loses a label and another gains one. On each of the eight central arcs a single cell shifts by a whole cell position, retaining length 522. Call these 168 cells the changed cells. They have 43,808 reflection pairs and 80 midpoints per origin. All 160 other midpoints are common. The two central angular masks on each of four sides couple two cells of that side. At origin one all eight touched cells are **unchanged**. At origin two all eight are **changed**.

Use the [LXI signed projection](campaign61_waves_field.md#two-different-payments). In each cell of length $m$ take the odd subspace for reversal, remove the slope $t_i=2i+1-m$ for $0≤i<m$, then remove the eight projected angular rows over the band. Denote the two orthogonal projections by $M_1,M_2$, extending by zero outside each domain. Their kernels allow arbitrary even parts. The differences
$$
 x_i-x_{m-1-i}
$$
in a kernel vector are a multiple of $t_i$ plus, on the touched cells, a combination of the two raw antisymmetrized mask rows, whose coefficients are shared across the corresponding cell pair. This follows by adding the slope back into the projected masks. On **each** cell the two raw masks have the three marked positions $3k,4k,6k$ on the left or $2k,3k,6k$ on the right, counting from one, $k=87$. The coefficients on the left have form $(u+v,-u,-v)$ and those on the right $(-u-v,u,v)$. Their reflected positions have opposite coefficients. Hence a nonzero combination requires at least two reflection pairs on each cell. A slope cannot cancel these sparse vectors.

### Linear measurements

The two signed row spaces share exactly the old signed directions on unchanged cells at origin one. To see the only possible obstruction, take a vector odd at both origins. Inside an overlapping changed cell its entries are periodic under the composition of the two reflections. On noncentral cells one length differs by one, so the common interior is constant and oddness forces zero. On central cells the shift gives period two. On the full old cell, entries with indices $i$ and $i+2$, $0≤i≤m-3$, are equal by the two reflections. Oddness makes the two values opposite. Orthogonality to the old slope kills this alternating vector. These arguments use only interior reflections, so a change of cell membership at an end cannot restore any missing dimension.

The common rank is $645112-2472-8=642632$. Each separate rank is 686,272 and the joint rank is 729,912. This gives both linear prices by subtraction. A basis of the missing quotient supplies the readings. Conversely along the all-zero transcript the acquired functionals together with the prior rows must span every target row.

### Point purchases on the changed cells

It suffices for a lower bound to follow the same all-zero transcript. A point at the new outer edge is compulsory, as are all old midpoints of changed cells. Each is a prior null direction visible at the new origin. At least one point from each old reflection pair of changed cells must be queried. Otherwise the **sum** of those two coordinate vectors is hidden at the old origin and visible at the new one. The new reflection does not pair them and at least one belongs to a nonmidpoint of its new cell. At a joining seam the two points could be in different cells. No nonzero odd part supported on two points before antisymmetrization can be lost to a dense slope or the two-cell masks described above.

After these compulsory purchases, any unqueried variation in the prior kernel that also belongs to the new kernel must vanish on the changed cells. Here is the local argument.

1. In one old changed cell at least $\lfloor m/2\rfloor$ of the entries are zero. On its common interior use the two kernel equations at reflected positions. Write $a$ for the old reflection constant ($m-1$ in old coordinates), $a+δ$ for the new, with $|δ|=1$ or 2. Subtract the old equation at $i$ from the new equation at $i+δ$, which has the very same reflected point $a-i$. For all $i,i+δ$ in the old cell both equations used here are defined. This gives
   $$
      x_{i+δ}-x_i=(b'-b)(2i-a)+b'δ+\text{mask terms},
   $$
   where $b,b'$ are the two slopes. Only the central cells can have mask terms, at at most six steps per cell since just origin two is touched.
2. A nonzero affine increment makes the values on each uninterrupted progression a nonconstant polynomial of degree at most two. Deleting the exceptional steps leaves at most $|δ|+6$ progressions. They cannot supply the required number of zeros, at least 260. Thus $b=b'=0$. In a noncentral cell the old differences are now zero and every pair has a queried endpoint.
3. For an old origin-one central changed cell the old differences likewise vanish. In the reverse direction a nonzero old mask combination would force a nonzero difference on an interior pair in the left half, at $4k$ if $u≠0$, otherwise at $3k$. One endpoint is queried and the other would be nonzero. Reflection in the new cell would equate that entry to a position two places from its old partner. This is interior and belongs to no old mask pair, hence is zero. This last assertion uses the literal mask supports at $k=87$, where no two support positions are two apart. This proves vanishing in both directions.

Consequently every scalar freedom remaining on the changed cells **must** be determined by the later purchases. With just one point per old pair and every midpoint, the differences can still realize arbitrary slopes on all 168 cells and, when origin two was first, eight angular coefficients. Those parameters are independent. One extra purchase per scalar is necessary. For sufficiency, complete a pair away from the masks in each cell, fixing its slope. If the old masks are present, complete two more on the left cell of each touched side at $4k$ and $3k$. The three differences with the off-mask pair at position four have coefficient rows $(-515,0,0),(173,-1,0),(-1,1,1)$, with nonzero determinant. These choices determine the entire field on the changed cells. The bill including the new edge point before the eight optional coefficients is $43808+80+168+1=44057$.

### Point purchases on unchanged cells

Starting at origin two the target on unchanged cells is already determined by further projection. Starting at origin one the eight omitted mask coefficients have to be recovered on the four coupled sides. In each pair of cells a measurement of one endpoint alone can always be matched by the arbitrary even component. A complete pair supplies one difference. Two differences cannot recover two mask coefficients while leaving even one unconstrained slope in those equations. Each has a nonzero slope entry, and the mask coefficients must be unique modulo the span of the slope columns. Three complete pairs on the left cell suffice by the same determinant. This costs $4·6=24$. Changed and unchanged supports are disjoint at both dates, so their purchases add. This proves the claimed directional prices.

## Three different forms of retention

* For point inputs bought from scratch all nonmidpoints are necessary and sufficient by the single-coordinate test. One origin omits its 240 midpoints. The union needs every coordinate except the 160 common midpoints.
* Endpoint interpolation needs the first and last 30 labels of each arc. Translating each of the resulting 89 disjoint runs by one adds 89 purchases.
* For fitted lines, the two old moments in each cell can be taken as the sum and the absolute-label weighted sum. The second list is obtained from the first using the 89 distinct labels crossing arc ends. Conversely the two lists determine each crossing value. A changed cell with one edit gives it by subtraction, and a cell with two edits gives both by the nonsingular two-moment system. These 89 coordinates are independent modulo the old affine rows since each cell retains a long interior. Finally the two sets of eight angular rows have disjoint cell supports. Each set stays independent modulo affine rows and the seam coordinates, as seen at the reflected interior support sites. The combined rank is $5280+89+16=5385$.

This gives a return test for [one marked contraction](campaign62_movement_mark.md). A small number of extra linear summaries can settle the quotient after an observation changes, while an actual mark may have to resolve nuisance coordinates too. Here the sharp six-point lower bound would be missed by charging the two mask summaries as if they were physical labels. Conversely the three selected pair differences exhibit a realizable marking. Testing the virtual intersection there should include the corresponding proof of realizability.
