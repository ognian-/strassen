# Two odd runs and three delayed names

[Prediction](campaign63_choicesforecast.md) · [Even runs](campaign62_choicescal.md#beyond-six-slots-one-surplus-mark-on-arbitrary-even-runs) · [Calendar code](sixtythree/choicesodd.py) · [Census](../artifacts/campaign63/choicesodd.json)

## Splitting a single even path

Keep $n=h+1$ marks before $2h$ ordinary slots, $h\ge3$, separated from them by one long opening. Split the slots into two runs of lengths $2a+1,2b+1$, $a+b=h-1$, by closing the first ordinary name. All marked assignments respecting the same all-premium price cell are available. Each ordinary adjacency demands one of its matched slots and that slot's actual mark. Every adjacent pair of marks demands at least one named match. A partial matching meeting those two covers suffices for all other requests by the [calendar test](campaign61_choiceswrite.md). A common response necessarily fixes a partial matching meeting them, since the paid requests name actual dates.

Let $m_j$ count **inclusion-minimal** vertex covers of the two slot paths with $j$ vertices. Their smallest cover $B$ has size $h-1$, uniquely the even positions in one-based order on each path. The exact alphabet is
\[
           (m_h+m_{h+1})\,n!
             +\left(\binom h2+hn\right)(n-2)! .
\]
For computing the $m_j$, count binary words with no consecutive zeros and no selected position lacking a zero neighbor. Use a zero on the isolated one-vertex path. Multiply the path polynomials recording the number of ones. At six slots every odd split costs **102**, compared with 120 on the unbroken even run. At eight the splits $1+7$ and $3+5$ cost **876 and 996**. The verifier checks the construction through fourteen slots and all labelled assignments at six and eight.

Every minimal cover of size $n$ forces the whole matching. A minimal cover of size $h$ leaves one of the odd paths at its smallest cover. To force a particular labelled reply there, add the unused mark at any unmatched slot of that minimum path. Every old covered vertex still has a private edge to an uncovered neighbor. On the untouched minimum path each selected vertex had two zero neighbors, so at least one remains. Thus every such reply is indispensable. For each of these two cover sizes the number of ways to assign distinct marks is $n!$. These purchases cover any instance containing one of those labelled covers.

Now consider replies forced to contain the labelled $B$. Fix the identities on $B$, leaving two marks unassigned. If nonadjacent, the labelled $B$ alone suffices. To force a transaction containing $B$, add one slot from each run. There are $\binom h2$ nonadjacent pairs with $(n-2)!$ assignments per pair.

If the two labels are adjacent, at least one must be named. There are $n$ available slots. Always name the lower label with its slot, giving $n$ replies per labelled $B$. For necessity arrange the available slots in increasing order and assign the two labels respectively to slot $i$ and slot $i+2$ cyclically. These are distinct and never neighbors in the available order, since $n\ge4$. Hence no vertex of $B$ loses both its zero neighbors. Each such assignment forces $B$ and at least one named extra label. Any two of the $n$ assignments disagree at both extra labels. No reply is shared. As there are $h$ adjacent label pairs this proves the formula. Thus the relevant parity after a split is adjacency of the **remaining marks**, whereas on isolated even contests the earlier choice was between two permutations.

## The advance message can depend on the tariff

[Installed ORs](campaign61_choicesrenew.md) · [Lower envelopes](sixtythree/choicesnames.py) · [All four public addresses](../artifacts/campaign63/choicesnames.json)

Use five dates. Initially the public suspect is $j$, the second date has one hidden outsider, and on dates three through five the respective new names are given upon arrival. Keep one installed list and a single lie across all five dates. Before installation the advance signal may depend on the ordered triple, on counts alone or just on its set of distinct names. Price $p$ per refreshed address on every date. A forced change means neighboring names of the triple differ.

| Tariff | One message | Two messages with counts | Two with support | Three with support |
|---|---:|---:|---:|---:|
| Verified, 1 | 41 | 41 | 41 | 41 |
| Verified, 5/4 | 45¼ | 45 | 45¼ | 45 |
| Exposed, 5/8 | 44⅛ | 43⅜ | 43⅜ | 43¼ |
| Exposed, 5/8, forced change | 44⅛ | 43¼ | 43¼ | 43¼ |

Forced changes do not alter the verified rows. The ordered triple never improves the message frontier over counts. My prediction that repeats would matter on the exposed tariff was wrong. They matter instead when the channel is verified and restricted to a single advance bit.

Lower test each actual list $z$ with LXI's first two honest costs $g,T$ and known outsider honest and robust costs $a_i,b_i$. For a triple $i,j',k$ a lower bound is
\[
             5p\sum z_l+g+T+a_i+a_{j'}+b_k .
\]
Follow honest replies through four fresh words and retain the robust final date. Maximize within each allowed message atom. At each candidate bill cover these atoms by the sets of lists passing the test, equivalently covering by one subset of atoms per list. The residual recursion branches over lists covering the first uncovered atom. It keeps the multiplicities up to the [old reduction](campaign61_choicesrenew.md#how-long-does-the-naming-effect-last). The stored lists certify lower-envelope feasibility. Attainment uses the following direct policies, which may use different lists.

* Verified at one, refresh everything. The raw costs are $4,4,4,4,5$, so the total is 41. At $5/4$ use just $j$ for the one-message policy, with $4+10+3\cdot8+1$ raw calls. For two messages tell whether the mate of $j$ occurs at least twice. With at most one mate, use no postings. This costs $8+10+3\cdot8+2+1=45$. With at least two mates refresh $j$ and its mate. Raw cost is at most $4+10+2\cdot4+8+1$. For the support-only version, if the set could contain two mates, add a posted opposite covering any remaining name. The raw cost with these three addresses is $4+8+3\cdot4+1$. Name this choice of opposite or the no-post policy. Only three signals are needed.
* Under exposure use just $j$ with no information, costing $6+10+3\cdot8+1$ raw. If any opposite name is known to occur, use $j$ and that opposite. This costs $6+8+6+2\cdot8+1=37$ raw. Otherwise use $j$ and the mate with $6+10+3\cdot6+2$ raw. This last case disappears under forced changes. For the intermediate two-message price, if one specified opposite occurs use the two-address policy there. Otherwise post $j$, its mate and the other opposite. Raw cost is at most $6+8+3\cdot6+2=34$.

These use the [physical one- and two-slot policies](campaign60_choiceswalsh.md#constructing-the-upper-policies). With both suspects exposed in one half the six honest calls can overrun to eight. Only the single shared lie permits charging at most two extra calls in total. The distinction between support and multiplicity arises before placing the list. At use each disclosing date is still charged and its actual name is required.
