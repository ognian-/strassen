# Campaign LV · Balanced cuts on a public board

[Scope](campaign55_plan.md) · [LIV integral basis](campaign54_shellbasis.md)

## Before the construction search

I predict three writes still force 32 reads at $(R,r)=(12,4)$ but four suffice for 17. Start from the [radius-six colouring](fiftyfour/_ringtables.json), using edges of a path from 0 to 32. Seek an assignment of opposite-parity edges on 33 vertices, testing each receiver for cuts with endpoints 0 and 32 separated and even-minus-odd count zero or one on the side containing 0. The proposed sender column for oriented even and odd endpoints $i,j$ is $e_i+e_j-e_0-e_{32}$. Use every ordered centre and erasure, counting all surviving coordinates in the actual inverse. This is a feasibility question with an exact one-list lower bound. No claim about performance of a search order will be based on the successful assignment.
