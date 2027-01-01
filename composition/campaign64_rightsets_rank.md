# The binary optimum without a retention promise

[Prediction](campaign64_rightsets_predictions.md) · [Unconditional rank theorem](campaign63_rightsets_rank.md) · [Twelve-position search](sixtyfour/rightsets_all.py) · [All cosets and spans](../artifacts/campaign64/rightsets_all.json) · [Circuit check](sixtyfour/rightsets_basis.py)

**On binary walk 19 there are exactly 387 optimal unordered fifteen-term decompositions.** All contain the full term $(195,32,6)$. This classification concerns the specified tensor over $\mathbb F_2$ with its original three nine-coordinate legs, modulo reordering the summands. In particular it allows completely different first labels and replacement of every dyad, subject only to producing the tensor. We did not impose any of the previous retention constraints.

## Start with the possible spans

Use $T,T_0$, the isolated term $(x_*,y_*,z_*)=(195,32,6)$, and the linear forms $\eta(y)=\langle 54,y\rangle,\ \xi(z)=\langle4,z\rangle$ as in LXIII. The two forms take value one on their respective starred vectors. The slices of $T_0=T+x_*\otimes y_*\otimes z_*$ form an eight-dimensional space $Q$ inside $\ker\eta\otimes(\ker\xi\cap\{z_8=0\})$, with coordinates numbered from zero. The two independent dyads of the pair $B=\{(1,8),(6,32)\}$ already belong to $Q$.

First classify minimal presentations of $T_0$ in this eight-by-seven matrix geometry. Its rank is fourteen. For each such presentation the fourteen dyads are independent, else elimination would reduce its rank. Their space $H$ contains $Q$. Start **another** basis of $H$ with $B$ and extend with dyads from the presentation. Every additional basis element occurs on at least one slice, or the rank would fall. This argument forces the tested pair into a convenient basis of every possible space. It does not force both into every basis of a space.

On the six-dimensional quotient $Q/\langle B\rangle$ enumerate linear coordinate maps on twelve positions with every position used. At every reading the Hamming weight must dominate the smallest matrix rank of its four lifts. Lexicographically order the positions, breaking previous ties as each row is added. Impose all 63 inequalities, as in the [eleven-position proof](campaign63_rightsets_rank.md#eleven-addresses-fail). This gives **1,058,154 arrays**.

In a tight reading at weight $k$, the actual representative must have rank $k$. Removing any specified summand drops rank. For each minimal-rank lift list every dyad that lowers rank, modulo $B$. In a rank factorization $UV^t$ the choices are $(Ua)(Vb)^t$ for $a^tb=1$. Necessity follows from containment in both column spaces and rank drop of $I+ab^t$. Each common position has to work in every reading using it. Branch on a short intersection, subtract from every affected residual, and repeat the rank and independence tests. It suffices to intersect only some tight readings before the next level. They give a superset, and a leaf is checked on every reading. There are no calls requiring fallback to the unrestricted domain. The [placement procedure](sixty/rightsets_ten.cpp) uses the same representation as before with the address count and kernel size adjusted by the producer.

At depth twelve 52 leaves survive, giving **43 distinct unordered sets of dyad cosets**. Take every genuine dyad in every coset and solve all first labels by exact elimination. The 172 presentations containing both tested dyads determine **nine** different fourteen-dimensional spaces. No new space can arise from another basis by the initial exchange argument.

## Do not confuse the tested pair with the requested lists

List all dyads in each of the nine spaces by examining every nonzero vector. Take all independent fourteen-subsets and solve their first labels. These supports are disjoint as families of bases because a basis determines its span. Reconstruct the entire tensor after adjoining the starred term. The comparison with the [packed lists](../artifacts/campaign56/sevenlabels.json) and [additional flips](../artifacts/campaign58/rightsets_rank.json) has no omissions or extra lists. The full answer follows already by elementary matroid structure once the nine spaces are in hand.

| Spaces | Dyads available per space | Independent bases per space | Total |
|---:|---:|---:|---:|
|2|16|9|18|
|3|17|27|81|
|4|18|72|288|

The [relation ledger](../artifacts/campaign64/rightsets_basis.json) gives all vanishing triples. Their indicator vectors are independent, with count exactly the nullity. Thus they generate **all** relations. Two disjoint triples occur throughout, each giving three ways to keep two. In the 17-dyad case a third disjoint triple contributes another factor of three. In the 18-dyad case there are two additional triples sharing one dyad. On their five entries choose three, excluding either complete triple. The remaining $\binom53-2=8$ choices work since the only other relation has size four. This gives $3^2\cdot 8=72$. No exchange within a circuit changes the rank, although it can change which input carries a first label.

## Why this also settles the original tensor

On every compact fourteen-list, the fourteen $x\otimes y$ are independent even after including the additional starred term. The [archive](../artifacts/campaign64/rightsets_all.json) records zero failures and checks that first label 195 appears exactly once, on that term. For any presentation of $T_0$ inside the two kernels of length at most fourteen, deleting coordinate 8 of $z$ leaves the represented tensor unchanged. It cannot lose a term by the rank bound. On the resulting compact list, the missing-coordinate equation is a zero linear combination of the independent $x\otimes y$. Thus every deleted coefficient was zero.

Take now any fifteen-term presentation of $T$. Choose $i$ with $\eta(y_i)=1$ and $j$ with $\xi(z_j)=1$. Such terms are required by the two nonzero contractions. Suppose they can be different. Project the second leg along $y_i$ and the third along $z_j$ onto the respective kernels. This kills at least those two terms, fixes $T_0$ and replaces the starred term by
$$
          x_*\otimes(y_*+y_i)\otimes(z_*+z_j).
$$
Adding this correction gives a presentation of $T_0$ in the two kernels of length at most fourteen. Rank forces exactly fourteen with a nonzero correction. The missing-coordinate argument applies, so this is one of the compact lists. Yet it contains first label 195 *before* adjoining the starred term, impossible.

Therefore the two contractions are each supported on a single common summand. Over this field the first contraction forces its $x,z$ to be $x_*,z_*$, the second forces $y_*$. Every remaining term lies in both kernels. Apply the same missing-coordinate argument again. This proves that the nine-space computation exhausted the original problem.

There is a second compulsory **dyad**, $(26,128)$, besides $(32,6)$. Its first label ranges over $128,144,384,432$. Requiring a fixed product address and requiring the entire corresponding tensor summand consequently have different effects. This predicts a difference between two withdrawal contracts and gives a direct test of the [appointment distinction](campaign64_rightsets_marks.md).

## Inventory when a report can be withdrawn

[Card types and complete subfamily optimization](sixtyfour/rightsets_basis.py) · [Installed deck](../artifacts/campaign64/rightsets_basis.json)

Buy cards before any withdrawal. When the loss is disclosed select an optimal list on the survivors. Each card can supply one of its terms. A duplicate is a separately removable physical copy. Compare a card permanently marked on all three legs with one permanently marked only on its final two, whose first leg can be assigned at service.

**With all three legs fixed the price for $r$ withdrawals is exactly $15(1+r)$.** A remarkable private-point certificate is available even though only one full term is common to all the lists. There are 109 possible cards. Join cards appearing together in any optimum. The producer gives a proper 15-coloring, obtained by repeatedly choosing the card with the fewest open colors, breaking ties by decreasing frequency then the numeric triple, and taking the first available color. Success here is verified by checking all 387 lists. Every optimum is a clique of size fifteen, so every color must occur exactly once. If some color has at most $r$ physical cards all can be removed. Duplicating one optimum attains the bound. The colors give fifteen disjoint necessary sets even though no termwise argument using only the globally common card would find them. This is the reverse application of the [private appointment bit](campaign64_rightsets_marks.md).

### When only product addresses are physical

For one withdrawal there is also a complete minimization over the 387 lists without enumerating their power set. Separate the two copies of the compulsory dyad $(32,6)$. On all other dyads form the components generated by the triples of the nine spaces together, keeping isolated vertices. Every basis of a specified space factors over these components. Indeed all its ambient dyad relations are sums of the indicated triples, so its independent choices in different components can be combined freely. The producer also checks equality between the product of the projected family sizes and the actual number of bases.

Fix any nonempty family of spaces $F$. For a component let $S$ be the set of distinct cards purchased and require that each member of $F$ have at least one local basis choice contained in $S$. Let $I$ be the intersection of **all** such choices over all members of $F$. The local price is
$$
                          |S|+|I|.
$$
Any element of $I$ needs a duplicate. If a single card outside $I$ disappears, at least one space has a local choice avoiding it. Use this same space on every other component, where no fault has occurred. Conversely take for $F$ all spaces providing a complete basis before any damage. Withdrawal can only reduce the family, so every card in the indicated intersection must already have a second copy. This proves sharpness by minimizing locally over all $S$ and globally over the 511 possible families. The use of a single failure is essential to this argument. Two damaged components might each require a different space.

The direct price is **26**, versus **30** on complete cards. Exactly four of the 511 subfamily optimizations attain 26, each a single 18-dyad space. The archive gives the actual cards and the selected list after every deletion. The twelve-position repeat used the same placement rules with scratch vectors retained per depth, after a first replay stopped at a CPU cap. The two completed outputs agree including the recursion counts.

## An exact retraction for every number of withdrawals

The single-failure computation suggests a much stronger result. For $r$ withdrawals write $t=r+1$. The optimum number of physical product cards with a freely assigned first leg is
$$
                     \boxed{13t+2(t\bmod 2)}.
$$
This compares with $15t$ for fixed complete terms. The first six prices are $15,26,41,52,67,78$. The parity correction is essential.

The reason is a **retraction of the 387 lists onto 72** preserving the full deletion problem. Treat the lists as sets of addresses $(y,z)$. Collapse 51 addresses onto 19. Here is the full rule in the zero-based numbering of the [component table](../artifacts/campaign64/rightsets_basis.json). Write $C_i$ for component $i$ and use square brackets for positions within it. Unlisted addresses on the smaller system map to themselves.

* Keep $(32,6)$. On $C_0$ keep $(1,8)$, mapping every other address to $(64,8)$ or $(65,8)$ according as its first entry is even or odd. Keep $C_1$.
* On $C_2$, identify the five groups of indices $(0,1,5),(2),(3,4),(7,9),(6,8,10)$ with their respective first entries. Call these five images $A,B,C,D,E$. Also send the sole addresses of $C_7$ and $C_{28}$ to $A$.
* All remaining components are singletons. Identify the components in each row below, keeping the first representative.
$$
\begin{gathered}
 (3),\quad(4,5,6,8,29),\quad(13,14),\quad(11,24,23,9,10),\\
 (18,15,16,12),\quad(25,17,20,19),\quad(27,26,21,22).
\end{gathered}
$$

The [independent test](../test_composition64_rightsets.py) checks directly on all lists that their images are precisely the following 72 members of the original family. Each image still has fifteen addresses. Include the eight fixed addresses, choose two of three independently in each of the first two components, and choose any three of $A,B,C,D,E$ except $ABC$ and $ADE$. The choices are independent. In particular mapping a deck card by card leaves the identities of physical copies available for any specified withdrawals. Every feasible response on the larger deck maps to a feasible response on its image deck. Conversely the entire smaller family is present in the large family. This proves equality of the optima without assuming that two damaged components can choose different spaces. It would fail as a proof about complete cards, since the first leg can change in passing to the representative list.

Each fixed address costs $t$. On either simple triple the sum of any two inventories must be at least $t$, since erasing both leaves only one direction. Balanced inventories attain the minimum $\lceil3t/2\rceil$. For the five remaining addresses let their multiplicities be $a,b,c,d,e$. The conditions are
$$
 b+c\ge t,\qquad d+e\ge t,\qquad
 a+\min(b,c)+\min(d,e)\ge t.
$$
Indeed any loss preventing a valid triple leaves a subset of $ABC$ or $ADE$ or of a two-element set meeting $BC$ and $DE$ once each. Erasing the complements of these maximal failures gives the stated tests. This part costs at least $2t$. At equality, $a=0$ and each pair sums to $t$, making the last inequality impossible for odd $t$. Split both pairs evenly up to rounding and add one copy of $A$ precisely for odd $t$. Adding the four contributions proves the formula.

The [loop experiment](campaign64_rightsets_return.md) puts this finding in perspective. A small description on each static state need not permit reversible updates. The map here is stronger than a pointwise compression. It commutes with every deletion of labeled physical positions, and inclusion of the smaller family supplies a section. No linear map on the original tensor entries is asserted. A reverse test would force the labels of the surviving product cards to be reused unchanged after each deletion, asking whether a small amount of extra state restores an optimal controller, as in the one-bit loop rule.
