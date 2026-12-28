# Campaign LVI · One critical corner changes three classes into 126

[Two rings](campaign55_rayjoins.md) · [Prediction](fiftysix/measurement_protocol.md) · [Panel](fiftysix/raystrip.py) · [Evidence](../artifacts/campaign56/raystrip.json) · [Checks](../test_composition56_raystrip.py)

A polynomial on the labels of a square spiral has three different limitations. At precision 625 a smallest failed sublist never needs more than five entries. The degree of deciding success grows linearly with the number of rings. Moving the cut past northwest can make the number of necessary polynomial choices grow exponentially in **precision**, even with the actual radius marked for assigning those choices.

## The physical strip

Take $H$ consecutive radii starting at five. Each set of east, north, northwest, west and south reports uses the same fixed centre at the origin. East and west as ends of the horizontal diameter and north and south as ends of the vertical diameter already force it. Check the original sites with the [one-based index](liv_pilot/shells.py), then use the LV cut convention
$$
 n=1+4r^2+b_i r,\quad b_i=(-3,-1,0,1,3)_i+8[i<c_r],\quad 0\le c_r\le4.
$$
Only the address changes. Request $x^2y$ as an integral polynomial in $n$ modulo $5^N$, hence $r^3$ at northwest and zero elsewhere. Multiple classes mean one polynomial per class. Assignment may see the marked request, and the receiving polynomial sees just its class and label.

**Exact worst cases.** For $N=4$ and fixed seam, the least class count on any 625 consecutive radii is 3 for cuts 0–2 and 126 for cuts 3–4. For arbitrary seams and length the maximum minimum is **128**. In fact for all $N\ge2$ that last answer is $5^{N-1}+3$.

* On a residue ball where $8r+b$ is a unit the inverse branch of $n$ is polynomial at each finite precision. Start with the known residue and use Newton correction, replacing a unit inverse by a sufficiently high positive power. Different label residues can use independent polynomials. For example $1-(n-a)^{4\cdot 5^{N-1}}$ selects residue $a$.
* For cuts 3–4 the corner reads $n=-3+4(r+1)^2$. When $r=-1\bmod5$, the derivative on labels vanishes modulo five, while $3r^2$ is a unit. Two distinct such radii modulo $5^N$ have label difference strictly more divisible than their target difference. They need $5^{N-1}$ separate classes, all with label residue two and target residue four. A south zero with $r=4\bmod5$ needs another. Constants suffice on the critical classes. On other label residues at most two inverse branches and the zero class suffice.
* For cuts 0–2 the corner reads $1+4r^2$. Two branches at $r=2,3\bmod5$ have label residue two and target residues three and two. Both conflict with all the preceding critical demands and the zero, even when placed on later rings. At precision 625 the only remaining critical case is $r=5z$. Its target is $125z^3$ and label $1+100z^2$. Group $z=1,2\bmod5$ together and $z=3,4\bmod5$ together. Each group admits $125a+5b(n-1)$ by solving two linear equations for $a,b\bmod5$. Use zero at $z=0\bmod5$.
* Across changing seams, the two extra branches at residue two give the lower bound. Realize all cases by blocks of $5^N$ consecutive radii for each cut. At label residue one use at most $5^{N-1}$ constants for the unshifted critical case, two regular branches of the shifted case and the zero. On the other residues the same menu suffices. The panel verifies all 15,625 actual requests at $N=4$ with 128 classes and extracts 128 pairwise incompatible sites.

Thus seven bits suffice and are necessary for the worst fixed-width class address at $N=4$. A constant-cut-zero deployment needs two. A later change of cut requires the sender to retain which corner chart is active and enough radius information to distinguish every critical residue if the polynomial receives only the address and label. In the fixed displaced chart the same obstruction applies even to a receiver given the exact label when multiple radii have that label, although the full lower bound uses polynomial compatibility. A common translation on all labels costs nothing by substitution. Independently translating different sites lies outside this menu.

## Length, smallest failures and highest interactions

Write $h$ for the base-five logarithm of the polynomial image size. In a single residue ball the greedy [Newton pivots](campaign55_rayjoins.md#an-adjacent-ring-compatible-classes-and-a-missing-source) each multiply the remaining basis by a difference divisible by five. At most $N$ informative pivots are possible. At a failed step, those earlier pivots and that step alone still fail, since removing other candidates preserves their minimizing order up to ties. Residue balls are independent. Thus $N+1$ bounds every minimal failure, including when labels coincide. At $N=4$ the first cut-zero five-site failure attains the bound. Displacing the very first ring to cut one permits the two-site failure on the next ring from LV. No Jones witnesses or arithmetic searches are needed for these supplied controls.

For $H\ge25$ the sharp bounds at $N=4$ are
$$
40\le h\le50,\qquad 20H-50\le \text{missing length}\le20H-40.
$$
A residue contributes at most $4+3+2+1=10$, attained with four distinct lifts modulo 25. On fixed seams each residue has a regular branch giving all five lifts. On any seam sequence south supplies all lifts of residues one and three. For $r=1,2\bmod5$ respectively, use northwest if $c_r=0$ and east otherwise. The selected label is $1+4r^2$ or $1+4r^2+5r$, giving residues zero and two. Each next digit has at most two preimages among the five lifts of $r$, so at least three digits occur, contributing at least nine. If residue four occurs anywhere the total reaches at least 42. Avoidance forces cuts 2 or 3 for $r=1\bmod5$, and cut 4 for $r=2\bmod5$. Both preceding selections then have all five digits. Repeating cuts $(0,2,4,2,4)$ attains 40.

The coordinate conductor exponent is $4-h(S)+h(S\setminus i)$. At 25 rings every coordinate ideal vanishes on the fixed and avoidance examples. Changing just the cut at six to zero adds four digits, restoring a full unit ideal at **only north on radius six**. That is the next erasure probe selected by the conductor. The chart bought an entire new residue ball on a single vulnerable site.

For **all** seam sequences the exact multilinear failure indicator has degree between $2\lfloor H/5\rfloor$ and $5H$. In each full block of five keep the corner at $r=2\bmod5$. Every such corner has target residue three, and inside each label residue (two or three) these lie on one regular branch. Keep also the south zeros at $r=4$ or $2\bmod5$ in every block for each used residue respectively. Within a residue failure means some corner and some zero were requested. The product of the two nonempty-set indicators has full degree. Across used residues combine by Boolean OR on disjoint variables, preserving the sum of those degrees. This is a linear lower bound even with a fixed maximum minimal failure. It uses actual distinct sites and keeps the centre fixed.

## The strip as germs

For a fixed cut let the ground ring be $K[[t]]$, with $t$ known. In its product over $h=0,\dots,H-1$ and the five sites substitute
$$
 (x,y)=(t+h)u_i,\qquad n=1+4(t+h)^2+b_i(t+h).
$$
Use the closed algebras $A$ from $x,y$ and $B$ from $n$. Deleting a site drops its coordinate, reducing coefficients takes the **generating maps** to their reductions, and truncation drops terms at $t^M$. Lengths below refer to the images after truncation for $M\ge4$. For intersections use the intersection of those images. An intersection over the full ring need not commute with reduction.

Over $\mathbb Q$ each outer site is distinct at $t=0$ in both projections. For labels, consecutive constant bands are separated because the slope span is at most eight and the next band's first increment is positive. Only the inner five germs interact, retaining the [LV](campaign55_rayjoins.md#formal-restrictions-and-conductors) missing lengths $(6,10,5,11)$ for $A,B,A+B,A\cap B$. In $B$ the conductor exponents are four on the inner five and zero elsewhere.

Over $\mathbb F_5$, for $H\ge5$, remove $L=(5H-25)M$ from every missing length by keeping the first five bands. Every later band repeats one of these. In the 25 remaining coordinates the additional missing lengths are

| Cut | $A$ | $B$ | $A+B$ | $A\cap B$ |
|---|---:|---:|---:|---:|
| 0,1 |14| $10M+18$ |9| $10M+23$ |
| 2,3,4 |14| $10M+18$ |10| $10M+22$ |

At constant spatial position zero the original inner loss is six. At the eight other doubled positions along the axes, two germs meet with contact one. Their loss is one each. Distinct constant positions can be separated by interpolation to any finite order. For labels, equality of a constant and slope is equivalent to equality of $8h+b_i$ and $b_i^2$ in the field. There are 15 distinct germs in groups of sizes $3,5,3,2,2$ by constant. Distinct germs sharing a constant have contact one. The Vandermonde length is 18 and individual conductor exponents on the distinct germs are group size minus one. Any repeated position has zero ideal in the larger coordinate product.

To compute the sum, project label values to the missing spatial data. On the inner five, one new tangent direction is supplied by $b$ by the LV first-order test. On each doubled outer position take the difference between the two corresponding constant label values. The eight edges on five residues have incidence rank four for cuts 0,1 and three otherwise. Values and the inner derivative are independent by polynomial interpolation with prescribed first derivative. This gives the two sum losses, then subtraction gives the intersection column. The [test](../test_composition56_raystrip.py) expands the actual generators and powers independently at $M=5$.

The critical integer corner predicts the need for many conditional choices. The field change tests a converse that fails here. The label germ profiles at cuts 0 and 3 coincide in multiplicities and conductor lengths, while the two physical class counts differ by 123. A transfer that uses just the profile must at least restore the address of the vanishing derivative and the requested target there.
