# Four missing cuts at one endpoint

[Prediction](fiftysix/cuts_plan.md) · [Earlier losses](campaign55_peripheral.md#losing-a-cut-in-a-different-observation) · [Definitions and positive inverse paths](campaign54_roots.md) · [Checker](fiftysix/fourlost.py) · [Data](../artifacts/campaign56/fourlost.json) · [Tests](../test_composition56_fourlost.py)

**The largest ambiguity among nonconstant profiles after four known erasures is four at a common endpoint.** This is sharp for both the gap and the displacement menu. Forget the endpoint and the gap maximum becomes five. The displacement maximum stays four. The bounds are uniform over lengths and public weights. The witnesses below use length 20 with an endpoint and length seven for the extra gap possibility.

A binary record of length $n$ has $s\ge2$ occupied sites. Each distance $d$ between successive occupied sites contributes a block of $d$ copies of $d$ ending at the latter site. Write $g$ for that cyclic gap profile, $Q=\sum g_i$ and $R_i=Q+n^2-2ng_i$ for the clean displacements. Each run of $d$ has length divisible by $d$. In a nonconstant profile splitting the runs determines the occupied sites uniquely. We retain the full date of every surviving answer. The word and the actual incoming path are different targets if the endpoint is hidden.

## Displacements determine all surviving gaps through six losses

Suppose the surviving $R$ agree, with at least one survivor. The surviving $g$ must differ by a uniform integer $h$. If nonzero, exchange the profiles so that $h>0$ and $Q_A-Q_B=2nh$. Think of the $s$ individual arc lengths in each profile. For every $a>6$, all arcs of length $a$ in $A$ can be injected into distinct arcs of length $a-h$ in $B$. Indeed at least one date of each such arc survives. If there are $u$ copies and only $v<u$ candidate arcs in $B$, then $au-(a-h)v\ge a>6$ dates have been erased. Different $a$ have distinct images.

Match the remaining lengths arbitrarily. Each matched large pair contributes $a^2-b^2=2ha-h^2<2ha$. For the small pairs the remaining sum of $b$ is at least the remaining sum of $a$. Use
\[
 a^2-2ha\le a^2-2a\le5a-6\quad(1\le a\le6),\qquad 5b-6\le b^2
\]
where the second inequality uses integrality. Thus the small pairs contribute at most $2h\sum a$. Equality overall would require no large pairs, $h=1$, all $a$ in $\{1,6\}$ and all $b$ in $\{2,3\}$. There can be no surviving pair with $a=b+1$ in these sets. This contradiction proves the assertion. Consequently $Q$ is also fixed. The argument does not need a common endpoint.

## A four-hole counting lemma

Call the erased sites holes. For each value $d$, its missing count modulo $d$ is known. After taking the least nonnegative residues, the remaining multiset consists of whole blocks. Both their total length and their number are fixed, the latter by $\sum 1/g_i=s$. Among partitions of at most four with a specified number of parts the only ambiguity is $4=1+3=2+2$. Thus the missing multiset is unique except for **1333 versus 2222**, with no other missing symbols. Their contributions to $Q$ differ, so displacement readings keep them apart.

Here are two useful rules for a fixed multiset.

1. If $d>1$ occurs at just one hole, its possible sites lie at the ends of a single arc of observed $d$'s between consecutive holes. Indeed among the observed runs of $d$ at least one has length indivisible by $d$. The single missing $d$ must attach to it. This also covers a join of two such runs. Different flexible symbols require different arcs.
2. Start just after an observed non-$d$. At any hole assigned a non-$d$, the number of $d$'s before it from this start is divisible by $d$. Thus the number of *hidden* $d$'s before that hole is fixed modulo $d$, whenever it does not itself receive $d$.

We bound the number of orders for every multiplicity pattern.

* **4 or 3+1.** There are at most four permutations.
* **2+2.** Choose a repeated $d>1$. If there is a known non-$d$, the two holes missing $d$ have distinct roles in linear order. No hole can occur both first and second in different completions, since its preceding hidden count would differ by one. Thus there are at most $2\cdot2$ choices by splitting the four sites between roles. If all observed sites carry $d$, then between the two non-$d$ holes the number of intervening sites is divisible by $d$ in each direction. Their possible pairs form a triangle-free graph. Three dates in increasing order cannot have all three differences equal to one modulo $d$. On four vertices there are at most four such edges.
* **2+1+1.** If the singles both exceed one, rule 1 gives at most four choices. Otherwise the singles are 1 and some $c>1$, and the repeated value is $d>1$. If $c$ is fixed, at most three choices remain. If it can move between two ends of an observed $c$ arc, start after this arc. The possible holes for $c$ are first and last. For each choice of where to put 1, there is at most one possible position for $c$. Indeed at an interior 1 the two choices would violate rule 2 for $d$.
* **Four different symbols.** Select three greater than one. A fixed position leaves at most four choices. Otherwise the three distinct arcs of rule 1 form a path on four vertices. Assigning them distinct ends leaves one unused vertex, which determines the assignment by working inward from the leaves. There are four choices.

## Where the fifth candidate goes

Only the two different multisets could give five candidates, and all four placements of the 1 must work. If a surviving non-3 exists, start after it. In a 1333 completion the prefix through just before the 1 consists of complete 3-blocks interspersed with fixed non-3 positions. Between any two alternative locations of the 1 there can be no fixed non-3, since the prefix counts of 3 there would differ by one. Hence consecutive possible locations are separated by a positive multiple of three. Then the two interior holes have fixed neighbors equal to 3, making 2222 impossible.

So all survivors equal 3. The four holes must split into two adjacent pairs to admit 2222. Write $n=3s-2$. In the 1333 completion with exception at date $j$, the occupied sites are $j-1,j,j+3,\ldots,j+3(s-2)$ modulo $n$. Moving the exception one step forward rotates the word one step. The incoming residue on sorted occupied sites $t_0<\cdots<t_{s-1}$ is
\[
                B=\sum_i 3^{s-1-i}2^{t_i}\pmod{3^s}.
\]
It is nonzero modulo three. If the last site is unoccupied a shift doubles $B$, impossible at one endpoint. Thus the starts $j<k$ of the two adjacent pairs must both give occupied site $n-1$, which requires $j,k\equiv0\bmod3$.

Now compare exceptions at $j+1$ and $k+1$ modulo $n$. The sorted occupied lists differ exactly at indices $j/3+1,\ldots,k/3$, by two dates at each. This also holds if $k=n-1$, when the second exception is zero. Each power-of-two difference has 3-adic valuation one. The term at $k/3$ has strictly smallest total valuation $s-k/3<s$. Hence the two residues disagree. This removes the fifth candidate.

## Sharpness and paid marks

At length seven leave three consecutive 3's visible. The four remaining dates can all be 2, or any one can be 1 with all others 3. All five profiles are nonconstant of weight three. At length 20 use the four weight-two records with consecutive ones ending at dates $1,7,13,19$. Erase these dates. Every surviving gap is 19 and every displacement agrees. Each residue is 5 modulo nine. The [archive](../artifacts/campaign56/fourlost.json) reconstructs all four positive paths ending at 8. The only positive surviving stem for each candidate is at its own predecessor, where it reads 2. Thus three additional single-stem questions are necessary and sufficient on this family. This last assertion concerns the displayed family.

Keeping just the first two or three endings and shortening the calendar to 8 or 14 gives the earlier sharp controls. The finite census over all nonconstant words of lengths 5 through 9 checks every four-date deletion and each public weight. The four columns are gap, gap with endpoint residue, displacement and displacement with endpoint residue. Constant profiles, unknown erasure locations and independent changes of the displacement observation require different information.
