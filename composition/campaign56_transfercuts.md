# Campaign LVI · An owner graph with a conserved last date

[Complete floor census](../artifacts/campaign56/lastowners.json) · [Charged paths](../artifacts/campaign56/transfercuts.json) · [Two physical swaps](../artifacts/campaign56/cutwitness.json) · [Tests](../test_composition56_lastowners.py)

**On either plan, swapping dates 59 and 80 takes eight edits at peak price 96. A path at price 95, if one exists, requires at least 105 edits.** This proves an initial interval from eight through 104. A [further packing argument](campaign56_latepacking.md) closes this case at every length and gives another interval through 100, [extended to 107](campaign56_firstvacancy.md) by charging first replacements. At another pair, 12 and 71 on the original plan, retaining public service after its first appearance makes 95 impossible at *every* length. Ten edits at 96 are then optimal.

These bounds come from the chronology of a [fully occupied calendar](campaign56_gateproof.md). The last dates in a connected component are rigid, and even moving within the component can require a long sequence of paid transfers.

## A last date cannot move

At the floor of 95 all 178 mandatory owners are served, no others are introduced and all 83 dates have a new owner. Make a graph on those owners. Connect two when some physical address serving only mandatory owners contains both. Every legal request at this price lies in one component. Keep the two tail deadlines even though relaxing them would preserve the following necessity.

For each component $C$ mark the largest date whose request contains an owner of $C$. If an edit made this date larger, every member of $C$ would already have been served earlier. The new date could serve nobody new. Reversing the edit rules out a decrease as well.

When the endpoint action for 73 is private and the protection rule holds, 73 must remain private throughout. Remove vertex 73 **after** restricting to affordable masks. Every date still has a new owner among those retained. The same proof now applies in the smaller graph. Either direction of any step remains valid as far as the private status is concerned.

The [enumerator](fiftysix/lastowners.py) screens all legal two-change targets of price 95, separately counting two new addresses, one moved original and swaps. It removes the two dates, computes first service for every surviving original, and tries both replacement masks. Require missing owners to be restored, earlier service of each newly inserted mask to leave at least one new owner at each affected date, and both deadlines to hold. Multiply by unused physical multiplicities, decrementing the second supply when reusing one mask. Each type total agrees with [LV](../artifacts/campaign55/longdates.json).

| Endpoints whose component maximum changes | Two new | One moved | Swap | All |
|---|---:|---:|---:|---:|
| Original | 44,446 | 31,173 | 771 | 76,390 |
| Alternate | 44,896 | 32,186 | 837 | 77,919 |

Every row here excludes 95 at all lengths even before requiring public protection. The census checks the ordinary components. Below we additionally price the paths inside them and remove the public vertex on longer private targets.

## How to price movement inside a component

Let $i<j$ be the two final changes. Let $A$ be the initial owner set on $j$, $B$ its final set and $K$ the union of all owner sets on later dates. Use only visible vertices in the version with 73 removed. Charge an owner $x$ the **set** $S_x$ of original dates strictly before $j$ other than $i$ on which it appears. For two subsets of vertices let $d$ be the least of the following prices over paths starting in one set and ending in the other, with infinity for no path.

$$
\operatorname{cost}(x_0,\ldots,x_t)
=t+2\left|\bigcup_{r=0}^t S_{x_r}\right|.
$$

The result concerns this set-to-set minimum. It does not assume the triangle inequality. Every legal price-95 route has length at least

$$
2+\min\{d(A,B),\max(d(A,K),d(B,K))\}.
$$

### Proof by following first service backwards

Call an owner late if its first service is at or after $j$. At the end some owner of $B$ is late. Take the first instant at which any owner $x$ of $B$ becomes late. If already late initially, it supplies the trivial lower bound. If it lies in an original request on or after $j$, keep it as the final vertex of the following construction.

Otherwise consider the state immediately before its first transfer. The edit removes its last occurrence before $j$. A later request already has $x$ and had to serve a new visible owner $y$ while $x$ was still early. Thus $y$ is adjacent to $x$ and was late strictly before $x$ became late. Repeat this argument with the first transfer of $y$. This terminates at a member of $A$ or $K$.

Each distinct mask used to join successive owners costs at least one insertion on or after $j$. None of these masks occurred there initially, since in that case one can stop at the current vertex. They also cannot be the final $B$ write, as $B$ could not serve anyone new on or after $j$ before the first transfer from $B$. If a joining mask repeats, shortcut the intervening segment using that same mask. Erase any resulting cycle. This leaves an owner path with at most as many edges as paid late insertions.

Each encountered owner was late at some instant. Every date in the union of its charged original dates must therefore be changed and restored, whether or not those absences were simultaneous. The earlier writes, the distinct late insertions and the two final writes are disjoint charges. This gives $2+\min(d(B,A),d(B,K))$. Reversing the route gives the other bound since the charged dates exclude $i$. Taking the maximum proves the formula. When the rule allows a change from private to public we use the ordinary graph on both passes.

An infinite result is exactly a changed component maximum at $j$. A change of maximum at $i$ also forces one at $j$. Indeed an owner new on $i$ before its component disappears there must still occur at $j$, the only possible replacement elsewhere. The same reasoning in reverse handles an arriving component.

### A shortest-path algorithm for the union charge

[Implementation](fiftysix/transfercuts.py)

Begin with charge $2|S_x|$ at a source. Use directed edge lengths $1+2|S_y\setminus S_x|$ on a step from $x$ to $y$. This can overcharge a date that vanishes and reappears. However all owners served on the same initial date form a clique. A shortest path for the union objective has no chord, because the shortcut removes at least one edge and adds no owner. Thus no date reappears after a gap on that path. The ordinary shortest-path answer is exact for the union objective.

For each $j$ the algorithm first charges every earlier date including $i$. For a given source family retain two bitsets per vertex. These collect all dates seen by a shortest walk and all dates seen by a walk one unit longer, taking the union over tied walks within each class. To compute them process shortest distances in increasing order for each of the two excesses 0 and 1. An edge adds a nonnegative excess, and an edge of zero excess strictly increases distance.

Making $i$ free reduces distance by two if it belongs to the first bitset, otherwise by one if it belongs to the second, otherwise by zero. Indeed any such walk gives the advertised upper bound after subtracting the date once. For the converse use an optimal chordless path with $i$ free. Restoring that charge increases its length by at most two, and a strict improvement could have come only from the two recorded excesses. The executable reconstructs a path and checks its actual union price. Tiny exhaustive graphs also compare every exemption against a fresh shortest-path calculation and every simple path. This is a way to answer many related price questions without retaining separate search trees for all 83 dates.

## Observations on the long targets

Use all price-95 endpoints whose unrestricted shortest distance in the original [distance census](campaign54_owners.md) exceeds four. The archive stores 10,000 for infinity. The margin table clips infinity to 100. All finite margins on these tests are smaller. Retain the distance floor from LIV whenever it is stronger.

| Bound on how to reach 95 | Original | Alternate |
|---|---:|---:|
| Physical targets | 40,060 | 40,616 |
| Impossible at any length by ordinary components | 3,212 | 4,019 |
| Impossible by components after imposing protection | 3,531 | 4,019 |
| Finite ordinary bound exceeds shortest by more than one | 19,205 | 19,149 |
| Finite ordinary bound exceeds shortest by more than four | 17,972 | 17,739 |
| Largest finite bound | 105 | 105 |

Removing 73 increases the lower bound on 579 original endpoints, including 319 new impossibilities. This is a change in **certified lower bounds**. A finite bound alone supplies no route. At the [12 to 65 example](campaign56_gateproof.md) the transfer bound with protection is eight. Counting the other required addresses at the moment of transfer raises it to the sharp ten. That strict difference is a test of the limitations of projection.

### The two swaps

For 59 and 80 the owners first seen at 81 and 82 belong to separate singleton components. There is no contact through $K$. One minimum path joining the two changing masks has 37 edges and touches 33 charged dates, giving $2+37+66=105$. Both plans have this bound. A direct rerun with the earlier exemption already applied verifies the contact length.

To attain the LV price at the shortest allowed length, move 50 to $\{140,214\}$, 60 to $\{112\}$, 80 to $\{174\}$ and 59 to $\{133\}$. Install original 59 at 80, original 80 at 59 and then restore 60 and 50. Date 50 retains its other owner while making 214 available early. Both deadlines and the public obligation hold. This borrowed date avoids paying for two empty dates at once.

On the original plan, swapping 12 and 71 has an especially transparent exclusion. At price 95 the private graph isolates $\{119,189\}$ after removing 73. The only other requests adjoining these vertices carry owners 40 or 43 outside the affordable roster. Their component's last date would move from 71 to 12. The swap can instead be carried out at 96 in ten edits, matching the earlier distance lower bound. Use 60 for 119, 71 for 189, 60 for original 71, 71 for 149 and 12 for 164. Put original 12 at 71, 119 at 12 and 189 at 60. Put original 71 at 12 and restore 60. These singletons keep 73 private throughout.

The second example demonstrates a topological obstruction to the [chronological price](campaign56_fourcarry.md). The first charges a long path even where the component test passes. In both, summing the number of dates touched by each owner separately would double count physical work.
