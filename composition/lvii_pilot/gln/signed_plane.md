# An order-two class controls a measurement construction at two odd primes

[Projective thresholds](fano.md) · [Global observations](menus.md) · [Incidence proof](norms.md) · [Finite checks](signed_plane.py) · [Data](../../../artifacts/campaign57_pilot/gln_signed_plane.json)

The finite projective plane and the **real** projective plane both enter. The finite one restricts how many rows may be invisible together. The real one supplies the signed boundary relations realizing the sharp total with only two slots. Its torsion must be checked even though both primes of the observation problem are odd.

## Statement

Use the [global disjointness rule](menus.md#statement) for a finite abelian group with exactly two noncyclic Sylow subgroups, at odd primes $3\le p<q$, of ranks at least three and at least two respectively. Let $S$ be the sum of the two input ranks. Put
\[
 t=p+1,\qquad N=p^2+p+1,\qquad B=N+t(q+1),\qquad b_0=B+p-2 .
\]
The smallest $S$ at which a two-list input can defeat every installed menu of length $S+t$, with the adversary choosing the input after seeing the menu, is
\[
                       \boxed{S=b_0-t.}
\]
At this total every split with both parts at most $b_0/2$ attains the bound. The minimum over two-list shapes is sharp. The precise threshold for every more uneven split remains open here.

For $p=3,q=5$ this is **34 entries and 38 failures**, achievable with ranks $(19,15),(18,16),(17,17)$ up to order. The [three-slot realization](fano.md) needs just 33 entries for the same excess of four. The excess measures the number of failed choices above the entry count, with one first reading fixed. None of these bounds concerns decoders which may keep ambiguous translates and resolve them by other means.

## Necessity

Assume a simultaneous [tag system](menus.md#the-global-argument) has $b=B+e$ failures, $0\le e\le p-3$, with $S=b-t$ variables. The [projective obstruction](fano.md#at-every-odd-p-the-first-optimum-is-impossible-with-two-slots) handles $p=3$. Take $p\ge5$. Throughout, deleting rows means also restricting the diagonal test columns, leaving the same surviving witnesses over both group rings.

If $k>0$ variables touch at most $k$ rows, remove them and those rows, discarding further rows to reach exactly $k$. The excess is unchanged. The averaging and pencil estimates still require at least $B$ rows. Thus we can assume after this pruning that any nonempty set of variables touches strictly more rows than its size.

In each slot choose a spanning forest on the row edges using two distinct entries of that slot. Let their sizes be $f_1,f_2$ and set $J=f_1+f_2$, $f=\max f_i$. Mark the $f$ rows of a larger forest, calling this set $F$.

**Change coordinates before hiding variables.** In each tree keep its root variable. Replace each child by the signed two-entry expression in its own slot on the parent tree row. This is invertible by unit pivots down the tree. Each forest row now has only its child coordinate on its own slot. Removing the old child without this substitution could leave a root coefficient and invalidate the count.

Hide these $J$ child coordinates temporarily. Draw one edge per row. In each slot put an endpoint at the root of the touched component, except on the slot's own forest rows. This bounds root support from above even when a coefficient cancels. Put missing endpoints at one dummy. A loop at the dummy counts twice toward its degree $d$. Thus $d\ge J$. For any nonempty set of roots take all original variables in their components. Pruning says they touch more rows than variables. Removing at most one forest incidence per nonroot leaves more touched rows than selected roots. Every root therefore has degree at least two, with no component consisting entirely of degree-two roots.

Compress paths through degree-two roots into chains, stopping at the dummy or vertices of degree at least three. With $M$ chains, including dummy loops, degree counting gives
\[
 d+\sum_v(\deg v-2)=2(t+J),\qquad
 M=t+J+\#\{v:\deg v\ge3\}\le 3(t+J)-d\le3t+4f.
\]

For each inactive set $I$ given by a hyperplane at either prime, at least $t$ distinct chains contain **unmarked** inactive rows. To prove this, use the scalar chain ring with the other prime as characteristic and the chosen hyperplane as kernel on the order-prime space. Retain the diagonal test columns outside $I$. Every entry there supplies its full socle, with zero output on $I$.

The $|I\cap F|$ marked inactive rows give unit pivots on the hidden nonroots of their forest, one distinct child each. In each chain consider each interval between consecutive unmarked inactive edges. Its $k$ interior root variables touch at most $k-1$ active rows. They touch no marked edge since each marked edge has a dummy endpoint and can occur only at a chain end. A chain returning to a junction is read as an interval starting there. Solve the marked inactive equations for their pivot variables. These substitutions do not involve the interior variables just identified. Ignoring the other inactive equations gives an upper bound. Each interval's variables contribute to at most $k-1$ output coordinates. The remaining variables each cost at most one generator by the [wire bound](menus.md#the-global-argument). If $D$ chains meet the unmarked inactive set, this gives
\[
            b-|I|\le S-|I\cap F|-(|I\setminus F|-D)=S-|I|+D.
\]
Thus $D\ge t$. The forest charge and the interval charge are independent.

Consequently at least $t(q+1)$ unmarked rows are needed on the $q$ side by the pencil or averaging estimate. At most $T=N+e-f$ unmarked $p$ labels remain. Let $r$ be the rank at $p$ and $h=(p^{r-2}-1)/(p-1)$. A chain carrying $m$ such labels meets at most $m p^{r-2}+h$ hyperplanes. The first point belongs to $p^{r-2}+h$ hyperplanes, and each other point shares at least $h$ with it. Sum the required $t$ chains over all hyperplanes to obtain
\[
 t\big((p+1)p^{r-2}+h\big)\le T p^{r-2}+M h,\qquad
 M\ge t+(p-e+f)(p-1+1/h).
\]
For $e\le p-3$ this exceeds $3t+4f$, since $t+(3+f)(p-1)-(3t+4f)=(p-5)(1+f)\ge0$. This contradiction proves the lower bound on $S$.

## A signed boundary that attains the threshold

Use vertices $0,1,\ldots,t$ and the following oriented edges, writing $ij$ for the direction from $i$ to $j$.

* $a_i=i0$ for $1\le i\le t$.
* $b_i=i(i+1)$ for $1\le i\le3$, $b_4=41$, and $b_i=i(i-1)$ for $i\ge5$.
* $z_i=i(i-2)$ for $3\le i\le t$.

On $0,\ldots,4$ the graph is $K_5$. Take the oriented polygons
\[
 (0,1,3,4,2),\quad (0,1,4),\quad (1,3,2),\quad
 (3,4,0),\quad (4,2,1),\quad (2,0,3).
\]
The five triangles arranged in order $014,421,132,203,340$ form a strip with its two ends identified. Its remaining boundary is the single cycle $01342$. This is a Möbius band, capped by the pentagon. For $i=5,\ldots,t$ split the face on $0,i-2,i-1$ into three triangles by joining $i$ to the corners. Orient them consistently with the removed boundary. Every edge occurs in two distinct polygons.

The signed incidence matrix has one variable per face and a row per edge. Each face imposes its oriented boundary as a relation on the row classes. Repeating an edge $l$ times replaces the corresponding dual edge between its faces by a path of length $l$, with $l-1$ extra variables identifying the $l$ classes. The boundary signs stay at the two ends of the path. Before subdivision there are $3t-2$ edge types and $2t-2$ faces. After using $b_0$ rows there are exactly $b_0-t$ variables.

**Compute over the integers first.** Map $ij$ to $e_i-e_j$ with $e_0=0$ and use the deviations $y_{ij}=[ij]-[i0]+[j0]$. The three base triangles through zero set $y_{14}=y_{34}=y_{23}=0$. The other two give $y_{13}=y_{12}$ and $y_{24}=-y_{12}$. The pentagon gives $2y_{12}=0$. Each split eliminates two new deviations with the triangles through zero and restores the original remaining relation. Thus the incidence quotient is
\[
                       \mathbb Z^t\oplus\mathbb Z/2.
\]
After reduction at two the extra coordinate $w_{ij}$ is one on the unoriented edges $12,13,24$ and zero elsewhere. Over odd fields just the free coordinates remain. This calculation also proves the orientation defect independently of the surface description.

### Labelling by the first prime

In a projective plane on the order-$p$ space choose a centre $z$. Use $p-1$ copies of this point, one on each $z_i$. Number the $t$ lines through $z$ by $i$. Use their $p$ other points once each, assigning them to $a_i$ or $b_i$. We want each $a_i$ count odd and positive, each $b_i$ count even and positive. Every line avoiding $z$ must use at least one of $a_1,\dots,a_4$.

* For $p=3$, take the points on one fixed transversal avoiding the centre for the $a_i$ and put the rest on $b_i$. Every other transversal meets the fixed one.
* For $p\ge5$ choose two points for $b_i$ in each of the first four groups. Choose the first two pairs arbitrarily. Their four joining lines meet group three. Taking its two points of smallest incidence gives at most $\lfloor 8/p\rfloor\le1$ surviving join. Choose the fourth pair avoiding any surviving join. Put the rest on $a_i$. For $i\ge5$ put one point on $a_i$ and all others on $b_i$.

Every line avoiding the centre supplies a spanning tree in the free quotient. The only possible directed cycle of chosen $b_i$ would use all of $b_1,\dots,b_4$. Every other directed path reaches zero. A line through the centre supplies the two parity trees of the $z_i$ edges on the nonzero vertices, plus both $a_i,b_i$ for its own group. The edge $b_i$ joins the parity classes and $a_i$ attaches zero. In either case the free determinant has magnitude one.

### Labelling by the second prime

Use one spanning tree of the auxiliary graph per line of an order-$q$ plane. In characteristic two such a tree spans the graph of a linear functional. Its potentials satisfy $\lambda_0=0$ and $\lambda_i+\lambda_j=w_{ij}$ on the tree. Put $C=\{a_1,z_3,b_3,z_4,a_2\}$, the boundary of the pentagon.

1. For the first two lines use $C$ with $z_3$ or $z_4$ removed respectively.
2. For the next two use $C$ with $a_1$ or $a_2$ removed respectively.
3. For the next two use $a_1,b_1,b_3$ together with $a_3$ or $a_4$ respectively.

Append all $a_i$ for $i\ge5$ to these six trees. If $t>4$ then $q\ge7$. Use two more trees on $C$ minus $z_3$, one extended by all $a_i$ and the other by all $z_i$ for $i\ge5$. Use the remaining even number of lines on identical pairs of the first tree. Each appended edge joins a new vertex to an earlier one.

Modulo two the sum of all order-$q$ tree incidences uses precisely the $a_i,z_i$ types. This equals the parity of the order-$p$ counts. Thus every dual path has positive even length. Colour the original face variables blue and alternate along the paths. The two counts are $b_0/2$ red and $b_0/2-t$ blue. There are $N+p-2$ rows of type $p$ and $t(q+1)$ of type $q$.

### Check the binary class

At any odd residue characteristic the norm labels from a surviving prime already span the free quotient. At characteristic two both primes survive. We also need the extra coordinate. Each order-$q$ tree has initial potentials $0011$ or $0100$ at vertices $1,\dots,4$. For each of these signatures every projective order-$p$ line has a row outside its graph.

* At $0011$, both edges of group four violate the potential condition, so lines avoiding the centre cannot fit. A line through the centre requires both $a_i,b_i$ in one group. In groups one and two the $b_i$ fail. In groups three and four the $a_i$ fail. For later groups the required $z_i$ force the potentials to repeat those on vertices three and four, so again $a_i$ fails.
* At $0100$, both edges of group two violate the condition. For lines through the centre $z_3$ fails.

Hence also in characteristic two the surviving norms span the full incidence quotient. The [maximal minor argument](norms.md#a-construction-against-any-shorter-menu) gives an integral right inverse. Placing the two colours in different slots produces legal differences of character entries. This completes the sharp total-entry proof.

## Adjusting the split at the same sharp total

For $0\le d\le t/2$ we can use slot sizes $b_0/2-d,b_0/2-t+d$. Turn $2d$ triangular face variables red, changing the parities of path lengths on their boundary. All other parities stay fixed. Then every edge again joins opposite colours. Each triangular vertex turned red has degree three, while other red vertices have degree two. Summing red degrees gives $b_0$, so the number of red vertices falls by $d$.

For $t\ge6$ and $1\le d\le t-4$, take $i=t-d+1$. Flip the triangles on $(i-2,i-1,i)$ and $(0,i-1,i)$ including all descendants of the latter. This flips $2+2(t-i)=2d$ triangles. The boundary consists of $a_i,z_i,a_{i-1}$ and the edge between $i-2$ and $i-1$. Replace $a_i$ by $z_i$ in the first order-$q$ tree. This reattaches a leaf and preserves the initial potentials.

* For $i\ge6$ the last boundary edge is $b_{i-1}$. Move one point from $b_{i-1}$ to $a_{i-1}$.
* For $i=5$ the edge is **$b_3$**, since $b_4$ joins 4 to 1. Move one point from $b_3$ to $a_3$, then replace $a_3$ by $a_4$ in tree five. This toggles $b_3,a_4$ as needed, preserving potentials $0100$.

This covers every split for $t\ge8$. The remaining cases use the base pair $(0,1,4),(4,2,1)$. Its boundary is $a_1,b_1,a_4,z_4$. Move one point from $b_1$ to $a_1$ and replace $a_4$ by $z_4$ in tree six. This keeps the signature $0100$. For $t=6,d=3$ combine this change with $d=2$. For $t=4,d=1$ use it alone.

For $t=4,d=2$ flip the base pair together with $(3,4,0),(2,0,3)$. Their combined boundary is $a_1,b_1,a_2,b_2,z_4,b_3$. Move a point from each of $b_1,b_2$ to its $a$ type. In tree five replace $b_3$ by $z_4$. This remains a tree with potentials $0100$. All moves shrink the designated sets of $b$ points while leaving both types positive, preserving the transversal condition.

In the extreme arrangement the larger side consists entirely of degree-two vertices and the graph is connected. Consequently the [packing argument](norms.md#fitting-any-list-of-slots) also realizes any number of slots at this total with none larger than $b_0/2$. The lower bound proved above specifically uses **two** slots.

## What goes back into the other lines?

The [Fano feedback experiment](flags.md#two-copies-use-three-feedback-values-in-the-fano-plane) and the present argument both use a pencil of lines. Here an inactive hyperplane charges entire paths, giving a quantitative obstruction to sharing two slots. In the converse the [transport around a loop](../../campaign57_readloop.md) becomes an actual entry of the integral cokernel. A calculation keeping only rational Betti numbers would have missed the binary test. This is a useful scale comparison with [Theory 147's distinction between rational orientation and an integral multiplicity](file:///home/ogi-agent/poly_complex/poly_complex/theory-147.md#L90-L101). The two index calculations live in different complexes.

The [program](signed_plane.py) builds the polygons, computes a minor of magnitude two, checks the two field ranks, generates the edge labels and traverses the actual subdivided graph. For every indicated split it checks every projective line on the first side, every tree on the second and every pair in characteristic two. In particular it checks both placements of the first added vertex where the boundary index changes. The proof for arbitrary primes is separate from the finite checks.
