# Mid-LIV assessment · Who knows the centre?

[Scope](campaign54_compression.md) · [Try the spiral](campaign54_compression.html) · [Python reconstruction](liv_pilot/shells.py) · [Centre disclosures](liv_pilot/shells.cpp) · [Evidence](../artifacts/campaign54_pilot/shells.json) · [Independent checks](../test_geometric_pilot.py)

**The centre can be almost as valuable as the angle.** On a full square lattice a shared centre and positive radius $r$ need $8r$ angular names. If only the receiver has the centre, the exact number becomes $(2r+1)^2$. Requiring indices to advance along the spiral changes that answer. Even on a straight side there is still a quadratic cost.

Use the proposed east-first, anticlockwise square spiral. Write $p_i=S(i-1)$, so $p_1=(0,0)$. Throughout, radius means $\|p_j-p_i\|_\infty$, measured **in the original embedding**. The square at radius zero needs no supplement. An index $i>1$ is in absolute ring $\lfloor(\operatorname{isqrt}(i-1)+1)/2\rfloor$. From one ring to the next start the side at $(r,1-r)$ and generate the other three by quarter turns. The tests construct the same positions by walking the prescribed run lengths.

## The communication contract

The receiver knows the centre label $i$ and radius $r$. A sender knows the destination $j$ and whatever additional information the experiment specifies. Require exact recovery of $j$. For any one sender context make a graph on the possible destinations. Two destinations conflict if there is at least one receiver context that allows both. The least alphabet size is the chromatic number. Each conflict must have different names, and a proper colouring permits direct lookup on each possible list. This is the classical [zero-error side information problem](https://scl.ece.ucsb.edu/sites/default/files/publications/c03_3_0.pdf#page=1) and the graph behind the [digit sender](campaign54_sender.md).

These are fixed alphabet sizes. Take ceiling binary logarithms for the fixed-width forward message. The radius is provided in this experiment. Transmitting it, selecting a rule and computing a hint are separate costs. The two sides of an ordinary sequential codec usually both know the centre. The restricted experiment models a separate reader or a site restarting from partial state. If only the output block matters, two records giving the same output may still require different [future behaviour](campaign54_frames.md). Apply the graph to the actual legal candidates and the required distinction.

## Full lattice and partial disclosure

Write $L=2r$, $m=L+1$. Two destinations have a common centre exactly when their distance is at most $L$. Necessity is the triangle inequality. Place the centre's first coordinate $r$ units from the first point towards the second, and its second coordinate $r$ units from the second point towards the first. Ties allow either sign. This works over the integers. An $m$ by $m$ box is a clique, and the two coordinates modulo $m$ attain the bound. The same proof applies inside a finite board containing such a box and all centres used in the proof.

### A whole price curve

Let the receiver disclose which part $H$ of a public partition contains its **vertical coordinate modulo $L$**. Assume every integer centre is possible. For a part of size $t$ the least forward alphabet has size
$$
     B(t)=(t+1)(L+1)+2(L-t)=8r+(2r-1)(t-1).
$$
Hence $a$ nonempty feedback choices in this model give the best worst-case alphabet $B(\lceil L/a\rceil)$ for $1\le a\le L$. Use a balanced partition. The feedback message itself costs $\lceil\log_2 a\rceil$ fixed bits. This is a result for the specified residue observation.

A row at height $y$ can be the top or bottom of a square precisely when $y-r\bmod L\in H$. Order all such rows along the integer line. A shell sees $t+1$ consecutive such rows, including both ends. Colour those rows by their order modulo $t+1$, and the horizontal coordinate by its residue modulo $L+1$. On the other rows send the row residue and the parity of $\lfloor x/L\rfloor$ to separate the two sides. Use disjoint palettes. This needs the stated number of names.

For the matching clique take a horizontal interval of $L+1$ points and $L+1$ consecutive rows beginning at a possible bottom row. On every possible top or bottom row take the whole interval. On every other row take just its endpoints. Two points from the latter rows share the original square. If one lies on a possible top or bottom row, use it as an extreme in the vertical direction and put the other on a vertical side. Choose both signs towards the companion coordinate. Either vertical sign has the same allowed centre residue. This works for every pair. The [checks](liv_pilot/shells.py) include 6,372 actual shells at radii one through five with every nonempty $H$. The [other construction](../test_geometric_pilot.py) verifies the lower clique directly through four.

### Ordered indices on a straight side

Even when $i\le j$ is compulsory the receiver may need much more than the size of one list. Consider centres $(a,b)$ with $a>|b|+2r$, far from either turn on the right-hand side. Every possible centre in that region is allowed and the radius is shared. In local coordinates the later destinations on its shell are

* $x=r$ with all $-r\le y\le r$,
* $1\le x<r$ with $y=\pm r$,
* $(0,r)$.

All $4r$ points are legal. For equal absolute ring the order ascends the right side. The exact alphabet when the centre is hidden is
$$
                           M=r(2r+1)+1.
$$
Send $(2r+1)x+y\bmod M$ using **absolute** coordinates. For a horizontal difference strictly between zero and $r$, the positive difference before reduction lies between 1 and $M-2$. At horizontal difference $r$ the left point must be the top point. The vertical difference is nonpositive, giving a result between 1 and $M-1$. Points in the same column have different heights within $2r$.

For a lower bound take $X=5r+1$. Fill the rectangle with $X\le x<X+r$ and $-r\le y\le r$, and add $(X+r,-r)$. For two points $p,q$ with $p_x\le q_x$ take $a=q_x-r$ and $b=p_y\pm r$ towards $q_y$, choosing the minus sign on a tie. Then $a>|b|+2r$. If $p_x=a$, the special last point ensures $p$ is on top. Thus both points are legal on the same forward shell. This gives a clique of size $M$. The test checks every pair through radius twelve. In particular for $r\ge4$ even this one region can force **more** than the $8r$ names of an unrestricted ring with public centre.

If the feedback can depend **only on $a$**, exactly $r$ feedback labels suffice to bring the forward alphabet down to $4r$. For necessity, if two different columns at distance less than $r$ share a label, take both corresponding rightmost columns of destinations and in each keep all $2r+1$ heights from $-r$ to $r$. The preceding common-centre construction works using only those two centre columns, chosen sufficiently far right. This forces $4r+2$ names. For sufficiency disclose $h=a\bmod r$. If $x\not\equiv h\bmod r$ send the column residue and parity of $\lfloor y/(2r)\rfloor$. On the two remaining columns send
$$
      (2r+1)(x-h)/r+y \pmod{2r+2}.
$$
The two columns differ by $r$ and the left point is on top, so their codes are disjoint. Together these use $2(r-1)+2r+2=4r$ names. These formulas leave the global ordered problem across turns open.

## A finite spiral with no radius at the sender

Allow all ordered pairs of distinct positions in the prefix of length $n$, including backward movement. The receiver has the radius as before. If the sender knows only the destination, **the graph is complete with at most one edge missing**. For $n\ge2$ its chromatic number is $n$, except in the following intervals, when it is $n-1$.
$$
          (2a+1)^2+a+1\le n\le(2a+1)^2+3a+1,
                       \qquad a=0,1,\ldots
$$
The sole possible shared name in such an interval belongs to the points $(-a,0)$ and $(a+1,0)$. This is an exact statement for every prefix. At $n=32$ the labels are **19 and 28**.

Here is a proof using lattice squares. For two distinct points at maximum coordinate gap $D$, take $r=\lceil D/2\rceil$. Use one point as an extreme on a longest axis and the other as an extreme on the transverse axis. On the longest axis both assignments give a position between the points. On the other axis, with at least $2r$ available positions, one can always go $r$ from one endpoint towards the other and stay in the available interval. Indeed if the endpoints are $u\le v$ in $0,\ldots,s-1$ and neither $u+r$ nor $v-r$ fits then $s-r\le u\le v<r$, impossible for $s\ge2r$. In a full square of side $s$ this proves completeness since $D\le s-1$.

After a full square the spiral first extends one column to form a rectangle and then extends one row to the next full square, up to rotation. Use coordinates $0,\ldots,s-1$ on both axes with the new column at $s$ filled upwards from zero. The new row at $s$ then fills from the right.

1. For a pair in the added column put the centre inward by $r$ and choose the other coordinate between the heights within $r$ of both. For one old and one new point, if the height gap is longest, put the horizontal coordinate at $s-r$ and make the old point an extreme along the height. If the horizontal gap is longest and at least two, either extreme choice gives a centre in the old horizontal interval. At horizontal gap one put the centre at $s-1$ and use a height one away from the old height towards the new one. On a tie use either available direction.
2. The only possible failure of the transverse choice occurs at $D=s=2a+1$ and both heights equal to $a$. This includes the initial single-point square. No available height reaches distance $a+1$ from the midpoint, and equality of the two horizontal distances is impossible at odd gap. The pair appears on adding position $a+1$ of the new column.
3. For pairs involving the new row repeat the column argument with axes exchanged. The transverse interval now has $s+1$ points so the choice always exists. The old exceptional pair acquires a common centre on this row as soon as the horizontal position $a+1$ is reached, since the permissible positions there are just $a,a+1$. This happens at $n=s^2+3a+2$. On the specified spiral odd squares have precisely the orientation stated above.

The [literal enumeration](../artifacts/campaign54_pilot/shells.json) adds each new position both as a possible centre and as a possible target through length 256.


## What happens on the proposed 32 positions?

Entries are exact numbers of names sufficient for all centres under the indicated rule. The public column uses the largest actual list. The hidden column supplies the radius to the sender unless stated. In a sorted tuple a new index must be at least the preceding one. Between blocks this restriction is released. The fifth radius is the last possible one. In either model a repeated index is already determined at radius zero.

| Radius | Across blocks, public | Across blocks, hidden | In a sorted tuple, public | In a sorted tuple, hidden |
| --- | ---: | ---: | ---: | ---: |
| 1 | 8 | 9 | 8 | 8 |
| 2 | 16 | 23 | 16 | 16 |
| 3 | 11 | 17 | 11 | 15 |
| 4 | 11 | 15 | 11 | 12 |
| 5 | 10 | 10 | 7 | 7 |
| Sender lacks both centre and radius in the hidden columns | 16 | 31 | 16 | 18 |

Each hidden entry has both a clique and a colouring in the [archive](../artifacts/campaign54_pilot/shells.json). A missing physical name in a context has colour $-1$. The last row unions the conflicts before colouring. At radii three and four the two public sizes are identical even though different numbers of names are needed with a hidden centre.

The data also test a restricted linear readout. Use the five digits of $j-1$ and send binary linear functions of those digits. At each of radii one through four in the unrestricted case, the differences under XOR of conflicting pairs cover **all 31 nonzero vectors**. Thus every such readout must have rank five. At radius five, sending the low four digits suffices, and the ten-name obstruction forces at least four bits. This is a linear-measurement price. Translating it into a tensor wire price would require specifying the tensor, parties, ring and allowed maps.

## One centre bit, three different optima

Return to unrestricted movement. The radius is public. Allow one bit from the receiver computed from the centre alone, using the **same function at every radius**. After that disclosure the forward table may depend on the bit and radius. Require the optimal worst forward size at every radius, charged separately. Write $c_0,\ldots,c_4$ for the digits of $i-1$, low to high, and $P_a$ for the parity selected by mask $a$. Count a bit and its complement once.

* To match just the **binary widths** $3,4,4,4,4$, the unique affine choice is $c_0\oplus c_4$. There is an explicit colouring for every bit and radius and a clique refusal at radius one or two for each of the other 31 masks, including zero. With this choice at radius three one part contains a twelve-clique, so eleven names are impossible.
* To match the **alphabet sizes** $8,16,11,11,10$, exactly **20,356** disclosure functions work. Allow free binary linear combinations and count Boolean AND gates. Exactly one successful function uses one gate,
$$
                   P_{11}\oplus(P_6\cdot P_{26}).
$$
Indeed any circuit with one multiplication has this form with some three linear functions after constants are absorbed. The enumeration covers 4,960 distinct nonlinear functions of that form. All five digits are essential for the winner. It takes four adaptive reads on every centre. Read $c_0,c_1,c_2$ and then either $c_3$ or $c_4$ according as $c_1=c_2$ or not.
* To minimize the **digits read adaptively** for exact alphabet sizes, the unique winner both for worst case and uniform mean is
$$
          \begin{cases}
          1-c_3 & c_4=1,\ c_2=0,\\
          c_0 & \text{otherwise}.
          \end{cases}
$$
Read $c_2$ first. If it is one, read $c_0$ and stop. Otherwise read $c_4$ and the appropriate last digit. This takes at most three reads and exactly 80 reads summed over 32 centres. It has degree three over the binary field, and two multiplications suffice. Only two feasible functions use at most four **fixed** digits. Each needs all four of its fixed digits.

For two clients sharing one installed function, charge $g$ per multiplication in the circuit client and $a$ per mean adaptive read in the second client. The joint minimum is
$$
                  \min(g+4a,\ 2g+\tfrac52a)
$$
for nonnegative prices. The separate lower bounds and explicit implementations prove it. The communication charge of one feedback bit is additional for either rule. If an ordinary sequential decoder already has the centre, there is no need to buy such a hint. In the restricted setting a one-bit reduction in forward width does not by itself repay a fresh one-bit hint plus computation.

### How the finite minimum was certified

[Exhaustive search](liv_pilot/shells.cpp) · [Independent table checks](../test_geometric_pilot.py)

Fix the bit at label one to zero. Assign each remaining centre in turn to one of two parts. On each side and at each radius add all pair conflicts of the new list. A failed colouring remains impossible after adding further centres. Radius five already has an unconditional ten-colouring. The search thus covers $2^{31}$ normalized assignments.

For colour budget $k$ first reject a $(k+1)$-clique. A vertex of degree less than $k$ can be put back last. A universal vertex consumes a whole colour. If one open neighbourhood is contained in another, the former vertex can copy the latter's colour. Otherwise choose a nonadjacent pair. Giving them the same colour contracts the pair, while requiring different colours inserts an edge. If their common neighbours contain a $(k-1)$-clique the second branch is impossible. These reductions preserve feasibility and exhaust the choices. Every prefix count and first rejection total is saved. A second traversal postponing all colouring tests until after the clique filters leaves 377,981 candidates and produces exactly the same 20,356 masks. Permuting the order of the centres also reproduced the sorted list. The included replay uses the prefix traversal.

For each successful mask, on a subcube where the feedback is constant stop for free. Otherwise try every unread digit and recurse on the two subcubes. Minimize one plus the larger child depth for worst reads, and the size of the subcube plus both child totals for the sum. The two objectives are minimized independently. The [archive](../artifacts/campaign54_pilot/shells.json) retains their joint histogram, a digest of the complete mask sequence and explicit forward colourings for the three displayed rules. The decoder tests use a second construction of the physical spiral and check every allowed list.
