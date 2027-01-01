# A state bit can fail on either side of a transition

[Forecast](campaign65_rightsets_predictions.md) · [Earlier lift](campaign64_rightsets_return.md) · [Table inversion](sixtyfive/rightsets_phase.py) · [Moves and profiles](../artifacts/campaign65/rightsets_phase.json)

Keep the full 247-host bank, core, absent ports and the 28 writable phase entries. Each loss pair leaves 26 live entries. Preserve **every** return to every visited service, with any initial physical table and only the next exchange given. A mixed loss removes one name of each type. A pure loss removes two of one type. There are 378 services. The number of initial tables on a mixed service is $M=2(13!)^2$ and on a pure service $P=12!14!$. The strict inequality $P<M<2P$ separates two timings.

* Corruption **after** forming the pure state, before using that state for a possible return, requires two marker bits against one declared erasure or three against one unknown substitution. Both prices are sharp even with no peak constraint. Indeed fix a two-edge loop from one mixed to a neighboring pure service and back. The intermediate table and surviving marker together must identify the starting table. At some pure table two starts need different markers. Erase a fixed position, or require two disjoint one-error balls, to get the bounds. Repeating the [earlier single bit](campaign64_rightsets_return.md) suffices and retains four changes and five writes.
* Corruption **before** the mixed-to-pure transition, confined to its mixed input, permits **one** marker bit under either fault. The bit may even be arbitrary at every mixed input. This includes repeated faults. A fresh marker can be stored on the pure output. The new implementation gives five changes and six writes. Zero bits remain impossible by the same two-edge loop. The price in writes at one bit is bounded between five and six. At the smaller known peak four changes and five writes the repetition upper bounds remain available.

Thus a mixed-to-pure cardinality argument alone would give a wrong answer to the second experiment. On that input the source table is still available in full. What matters is where extra information has to be retained **after** service.

## A chart with unique mixed inversion

Use numbers 0 through 13 within each type. Designate $r=13$ as a common spare. Choose one ordinary dual number $x$ for type A and $y$ for type B, independently in 0 through 12, allowing equality. Choose the A dual position $d$ and the other position for B. For each type take an arbitrary ordered array of the twelve numbers other than its ordinary number and the spare. The same parameters are kept through the entire journey.

Here is the rule for one type with ordinary number $a$ and opposite number $b$.

1. For a single loss $i$, interchange $i$ and $r$ in its home list and ordinary dual entry. This includes the identity when the spare is lost.
2. With two losses, neither dual is available to this type. Match the missing home numbers in sorted order to the available members of $\{a,r\}$ in sorted order.
3. With zero losses, fill the ordinary dual with $a$ and the other dual with $r$. If $a\ne b$ interchange $b$ and $r$ everywhere on this type, including the home array.

Every mixed table reveals the orientation from the two types. Undoing the two known transpositions recovers both ordinary numbers and home arrays uniquely. Thus the marker received here can always be ignored. On a pure table choose an orientation. Its ordinary dual of the full type must be different from $r$. This dual reveals $a$ and the other gives $b$, interpreting $r$ as equality. Undo the known full-side transposition and the sorted replacement on the other side. Both inverses are forced and always legal. At least one orientation is possible and at most two. The marker on a pure output stores the chosen orientation. A first visit handed in externally may choose any valid lift and initialize that marker. On all subsequent visits the parameters are preserved. In particular every loop restores every intermediate table, including either triangle type.

Same-type exchanges change at most three positions of the affected type. For two losses the sorted replacement acts only on homes of the three names in the union of the two loss pairs. For one loss each transposition can affect at most one occupied entry. On crossing from mixed to pure, at most two dedicated entries change on the side losing its other name. On the full side, undo the one-loss transposition and apply the new full-side transposition, each costing at most one position besides the dual that changes type. This last dual costs one change and two writes. The reverse costs the same. The ledger replays 19,656 oriented edges per sample with equal and distinct ordinary numbers, verifies the inverse and records the one- and two-lift profiles. The proof covers arbitrary home orders.

## Why the old hidden bit cannot simply be ignored

Even if the controller may choose the first lift, keeping the **old fixed-parameter rule** and erasing the marker on mixed inputs is impossible. Fix an initial mixed service. From every initial table choose any one of its old lifts. Follow a common path visiting every mixed service, going next to a pure neighbor at each designated test. On that input an erased marker must still permit eventual restoration of the starting table. Consequently at every mixed service the sampled old parameters must produce pairwise distinct tables. Their number is exactly $M$, so they give **every** table there.

Here is an obstruction independent of the orderings. Fix an orientation and choose uniformly among sampled lifts of that orientation. In the old rule write $(x,y)$ for the distinct special numbers, with $y$ the spare on the A side and the usual dual on B. For each A loss $i$ and $u\ne i$, uniformity of the displayed A number says
$$
      \Pr(x=u)+\Pr(x=i,y=u)=1/13 .
$$
Thus the joint mass off the diagonal in each column is constant within that column. The B equation gives constant rows. Since the off-diagonal bipartite graph is connected, every ordered pair has the same positive probability. But with both types losing the same number $i$, a common displayed pair $(u,u)$ can arise only from $(i,u)$ or $(u,i)$. It has probability $2/(14\cdot13)$, differing from the required $1/169$. This contradiction explains why the new chart changes the multiplication of choices across the two sides. The unrestricted one-bit problem at five writes remains open.

The transfer to [locked list labels](campaign65_rightsets_rank.md) tests a genuine difference. There the projected products can carry fixed labels on a section through every attempted loss. Here a section selected in the older parameter space cannot stay injective on the required mixed tables. The return test forced us to change the section itself.
