# Six bits of order before buying a fresh 78

For the [Jones installation](campaign62_retire.md#a-fresh-78-requires-every-address-in-an-odd-relation), start with 78 physical settings, no earlier stock, and ask for integer recovery of 70 coordinates after any three losses. We advance the **necessary binary trade** problem. There are sharp bounds on the cubic part of a trade, the price of changing its cut, and a delayed role choice. The best actual list in the [prespecified search](campaign65_fresh_predictions.md) has 71 distinct binary check columns, up from 68. **Two losses still defeat it.** The fresh interval remains 78–81.

The addresses, the support four-sets, their formats and the ordered role assignments are separate data. Labels run from 0 to 7. A dimension reading `o0123` means $O(0123)$. A word $abcd$ means $J(a,b;c,d)$ with $c<d$ and support $S=\{a,b,c,d\}$. The first two positions are distinguished.

## Strip off the support before assigning an order

Let $B_{ij}$ sum values on $i$-subsets inside each $j$-set over $\mathbb F_2$. Write $D$ for the parity of the number of copies of each support, $o$ for the parity of the number of dimension readings. Define a pair vector $P$ and a triple vector $T$ by adding the following terms over all rows.

| Row | Pair contribution | Triple contribution |
|---|---|---|
| $O(S)$ | All six pairs in $S$ | None |
| $J(a,b;c,d)$ | $ab$ | $S-\{b\}$ |

The physical integer readings on a four-set $U$ are $1+\binom{|U\cap S|}2+[S=U]$ and $[a\in U][b\in U\text{ or }c,d\in U]$. In the second row inclusion/exclusion adds precisely the quartic $[S=U]$ modulo two. Hence the full trade equation is
$$
R:=D+o\mathbf 1=B_{24}P+B_{34}T. \tag{1}
$$
This was checked on all 910 readings. Applying the next simplex coboundary gives $B_{45}R=B_{25}P$ since each pair occurs three times and each triple twice in a five-set's four-faces.

The kernel of $B_{25}$ consists of **cuts plus an optional all-pairs vector**. Compare five-sets obtained by adjoining $i$ or $j$ to any four of the remaining six vertices. All four-term sums of $P_{ix}+P_{jx}$ vanish, so exchanging one member makes these six values equal. All triangle sums are therefore equal by exchanging one vertex. Subtract their common value on every pair. Zero triangle sums give a cut by reading the edges at a fixed vertex. Conversely a five-set has ten pairs, and its intersection with any cut has even size. This proves rank 20. On four-sets the all-pairs vector again vanishes, and a cut with side $K$ evaluates to $|K\cap U|\bmod 2$. This vanishes everywhere only for the trivial cut. Consequently $B_{24}$ has rank 27.

For $B_{34}$ the kernel is exactly $B_{23}$ of pair cochains. If $B_{34}t=0$, put $u_{ij}=t_{0ij}$ away from 0 and $u_{0j}=0$. The four-set equations give $t=B_{23}u$ also away from 0. This supplies 21 free coordinates without duplication. Thus $B_{34}$ has rank 35. The joint map in (1) has rank 55 since the image of $B_{24}$ modulo the kernel of $B_{45}$ has dimension 20 and that kernel is the image of $B_{34}$ by the same cone argument.

### Exact first-role completion at fixed second roles

Prescribing $b$ fixes $T$. Test $R+B_{34}T$ against $B_{24}$. Failure excludes **every** first-role assignment. On success there are just two complementary possible $P$ matrices. After subtracting the dimension contributions, a perfect matching test for each matrix resolves the remaining incidence constraint including the prohibition on repeated settings.

Group the $J$ slots by $(S,b)$. A group of size $m$ needs $m$ distinct choices among three possible $a$'s, so reject $m>3$. Make a left and a right vertex for each possible choice in each group and join the two by a selectable edge. Join the three left vertices in a group to each of $3-m$ private dummy vertices. At an unordered pair $ab$ make its $d$ right vertices a clique, adding one more vertex to this clique if $d$ differs in parity from the required count. In a perfect matching the private vertices force precisely $m$ selected choices. Each residual clique has even order precisely at the required parity. Conversely every legal selection extends by those private edges and arbitrary pairings in the remaining cliques. Check repeated $O$'s separately. This equivalence solves the trade decision at fixed second roles. Rank and lost-address independence are further tests. The constructions below give explicit first roles by smaller linear subproblems and require no matching oracle.

## Sharp cubic lower bounds on the odd template

Use [all seventy supports once plus two extra copies each](campaign64_cuts.md#a-fresh-78-before-and-after-the-role-assignment) of 0123, 0145, 2367, 4567. More generally take any 78 with every multiplicity odd. The [vertex projection](campaign63_survive.md#before-choosing-roles-at-a-fresh-78) forces $o=1$ since 35 supports contain each vertex. Then $R=0$. Thus $P$ is a cut up to complementation. Its weight is odd because each $J$ adds one pair and each $O$ adds six. Its smaller side $K$ must have size one or three. In either case
$$
B_{34}T(U)=|U\cap K|\bmod2,\qquad
T(t)=|t\cap K|+B_{23}u(t)\pmod2. \tag{2}
$$
Indeed each vertex occurs three times among the four triangular faces. Here $u$ ranges over the 21 coordinates above. A triple in $T$ records the parity of the number of readings.

* **One label.** Split the triples by absence or presence of this label. Call the counts $a,b$. The 35 four-sets containing the label give $a+5b\ge35$. If $a>0$, any selected outside triple needs a partner at each of its four outside extensions to a four-set, giving $a\ge5$ and $a+b\ge11$. If $a=0$, the pairs under the selected $b$ triples must be odd on every outside triangle, hence form the complement of a cut on seven vertices. Two cliques of sizes three and four are optimal. The minimum is **nine**, with 35 minimizers for this fixed $K$.
* **Three labels.** Write $a,b,c,d$ for counts of triples meeting $K$ in $0,1,2,3$ vertices. The 30 four-sets meeting it once require $3a+3b\ge30$. The five meeting it three times require $c+5d\ge5$. Thus the minimum is at least **eleven**. All triples internal to either side attain it. At equality $c=0,d=1$ and each of the 30 sets is covered exactly once. For each vertex in $K$, the selected pairs on the five outside labels form a matching, since two incident edges would overcover a triangle. For all three vertices these matchings cover the same triangles, namely the outside triples omitted from $T$. The difference of any two matchings is a cut, and has maximum degree at most two. Every nontrivial cut on five vertices has maximum degree at least three. Thus the same matching is used throughout. Conversely any such matching works, since outside four-sets contain an even number of triangles avoiding it and sets with two labels on each side get paired contributions. This gives $1+10+15=26$ minimizers for fixed $K$.
* Complementing $T$ preserves (2). The corresponding upper bounds are 47 and 45. The [full spectra](../artifacts/campaign65/fresh.json) each cover $2^{21}$ cochains and confirm both extremal multiplicities.

The reverse test prescribes one minimum of each kind. Assign each requested triple to a containing four-set. Pair off further four-sets sharing a triple so their contributions cancel. Put dimensions on singletons left over and a pair of different first roles with the same second role on each double supplement. Solve for the remaining first roles using two alternatives per movable slot. [Both actual lists](../artifacts/campaign65/fresh_moves.json) work for the pre-loss screens, each with seven dimensions. Their respective minimum binary circuit lengths are 22 and 28, with 55 and 61 distinct check columns. Both lose rank after a pair of erasures, at zero-based addresses $(3,44)$ and $(0,19)$.

## Changing a second role and changing a cut

Consider any two binary full trades with the same supports and formats, with **arbitrary reassignment of first roles everywhere**. The difference of their pair vectors is a cut plus an optional all-pairs vector, since $R$ is fixed. The difference cut has even side size by the parity of the number of $J$'s. Thus $B_{34}\Delta T$ has weight 0, 40 or 32 for smaller sides of size 0, 2 or 4 respectively.

One change of $b$ toggles two distinct triples inside its support. Their images under $B_{34}$ each have five entries with just their common support overlapping, so the change has weight eight. In particular **one change is impossible**. In the two minimum constructions all $213+213$ single changes were replayed against the unrestricted $B_{24}$ test and every one failed.

For at most three changes the difference cut must be trivial. If $\Delta T$ is nonempty and closed, pick a triple in it. Each of its five extensions needs a distinct partner, so there are at least six triples. Equality forces a full star on one pair. Indeed each extension contributes just one new triple, consisting of the new vertex and a retained pair. If two retained pairs differ, the two new vertices together with the first retained pair would form a four-set containing only one selected triple. On **distinct supports**, two changes therefore cannot work, since the two endpoints of a change determine their union. At three changes either the six toggles form the star or they cancel in a triangle of triples. In the latter case the three pairwise adjacent triples share one pair, since otherwise they lie in one four-set. Thus at three the support pattern must consist of a fixed pair plus a matching of the six outer labels or a triangle on three of them.

### Six distinct supports are necessary and sufficient for a cut change

Count changes of $b$, at most one per support. The following threshold concerns the cut of $P$ modulo all-pairs complementation.

* For a difference cut of size two, call its sides $A$ and $B$, with $|A|=2$. All 40 sets with one label in $A$ require odd coverage by $\Delta T$. A triple covers at most four, with equality only if it meets $A$ once. At five switches there could be at most ten triples, so all must attain equality. For each label in $A$ the corresponding pairs on $B$ must then be odd on every triangle. Each such pair family is the complement of a cut on six vertices, of size at least six. This requires at least twelve triples, a contradiction.
* For a balanced cut, 32 sets require coverage. A switch on a monochromatic support can touch eight of them. Every other support touches at most four. To see this, write the two toggled triples as $e+u,e+v$. The eight changed sets consist of $e$, one of $u,v$, and one label outside the support. If $u,v$ differ in color exactly four qualify. When their colors agree, a two-two support has four qualifying sets and a three-one support has two. At most two distinct supports are monochromatic. Five switches reach at most $16+3\cdot4=28$ required sets.
* To attain six, orient the triangles $234$ and $567$ cyclically. For every directed edge $u\to v$ replace $J(u,0;1,v)$ by $J(v,1;0,u)$. The pair difference is exactly the cut $01$ against the other six labels. The triple difference contains both extensions of each triangle edge by 0 and 1. Its four-set evaluation matches the cut, since every triple on the six outside labels contains an odd number of these edges. A four-set containing both 0 and 1 gets paired contributions.

The [literal embedding](sixtyfive/fresh_moves.py) fixes the six old rows and solves for a common remainder on the earlier template. Both completed lists have five dimensions, full rank and minimum circuits 24 and 26. Distinct check columns change from 62 to 58. The threshold is sharp under the stated screens. It does not impose a six-switch price on a search willing to change several copies of the same support or retire a format.

## Hiding order until after the first roles are committed

Use label 0 as anchor. Arrange the other seven labels cyclically modulo seven. Pick any six centers $i$ on the cycle. For each center use three supports $\{0,i,u,v\}$ where $u,v=i\pm t$ are opposite about $i$ for $t=1,2,3$. These supports are distinct. A triple with two different midpoints would imply three times their difference was zero modulo seven.

One bit at $i$ interchanges $J(u,v;0,i)$ with $J(v,u;0,i)$ on **all three** supports. This describes the two candidate completions. It preserves $P$ and toggles exactly the complete star on $0i$ in $T$, preserving (1). In the decision problem only the second roles are fixed by these bits. All first roles are available to the buyer. Supports, formats, addresses and the remaining second roles are public. The buyer must commit the entire vector of first roles by the decision date.

Suppose two different menus shared such a vector satisfying the full trade. For each changed center $i$ the common first role on each changed support must be 0 or $i$. The pair difference contributed there is either $0u+0v$ or $iu+iv$. Completed first roles elsewhere contribute no difference. Since the star changes are closed, the total pair difference would have to vanish or be all pairs. The latter is impossible because each contribution touches zero or two edges outside 0 while the complete graph there has 21.

For zero difference, let $I$ be the set of changed centers. Direct arcs from $i$ to $u,v$ for each choice of first role $i$. To cancel non-anchor edges every arc must have its reverse. Every outdegree is even, so every indegree is even. Edge $0j$ then has parity $|I|-[j\in I]$, since every changed center other than $j$ includes $j$ once among its outer endpoints. Vanishing at all $j$ is impossible for a nonempty proper subset of the seven centers. This also explains the control at seven. If every center changes, choosing 0 everywhere locally makes the pair difference vanish. The [independent linear test](sixtyfive/fresh_price.py) on all 127 nonempty masks permits only mask 127 at this difference stage. It does not certify a completion for that seventh-center control.

The [64 actual menus](../artifacts/campaign65/fresh_price.json) share one remainder. All pass full rank, dimension counts, the transversal tests and the circuit bound. The minimum circuits range from 20 to 30. Thus **six bits** are necessary and sufficient in a fixed-length message before committing first roles, even when the objective includes these screens. Sufficiency uses the displayed swap completions. A late disclosure leaves no common valid action even for two menus. This is a decision price for reaching the screens. None of the 64 lists survives all losses, with 53–66 distinct check columns.

## The seventeen-coordinate test

The [driver](sixtyfive/fresh.py) uses the seeded menus from LXIV and the identical elimination coordinates for the 23 free switches. It visits all choices on the first seventeen, the rest zero, in Gray order. At each full-rank point it tests the dimension and role quotas and all 255 nonzero binary relations for minimum weight at least 14. The same 105 transversal masks have rank 14, zero odd weights and minimum nonzero weight 16 throughout. All cases have the same odd vertex incidences and a full trade. Thus the check columns lie in an affine hyperplane avoiding zero and three-column dependence reduces to repetition.

| Free coordinates varied | Assignments | Full rank | Pass screens | Best distinct columns |
|---|---:|---:|---:|---:|
| 11 | 2,048 | 2,034 | 1,889 | 68 |
| 17 | 131,072 | 130,029 | 124,031 | 71 |

There are two leaders at 71. We test both. The [archived assignment](../artifacts/campaign65/fresh.json) at 56,669 has seven dimension readings, cut side 247, cubic weight 27 and minimum circuit 30. Equal-column pairs are $(2,36),(6,19),(8,12),(14,30),(16,35),(39,54),(58,75)$. Directly deleting 2 and 36 leaves rank 69 over the binary field, excluding an integer decoder. At three the same list fails on 14 and 55, at five on 3, 7 and 57, at seven on 8, 22 and 48.

The other leader at 82,276 has five dimensions, the complement of the cut at 3, cubic weight 33 and minimum circuit 30. Addresses 30, 58 and 63 share a check column. Deleting 2 and 48 already gives binary rank 69. The losses $(0,27,65)$, $(2,20,58)$ and $(9,42,51)$ fail at three, five and seven respectively. All indices are zero-based. Both leaders improve binary diversity and both lose the earlier first leader's success at seven.

### Projected losses versus the whole installation

[Independently](../test_composition65_fresh.py) test all 70 lists displayed or generated as witnesses here, namely the two leaders, two minima, two ends of the six-switch move and all 64 menus. In each, every triple of erasures preserves the constant input modulo nineteen and **all 20 directions in the common kernel of the 70 dimension settings modulo seven**. For the former count nonzero row sums. For the latter compute a basis of that kernel and restrict the physical rows to it. Normalize 20 independent restricted coordinates to give $I$, leaving a block $C$. A word of weight at most three would have a nonzero message of weight $k\le3$. Every column of $C$ has weight at least three, and every combination of two columns with both coefficients nonzero has weight at least two by checking the six normalized ratios. The block $C$ has full rank, supplying at least one further nonzero location when $k=3$. This proves the projected tests. The failures modulo seven of both leaders therefore require an input outside that dimension kernel.

The simplex differential predicts exact obstructions when a role is hidden, and the decision problem supplies a reason to retain closed stars that vanish under that differential. A next test would fix a minimum cubic pattern, optimize lost-address separation over the matching completions, and reverse the timing by fixing first roles before permitting reassignment of second roles. The omitted six free coordinates, other menus and other support multisets remain open. No list passed the binary loss requirement, so none called for an integral all-loss construction.
