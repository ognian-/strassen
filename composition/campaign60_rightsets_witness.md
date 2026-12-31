# A fixed physical count and a single concealed exception

[Study](campaign60_rightsets.md) · [Prediction](sixty/rightsets.md) · [Enumeration](sixty/rightsets_witness.py) · [All 1,024 counts](../artifacts/campaign60/rightsets_witness.json) · [Checks](../test_composition60_rightsets_witness.py)

On the [153 client pairs](campaign56_clientmenus.md) the late selector sees the loss and saved count bin. The encoder, reserve site and instruction for this client pair are selected before the first count. An instruction includes its whole late command policy. The actual game is known to the final chooser only. The reply budget remains two bits, with each date charged separately. A reserve address remains a four-bit field, ten physical positions come in five two-site domains, and the second mask must differ from the first. Keep outages of one through three domains.

**Exactly five physical first masks work through three losses.** Each attains the three-instruction minimum even when the late selector never learns the client identity. No larger instruction library rescues any other first mask.

| Common count | Contacted sites | Fixed reserve on all three instructions | Fewest distinct encoders at this reserve |
|---:|---:|---:|---:|
| 576 | 2 | 7 | 3 |
| 704 | 3 | impossible | – |
| 831 | 8 | impossible | – |
| 887 | 8 | 6 | 2 |
| 895 | 9 | 6 | 2 |

Interpreting the [earlier two-instruction success](campaign59_servicecost.md#which-early-address-matters) as three interchangeable pieces of hardware fails. Retaining one count, one encoder and one reserve is impossible. The common count with the fewest contacts is 576. On this reserve-7 construction two instructions save different binary tests of that count. The other saves its full three possible values and uses a null second mask. All these alternatives still cost two reply bits. The [archive](../artifacts/campaign60/rightsets_witness.json) contains the live second masks for every answer branch and outage in each displayed construction.

## What can be postponed?

Freezing the encoder across all clients leaves only mask 887. Its first bin can be any of four level sets, coded by masks 15, 51, 13 and 49 in levels zero through five, with level zero in this bin. Each works with two sites, 6 and one of 0, 2, 3 or 4. In particular keep the [threshold before four](campaign59_servicecost.md#which-early-address-matters). The six active games are 22,48,89,135,137,172. The other twelve are freely served by all instructions below.

| Active games covered together | Protected site | Second masks on the low bin | On the high bin |
|---|---:|---|---|
| All except 172 | 6 | 1,4,8,16,128 | 64 |
| All except 137 | 6 | 1,4,8,16,512 | 64 |
| 137 and 172 | 0 | 1,4,8,16 | 0 |

Use the first available mask. The two ordinary prescriptions differ only at the low bin under loss mask 63, i.e. the failure of the first three domains together. Every other outage leaves one of the shared commands 1,4,8,16. Those four are the complete simultaneous low-bin command list on all eighteen games. None survives that particular loss. A client-independent selector for the two ordinary groups there is impossible even if allowed to choose a different common command. On a low bin with this loss, 128 and 512 separately suffice. Thus if a late bit is allowed conditionally, **exactly one** such bit is needed on this one ordinary branch, in addition to the early exceptional-site address. The sender need only distinguish whether 172 is requested. This is a separate timing contract. With the client withheld all the way, three installed policies require a ternary name, two bits in a fixed field before service. No extra physical count or extra saved answer bit is required by that name.

## Exhaustiveness and controls

For each of 1,024 first masks, use the [physical count predicate](fiftyeight/_rightsets_clients.py) on every partition into up to four bins. A two-bit first message leaves only the null second mask. A single bit allows null or singleton. A constant bin allows masks of size up to three. Even on this last split we restore every possible first mask, excluding its own second command. A constant bin contains the entire active population, so the feasibility column for each second mask is independent of the first. The source at 1023 has every such column.

Keep one bit for each simultaneous subset of the six active games. Intersect the game requirements **inside** a command, union the feasible surviving commands at a given loss, then intersect over losses and bins. For a one-bit first message this needs a null command, a protected singleton, or successful unprotected singleton choices in at least $h+1$ domains at horizon $h$. Turn each simultaneous subset into the pairs it covers. Repeatedly branch on the first uncovered pair and discard subsets dominated at the same hardware setting. A subfamily is retained as a controller only if a common command exists for all its games on each branch. Two proper subfamilies cannot cover all pairs. A missing game from each gives an uncovered pair or one missing singleton.

At fixed first mask, repeat the cover separately per site, across sites, and at each common encoder across sites. The count of feasible masks, with any number of instructions, at horizons one through three is 9,5,5. A single instruction through two losses is possible only at 887. With no reserve, and separately with site 9, four instructions at one loss and impossibility at two and three agree with the [independent earlier menus](campaign59_servicecost.md#which-early-address-matters). Checking the policy tables uses all eighteen games, both masks held to their live permissions, all 153 clients, no loss, and every smaller outage as well as the largest ten.
