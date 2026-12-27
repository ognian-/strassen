# Campaign LIV · A common integral basis on every square shell

[Ordered board](campaign54_rings.md) · [Distant turn](campaign54_corners.md) · [Public lists](campaign54_wirelists.md) · [Checker](fiftyfour/shellbasis.py) · [Evidence](../artifacts/campaign54/shellbasis.json) · [Independent matrices](../test_composition54_shellbasis.py)

**On the radius-12 board at jump four, one public name per destination needs at least 38 names. A common integer encoder needs exactly 32 coordinates and can write only two of them per destination.** These coordinates carry arbitrary integer superpositions on the receiver's list. A known missing coordinate raises the dimension to 33. At that price, with two writes, one lost coordinate can force the receiver to consult all 32 survivors to recover a single coefficient.

This deduction came from asking whether the [turn obstruction](campaign54_corners.md) still works for the [integral channel](campaign54_wirelists.md). The obstruction applies to the single-name restriction. The two-write construction works even on all translates of a full square boundary. No claim about compressed file length follows.

## Channel and exact dimension

Fix the first $(2R+1)^2$ addresses on the square spiral and a **public** jump $1\le r\le 2R$. Only the reader is told the earlier centre $c$. Its list $F_c$ consists of later destinations at Chebyshev distance exactly $r$. The sender has one matrix $A$ over $\mathbb Z$, independent of $c$, with one column per destination. For a known set $E$ of erased output coordinates, require an integral matrix $B_{c,E}$ with
$$
                   B_{c,E}A_{E^c,F_c}=I.
$$
Thus the same encoder must preserve every integer coefficient on each list. The public jump distinguishes this task from the suffix menus in which only the reader receives the radius word. The sender receives no erasure location. Count transmitted coordinates, nonzeros in one column and nonzeros in a single decoding row separately.

**Theorem.** With no erasure the least dimension is
$$
                k=\begin{cases}
                   8r& r\le R,\\
                   4R+1& R<r\le 2R.
                   \end{cases}
$$
In each case there is a common encoder using at most two nonzeros per column. Both the encoder and the list inverses can use entries in $\{0,1,-1\}$. With a single nonzero per column the least dimension is exactly the [ordered colouring price](campaign54_rings.md), since no two columns in one list can use the same coordinate, and unit vectors realize every colouring.

**Largest receiver.** For $r\le R$, the origin sees the complete shell of $8r$ destinations. For $r>R$, each list lies on at most one horizontal and one vertical line of the board. The union of two such lines has $4R+1$ points. Take $c=(r-R,r-R)$. Every point on $x=-R$ or $y=-R$ has distance $r$ from $c$. When $r<2R$ these points are on a later ring. At $r=2R$ the first corner $(R,R)$ precedes both opposite sides in the spiral order. This proves both lower bounds by ordinary rank.

**The cross when $r>R$.** Take two disjoint copies of the $2R+1$ possible coordinate values. Send the difference between the vertex for $y$ on the second copy and that for $x$ on the first. Omit one fixed ground coordinate. A full cross forms two stars joined along their common edge, a tree on $4R+2$ vertices. Every sublist is therefore decodable by signed cuts. The same cut argument will apply to the next construction.

## A spanning tree on every translated shell

Let $m=2r+1$. Use the following $8r+1$ vertices, including one ground vertex $0$.

* For each residue $i$ modulo $m$, two vertices $U_{i,0},U_{i,1}$.
* For each $1\le j\le m-2$, two vertices $V_{0,j},V_{1,j}$.

For the destination $(x,y)$ take $i=x\bmod m$, $j=y\bmod m$ and $a=\lfloor x/(2r)\rfloor\bmod 2$. Send the displayed column, writing vertices for their coordinate vectors and dropping the ground entry.
$$
 A(x,y)=
 \begin{cases}
 U_{i,0}-e_0 & j=0,\\
 U_{i,1}-U_{i,0} & j=m-1,\\
 V_{a,j}-U_{i,j\bmod 2}&1\le j\le m-2 .
 \end{cases}
$$
Here $e_0$ denotes the coordinate of the ground vertex before deletion. The following inversion works for **any translate** of the whole boundary, independent of spiral order.

1. For a fixed $x$, the $U$ rows in its residue record the two-dimensional column $f(j)$ given by $e_0$ at zero, $e_1-e_0$ at $m-1$, and $-e_{j\bmod2}$ otherwise, with $e_0,e_1$ now the two unit vectors of this local pair. Any cyclically adjacent pair has determinant $\pm1$. The $m$ horizontal positions have distinct residues $i$. For each interior $x$ only the top and bottom points contribute to this pair of rows. Their $y$ values differ by $2r=m-1$, so recover both coefficients.
2. Subtract the contributions of all these recovered points from the entire message. The two remaining vertical sides have $x$ values differing by $2r$, hence opposite values of $a$. On each side the $m$ values of $j$ all occur once. The $V$ rows now give every coefficient with $1\le j\le m-2$ separately on each side.
3. Subtract those coefficients. Each of the two remaining $U$ pairs separates its residues zero and $m-1$ by the same unit determinant test.

The full shell has $8r$ independent edge columns on $8r+1$ vertices. Any undirected cycle, including parallel edges, would give a signed dependence. Hence the edges form a spanning tree. On a smaller list they form a forest. To recover a coefficient cut its edge, sum the received entries on a component away from the ground and choose the sign of the edge crossing that cut. This proves the claimed unit coefficients in the inverse, independently of intermediate subtractions. On $n$ independent boards with the same $R,r$, taking products of the columns and of their left inverses attains $k^n$, forced by the product of largest lists.

### Higher dimensions

Take positive integer radii $r_i$ on independent axes, widths $m_i=2r_i+1$ and the lattice points on any translated boundary of their box. The least common integral dimension is its cardinality
$$
                    \prod_i m_i-\prod_i(m_i-2).
$$
A column needs at most $d$ nonzeros in $d$ dimensions. In one dimension send the unit vector indexed by $\lfloor x/(2r_1)\rfloor\bmod 2$. For the induction let $x$ denote the first $d-1$ coordinates, $j$ the last residue, and $C(x)$ the earlier encoder. Use
$$
         e_{x\bmod m}\otimes f(j)\ \oplus\ g(j)\otimes C(x),
$$
where the first index uses the respective widths of the first $d-1$ axes. The vector $g(j)$ is the unit vector indexed by $1\le j\le m_d-2$ and is zero for the two exceptional residues. Use the preceding $f$ for width $m_d$. If $P,Q$ are the products of the full and interior widths on the earlier axes, the size is $2P+(m_d-2)(P-Q)$ as required. At the two exceptional residues only the first summand is present. Else it contributes one nonzero beyond the recursive cost.

For each interior $x$ recover its two endpoint values from the first summand. After subtraction the second summand decodes the earlier box boundary independently at each nonexceptional $j$. For any boundary $x$ the last coordinate ranges over all residues, so the two exceptional positions now follow from $f$. This proves the induction. No spanning-tree assertion in dimension above two is needed.

## When the channel itself loses coordinates

For up to $t$ known erasures let $N$ denote the least dimension. On either square model the exact answers are

| $t$ | Least $N$ | Construction |
| ---: | --- | --- |
| 0 | $k$ | Grounded incidence |
| 1 | $k+1$ | Keep every vertex including the ground |
| 2 | $k+b$ for the least $b$ with $k+b\le2^b-1$ | Distinct nonzero binary check columns |
| 3 | $k+b$ for the least $b$ with $k+b\le2^{b-1}$ | Distinct odd-weight binary check columns |

For one erasure, rank gives necessity and the zero sum of all incidence rows restores the missing value. The last two assertions allow unrestricted column support. In fact they apply to *any* integral channel attaining its largest list size $k$ without loss.

For necessity restrict to that list and reduce modulo two. The code has dimension $k$ because the integral inverses reduce as well. Choose $b=N-k$ independent binary parity checks spanning its annihilator. Every set of up to $t$ check columns must be independent, since otherwise a nonzero codeword could vanish on the surviving coordinates. For $t=2$ this requires distinct nonzero columns. For $t=3$ the set $S$ of columns must be disjoint from $s+S$ for each $s\in S$, giving the second bound.

For sufficiency choose the indicated check columns with the last $b$ equal to the unit vectors. In the triple case the sum of two odd-weight columns has even weight, so any three distinct columns are independent modulo two. Write the matrix as $[P\ I]$ over the integers and send $(z,-Pz)$ for the original $k$ coordinates $z$. For any $q\le t$ missing columns choose $q$ check rows giving an odd minor. This minor is a unit. The only case needing care is size three. Border a binary $3$ by $3$ matrix $D$ by a first row and column of ones, using the block $1-2D$ in the interior with entrywise subtraction. Row subtraction gives determinant of magnitude $8|\det D|$, and the product of row lengths bounds it by 16. Thus an odd determinant has magnitude one. Solving these check rows over the integers restores the erased coordinates. On the square encoders the additional rows still use only $0,\pm1$, since each old column was a grounded difference.

## The cost of reading one answer after one loss

Fix the minimum dimension $k+1$ and one known loss. **With at most two nonzeros per column, the least worst number of surviving coordinates needed to recover an individual coefficient is $k$.** On a largest list reduce any such encoder modulo two. Each column must have two odd entries, since a column with fewer could be erased. The $k$ independent binary edges on $k+1$ vertices form a tree. Erase a leaf vertex. The unique binary reading for its incident edge is the sum of all remaining vertices, since each other edge contributes twice. The integer reading must therefore use all $k$. The incidence construction achieves this price.

For comparison, allow arbitrary column support on just one full list, with $k\ge2$. The sharp worst number of reads becomes
$$
                \left\lceil(k+1)/2\right\rceil+[k\text{ odd}].
$$
All $k$-row minors are units, so by signing the transmitted coordinates one can make their single relation the sum of all rows. For each desired coefficient the reading vector is unique up to adding a constant. When row $i$ is lost, subtract its entry everywhere. The worst cost for this coefficient is therefore $k+1$ minus the smallest multiplicity among distinct values of its reading. There are at least two values. When $k+1=2h$ even, attaining $h$ for every coefficient would require exactly two values of multiplicity $h$ each. Ground one common row at zero. Every remaining reading row would have sum divisible by $h$. Adding all columns into one would force the determinant of this inverse to be divisible by $h>1$, which is impossible.

For attainment let $S$ be the first $\lfloor k/2\rfloor$ of the $k$ nonground rows, choose $i_0\in S$ and $j_0$ outside. Use as the rows of a matrix $B$ the indicator of $S$, those of $S\cup\{j\}$ for every outside $j$, and those of $(S\setminus\{i\})\cup\{j_0\}$ for $i\in S\setminus\{i_0\}$. Subtractions recover each outside unit, each inside unit except $i_0$ and finally that unit from the original sum. So $B$ is unimodular. Encode by $B^{-1}$ and append the negative of the sum of its rows. Each reading or its complement now has the required size. This also works simultaneously whenever the receiver lists admit a $k$-colouring, by filling absent colours with zero before encoding. Whether this read price can be attained jointly on the radius-12, jump-four example remains open here.

## Checks and transfer

The [archived replay](../artifacts/campaign54/shellbasis.json) checks 156 board and jump pairs through $R=12$. It constructs signed cut inverses on **44,564** nonempty lists and multiplies out every row for **589,680** coefficient recoveries. For $(12,4)$ the 621 lists have 7,728 requested coefficients. In this construction the largest clean reading uses 23 coordinates. This is an upper bound for the clean read problem. The erasure dimensions at that jump are 33, 38 and 39 respectively. The one-list comparison at 33 coordinates costs 17 reads, against 32 at two writes.

The replay also checks translated box matrices through dimension five, parity-check independence for pairs and triples through $k=96$ on the displayed sample and the balanced reading construction on $2\le k\le96$. [Independent tests](../test_composition54_shellbasis.py) construct small spiral lists by unit steps, compare all largest-list counts with the earlier census, use exact determinants on boxes and repair actual erasures on small matrices.

Run `python -B -m composition.campaign54 shellbasis` and `python -B -m unittest test_composition54_shellbasis` at the repository root. This is an additional mathematical consequence of the two earlier measurements. It uses no held-out file data. The current model gives the jump to both sides, allows a different matrix per public jump and charges neither evaluation nor the address of a coordinate. Charging those resources or hiding the jump at the sender gives different experiments.
