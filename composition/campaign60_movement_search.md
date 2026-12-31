# The missing pair is determined by the stars

[Movement](campaign60_movement.md) · [Predictions](sixty/movement.md) · [LIX](campaign59_jacobisearch.md) · [Census](sixty/movement_stars.py) · [Evidence](../artifacts/campaign60/movement_stars.json) · [Tests](../test_composition60_movement_search.py)

**Any finite family of labelled jobs with arbitrary allowed site sets has its pair-omission graph determined up to isomorphism by the multiset of vertex stars.** A star here is the complete multiset of incident edge colors. A color is the *entire* language of possible hole sets on removing that pair. Site names never move. The result holds with repeated jobs, even when full placement fails. At deficiency zero or one the reconstruction works with the job names kept too.

## A rigidity argument using all subsets

More generally omit $k$ out of $t$ jobs. For each set $S$ of at most $t-k$ sites form the $k$-uniform hypergraph $E_S$ of omissions leaving a full matching of the remaining jobs whose occupied sites include $S$. A vertex degree in $E_S$ is read from its star by counting colors with at least one such completion, once per edge. Start with $E_\emptyset$, the edges of nonempty color.

**If the named $E_\emptyset$ is given, every $E_S$ is forced by the named stars.** Induct on size. Intersect all $E_{S-\{s\}}$ for $s\in S$ to get the known parent $H$. For a candidate $e\in H$ write $N(S)$ for the jobs adjacent to at least one site in $S$. Then
\[
 e\in E_S\quad\Longleftrightarrow\quad |e\cap N(S)|\le |N(S)|-|S|.
\]
Indeed each proper subset already meets Hall's inequality for covering the sites by distinct remaining jobs. The displayed condition adds exactly the last inequality. A matching covering $S$ can then be enlarged to cover all remaining jobs without dropping any covered site, by augmenting paths and membership in $E_\emptyset$.

Thus $E_S$ is selected inside $H$ by a strict threshold on the sum of vertex weights. Give weight $-1$ on $N(S)$ and zero elsewhere, cutting halfway between successive integers. **Any** other selection of the same degrees has the same number of edges and total weight. Replacing even one selected edge by an excluded one strictly lowers that total. This proves uniqueness without supplying the unknown weights. For $|S|=t-k$ membership gives the exact color bit for holes outside $S$.

For pairs there is a direct algorithm. Either the retained edges or the deleted edges are induced in $H$. Their degrees and therefore both supports are known. Test inducing on each support and accept a candidate giving the requested degrees. An induced solution is unique even among all subgraphs because every edge with positive degree at both ends is then required. In the [six-site census](../artifacts/campaign60/movement_stars.json) the retained side alone worked 130,482 times at full rank. The deleted side alone worked 336,904 times. Keeping just one rule would fail.

## Starting the induction

Let the largest matching have size $t-d$.

* For $d=0$ every omission starts. For $d=1$ the jobs have just one circuit in their transversal matroid. To see it, add the sole omitted job to a basis. Every dependent subset must contain the added job and the fundamental circuit is unique by circuit elimination. Valid omissions meet this circuit, again a strict threshold of vertex weights. At $k=2$ the absent edges form a clique. Both cases reconstruct with names for any $k\ge1$.
* For $d=k$ all nonempty colors coincide. Any maximum matching may switch to the job set of any other maximum matching while retaining its own site set. Overlay the two matchings. Every path has even length, since an odd path augments one of them. Switch just the paths with job endpoints. At $k=2$ the feasible pairs form the bases of the rank-two dual, hence a complete multipartite graph apart from isolated vertices. Equivalently nonadjacency between nonisolated vertices means parallelism. With $m$ nonisolated vertices, degree $a>0$ identifies the part size $m-a$. This recovers the graph up to permutation.
* For $d>k$ all colors are empty.

For pairs, if there are at least two distinct nonempty colors the first case applies. If just one, the initial graph is complete multipartite apart from isolates in all applicable cases. There is no need to identify the deficiency from the observations. With distinct nonempty colors the automorphism order is the product of factorials of tied star multiplicities. With only one nonempty color, $z$ isolates and $b_s$ parts of size $s$, it is
\[
 z!\prod_s (s!)^{b_s} b_s!.
\]
For all empty use $t!$. This removes **all** tied-block permutations from the [LIX orbit sum](campaign59_jacobisearch.md). Sum $t!$ divided by this order once per distinct anonymous star profile. On the 53,130 six-site interval multisets this recovers all 40,229 anonymous classes and 3,300,371 named states, including the old stabilizer distribution. For four sites with unrestricted nonempty supports the 3,060 multisets give 2,368 classes and 40,432 states.

The named limitation is real. For $A,B$ the singleton jobs at 1 and 2, $AABB$ and $ABAB$ have the same colors at each named star. Omit jobs one and two. The latter alone can be placed. The hidden partition survives as a price for retaining names.

## The third omission changes the problem

[Construction and bounded classification](sixty/movement_lines.py) · [Results](../artifacts/campaign60/movement_lines.json)

Take nine jobs and nine sites, using only the first six sites. Five core jobs touch sites one and two. For each of four edges of a five-vertex graph add a site touched by its endpoints and by one private job. All nonempty colors coincide. The only forbidden triples are an edge's endpoints and its private job, checked by literal matching. Compare the four edges of a path with the three edges of a triangle and a disjoint edge. Both forbidden hypergraphs have three degrees two and six degrees one. Only the path example is connected. Thus arbitrary support sets already fail at $k=d=3$.

**Interval jobs resist this example.** For $k=d=3$ their anonymous stars determine the graph at least through **17 nonisolated vertices**, by the following structural reduction and finite verification. Restrict to one common set of $t-3$ occupied sites. Interval supports stay intervals there, and every valid omission works on this fixed set by the maximum matching argument above. Each job can occur in a matching of maximum size since a single matched job can be extended. Thus each restricted interval remains nonempty.

Use the rank-three dual of the job matroid. Remove loops and give each remaining simple point its parallel multiplicity. Omission triples are bases. They choose three different points off a common line. Here a line of interest has at least three simple points.

1. There are at most **two** such lines. Pick representatives of three distinct collinear points. After omitting them there is a Hall violation witnessed by an interval $I$ of sites. Indeed the union of a violating family's supports splits into intervals and some component must already be overloaded. Write $a$ for the excess of the number of original jobs contained in $I$ over $|I|$. Every legal omitted triple must leave at most $3-a$ of its omissions **outside** the jobs contained in $I$. If $a\ge2$ then at least two of the violating triple would lie outside together and could not extend to a basis, impossible for distinct points. Hence $a=1$. The outside jobs include the whole chosen triple and have rank at most two. If one witness interval contains another their lines coincide. Three different witnesses must therefore be ordered by both endpoints. Every job outside the middle one is outside the first or the last. Each extreme line meets the middle line in at most one simple point, leaving no room for its three representatives.
2. On contracting any nonloop there are at most **two** nonsingleton nonloop parallel classes. This contraction is deletion of a dispensable job in the original interval system, with the same attainable site set. Repeat the argument in rank two with dependent pairs chosen from distinct nonsingleton classes. Each violating pair forces excess one and a rank-one outside. Three different classes are impossible by the same middle-interval test. The bound applies *after* contraction. Three doubled singleton jobs on distinct sites can already give three nonsingleton classes before contraction.
3. Enumerate the weights off either line, exclusive to each and on the optional intersection point, using nondecreasing partitions and swapping the two lines into lexicographic order. Include also zero and one line. For each point, contraction merges all the other points on each incident line. Other points keep their weights. Reject any contraction with three nonsingleton classes. For each surviving model add the product of the other two weights to a point's degree on every independent triple of points, then copy that degree once per element of its class. Through 17 active jobs **no two models have the same degree list**. There are 4,315 candidates at 17 alone. Isolates are identified by degree zero. The enumeration is a superset test, with no realizability assumption on its candidates.

Without the contraction guard already at ten, four singleton points and three doubled points in general position imitate disjoint lines of four and six singleton points. Both give six degrees 26 and four degrees 33. Contract one of the four singleton points of the first model. Its three double classes remain, excluding the interval interpretation. The general size bound at deficiency three remains open. The [intermediate deficiency-two question](campaign60_movement_parallel.md) is resolved at every size, even for arbitrary supports.

## How long can one bit travel?

[Physical enumerator](sixty/movement_advice.py) · [1,470 shortest repairs](../artifacts/campaign60/movement_advice.json) · [Signed lattice](campaign57_erased.md)

A star sufficient for reconstructing an anonymous graph need not tell a physical controller its first action. On every one of the fourteen cap-thirteen terminal orders, let the damage be **any one or two** of the fourteen free rows of the determinant-two basis. Publicly identify the terminal to the controller. Send one bit before the first swap and disclose the complete fault only after the second. **One bit is necessary and sufficient for all 105 faults at their individual shortest lengths. The sender can even choose that bit without the terminal.**

For one lost index in the free set $J$, project each new signed row by $2B^{-1}$ and require gcd one in that coordinate. For any two, the image of the ambient lattice after quotient by survivors is precisely the equal-parity sublattice of the two coordinates. It contains both doubled unit vectors and an odd pair. The two-row minors must therefore have gcd two. Enumerate every cap-respecting adjacent swap suffix to first success per fault, keeping the complete set of first one- and two-swap words. Coalescing identical lists of new projections can only merge **after** retaining every prefix. Zero projections still cost moves. The archive stores one full path per terminal and fault, and all 1,470 are independently replayed.

Each terminal has fourteen two-step singles and 76 three-step pairs. Twelve have fifteen four-step pairs. On terminals 2 and 11, numbered from zero in archive order, the pair $4,24$ needs **five**. Each terminal has exactly one unordered pair of two-letter prefixes serving all individual optima. Even a common first swap fails for pairs alone. Name the prefix required by single 3 zero. The forced choices agree across orders, with 27 faults requiring zero somewhere, 24 requiring one somewhere and 54 permitting either everywhere. These last get zero in the witness.

For example, on terminal zero the prefixes are $5,4$ and $14,13$. Double $3,11$ uses $14,13,5$. Starting with the common single-loss 5 still takes four as in LIX. On terminal one, $4,18$ requires $12,13$ and finishes with $10,11$. The pair $4,24$ requires $3,4$ and finishes with $7,6$. Both losses have optimal length four. In each damaged coordinate, the **full signed projections** of those two offered prefixes are identically $(0,1,0,1)$ for both losses. Even retaining their signs and the optimal length cannot select the action. Which named rows remain matters at the next movement.

Return this to [the marked braid](campaign60_movement_phase.md). The first successful probes in a lossy context should be priced by their *sets* of shortest continuations. Test whether one terminal-independent instruction still works before the third swap, allowing public early stops. In reverse expose a second marked displacement only after the probe continuation, keeping the prefix tariff and checking for disjoint optimal completions even among equal initial observations.
