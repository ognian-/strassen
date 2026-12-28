# When can the intermediate ledger distinguish two orders?

[Original competitions](campaign54_signedorder.md) · [One added loan](campaign55_loanorder.md) · [Two-centre trail law](campaign56_twinturns.md) · [Ledger replay](fiftysix/twinloans.py) · [All contests](../artifacts/campaign56/twinloans.json) · [Tests](../test_composition56_twinloans.py)

**On all 60 accepted adjacent exchanges the middle debt reading agrees. On 40 of them the live terms at the same instant differ.** At the first and third cuts all 60 debt readings differ. This is a timing failure for an observer which keeps only transitions of the two debt indicators.

## The tested graph

Use each of the ten four-instruction competitions at 508,509,539,565 in the signed ledger. Keep the original exterior and its occurrence names, choosing the common representative in that date. On each side add one further copy of the opening immediately paid by its exact inverse just before the original loan of that side. The two ordered chains are now $A',A$ and $B',B$. Only complete loans are interleaved. The original later payment can split the term differently from the inverse. The verifier rebuilds each of the 60 complete histories, including all forced instructions, closure of the signed ledger, peak 31, the final live terms and the actual debt slots.

Project the two debts to $0,A,B$, where zero means neither outstanding. Cut at centres $0,A$. Hold the two $B$ returns fixed and add a sentinel passage from zero back to zero. The remaining graph has five departures from zero and two from $A$, with two labelled edges each way between centres. The two-centre law counts $2\cdot4!\cdot1!=48$ single cycles on these path labels. The verifier enumerates the $5!2!$ pairings. Each unlabelled binary order of two $A$ and two $B$ excursions occurs eight times. Requiring each payment on its own occurrence and preserving the order of both chains admits exactly one labelling per order. Thus all six projected orders have an actual paid-loan lift, while a labelled single cycle by itself does not imply the stipulated lift.

## Both directions of the exchange test

Each window has six undirected adjacencies exchanging consecutive opposite loans. The directed transition table stays fixed. Compare the three intermediate slots between the two openings and payments in each pair of histories. At the middle slot, after one complete loan, the sets of debts agree. The sets of live terms agree there only in the two exchanges of the initial inverse loans. At the odd slots the identity of the open loan already separates the histories. The graph at a specified intermediate read must refine the pair table by that actual reading.

Conversely, to replace one exchange by individual swaps, denote the two loans by instructions $a,b$ and $c,d$. The four-step route through $acbd,cabd,cadb$ replaces $abcd$ by $cdab$. The replay uses the real signed stock at every common prefix. On each of the three intermediate orders the ready-read guard fires exactly after the second instruction and requires waiting for one immediate payment. The two endpoint orders have no such obstruction. All five orders yield the same endpoint terms and debts under that one-payment relaxation. A read of outstanding loans at that simultaneous-open cut sees both, distinguishing all three intermediate orders from both endpoints. Thus one can count entire exchanges as edges under a whole-excursion rule, and pay four adjacent swaps under a relaxed guard. Neither convention identifies the three intermediate ledgers with the endpoint ledgers.

These are results on the named windows with fixed exteriors. No arbitrary changes of attachment date or additional concurrent writers are assumed. Run `python -B -m composition.campaign56 twinloans`.
