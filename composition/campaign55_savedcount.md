# Campaign LV · An early statistic and a later physical loss

[Scope](campaign55_plan.md) · [LIV clients](campaign54_counts.md)

## Before the price calculation

Keep the full stock, 18 damaged cases, 153 client pairs and all outages through one, two or three domains. Only one first mask is allowed per pair, even if the outage size varies. Price the smallest possible worst size of a second count, including zero and requiring a different mask. Compare a saved count encoded in at most one or two bits, with and without letting the second command depend on that message. Use both separate and joint reply prices on the original raw-count controls. When the saved message guides the later question, charge its width and the worst fixed-width answer separately. Retain the rigid six-bit control with its address bill.

Use a separately protected site chosen before loss and all ten possible named sites. Pay its address as four extra bits if installed, even when it survives by chance. Compare a common site and client-specific choices. Also retain the reservation and physical failure controls. I expect at least one pair to benefit from giving the actual encoded count to the second selector, and at least one individual loss to defeat even an optimally selected question when a protected site is absent. These are exhaustive finite optimizations with free installed public policies, distinct from optimizing the complete command tree.
## One reserve can replace a second bit

Let $h$ include every loss of one through $h$ domains, with one pre-loss policy for all addresses. The entries count clients by the **least possible worst second size**. The first count is partitioned into at most $2^m$ messages, independently per client pair. Each message and each second count must together leave only classes covered within each game's original cap. As in LIV the game is known at recovery. The masks and the early encoder are common to the two clients. The early mask uses full installed stock, including sites lost later. An empty second mask is legal when distinct from the first. Its answer costs zero.

| Saved bits $m$ | $h$ | Zero sites | One | Two | Three | Impossible |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 66 | 24 | 12 | 37 | 14 |
| 0 | 2 | 66 | 0 | 12 | 0 | 75 |
| 0 | 3 | 66 | 0 | 0 | 0 | 87 |
| 1 | 1 | 144 | 9 | 0 | 0 | 0 |
| 1 | 2 | 144 | 7 | 1 | 0 | 1 |
| 1 | 3 | 144 | 3 | 1 | 0 | 5 |
| 2 | 1 | 147 | 6 | 0 | 0 | 0 |
| 2 | 2 | 147 | 4 | 2 | 0 | 0 |
| 2 | 3 | 147 | 2 | 1 | 0 | 3 |

**No reserve.** All rows hold with either timing of disclosure. Even the uncompressed count cannot improve the two-bit rows for a second choice made without the answer. At three losses the failed two-bit pairs are $(22,135),(48,135),(22,137)$. Of these, the first two have an individual impossibility at each of the losses of domains $\{0,2,3\},\{0,3,4\}$ even if the outage is disclosed before selecting the intact first count. The last admits a protocol for **every** loss in isolation. Its obstruction is the obligation to choose early.

**Protect one site.** At three losses the only common choices that give finite service to all clients with two bits are site 6 or site 7. Either suffices also with one bit, with at most a singleton second mask, for all three horizons. Even client-specific backups cannot increase the zero-site columns for one or two saved bits. Reserve protection cannot help an absent second read. At $h=2$ one bit and a common reserve also attain a singleton bound on site 1. Every reserve pays four address bits on top of the saved count and the second answer. Thus six bits suffice for all 153 clients at $h=3$ with a common reserve by this convention, including the first answer but excluding any loss address or mask commands. Six is sharp when every installed reserve address is charged. With no saved bit at least eleven clients fail even choosing the best site individually at three losses. With no second reply at least six fail even with two stored bits.

A single shared public controller is a different model. At site 7 the two constant masks $576,128$ cost three reply bits and four reserve bits regardless of the outage. Without a reserve at one loss, the [rigid six-bit protocol](campaign54_counts.md#a-rigid-six-bit-protocol) uses two bits for 576, then either 128 with three address bits or one of 814 and 319 with one address bit. The replay verifies both prices on every game. Our cheaper per-client prices require installed policies and omit the cost of telling the controller the client, the commands and the outage.

## Feedback matters precisely off the unprotected frontier

Here are **all** strict improvements of the second size by seeing the saved message before selecting the second mask. Site numbers start at zero.

| $h$ | Stored bits at most | Reserve | Client | Fixed to disclosed |
| ---: | ---: | ---: | --- | --- |
| 2 | 1 | 4 | 48,135 | 3 to 1 |
| 2 | 1 | 5 | 22,135 | 2 to 1 |
| 2 | 2 | 4 or 8 | 48,135 | 2 to 1 |
| 2 | 2 | 5 or 8 | 22,135 | 2 to 1 |
| 3 | 1 | 3 | 89,137 | impossible to 2 |
| 3 | 2 | 0 | 48,137 | 2 to 1 |
| 3 | 2 | 3 | 22,137 | impossible to 3 |

For $(22,137)$ protect site 3 and ask 983. Save the count clipped at five in classes $0$ through $3$, $4$ and $5$. [The certificate](../artifacts/campaign55/savedcount.json) lists all 25 rows in `improvements`, with the ten-site deleted mask first and the three corresponding second masks following it. This succeeds even though **no uncompressed answer can support a fixed second command** for these losses. For $(48,135)$ on site 4 and its one-bit partner $(22,135)$ on site 5, use the predicate “the 631 count equals four”. A binary statistic directs the next read. In contrast the LIV reserve test asks which *domains both masks must be permitted to touch*. The independent reconstruction with raw answers still finds empty permissions feasible on every single address for $(22,137),(48,137)$ but a singleton among domains $1,2,3$ or $1,2,3,4$ respectively necessary in advance.

The bit price is a further distinction. Count the early message at the width actually used and the second answer at $\lceil\log_2(1+|v|)\rceil$. With no backup, the optimized separated bill counts clients as follows. The best joint fixed-answer bill and the best disclosed bill agree client by client here.

| $h$ | 0 bits | 1 | 2 | 3 | 4 | Impossible |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 66 | 78 | 9 | 0 | 0 | 0 |
| 2 | 66 | 78 | 7 | 1 | 1 | 0 |
| 3 | 66 | 78 | 3 | 3 | 0 | 3 |

Among installed reserves joint coding of the encoded count and fixed second reply strictly improves just one optimized bill, from four to three for $(22,137)$ at $h=3$ on site 5. Disclosure improves four separated bills, including the feasibility gain for that pair on site 3. In the first row of the previous table the separated optimum falls from three to two by disclosure. A physical improvement need not save bits when it requires retaining a larger message. Joint coding counts the possible **pairs** over all ten-bit input strings and still requires the early sensor to hold its message. It does not pay for sending that message twice.

## Finite proof and replay

[Construction](fiftyfive/savedcount.py) · [Enumeration](fiftyfive/_savedcount.cpp) · [Independent tests](../test_composition55_savedcount.py)

Of 18 games, twelve admit the full live set within cap and impose no restrictions. Removing those from each of the 153 pairs leaves 66 empty projections and 21 nonempty types. A trivial pair uses a constant stored message on mask 1 and empty mask 0. For raw controls distinctness costs at least one reply bit. For each active game enumerate the inclusion-maximal unions of cap many goal sets, restricted to live states. They represent exactly the admissible classes by taking subsets.

For each of 1,024 possible early masks $u$, the live counts are among $0,\ldots,\min(5,|u|)$. Enumerate all partitions of this interval into at most four nonempty parts by introducing parts in order of first use. For each second mask $v\ne u$, each game and each second answer, a part of first levels is allowed if some maximal cover leaves no state at those levels uncovered in that second class. Record every such part by a bit. Intersect over the second answers and both games. For fixed questions intersect over the parts before taking the union over legal $v$ within budget. For disclosure take the union first and then intersect over the parts. Intersect over losses **before** selecting the partition and first mask. A separate control interchanges that last order. Raw count controls keep each level separate.

For the joint tariff put $a=|u|$, $b=|v|$ and $d=|u\cap v|$. At first count $i$ the second reply can take every integer in
$$[\max(0,i+d-a),\ b-d+\min(d,i)].$$
Sum the union sizes within each part before taking the ceiling logarithm. Assign any levels above five to the part containing five. Their successive intervals touch or overlap and add only values above the previous global maximum, which every assignment must pay for. This one extension is optimal for every second mask. For raw counts the sum is $(a+1)(b+1)-d(d+1)$. The direct checker replays every finite winner using recursive goal covers instead of the maximal unions.

The [evidence](../artifacts/campaign55/savedcount.json) gives `winner_index` in row-major order by eleven objectives, three horizons, eleven reserve choices (none, then sites in order) and the 21 entries of `pairs`. An index of $-1$ is infeasible. Each `keys` row gives the optimum, first mask and first-level sets as bit masks. The objectives are fixed sizes for exactly zero, one and two bits, disclosed sizes for one and two, raw size, raw separate and joint widths, and encoded fixed joint widths for zero, one and two. Exactly two includes both three and four parts. The `summary` uses at-most widths for its first five rows, then the three raw controls, then optimized encoded separated, joint and disclosed bills. Each row gives the no-protection histogram, the individual best-site histogram and all ten worst costs at common sites, with 99 for impossible. The four address bits are separate.

The link to [shell readbacks](campaign55_shellcuts.md) goes both ways. With a fixed command the joint outage obligation is an intersection of per-address unions of legal readouts, just as on the board. The saved-count partition moves a second union inside the message classes. The strict example on site 3 disproves any general reduction to a preselected list of linear reads. Conversely the board requires an identity on every integer input, which prevents importing the goal-class predicate as an integer inverse. Next test the price of storing just the distinctions among the second command menus instead of the whole client address.
