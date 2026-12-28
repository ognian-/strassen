# Two shared points, from trees to arbitrary diagrams

[Assessment](../campaign57_calendar.md) · [LVI tree formula](../campaign56_incidencejoins.md) · [Loop cost](loops.md) · [Checks](boundary.py) · [Data](../../artifacts/campaign57_pilot/calendar.json)

Two point slots contain $x\in E_m$ and $y\in E_n$ on a common cyclic grid. Their layers are fixed, and their actual values persist across the gluing. A continuation prescribes layers for any new variables and asks for the number or existence of completions by unmarked signed addition gates. Write $o(t)$ for the first-return layer of a point. Every statement about a minimum alphabet refers to one message that has to serve **every later permitted continuation**. A fixed future request can be cheaper.

## The exact state for a tree

For the bipartite variable–gate graph to be a tree, a gate must use distinct variables. With this condition, the exact state is
\[
                        (o(x-y),o(x+y)).
\]
Either entry can be tested by one gate. Sufficiency requires a little more work.

There is one path between the two slots. Each branch off it with a single attachment has constant completion count once the attachment layer is fixed, by common-unit transport. A gate along the path therefore contributes a constant times $\mathbf1_{o(u\pm v)=d}$ on consecutive path variables. Reflect intermediate variables as needed, preserving every layer. This converts the path to differences, with endpoint either $y$ or $-y$.

On each primary component, $o(u-v)$ records how long the two residues agree, starting at their lowest digit. Place the residues at the leaves of a rooted tree of digits, with all children available. The distances of $0,x,y$ in this tree are fixed by their orders and the order of the difference. Two triples with these distances are carried into one another by a rooted tree permutation. At each node the equality pattern of the three named next digits agrees, so extend the required correspondence of children to a permutation and continue. This also handles coincident points. Combine the permutations across primary components. The resulting permutation fixes zero and preserves the layers of all points and all differences. It transports the entire path sum bijectively. It need not preserve unrestricted addition, which is exactly why the path reduction came first.

For a fixed ordered layer pair the number of states is a product over primary components. Unequal exponents contribute one, as do two zero exponents. At equal positive exponent $e$ the local factors are
\[
\begin{array}{c|c}
\text{axis}&\text{number}\\\hline
2,\ e=1&1\\
2,\ e\ge2&2(e-1)\\
3&2e\\
p\ge5&2e+1 .
\end{array}
\]
Indeed divide both unit coordinates by the first, giving $1,w$. At an odd prime the valuations of $1-w$ and $1+w$, truncated at $e$, cannot both be positive. Either can take any positive value through $e$. Both vanish precisely when a residue other than $0,1,-1$ is available. At two both start positive, and for $e\ge2$ precisely one is one while the other ranges from two to $e$. Independent choices combine by the Chinese remainder theorem.

For gluing two trees, multiply their conditional counts at a common state and weight by the number of point pairs in that state before summing. The two trees may ask for opposite signs. On $E_3$ equality and opposition are both attainable and mutually exclusive, reproducing the LVI square.

## The first feedback and the unrestricted answer

When $m=n=p$ is prime, one independent cycle in the continuation gives exactly the individual tests
\[
                  y=\pm x,\qquad y=\pm2x,\qquad x=\pm2y
\]
and their consequences. Repeated inputs are implemented by an equality through a fresh zero. For example $x+0=x'$ and $x+x'=y$ have one cycle. A sign reversal takes a further tree gate.

Here is the upper argument. On the prime clock every hidden variable is zero or nonzero. On a larger grid the other primary components supply a constant independent of the two boundary values. Use inclusion–exclusion to impose the nonzero restrictions, leaving homogeneous linear equations with some columns deleted. With $x,y$ fixed, the number of solutions of each system depends only on whether the boundary right hand side lies in the span of the internal columns. Take a basis of those columns, append the boundary right hand side and check its maximal minors of size one larger than the basis size. Each check has the form $ax+by=0$. Each coefficient is a signed minor with at most two perfect matchings by the cycle argument in [part 1](loops.md#proof-part-1-which-determinants-can-occur). Thus $|a|,|b|\le2$ as integers. On nonzero inputs these tests reduce to the displayed ones, constants or impossibilities. This proves sufficiency even for exact counts. At $p=2$ there is just one possible pair.

| Prime | Tree | At most one cycle | Unrestricted |
|---:|---:|---:|---:|
| 2 | 1 | 1 | 1 |
| 3 | 2 | 2 | 2 |
| 5 | 3 | 4 | 4 |
| 7 | 3 | 6 | 6 |
| 11 | 3 | 7 | 10 |

For $p\ge11$ there are six singleton slopes and one class of the others. In particular a one-cycle continuation may identify the ratio on a given 7-layer even though one cycle cannot tell anonymous 5- and 7-layers apart. Pinning two inputs changes the experiment.

For general $m,n$ the note's unrestricted answer is correct. Put $g=\gcd(m,n)$ and define $k$ by
\[
                (n/g)y=k(m/g)x.
\]
Use one state $k=0$ at $g=1$. Otherwise the two sides before applying $k$ are generators at order $g$ and $k$ is a unique unit there. For $x=a/m,y=b/n$, it is $ba^{-1}\bmod g$. Two ordered pairs have the same $k$ precisely when the desired unit multipliers on the two slots agree modulo $g$. They then lift to one common unit by the Chinese remainder theorem, choosing a unit on every additional prime of the grid. This bijects all completions. All $\varphi(g)=|E_g|$ values occur by lifting units. A prescribed equality of the displayed multiples separates each class using ordinary addition, retained inputs and known orders. Every intermediate multiple has an order determined by the slot order and the prescribed coefficient. The argument allows arbitrary lengths and the corresponding auxiliary layers.

For $s$ slots of orders $m_i$, the **joint list of pair coordinates suffices**. The congruences for the common multiplier are solvable exactly when every pair agrees on its overlap. On each primary axis take the prescription of greatest height. Its shorter restrictions are then forced. Any discrepancy can be tested on that pair. The exact alphabet size is
\[
                      \frac{\prod_i\varphi(m_i)}{\varphi(\operatorname{lcm}_i m_i)}.
\]
Every orbit has $\varphi(\operatorname{lcm}_i m_i)$ elements, since equality on all slots makes a multiplier the identity modulo their least common multiple. To fix an external point of order $h$, append $h$ to the list. Every orbit meets the slice at that point by transitivity, and its intersection is one stabilizer orbit. On $E_5^2$ the price goes from four states to sixteen with a named point of order five, and stays four with an observer of coprime order. An absolute angle can carry still more structure.

For **one retained point** of a fixed layer $E_m$, the same argument gives a single message symbol for unmarked continuations and $\varphi(\gcd(m,h))$ symbols with one pinned point of order $h$. If the old point itself has to be produced at a named address, the price is $\varphi(m)$ symbols. The one-symbol case permits choosing any representative once for the whole future diagram. Resampling independently at each gate would destroy the very first-lap test.

## Exact checks on all ordered pairs

The columns below **sum** the prices for fixed ordered layer pairs. They give a joint alphabet when the message must include those layers. The first numerical column counts actual pairs, without compression. The linear rank concerns populations as explained below.

| Clock | Point pairs | Layer pairs | Difference alone | Either tree sign | Linear rank | All diagrams | Layer pairs with strict tree loss |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 36 | 1,296 | 81 | 120 | 130 | 130 | 170 | 27 |
| 60 | 3,600 | 144 | 250 | 300 | 300 | 350 | 36 |
| 70 | 4,900 | 64 | 100 | 144 | 136 | 252 | 28 |

The finite checker computes the entire composition histogram
$(o(z),o(x-z),o(z-y))$ over all $z$ for each ordered pair. It agrees within every fixed triple of orders of $x,y,x-y$. This verifies closure under adding a gate on these grids. Common-unit orbits were compared set by set with the coordinate fibres. The pinned comparison ran over every observer order. At 60 the total rises to 1,250 for an order-five pin and 3,600 for a generator pin.

## Positive populations and the order of averaging

A tree with two fixed slots uses one sign along its path. Every tree count summed over a population can therefore be obtained from the two **separate** marginal histograms. They are necessary since single gates read each bin. Make a bipartite graph with one vertex per possible difference layer and one per possible sum layer, and an edge per attainable joint type. The exact linear rank is vertices minus connected components. Changing the sign of one shore produces the oriented incidence matrix. In each component one row is redundant, and a spanning tree after deleting that row has determinant $\pm1$ by leaf elimination. Thus these measurements have an integral coordinate system.

On $E_{35}^2$ there are nine joint types and only seven independent marginal counts. Take $x=1/35$ and give the two populations the following numerators for $y$.

| Population | Numerators | $(o(x-y),o(x+y))$ | Hits on both 7 and 5 |
|---|---|---|---:|
| I | 6 and 2 | $(7,5),(35,35)$ | 1 |
| II | 16 and 27 | $(7,35),(35,5)$ | 0 |

All single-tree population counts agree. Gluing the two gates to the **same** pair reveals the missing intersection. This is a four-edge cycle in the marginal graph, and its alternating signs are exactly an invisible signed population. A forest in that graph has no such ambiguity.

The [six-slot primitive example](../campaign56_incidencejoins.md#an-actual-primitive-reading) also survives this comparison. With the choices in thirtieths $(5,25),(3,9),(22,4)$, the ordered pair coordinates on slots $12,13,23$ have six joint values. Only $(1,2,1)$ closes. Every single pair marginal of the signed population is zero. Its closing response is one. Pair coordinates on an **individual** tuple and pair marginals of a population answer different questions.

## The first failure on the old five-vertex board

Use the LVI simple graph with distinct prime labels at vertices and a point of layer $E_{pq}$ on edge $pq$. Each point is a sum of two nonzero vertex components. Along a simple cycle, closure is equivalent to cancellation of the two components at each vertex. This is seen by a pair sum at the incident edges, by checking whether the shared vertex component disappears. A leaf precludes closure. Every nonempty simple support with at most four edges and no leaves is a cycle. Indeed a vertex of degree at least three would require at least four active vertices, and the degree sum would then be at least nine. Thus the pairwise tree data suffice for closure through four edges.

At five edges use layers $(15,10,35,6,21)$, in that order. On a grid of 210 take
\[
                 (112,147,156,175,40),\qquad (112,147,114,175,40).
\]
The two records agree on **every tree test on every pair**. The component at five on the third edge changes from $3/5$ to $2/5$, while its two neighbours at five both have component $1/5$. Neither alternative agrees with or cancels that component. All other primary components agree. The totals are $0$ and $168/210=4/5$ modulo one.

One extra cycle suffices to tell them apart with two inputs. The layer of twice the second point plus the third is respectively **7 and 35**. The doubled point has layer 5. This uses the auxiliary layers of the full grid. If only the ten original edge labels may appear internally, that price must be reconsidered. The five-edge minimum concerns the stated simple graph model, with the whole chosen support required to close. Both records have subcollections to consider separately under a union question.

## Two cycles per pair are necessary and sufficient on the full comparison

Keep the same simple graph on the five labels $2,3,5,7,11$. Give the observer one fixed point per selected edge. Permit separate, arbitrarily many tests on individual pairs of edges, each with a fresh interior and access to auxiliary layers on the common grid. The observer retains all answers jointly. Charge the largest number of independent cycles in one pair test. Decide whether the given points on the **whole** selected support close.

**Necessity.** Change the degree-three vertex at five in the preceding construction to eleven. On the grid of 462 take layers $(33,22,77,6,21)$ and records
\[
           (196,357,360,385,88),\qquad (196,105,234,385,88).
\]
Their totals modulo one are $0$ and $2/11$. The only changes are the numerators at eleven, from $(1,3,7)$ to $(1,8,4)$. On either pair involving the first of these entries, the slope stays outside $\{\pm1,\pm2,\pm1/2\}$ modulo eleven. Between the other two the slope stays $6$. A pair with just one nonzero entry at eleven has one orbit on that component. Thus all one-cycle pair counts agree by the minor argument above, applied at eleven. All other primary components are identical. In particular all 250 layer checks on $ax+by$ for $-2\le a,b\le2$ and ten pairs agree. Adaptivity among separate tests does not help. The layer of three times the first point minus the second is **2 versus 22**, accessible with a doubling and one further use of the first input.

**Sufficiency.** At any vertex of label $p$, determine each relative unit of the incident edges by testing cancellation there in $ax\pm y$ and $ay\pm x$ for $1\le a\le4$. One reads the resulting layer, or checks each possible output layer separately. Multiples three and four use at most two cycles, and the final gate adjoining the other input costs none. For $p\le7$ the residues $\pm1,\pm2,\pm3$ cover all units. At eleven include $\pm4$ and $\pm 1/2=\mp5$. This covers every unit at every supplied vertex. The recovered relative units determine whether the incident components sum to zero, after taking any one as local unit. The whole selection closes exactly when every vertex passes.

This is a cost for the richest individual pair question. Total gates, simultaneous stored answers, lost dates, or testing without auxiliary layers are different prices. In particular the 250 equalities are finite controls. The proof that *every* one-cycle pair count agrees uses the structure of the continuation.
