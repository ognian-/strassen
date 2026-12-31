# A five-client code can fail when three such demands coexist

[Decision rule and budgets](campaign60_lag.md) · [Single-state sections](campaign60_sections.md) · [Chart check](sixty/lagsections.py) · [All clients and prices](../artifacts/campaign60/lagsections.json) · [Physical contacts](../artifacts/campaign60/lagstock.json)

Choose a single state satisfying a requested Jones prescription. The sender knows which prescription. The installer sees a possibly damaged word before selecting the state. At one substitution and two erased positions a minimal incompatible family of five prescriptions needs **four bits**. We found a list of six *positive union answers* in which every four fit, the only minimal failures have size five, and **five bits** are required. The same six-client experiment occurs on the physical sixteen-stock instrument with exactly the same common choices up to domination. It recovers its entire noisy bit price and its least inventory when that price beats repetition.

## What an individual minimal failure guarantees

Let $k\ge2$ clients have no common action while every proper subset has one. Each $i$ has a private action working for everyone except $i$. No action can do better than one of these. Consequently coding is equivalent to assigning $k$ binary words so that no received word can arise from all $k$. If a label can be ruled out, use its private action. This conclusion concerns this fixed roster and allows a different action at every received word.

At **one substitution**, $e+2$ bits are necessary by erasing $e$ and changing the last surviving bit. At that length a received word on two surviving columns is impossible from exactly its binary complement among the four possible pairs. Thus every pair of columns must realize all four patterns. The largest number of such columns on $k$ rows is

$$
 c(k)=\binom{k-1}{\lfloor k/2\rfloor-1}.
$$

Here is a short proof of this binary covering-array bound. Complement columns to have size at most $q=\lfloor k/2\rfloor$. For two or more columns their supports form an intersecting antichain. Raise its smallest members a level at a time to distinct supersets. At size $r<q$ the bipartite graph to level $r+1$ has left degree $k-r$ and right degree $r+1$, so counting incidences supplies Hall's condition. No new set can be contained in another old one by the antichain condition. Intersection persists. In a cyclic ordering at most $q$ of the resulting $q$-sets are consecutive arcs. Fix one such arc. The other possible starts are $1,\ldots,q-1$ steps forward or backward. Pair shifts $i$ and $i-q$ to obtain disjoint competitors. Averaging the arc count over permutations yields $q\binom{k}{q}/k$. Conversely all $q$-sets through a fixed row have nonempty intersection, both differences nonempty, and union smaller than $k$ for every distinct pair.

So the price is $e+2$ precisely when $e+2\le c(k)$, and $e+3$ otherwise by repetition of a binary choice. The following clients come from the [actual charts](campaign60_sections.md). The checker reconstructs each private state and verifies nonexistence of a common state. The large column counts are proved by the formula.

| Clients | $k$ | $c(k)$ |
|---|---:|---:|
| One address with $P=0,Q=0,R=1$ |3|1|
| Two negative single-site and three negative two-site requests |5|4|
| Positive unions on six sites |8|35|
| Negative branches on six sites |10|126|
| Negative unions on eight sites |21|167,960|
| Negative branches on eight sites |35|2,203,961,430|

In the five-client example use three of six sites, require absence of 0 and 1, and forbid each pair of 2,3,4. Any triple avoiding 0 and 1 contains at least two of 2,3,4. Dropping one pair permits that pair and site 5. Dropping a singleton permits that site with 2 and 5.

For **one five-client failure** the price extends to every $f\ge1$. At $e\le2$ it is $2f+e$. With two erasures, take columns having the smaller side of the split equal to one of the four pairs through a fixed centre. Give them multiplicities $1,1,1,2f-1$. After any two erasures at least two multiplicities are odd. Every column splits total weight equally when the centre has weight two and each leaf weight one. A word within $f$ substitutions of every sender on the $2f$ remaining symbols must thus have zero agreement margin on every row. The four sign vectors are independent by subtracting each leaf row from another and using the centre. Zero margins force every surviving multiplicity even. With fewer erasures in the channel permanently delete one or two original columns. For the matching lower bound and $e\ge3$ use the [five-word sign test](campaign59_sendstock.md#a-five-client-test-on-arbitrary-messages). It rules out $2f-1$ surviving symbols and forces every feasible four-type arrangement at two erasures to consist of the four star edges with odd multiplicities. At three erasures deleting any one column first would have to yield such a pattern. Two different deleted types would yield stars sharing at least three edges, hence with the same centre. They cannot both have the required parities. Deleting a fixed number of columns reduces all larger erasure counts to three. Repetition attains the resulting bound $2f+e+1$.

## A chart and a board with identical common-choice tables

On three of six sites pin $A=1$ and denote by $bcd$ the positive request $B\lor CD=1$ at the indicated sites. Use these six requests in the order shown. On the other side keep **all sixteen** [five-address stocks](campaign59_binkit.md). Use one contact after learning a lost slot.

| Client | $u_1$ | $u_2$ | $u_3$ | $v_1$ | $v_2$ | $v_3$ |
|---|---|---|---|---|---|---|
| Positive union |012|235|415|035|314|503|
| Slot |1032|343|137|423|1253|10|

The following are exactly the inclusion-minimal nonempty refusal sets in each case. No action works for everybody. Inspect all twenty states by membership and all sixteen stocks by the residue test in [the physical replay](sixty/lagstock.py). The table gives one representative of each type.

| Refused clients | State | Stock |
|---|---|---:|
|$u_1$|135|0|
|$u_2$|034|5|
|$u_3$|023|1|
|$v_1,v_2$|125|9|
|$v_1,v_3$|124|3|
|$v_2,v_3$|024|13|

Thus a common action exists unless the client set includes all three $u$ and at least two $v$. The three minimal failures are the five-element sets obtained by dropping one $v$. Any simultaneous information pattern restricting the possible clients has *exactly* the same safe or unsafe answer in the two experiments. A chart response transfers to a stock by choosing a row of this table whose refusal set lies inside its refusal set. The same procedure transfers a stock back. This preserves legality and the bit price. It need not preserve how many different bins must be held.

**The price is $2f+e$ when $f\ge1$ and $e\le1$, and $2f+e+1$ otherwise.** For the shorter construction select the three singleton refusals and any one pair refusal. They are disjoint, so use the [four-choice sign construction](campaign59_sendstock.md#four-choices-a-different-reason-to-use-a-code). The five-client lower bound applies. At two erasures the first two minimal failures have four common clients. In every feasible star on five clients those four words determine the fifth. If all four restricted splits are singleton splits, the missing centre equals the singleton at each bit. Otherwise the singleton split identifies the centre, and the missing leaf equals the centre on singleton columns and its opposite on balanced ones. Thus the two remaining $v$ words must coincide. The third failure includes them both and requires five different words. This contradiction proves the increase, which persists after fixing extra erasures. For $f=1$ the same conclusion follows from the covering-array proof alone. Four intersecting two-subsets of five with pairwise full patterns must be the four edges of a star.

Two unrelated obstructions of size five can each admit the short code. Their **overlap** can force different values for a single continuation. Indeed the private actions of every one of the three minimal failures still exist here.

## The physical bill of preserving more decisions

Among subsets of the sixteen stocks, charge the number of distinct bin addresses they use. The [full enumeration](sixty/lagsections.py) compares $2^{16}$ subsets on the six clients.

| Required clients per received word | Least addresses | One attaining stock list |
|---|---:|---|
| Individual service | 8 | 0,1 |
| Every triple | 17 | 0,1,9,10 |
| Every compatible subfamily | 27 | 0,1,3,9,10,13 |

Every three sent words at length $2f+e$ have a common report. Thus seventeen is necessary at the shorter price. The four stocks shown have disjoint refusals and suffice. Eight realizes the repetition price. In the last row each minimal refusal set must actually be represented, by applying the common-choice test to its complement. This explains why keeping all decisions costs more than attaining either optimum. It also recovers the first two inventory bounds on all 776 obstructed slots from only six of them. Use the existing full-population lists $0,1$ and $0,1,5,12$ for those upper bounds.

A next test is to let clients require two contacts under a change in the allowed pairing, then ask which dominance maps between the chart and the stock remain valid. The current equality is for a single successful state or a single contact. The [signed-population warning](campaign60_lagwarning.md) has a different decision and a different proof.
