# LXI · Three missing directions force the familiar fifteen-bit matchings

[Experiment](campaign61_observations.md) · [Local retirement law and plates](campaign61_observations_anchors.md) · [Small checks](sixtyone/observations_split.py) · [All cuts and support counts](../artifacts/campaign61/observations_split.json)

**Theorem.** Suppose a nonempty family of at most 128 old centres on the linear fifteen-bit Hamming board admits a matching and **three different direction labels are absent** from that matching. Then there are exactly 128 retirements. After translation the matching is among the fifteen covering assignments and 120 failures of [LX](campaign60_observations_balls.md#the-same-test-with-only-a-matching). Any new example at or below 128 must use at least **thirteen** different labels.

Keep the conditions on one common retired set $A$. At every $c\in A$ with chosen label $t$ all seven line moves $e_t+e_i+e_{t+i}$ must lead back into $A$. This is a closure condition. No assumption that the new balls cover or even that the reverse move is required has entered.

## Coordinate blocks

Let $Z$ be three missing labels. Take a three-space $V$ containing them, let $T$ be the four other nonzero labels in $V$, and $W$ the remaining eight outside. First fix the three bits on $Z$. In this slice write a centre as $(r,w)$ on $T,W$ and project to $r$. Two facts about the fibres above a four-bit vertex will suffice.

* A centre with label $a\in W$ forces a centre over every $r+e_i$, $i\in T$, by flipping $e_a+e_i+e_{a+i}$. Call $r$ marked if **any** of its centres has such a label.
* A centre with label $i\in T$ forces **four** centres over $r+e_i$, their $W$ words given by translating the four disjoint pair flips of difference $i$. Call this a demand at the neighbouring vertex. Demands of different directions at the same vertex overlap in at most two words. Indeed three answers would give two differences of pairs of answers. Their four-coordinate supports intersect exactly in the original shared two-coordinate pair, identifying its direction.

Consider all occupied $r$ in one slice. If none are marked, every $W$ word has four disjoint pair flips on the projected $W$ support. Thus this slice has at least 16 centres, with equality forcing four fixed pairs and therefore a constant label by [the disjoint flip lemma](campaign61_observations_anchors.md#when-the-directions-miss-a-dimension). If all centres use $W$ the projection is the full four-cube, also requiring 16, with equality one centre per vertex.

**Mixed slices of size at most 16 have only one marked vertex.** Here is the count. Write $a$ for the number of occupied vertices. In the mixed case at least one demand occurs, forcing three extras above $a$. Thus $a\le13$. Let $B$ be the vertex boundary inside this proper support, meaning its points missing a one-step neighbour. Each lies outside the marked set. From each such point take one demand. At a common destination there are at most four, with different directions, since each comes from a distinct neighbour. One demand costs at least three extra centres. Two or three cost at least five by the overlap bound. Four cost at least six since 16 incidences and at most 12 pair coincidences require at least seven centres by Cauchy's inequality.

Two marked vertices force $a\ge8$ by their two closed neighbourhoods. Every proper support with two or more interior vertices has $|B|\ge4$, and when $a\le10$ has $|B|\ge5$. These small facts can be checked on the $2^{16}$ masks, as in the archive. Hence for $a\ge11$ there are at least six extras, for $8\le a\le10$ at least nine. Both exceed budget. The same charge applies to **all unmarked vertices**, including any that geometrically lie in the interior.

## Independent missing labels

Write $Z=\{z_1,z_2,z_3\}$ independent. Then $T$ consists of their three pair sums, a line $L$, and $s=z_1+z_2+z_3$. A mixed slice with just one marked $r$ has all four neighbours. At each neighbour $r+e_i$ with $i\in L$, its assigned label requires one more occupied vertex.

* A label in $L$ requires flipping that whole line, giving $r+e_i+\mathbf1_L$.
* Label $s$ gives a demand at $r+e_i+e_s$.

These three additional vertices are distinct, whichever alternatives occur. Thus $a\ge8$ with at least seven unmarked vertices, already too expensive. Every occupied slice therefore costs at least 16, equality only in the two unmixed cases.

Project now on the three bits in $Z$. Write $P$ for their occupied words. Any word missing a one-step neighbour can have only labels from $L$. A label from $W$ or $s$ would require every single neighbour in this projection. In a boundary slice each $W$ word must occur at least twice, since flipping $L$ leaves $W$ unchanged. Its price is at least **32**. Furthermore each boundary word in $P$ admits disjoint moves on its three bits, a singleton and the complementary pair. For $i=z_1+z_2$ they come from the lines $\{i,z_1,z_2\}$ and $\{i,z_3,s\}$.

A nonempty binary family admitting $d$ disjoint nonempty flips at each point has size at least $2^d$ by splitting on any varying bit. At equality no point can have $d+1$ disjoint flips, since it would retain $d$ in one child of size $2^{d-1}$. Thus $|P|\ge4$, and if there is an interior point then $|P|\ge5$. With all boundary, the labels lie in a two-space and the earlier rank bound already gives the classification. A proper $P$ of size at least five with some interior and $b$ boundary vertices has $|P|+b>8$, by checking three-cube supports. This costs more than 128. Therefore the only remaining case is all eight slices of size 16.

In a slice entirely labelled in $T$, equality forces the constant $s$ since $L$ would cost 32. The $W$ projection is a four-pair cube. Along each pair edge just the $s$ bit of $r$ flips, so only two $r$ words occur. Each of the three adjacent slices inherits all sixteen centres with one fixed two-bit translation on $T$, by the moves through $s$ and each $z_j$. This cannot give the full sixteen $r$ words required in a slice with labels in $W$. Therefore all slices have the same kind. The assignment is constant or lies entirely in the affine half $W$.

## Collinear missing labels

Now $Z$ is the nonzero part of a two-space. Its other cosets $T,B,C$ have size four each, with $W=B\cup C$. The preceding four-bit argument works with **any one** of $T,B,C$ as its projection. All labels require every one-bit neighbour on $Z$, so all eight slices occur.

If a slice of size at most 16 has labels in two or more cosets, for each used coset exactly one projected word can occur on centres assigned a label elsewhere, by the mixed-slice bound. Three used cosets are impossible. From a centre labelled in $T$, a required move with one bit in each coset changes both distinguished words in $B,C$. Its destination would have to be labelled in both.

Suppose the used cosets are $T,B$. Write $p,q$ for their distinguished words. A centre with assigned $t\in T$ has $B$ word $q$. Each move through $t,b,t+b$ changes $q$, so all four destinations must have labels in $B$. Therefore the original $T$ word was $p+e_t$ and the new label is necessarily $b$, by the reverse reasoning. All states have forms
$$
(p+e_t,q,w),\qquad (p,q+e_b,w').
$$
Every label in the two blocks occurs. From the first form with label $t$, go by $b$ and then to $u\in T$ different from $t$. The new $C$ word is
$$
w+e_{t+b}+e_{u+b}.
$$
As $b$ varies there are two different answers. Thus every label has at least two states. This proves size at least 16 and, at equality, projection sizes $5,5,16$. Indeed the two $C$ words at each label differ in all four positions. Different labels in $T$ give different syndrome sums on $C$, and the $B$ words on $C$ have the opposite parity. A single-coset equality instead has constant label and projection sizes $2,16,16$ by its four-pair cube.

It remains to check the slices can coexist at this price. A move through $z\in Z$ sends each labelled centre to the next slice with the two positions $t,t+z$ changed within its own block. For a constant assignment this is a fixed translation. In the two-block case it simply permutes the four protruding words of each block by $t\mapsto t+z$, keeping $C$. Both are injections, hence bijections at size sixteen. The projection sizes force exactly the same active blocks in every slice. One or two cosets of this two-space lie in an affine half, as seen on the two-dimensional quotient. Apply the two square identities of LX there.

The count permits choosing any three missing labels. The 35 collinear and 420 independent triples exhaust the possibilities. The returned lesson for [adaptive readings](campaign61_observations_forest.md) is that two incompatible local types can still share a bill in isolation. Here the number of projected states, observable before specifying the remaining assignment, forces one common type on the whole board.

## A constraint on the remaining cases

Take any of the fifteen labels $t$ and project each centre to the seven parities on pairs $\{i,i+t\}$. This belongs to the seven-bit syndrome-zero board, with coordinate labels the nonzero cosets modulo $\langle t\rangle$. A centre assigned $t$ has all its demands in the same fibre. Every other centre has one local move and six moves projecting in pairs to the three lines through the assigned coset. In particular every occupied fibre has at least two members. A fibre with *only* $t$ would itself contain the full 128-point cube, so any new example requires every occupied fibre to support an assignment in the quotient. With thirteen distinct labels at least six projected directions must be available between these fibres.

The [test](../test_composition61_observations.py) checks every projected subset of size at most ten containing zero. For each vertex it retains all directions whose three neighbours are present, demands a nonempty menu everywhere and then tests their combined union. Only 210 subsets meet the requirements, all of size ten. Thus every new example must occupy at least ten of the sixteen fibres for **every** $t$. This count does not decide which demands can be lifted by one physical assignment. That remains an obstruction to closing the unrestricted case.
