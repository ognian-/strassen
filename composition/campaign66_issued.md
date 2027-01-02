# The notice on the six 388 installations

[Forecast](campaign66_rightsets_predictions.md) · [Walks](sixtysix/issued.py) · [Every continuation](../artifacts/campaign66/issued.json) · [Donor enumeration](sixtysix/issued_code.py)

The [six known optima](campaign65_issued.md) all release precisely the same zero-based positions **2, 10 and 12**. Their purchased walks have the following serials in the same cyclic projection and port convention, using serial $16384p+b$ at projection $p$ and port vector $b$.

| At 2 | At 10 and 12 |
|---|---|
|404411 or 439739|2826521 and 4847573|
|404411 or 439739|2826521 and 4912885|
|404411 or 439739|2826523 and 4912885|

To spare one of the three positions, restore its original walk and substitute the displaced new purchase at any of the ten unchanged positions. **All 180 attempts fail** on a separated pair. The archive gives one such pair in every case. The four short walks are compulsory, each of length six, their sum forced by the single dependence among seventeen reports. Enumerate all allocations and link walks having this sum by the earlier exact separated test. No incident test can change a separated failure. This permits any permutation of the three purchases, since the rank and loss test is invariant under that permutation. Other purchases or changes to several released positions remain open.

## A physical notice

For every original optimum check all thirteen paid walks and all 105 suffixes against the graph, closed edges, missing sites and length limit. After removing **each report** check the rank afresh. Now transplant each proposed suffix to all six inventories, and record its actual success mask. A cover by three masks suffices at every hole pair. On the seventy separated pairs the needed number is exactly the number of distinct early sums, respectively one, two or three on 50, 10 and 10 pairs. Necessity follows from the required total sum zero. Incident pairs take at most three. On two of them three different early sums are served by two suffixes. Thus projecting only onto that sum imposes a false distinction.

The same [three blocks](../artifacts/campaign66/issued_code.json) work before either hole is known. In the archived supply order these are $\{0,3\}$, $\{1,4\}$, $\{2,5\}$. For every block and every pair choose a replayed suffix whose success mask contains that block. There are exactly three joint separated profiles, so both deadlines require three instructions. This gives two clean bits, three with one announced erasure and five with one substitution. Four bits cannot carry three words at distance three, as appending parity would require a distance sum of twelve on five binary cuts contributing at most ten. The five-bit warning code below provides the upper bound.

## One substitution can move between the notices

Retain the [two physical seating policies](campaign65_issued.md#the-right-advance-bit-at-the-physical-seats), all roots, unchanged chronological commitments and the four disjoint warnings at displacement .0078. At the original and revised fee caps the cut between edits 32 and 128 going to root 7 forces two different seating choices. The fixed seat program for either branch and all earlier physical assignments are unchanged. Sending an independent seat selector at that deadline still costs one clean bit, two with erasure, three with substitution.

For the four warnings, suppose a first bit may say which pair, and an error may hit **either** this bit or the eventual command. Four command bits are necessary and sufficient on top of it. Send the five-bit representations of $0,7,25,30$ with the high bit first. Hamming distance is at least three. In four total bits the four radius-one balls would use twenty vertices. This price assumes the receiver may wait for the command to act. A damaged bit that must itself authorize the choice immediately requires protection at that earlier deadline.

After the holes are known, suppose instead one common packet is allowed and the three decisions are independent. There are exactly $3\cdot4\cdot2=24$ demands at the worst separated pair. Take its three incompatible sums, the four warning cuts and the two incompatible seat edits. The corresponding covers give attainment. Prices are five, six and **nine** for clean, declared erasure and substitution. For the last upper bound encode five data bits with four checks. Give the checks unit columns and take any five other distinct nonzero four-bit columns. This corrects one substitution. The naive ball bound leaves eight bits ambiguous.

For the sharper lower bound extend any putative eight-bit code by parity. From one word in the nine-bit code count its neighbors at distances $4,6,8$, then average these counts to $a,b,c$. Two distance-eight neighbors of the same word would differ in only two positions, so $c\le1$. Sum the squares of the coordinate sign sums and then the squares of the sums of pairwise sign products. Each is nonnegative. Dividing by the code size gives
$$
 9+a-3b-7c\ge0,\qquad 36-4a+20c\ge0 .
$$
Indeed at distance $d$ the pair sum is $((9-2d)^2-9)/2$. Hence $a\le9+5c$ and $1+a+b+c\le16+16c/3<24$. There is no eight-bit solution. This improves the joint clean and one-substitution bills by one bit each from the eleven 390 repairs. It neither delays a compulsory seating decision nor grants the walker a free replacement report.

## Donors whose answer may vary across a ball

For the [physical donor experiment](campaign65_rightsets_cycles.md), one notice bit depends only on the two punctures, before seeing either receipt or consultation. Four late bits face an unknown substitution which can instead corrupt the notice. With the destination disclosed, keep all eleven possible donor names, 110 placements and 2,992 receipt cases. Here is a structural obstruction to extending the earlier five-cycles. It holds for arbitrary placements of command centers and arbitrarily many used centers **provided each transmitted word has at most two possible donor outputs over its whole corrupted ball**.

Fix one notice half of the five-cube. Look at the graph on donor labels whose edges are the possible answer pairs of the transmitted centers there. Two donors hitting every such pair would already suffice as names on that half. This also happens if some center is a singleton. Every center avoiding its label has late word at distance at least three from it, so their late balls all contain its bitwise opposite on this half. That opposite vertex supplies the second name.

When no two donors suffice the graph has no matching of three, since three disjoint answer sets require three four-bit words at pairwise distance at least three, impossible by summing distances across the four coordinates. Nor can a triangle have an edge disjoint from all its vertices. The same opposite vertex would require one donor belonging to all three triangle edges.

These constraints leave just two graphs apart from isolated vertices.

* If the graph has no odd cycle, a vertex cover of size at most two follows by the bipartite matching theorem. An odd cycle can have length only three or five. A five-cycle permits no further edge. An edge out of the cycle gives a matching of three, and a chord makes a triangle disjoint from an edge.
* With a triangle, every outside edge touches the triangle, and each triangle vertex needs an outside neighbor or the other two cover everything. Pick one outside neighbor per vertex. They cannot be three distinct neighbors. If exactly two agree, those two triangle vertices and their common neighbor form a triangle disjoint from the third chosen edge. Thus all three must share the same unique neighbor, giving $K_4$.

Enumerate the two-name bounds, the 330 four-label cliques and 5,544 five-cycles. A receipt defeats the first if it forbids both names, the second if it forbids a triple of the clique, the last if it forbids a three-vertex cover of the cycle. Mark a puncture as failed if **either placement** has any defeating receipt, then intersect failures for every pair of halves. The projection forgets the geometry of the balls and so is generous to the sender.

For two surviving five-cycles with just one common label, consider the five chosen centers in one half. Nonconsecutive edges require centers at distance at least three. Each consecutive pair is within distance two, as the remaining edge disjoint from both already has distance at least three to each. Consecutive balls therefore share two positions, and no triple overlaps. They occupy $25-10=15$ of the sixteen **late** words. In the other half, the three centers private to that cycle's nonshared edges require three different late words outside this union. Otherwise flipping just the notice forces a label common to disjoint edges. This is impossible.

[The complete masks](../artifacts/campaign66/issued_code.json) give **zero** compatible pairs in every combination involving a two-name bound or a clique. Among cycles, only four unordered pairs even pass the projection, each sharing exactly one donor. The geometric obstruction excludes all four. This proves any four-bit solution has to authorize **at least three distinct outputs on some single corrupted ball**. A donor cycle without the extra notice fault needed only two.

For the control using just the 704 receipts that equal an advice word, two pair-cycle choices pass the projection, as do three pair-clique choices. This control illustrates why we kept every legal receipt when the prior advice damage is independent. A surviving projection supplies no decoder. An unrestricted satisfiability pilot on the entire five-cube stopped at its 18,000-conflict budget with neither a witness nor an exclusion. The disclosed-destination command price remains **four or five**, since ignoring the notice gives five and a perfectly protected notice still needs four. Independent unknown substitution on both the notice and command restores the common-table price five by forcing a common received notice. Hidden destination still costs six in either experiment by the earlier perfect-notice lower bound and common-code upper bound. These statements keep the advance bit a function only of punctures.
