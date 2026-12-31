# Two individuals suffice to hide sixteen independent bits

**[Open the offline experiment](context/driver/holes.html)**. Erase two readings and switch between two explicit populations. Check every old edge and triangle and follow the changed walk at the source. Restore both readings for a fresh test.

[Forecasts](sixty/glue.md) · [The lattice calculation](campaign60_glue.md) · [A fixed list before losses](campaign60_sphere.md) · [Checker](sixty/people.py) · [Populations and charts](../artifacts/campaign60/people.json)

A loss of $\beta$ binary coordinates on a space of arbitrary coefficients does not by itself establish what happens with a small population. Here **all $2^\beta$ answers occur at a common old observation with just two individuals**. If every old edge total must also be even, three individuals suffice and are necessary. This holds for every one- and two-site deletion with $\beta>0$ at both radii. The old observation can be chosen after the holes are specified. The all-even version uses the same old convention throughout.

An individual is an actual binary labeling of the surviving vertices, modulo reversing **all** its bits. The old measurements are total head count, parities of edge disagreements and parities of the four orbit counts on each surviving triangle. A new measurement is the parity of the sum of half the changes on a specified closed walk [as defined here](campaign60_glue.md#where-the-missing-factor-of-two-lives). Counts refer to populations of these geometric labels. No changes to the underlying lattice vertices are required.

## From hidden people to an edge problem

Fix a binary labeling $t$. Compare $(0,t)$ with $(x,x+t)$, using binary addition. The old edge parities agree automatically. Write $dy$ on edge $ij$ for $y_i+y_j$ modulo two. For a closed walk $C$ the change in the new answer is
\[
  \Delta_C=\sum_{ij\in C} dx_{ij}\,dt_{ij}\pmod 2 .
\]
Indeed on each edge the difference of the two integer disagreement totals is $2\,dx(1-dt)$. Summing $dx$ on a closed walk gives zero modulo two. The three-site orbit readings agree precisely when the change is zero on that triangle, since the total and edge readings already agree. Equivalently assign an edge label $w=dt\,dx$. Demand zero sum on all filled triangles and the desired sums on all missing cycles. Changing $w$ by any gradient leaves these sums alone.

Here is an exact criterion with no triangles required or imposed. Split the graph into the edges where $t$ agrees and the edges where it differs. **The two-person family realizes all cycle answers if and only if both subgraphs are forests.** A circuit within one of the two edge sets gives the obstruction. Conversely, for a desired labeling $b$ solve $dy=b$ on the first forest and $dz=b$ on the second, by summing down trees. Take $x=y+z$. Then $dt\,dx=b+dy$ everywhere. In particular any demand that vanishes on the selected triangles can be met by this family with those old readings unchanged.

More generally, on any graph the dimension realized by this $t$ before imposing triangles is
\[
             |V|+c(G)-c(G_0)-c(G_1)
\]
where the two edge sets retain every isolated vertex. Indeed $x$ is in the kernel precisely if it is a sum of labelings constant separately on the components of each subgraph. Their intersection consists of the constants on components of $G$. On a filled chart subtract the rank of the resulting triangular functionals of $x$. This gives a test for a new population without listing its individuals.


## Retraction changes the test

The full radius-two graph is much too dense for this two-forest test before filling. Use the triangles. If a surviving vertex $i$ has a neighbor $j$ adjacent to all its other surviving neighbors, map $i$ to $j$. For any cycle each replaced edge moves across a filled triangle or collapses. This preserves all cycle classes. In more detail, the inclusion after retraction gives the identity modulo triangle boundaries and the retraction sends each triangle to a triangle or to zero. A two-person installation on the smaller graph therefore works by copying both labels back, including every triangle constraint.

Keep the surviving neighbors of the missing **interior** sites as a core. Remove dominated vertices outside it until only the core remains. Search for a cut on the core and check both forests by binary incidence rank. The cuts in the replay are suggestions from a fixed random stream. Every certificate checks exact adjacency, the rank of each forest and the surviving cycle dimension.

| Radius-two case | Cores verified | Core vertices | Edges | Free answers |
|---|---:|---:|---:|---:|
| One inside, possibly with an outside loss away from it | 1,345 | 14 | 21 | 8 |
| One inside and an adjacent outside loss | 140 | 13 | 18 | 6 |
| Adjacent inside pair | 35 | 23 | 36 | 14 |
| Separated pair with shared edge | 42 | 26 | 41 | 16 |
| Separated pair with one shared vertex | 28 | 27 | 45 | 16 |

In the last row there are **three** additional edges and three filled triangles across the two links. Forgetting the triangles would report nineteen free answers. Radius one adds one 14-vertex core and fourteen 13-vertex cores. Every deletion with only exterior sites already has zero loss. The [archive](../artifacts/campaign60/people.json) includes a cut from each family. For the five displayed radius-two installations it gives columns of a linear map from the desired bits to $x$ on the actual surviving graph. For each basis change the replay directly checks all four triangle outcomes at each address and verifies that the chosen reading and the last spare change together. Linearity of the contrast proves the result on the whole cube.

One person cannot show any ambiguity, since edge parities alone determine its orbit by connectivity. With two people and zero edge parities their words have identical gradients, so agree up to a global reversal. Every new reading is then even. Conversely append a third individual $t$ to both populations. Every old parity becomes the one for three copies of zero, while every desired contrast survives. Thus the price of this added constraint is exactly one person. In particular there are at least 65,536 different populations of just three people giving identical old readings in a separated pair case. This is a fixed head count and a single common old record, with no negative masses and no comparison of averages across changing populations.


## Return to other contexts

The argument supplies a way to turn an arithmetic loss into an experiment at a fixed population size. The [Jones parity test](campaign60_rings.md) changes the joint test on a single individual, while here both the old and new sensors are fixed across a whole family. Try the cut criterion on the observation graph of another experiment before inferring a large necessary population from the dimension of a lost subspace. In reverse ask how many returns to one person simulate a two-person contrast when the other person's displacement $t$ is public. Reversing all sites at once does nothing. Charging individual edits can change the price.

Run `python -B -m composition.sixty.people --out /tmp/people.json` using the [insured walks](../artifacts/campaign60/glue.json). The two-person proof is for a chosen cut on each punctured graph. It leaves open one preassigned cut working with two persons at all later holes. The [outer walks](campaign60_sphere.md) solve a different question about preassigning the measurements themselves.
