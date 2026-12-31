# Three omissions before the deficiency reaches three

[Movement](campaign60_movement.md) · [Stars and the Hall induction](campaign60_movement_search.md) · [Predictions](sixty/movement.md) · [Reconstruction](sixty/movement_parallel.py) · [Witnesses](../artifacts/campaign60/movement_parallel.json) · [Tests](../test_composition60_movement_parallel.py)

**On arbitrary job supports at deficiency at most two, the named stars of the triple omissions determine the entire colored triple system.** The observer keeps the names of the sites. A color records all possible occupied site sets after omitting three jobs, equivalently all possible complementary hole sets. At a named star one receives a multiset of colors and loses both other job names. The recovery proof applies at every size. In particular any identification of two anonymous star lists in this range is already a color-preserving isomorphism.

The key is to read a smaller assignment problem back out of the colors. Looking at degrees of the nonempty colors alone loses that smaller problem. At deficiency three the [nine-job example](campaign60_movement_search.md) shows that the unrestricted conclusion already fails even up to permutation.

## The empty colors reveal sizes

Write $E$ for the triples whose removal permits all other jobs to be placed. Once $E$ is known with names the earlier Hall induction reconstructs all colors. At deficiency zero or one the triples outside $E$ form at most one complete clique. At deficiency two, pairs whose omission permits a full placement are the bases of the rank-two dual of the job transversal matroid. Its $z$ loops are the jobs required in every maximum placement. The $m$ other jobs, called active here, split into parallel classes. A valid pair takes members from two different classes. A triple lies in $E$ exactly if it contains such a pair, by extending its matched jobs to a basis. Consequently the missing triples are all triples inside one parallel class together with the common loop set.

For a member of a class of size $p$, its number of empty entries is $h_p=\binom{z+p-1}{2}$. For a loop it is

$$
 h_*=\binom{z-1}{2}+\sum_P\left(h_{|P|}-\binom{z-1}{2}\right).
$$

If the positive support induces just one clique this is recognized by having all possible incident triples within it missing. The all-present case is immediate as well. Otherwise, when $z>0$, at least two classes contribute and the maximum missing degree is strictly greater than all active ones. Its multiplicity is $z$ and the maximum exceeds $\binom{z-1}{2}$. When $z=0$, a positive maximum of multiplicity $b$ is at most $\binom{b-1}{2}$ since each largest class has size at most $b$. Thus the loop set and each relevant class size are identified. Degree zero needs no assignment since its triples all belong to $E$. Each relevant singleton determines itself. The only problem left is grouping the members of **repeated sizes $p\ge2$**, hence $m\ge 2p$.

## Removing the compulsory jobs from the readings

Let $U$ be the union of the active supports. Every maximum placement of the active jobs fills **exactly** $U$. Its size is $m-2$. Indeed any active job can be omitted from such a placement. Were a neighboring site unused in one of them, the switching of maximum matchings along paths with job endpoints would let one omit that job while keeping that site free. Adding the job there contradicts maximality. This is the same exchange as in the two-hole argument.

We can read $U$ from the stars. With no loops, take the union of all occupied observations. Each site of $U$ survives some additional omission from a maximum placement since $m\ge4$. With loops, take the **intersection** of all occupied observations incident to any loop. A valid such triple removes one loop and a valid pair, so every observation contains $U$. Every site outside $U$ can be omitted from at least one such observation. If a maximum placement uses that site, remove the loop using it.

At each active star project the occupied observations onto $U$, retaining just those with $m-3$ occupied sites there. Omit a color if it now has no such observation. For an originally valid triple this removes precisely the entries involving a loop. A placement of the remaining active jobs always extends by placing the loops outside $U$, as in any one maximum placement. A loop might also have occupied a vacant site of $U$. The size test discards those additional occupancies. We now have exactly the active stars of **valid** triple omissions with the loops removed.

For instance the job masks $1,2,1,2,7$ on three sites have one compulsory job, the last. Omitting jobs zero, two and three leaves masks 2 and 7. Both 3 and 6 occur as occupied masks. Including both projections could falsely report simultaneous coverage of the two active sites.

## A minimal lost site set recovers an entire class

Fix a repeated class $P$ of size $p$. The active jobs outside $P$ form a circuit. They cannot all be placed since their complement contains no valid pair, but any proper subset can be. By Hall's theorem their joint support has size exactly $m-p-1$. There are therefore $p-1$ sites in $U$ touched only by jobs of $P$. After omitting two members of $P$ and any one outsider, the remaining jobs are placeable yet cannot cover all those sites.

Search subsets $S\subseteq U$ in increasing size. For each, the projected stars give the vertex degrees of the family $F_S$ of valid active triples for which the remaining active jobs cannot simultaneously cover $S$. We need only those $S$ minimal with $F_S$ nonempty. Every proper subset can be covered for every valid triple. As in the original induction this leaves a single inequality. Writing $R$ for the active jobs touching $S$,

$$
 e\in F_S \quad\Longleftrightarrow\quad
 e\in E,\quad e\text{ active},\quad |e\cap R|>|R|-|S|.
$$

The excess on the right is at least one. Otherwise some valid pair meeting $R$ could not leave a full matching covering $U$. If the excess is one, $R$ belongs to a single parallel class by the same pair test. For a minimal failing subset of the $p-1$ private sites the excess must be one, since a valid triple removes at most two of $P$. Set $r=|R|$, with $2\le r\le p$. The failed triples consist of two members of $R$ and one outsider to $P$. Their observed degrees are

| Members | Degree | Multiplicity |
|---|---:|---:|
| $R$ | $(r-1)(m-p)$ | $r$ |
| $P$ outside $R$ | 0 | $p-r$ |
| Outside $P$ | $\binom r2$ | $m-p$ |

The first degree is larger than the last since $m\ge2p$. **Recover the whole class by taking the high and zero degrees together.** Two possible ambiguities must be excluded because the observer has no prior way of recognizing a private site.

* Excess two would give all valid triples inside $R$. Every member of $R$ is then incident to some failed triple, since one valid triple exists. The positive support would have size $m-p+r$. Let $b$ be the largest active class size. Repetition of size $p$ implies $m-p\ge b$. Each positive degree is therefore at least $\binom{b+r-1}{2}-\binom{b-1}{2}>\binom r2$. This contradicts the table.
* For excess one on a possibly different class $P'$, its outsiders all have equal degree. Their number is at least $p$ because some size-$p$ class lies elsewhere. To mistake these for the high group would require $r=p$ and exactly $p$ outsiders. Then there are exactly two size-$p$ classes, no zeros, and the same strict degree comparison precludes reversal.

This recognizes every needed class and rejects spurious groupings. Together with the empty-color step this finishes the proof. Only the projected degree observations are used to find the partition.

## Controls and return

For 48 explicit populations, give each parallel class private sites equal to one less than its size. Use all-to-all or path supports on these sites, plus one common site per class beyond two. The first job in each class can use any common site. Add up to two compulsory jobs with individual outside sites, allowing them also to visit the whole active support in some trials. This yields exactly the specified valid pairs. The algorithm receives only the stars and recovers all 106 repeated nonsingleton classes. The tests interleave their job names and replay every nonempty support multiset on three sites with five jobs of rank three. The latter caught an early implementation omission of repeated singleton classes when there were two loops. The example $1,1,1,2,4$ forces the three singleton clauses.

The next test is whether some part of this proof survives in the interval case at deficiency three. All nonempty colors then coincide, so the projection cannot by itself supply the missing distinction. Allow one extra omission on a held-out subpopulation to expose an active site set. Return the resulting test to the [stock disjunction](campaign60_movement_stock.md) by probing whether the addresses outside one compulsory set identify the next required set without solving another full feedback game.
