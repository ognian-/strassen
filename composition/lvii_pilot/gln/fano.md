# Projective planes separate two slots from three

[Observation contract](menus.md) · [Slot and norm proof](norms.md) · [Arithmetic checks](fano.py) · [Record](../../../artifacts/campaign57_pilot/gln_fano.json)

There are two distinct effects at the first prime where the plane formula can fail. The Fano plane improves the price at the same rank and distribution of slots. Over the field of three elements, the improvement at the first possible rank actually requires more slots.

Here and below **price** means the smallest number of options for a disjoint second reading, with the first reading fixed and unmarked. In particular these are global character data from a cofinite split set. A procedure using overlaps might pay less. Write $C_p^r$ for an elementary abelian group of order $p^r$.

| Galois group | Input ranks | Maximum failures forced against any menu | Price |
|---|---|---:|---:|
| $C_2^2\times C_3^2$ | $8,8$ | 18 | 19 |
| $C_2^3\times C_3^2$ | $8,8$ or $7,9$ | 19 | 20 |
| $C_2^3\times C_3^2$ | $6,10$ | 18 | 19 |
| $C_3^3\times C_5^2$ | $16,17$ | 36 | 37 |
| $C_3^3\times C_5^2$ | $13,10,10$ | 37 | 38 |

These statements hold whenever the indicated group acts as in [the character model](menus.md#statement). There is no assumption of a general higher-rank tensor transfer. The number of slots is the number of independently conjugated lists. The count of characters within all slots is $S$.

## How many rows does a projective plane require?

Let the only two noncyclic Sylow subgroups be at $p<q$. Suppose the rank at $p$ is at least three. Use $A$ for the largest rank and $K=S-A$. Put
\[
  t=p+1,\qquad N=p^2+p+1,\qquad B=N+t(q+1).
\]
Say excess $t$ is feasible if every menu of $S+t$ rows admits one input causing all of them to fail. The [forest and averaging argument](norms.md#how-far-does-the-plane-argument-extend) gives the necessary conditions
\[
                  B\le S+t,\qquad B\le 2(K+t).
\]
Indeed for two primes both minimum inactive counts must be at least $t+\delta$ after elimination. On the $p$ side averaging demands at least $p(t+\delta)+1=N+p\delta$ labels. On the $q$ side the pencil demands at least $t(q+1)$ if the minimum is at most $q$. For larger minimum averaging suffices. Comparing with the upper bounds on remaining rows proves both inequalities. At $S=B-t$ even one more failure is impossible by the first averaging estimate with $t+1$.

## At $p=2$ both inequalities are sufficient, in every arity

The following signed graph is an integral construction for $B=7+3(q+1)$ failures. Subdivide $AB$ of the complete graph on four vertices $A,B,C,D$ at $E$ and add a single edge to a grounded dummy $O$ from $E$. Use letters locally for vertices and path classes. Subdivide the eight edges as needed. Put opposite signs at each new internal vertex so that consecutive edges along a path have equal classes in the cokernel of the signed incidence matrix.

| Path | $AC$ | $AD$ | $BC$ | $BD$ | $AE$ | $BE$ | $CD$ | $EO$ |
|---|---|---|---|---|---|---|---|---|
| Class | $U$ | $V$ | $X$ | $Y$ | $W$ | $Z$ | $H$ | $R$ |

At the original five vertices impose
\[
 U+V+W,\qquad X+Y+Z,\qquad U+X+H,\qquad V+Y+H,\qquad W-Z+R
\]
as relations. Unit elimination gives a free quotient with basis $U,V,X$ and
\[
 W=-U-V,\quad H=-U-X,\quad Y=U+X-V,\quad
 Z=-U+V-2X,\quad R=2(V-X).
\]

Put one order-two label from the seven projective points of a binary three-space on each path except $H$. Assign the three lines through $R$ the pairs $UV,YZ,XW$. For definiteness give $R$ the binary vector $001$, the pairs $100,101$ and $010,011$ and $110,111$ respectively. Each of the three triples containing $R$ has determinant of magnitude two in the integral quotient. Every transversal of the three pairs has determinant of magnitude one or two. In particular every Fano line supplies three independent classes in odd characteristic.

Place each order-$q$ line of a plane on three paths. Use either row of this table, with $UVH$ for all further lines.

| Assignment | First four triples | Lengths at $q=3$ in the order above | Two colours |
|---|---|---|---|
| Equal | $UVH,UVH,UVH,UVH$ | $5,5,1,1,1,1,4,1$ | $8,8$ |
| Unequal | $VXH,UVH,UXY,UVX$ | $4,4,4,2,1,1,2,1$ | $9,7$ |

Each triple is unimodular. Each path gets one edge per assigned label. At residue characteristic two some order-$q$ line has nonzero norm and its three copies kill the incidence quotient. At every other characteristic the kernel on the binary three-space contains a Fano line. Its three norms kill the quotient. The [integral right inverse argument](norms.md#a-construction-against-any-shorter-menu) now constructs an input defeating any $B$ rows.

Adding the $q-3$ remaining lines increases each of three lengths by an even amount. The two colour differences stay zero and two. In the unequal arrangement $A,B,C,D$ are on the smaller side. The larger side consists of $E$ and internal vertices of degree two after omitting the dummy. The [prefix ordering and packing](norms.md#fitting-any-list-of-slots) applies with $V=B-3$ and $h=\lfloor B/2\rfloor$. Use any spare entries for individual failures. This proves sufficiency and the binary rows of the table.

## At every odd $p$ the first optimum is impossible with two slots

Take $S=B-t$. We prove an obstruction even for the most balanced allocation. Suppose that $B$ failures occur for the menu of independent tags. Applying the forest argument to **either slot** leaves at least $B+p\delta$ rows. Thus $\delta=0$, no marked row was removed, and no row uses two different entries in the same slot. Every row touches one or two variables. There are exactly $N$ rows assigned to $p$ and $t(q+1)$ assigned to $q$.

Every two of the $p$ rows can be included together in a minimum inactive set of size $t$. To see this in arbitrary rank $r\ge3$, project the order-$p$ space onto a three-space along a codimension-three kernel avoiding all $N$ assigned points. Such a kernel exists because a uniformly chosen one meets an expected
\[
                       N\,\frac{p^{r-3}-1}{p^r-1}<1
\]
of them, counting multiplicities. Every projective line in the quotient contains at least $t$ points with multiplicity, since its inverse image is a hyperplane. The average is exactly $t$. Pick a line through the two projected points, allowing coincidence. In characteristic $q$, exclude that line and activate every other row as in the wire bound. The $S$ active rows require $S$ socle generators. Consequently each set of $k$ variables must touch at least $k$ of those rows. Otherwise its contribution uses fewer than $k$ output coordinates and the remaining variables supply at most $S-k$ generators.

Draw a graph on the $S$ variables and one dummy using only the $q$ rows. A singleton row joins its variable to the dummy. There are at least $S-t(q+1)=N-t=p^2$ tree components away from the dummy, counting isolated vertices. Indeed a connected component has at least as many edges as vertices unless it is a tree. A component containing the dummy has at least as many edges as ordinary vertices. Each tree on $k$ variables touches just $k-1$ of the $q$ rows. It must touch at least three of the $p$ rows, or the preceding deletion would leave fewer than $k$ active neighbors. Each $p$ row can touch at most two trees. This forces
\[
                   3p^2\le 2(p^2+p+1),
\]
which fails for $p\ge3$.

## The same count is achieved with sufficiently many slots

Use the $N$ projective points over $\mathbb F_p$. Assign them vectors in $\mathbb F_q^t$ so every line is a basis. Do this greedily, avoiding the spans of earlier points on the $p+1$ incident lines. These are at most $q$ proper subspaces, which cannot cover the full vector space by counting their sizes and their common zero.

Use $t$ groups of $q+1$ rows for the order-$q$ labels. In each group put one copy of each line of an order-$q$ plane. Differences of adjacent row coordinates as columns identify each group of row classes with one basis vector in the incidence quotient. Each of the $N$ order-$p$ rows gets one private column expressing its class by its assigned vector modulo $q$. To obtain entries $0,\pm1$ use the required number of distinct copies of each basis vector. This is a legitimate difference of characters with singleton slots. Each row visits at most one variable in each slot. The norm proof only needs this condition. In characteristic $q$ the order-$p$ norms supply some projective line and thus a basis. In every other characteristic the order-$q$ norms supply all basis vectors. There are $N+tq=B-t$ variables, proving sharpness in this arity.

### Exactly three slots suffice at $p=3$, for every prime $q\ge5$

List the projective points as $(1,i,j)$ in lexicographic order, then $(0,1,j)$ and $(0,0,1)$. Write $a,b,c,d$ for the four standard basis vectors. In that order assign
\[
  a+b,\ c,\ b,\ b-c,\ b+c,\ a+d,\ d,\ a-d,\ c+d,\ a,\ a-b,\ a-c,\ b-d .
\]
The 13 line determinants in dual point order have magnitudes
\[
                 1,1,1,1,1,1,2,1,1,1,2,2,1 .
\]
The coordinate supports have sizes $6,6,5,5$. Thus each nonzero coefficient fits on a different row in its group of $q+1$ copies. Put the 13 private variables in one slot. Alternate the columns joining consecutive copies in the other two slots, reversing the choice of starting slot on two of the four paths. This uses exactly $13,2q,2q$ entries and no row repeats a slot. The obstruction for two slots proves that the least number of slots at this rank threshold is **three**. At $q=5$ this is the last line of the table. The plane construction still forces 36 failures on $16,17$ because its excess is three.

The [signed surface construction](signed_plane.md) determines the first total at which two lists can attain excess $p+1$ for every odd $p<q$. The proof uses the order-two class of a real projective plane alongside this finite one.

The arithmetic witness was found by a short search among signed unit and two-coordinate vectors. Its verification checks every projective line and the actual incidence matrix. No random inference enters the proof. The first graph uses the binary plane to attain the optimum with two slots. The second plane requires a genuine third slot. This gives a direct test of the distinction between local incidence coverage and legal simultaneous assembly.
