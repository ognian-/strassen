# LVI · An extra directory bit creates long minimal conflicts

[Prediction](fiftysix/continuationfees.md) · [Single request](campaign54_bookupdate.md) · [Sequential contract](campaign55_doublebook.md) · [Construction](fiftysix/turnbooks.py) · [Lists and streams](../artifacts/campaign56/turnbooks.json) · [Tests](../test_composition56_turnbooks.py)

A paid binary choice leaves the largest minimal obstruction on individual requests at **three**. Binding the choice across two consecutive requests produces a **four**, then minimal failures of **123** requests on one directory line or **247** on two alternating lines. The latter two are lower bounds. Rounding is itself an intervention. With a fixed-width tag per record and one compulsory book a byte-price obstruction of size **217** appears, while two coordinated books suffice for every byte request with individually renewable tags.

## Timing of the decision

A line has the original fixed inventory and Kraft load 12,418. Start from any installed 1,098,845-bit optimum for the old census. Its encoding and decoder stay fixed. A mode adds an installed book drawn from the same old optima. As in LV the books are public and installation and computation are outside the append price. A request is an alternative to be served from this starting point. **Families** ask which installations exist before disclosing the alternative. An alternative may be one word or a prescribed ordered pair of words, including repetitions. The service must match the benchmark at each prefix, retaining all written bits except padding.

Fixing the sender fixes its line. For two senders use independent installations A,B and the public schedule A then B. On each line the target is its own complete re-encoding price, including the same number of prescribed marker bits on both sides. A one-book service with a public route needs no marker. Under a binary service a selected mode is announced by one bit immediately before the self-delimiting record. It can be renewed on the next record for another bit, or retained across a pair, in which case both records must use that mode index. For two lines, retaining the index binds A and B even though their books are independent. In this experiment a bound pair is disclosed before its marker. Requiring the first decision without knowing the second word would be stronger.

## Renewed choices

With separate fixed senders, failure is failure of a projection. Each sender has a separate old optimum, and intersections commute with taking products. Thus a single arrival per sender still gives maximum minimal failure three. The same proof applies to independent LV double-arrival requests per sender with one fixed book each. The single-word example on 257,260,262 can be padded by 0 on the other sender or the same sender.

For independent single arrivals with two selectable modes, color each word by one mode, so each color must have a common survivor. The 2,695 groups can choose their two local plans independently because each demand concerns one group and every combination is an old optimum.

* A group with at most three old plans cannot need a failure larger than three. For every choice of two distinct plans some word must reject both, hence require the third. Exclude individually impossible words throughout.
* In the two large groups the [original clique test](campaign54_bookupdate.md#precisely-where-pairwise-decisions-stop-working) proved that pairwise compatibility suffices. So two colors fail exactly on a nonbipartite conflict graph. Any shortest odd cycle has no chord. The new enumeration starts each induced path at its smallest vertex, allows a single closing edge there, and forbids neighbours of every internal vertex once it falls behind the current endpoint. Of 63 and 26 distinct **word addresses** with partial service, respectively, the induced cycles have counts 249 and 37 triangles, 1,700 and 108 squares, none longer. In particular any three of 4,7,10,13,29,30 require three modes.

This proves sharpness for renewed independent single choices on one or both lines, even allowing families of pairs across separate senders. It does not reduce consecutive requests to independent single-word optima when a common re-encoding challenger sees both.

## One choice for two records

Two legal requests never obstruct two modes since one can install their two witnessing plans. Triangles already occur. The **first larger size** occurs on
$(257,5),(260,5),(262,5),(0,6)$.
In the first coordinate each pair of the first three words fits and the triple fails by the original three local witnesses. In the other coordinate 5 and 6 require disjoint 12-bit columns. So the fourth request forces all three leaves into the other mode. Removing any leaf works, and removing the fourth allows the leaves to split. The same example works on a single line. Both 5 and 6 reach the absolute lower price of 14 bits per append and are in a different group from the first words. Hence a qualifying first price plus this second price is optimal even against a re-encoding challenger after both records. The inactive word 0 always costs 17. This argument also verifies legality of all prefixes.

Here is a much longer obstruction with only pair conflicts. All 123 nonsingleton groups admit two disjoint short columns $(a_i,b_i)$. A demand using one of these words at its best price requires the corresponding column. Columns from distinct groups coexist by the load identity. On a single line take $(b_i,a_{i+1})$ cyclically. The conflict graph is the odd 123-cycle. Two colors fail, whereas deleting any vertex gives an alternating path. Every compatible set is realized, since on each group it uses at most one column.

On two lines take $(a_0,0)$ and then in index order
$$
(c_i,a_i),\quad (b_{i+1},b_i),
\qquad c_0=b_0,\quad c_i=a_i\ (i>0).
$$
Indices wrap modulo 123. The two neighbours of the first vertex require the same A-column $b_0$. Every other adjacent conflict alternates which sender supplies the disjoint pair. This is an induced 247-cycle. The experiment checks the exact graph and reconstructs the obligations at every deletion. The construction works for any odd number of independent groups on one line, and $2m+1$ on two lines with $m\ge 2$ such groups. It transfers the [lane-cover question](campaign55_staggered.md) to a directory. In reverse, testing the installed turn change exposes exactly where the original implication from small local witnesses to small global ones breaks. Renewing the choice removes this odd cycle because its consecutive constraints can then use opposite modes.

## Full price at a byte boundary

After either 14 through 17 bits and one marker the first length rounds to 137,358 bytes. After two records with just one retained marker the length ranges from 1,098,874 to 1,098,880 bits, always 137,360 bytes. **Two** markers cross that boundary exactly when both codes cost 17. This also applies if a single fixed book is required to send a reserved marker bit on both records.

There are 56,371 words invisible to every old optimum and 9,165 which some optimum can encode below 17 bits. Exactly $56{,}371^2$ pairs have zero gain even for a newly chosen common book by the [full re-encoding counts](../artifacts/campaign55/doublebook.json). They are precisely the pairs of invisible words. Thus for two tags a compulsory book need only see one of the two words whenever either is visible somewhere. Every active word is always visible. The optional visibility masks on inactive words yield 107 groups in which every plan misses one visible word, with two choices in 104 groups and three choices in three. Elsewhere one can miss none. A best fixed book therefore fails
$$
(56{,}371+107)^2-56{,}371^2=12{,}074{,}843
$$
ordered requests. Two installed books with disjoint missed sets work online by choosing one that sees each current word if possible. With prefix bit optimality required as well this byte argument would no longer suffice.

For a minimal failure choose two omissions at each of the 107 groups, indexed 0 and 1. In the three ternary groups first rule out omission 2 by requesting that word twice. Between successive groups enforce equality of the omission indices by the two requests for the forbidden mixed pairs. On the closing edge enforce inequality by the two equal pairs. Thus $3+2\cdot107=217$ requests are impossible. Dropping one binary request allows exactly that forbidden assignment at its edge and consistency elsewhere. Dropping one ternary restriction breaks the cycle by permitting omission 2 there. Actual omission sets are checked after **every** deletion. This is one compulsory book with the two paid headers. Allowing two renewable modes or paying only one header invalidates this obstruction.

The code writes and independently decodes a full initial census, then tags the calls $(0,196)$, restoring only the final padding. Two mode-0 entries end in 137,361 bytes. Changing the second to mode 1 ends in 137,360, as does retaining mode 0 and skipping the second marker. The archive gives each tagged bit string and partial-byte tail. On this instance the second question changes both the obstruction size and the byte bill. Larger binding windows and sharp maxima for the long constructions remain open.
