# Can naming the final Walsh outsider beat all multiplicities?

[Prediction](campaign64_choicesforecast.md) · [Posted lists](campaign61_choicesrenew.md) · [Three arrivals](campaign63_choicescal.md) · [Checks](sixtyfour/choiceslast.py) and [profiles](../artifacts/campaign64/choiceslast.json)

**No, for the worst bill.** This holds for every number of names $h\ge2$, any menu of legal words, any nonnegative refresh tariff and any limit on the number of advance messages. In fact one can disclose the whole order without improving on a message depending only on the multiplicities. On a *fixed* word the last name really can change the charge. The key distinction is whether the same continuation maximizes it for every posted list.

Keep exact immediate service on each fresh raw word. The public suspect is $j$, the second service also has an undisclosed outsider and the next $h$ services name their own additional suspect on arrival. There is one shared lie. In the exposed case it can strike a posted bit. A fixed list $z$ is paid at each service including the first two. Take its [$g,T,(a_i,b_i)$ table](../artifacts/campaign61/choicesrenew.json) in the actual order $i=j\mathbin{\mathrm{xor}}1, j\mathbin{\mathrm{xor}}2,j\mathbin{\mathrm{xor}}3$. The prices are the first honest charge, the honest charge with the outsider hidden, and the known-outsider honest and robust charges. The exact total for counts $n_i$ and last outsider $l$ is
\[
           (h+2)p\sum_j z_j+g+T+\sum_i n_i a_i + (b_l-a_l).
\]

The lower bound reserves the error for the last date. At every earlier date the strategy still has to be valid against a lie on that date, so the [honest lower charges](campaign60_choiceswalsh.md#lower-bounds-holding-the-list-fixed) apply there. Fresh words and the final robust subgame give the sum independently of earlier answers.

## Why the whole table can be used as an upper policy

The raw answer uses the two placement bits and, if they agree, the ORs of two pairs in the selected half. Keep the actual costs of one OR posting or two agreeing postings. In a selected half, classify each potentially stale OR as known, exposed once, or uncovered. Verified postings and agreeing doubles or triples count as known. Genuine uncontested entries are known. With two suspects in opposite halves, only the one in the chosen half matters.

| Hardest half | Honest | Robust |
|---|---:|---:|
| All known | 4 | 5 |
| One exposure, no uncovered | 6 | 7 |
| Two single exposures | 6 | 8 |
| One uncovered | 8 | 9 |
| Two uncovered | 10 | 11 |

Take the maximum over halves separately. The verifier checks every entry against the old compulsory charges on 16 verified and 191 exposed lists per public name, including $T$ by treating all four positions as potentially stale. Larger lists can be replaced by complete coverage if minimizing total costs. The table still defines a rule for a specified longer list by ignoring surplus copies.

The [LIX–LX policies](campaign60_choiceswalsh.md#constructing-the-upper-policies) give the first three and last rows. A discrepancy in repeated postings spends the error. Resolve that OR with two honest reads and use two placement reads plus at most two per other uncovered pair. A half with two uncovered and the discrepant posting on the opposite half costs at most eight this way. For the one-uncovered case it is important to keep the accompanying single posting, even when the stale names have been disclosed. Here is an explicit eight/nine rule.

Read the two placement bits. On disagreement verify both, taking one deciding query if needed, then only the one uncovered OR may need two reads in the true half. On agreement, if the companion posting says zero, check its pair directly. On consistency verify both placement bits. A contrary cell spends the error, so at most four further honest cell reads settle both ORs. For a known companion zero only the placement matters.

If the companion is positive, read the uncovered OR until a positive witness or two zeros. For zeros verify the placement **before** repeating the pair. A placement discrepancy and deciding read can then still be followed by two raw reads on the actual half, within nine. A discrepancy in the repeated pair requires just a deciding read. For a positive witness verify an exposed positive companion first, then repeat the witness. A contrary companion costs at most two more cell reads after revealing the error. A contrary repeated witness requires at most a deciding read and the other cell of that pair. If both positives are confirmed, mistaken placement in these agreeing initial reads could only mean unequal true placement, which also gives zero. This argument also works with a hidden outsider when each half has at most one uncovered posting.

After the lie is certified, the next named service saves at least two against its honest cap. Two placement reads suffice when all needed ORs are posted, and each uncovered pair needs at most two further reads. Any honest-cap overrun certifies a lie, and the largest overrun is two. Thus an earlier overrun can never cost more than the displayed final surcharge. This proves attainment without repeatedly billing a fresh lie.

## The common last choice

In verified mode every $b_i-a_i=1$. In exposed mode the only possible two is on the **mate** $j\mathbin{\mathrm{xor}}1$, when the two suspects in that half each receive one posting. For example, post one on $j$ and one on its mate. Ending at the mate instead of the opposite changes a fixed bill by one unit even at equal counts. Nevertheless at every multiplicity vector, if any allowed order ends at the mate then that order is worst **simultaneously** for all lists. Otherwise any legal ending is worst for all of them.

Take any advance encoding, even one depending on the entire word. For each multiplicity vector use the message originally assigned to its common worst representative. It now pays at most that old bill on every order with those counts. The number of messages does not increase. This proves exact equivalence without needing the optimizer or a continuing choice of lists. It also covers compulsory neighboring changes, where the candidate last position must be physically attainable. For a legal multiset the mate can finish precisely when present and no different name occurs more than $\lfloor h/2\rfloor$ times. For an inductive proof, remove the chosen last name and select a different last from the remainder. A strict majority in the remainder forces that choice. It cannot be the removed color, and in the absence of a strict majority any other present color works. This is equivalent to the count inequalities in the verifier.

The same argument applied to the [six-action books](campaign64_choicesfour.md) would require a single spent history forcing every support or fee choice. The three original trees all needed longer spent branches after their truthful histories were fixed, yet the reconstructed 3,423-node tree did not. Thus a common failure does not follow from matching honest prices or depths. Here it follows from the actual direction of the last surcharge, a property only visible after the exposure cases have been marked.


There is even a strict **individual** price discrepancy after optimizing the posted list separately for each known ending. At the exposed tariff $5/8$, take $h=4$ and counts $(2,0,2)$ in the relative order above. Both alternating words satisfy compulsory changes. Ending at the mate costs $404/8$, ending at the other used address $402/8$. Thus the individual price really moves by a quarter even though the advance-message optimum cannot improve. At $(2,1,1)$ the corresponding numbers are $420/8,416/8,416/8$. The verified comparison at $5/4$ shows no ending discrepancy. The archive tests the same alternatives with 4, 5, 9 and 16 names on all four public addresses.
