# The first exterior signs of word 538

[Advance questions](fiftyseven/outside.md) · [LVI optimum](campaign56_ledgercut.md) · [Catalogue](fiftyseven/_outstock.py) · [Physical transitions](fiftyseven/_exits.cpp) · [Decision tests](fiftyseven/exits.py) · [Counts and edits](../artifacts/campaign57/exits.json) · [Replay](../test_composition57_exits.py)

The first question has two clocks. **Through auxiliary action 32 a single linear bit can flag every possible first departure from the 129 terms. At action 33 two bits are necessary.** On a fixed 65-join program the same obstruction can be realized by paid excursions. Asking *which* excursion must be possible gives a separate deadline at action 75.

## Physical support

Use LVI's signed labels, fixed calls and protected initial stock. A departure uses a signed term outside the 129 in an auxiliary instruction. Fixed calls may use other terms. For example 2164243 is created and consumed by the greedy calls.

To list all labels with one exterior term, choose two old terms differing in just one factor. In that factor form their sum and both differences when represented in the original signed dictionary. Retain the additions with three distinct columns. This is exhaustive since in the equality $a+b=u$ any two terms determine the third. There are 93 exterior terms in 320 extra labels. Just one of the 93 occurs in a fixed call. Of the 93, **65** occur as first departures. Even an outside operand of a repayment must be counted.

For the full first-departure question enumerate the 33,868 reachable physical states and 134,515 edges within the 310 old labels, ignoring terminal balance for now. At each state issue every legal instruction before filtering by the alphabet. The enumeration checks that each departing instruction involves at most two exterior terms. This deserves a check since the live inventory can include terms contributed by fixed calls. We get the following incidences, counting occurrences at different states.

| Exterior terms | Openings | Payments |
|---|---:|---:|
| One | 5,395 | 22,419 |
| Two | 1,034 | 945,176 |

An instruction is read once by the binary incidence vector of the exterior terms it uses. No departure produces the zero vector, since the columns are distinct. A linear test is a coloring of exterior terms with the value zero assigned to a special anchor. An edge joins the two terms in a double departure, or the anchor to a singleton. A nonzero response on every edge amounts to a proper two-coloring. In general the minimum number of simultaneous binary linear tests for this task is $\lceil\log_2\chi(G)\rceil$. Translate all colors by the anchor color, assign the resulting binary columns to the terms and extend by linearity. In the reverse direction each nonzero response requires unequal columns.

The 4,438 different signed actions give 4,308 distinct edges on 5,517 vertices including the anchor. There are 17 triangles. Away from the anchor the graph is bipartite, so odd weight plus a side bit always suffices. Through time 32 the whole graph is bipartite. Breadth-first enumeration gives the first odd obstruction below. Dates count the compulsory opening and the departing action. In particular these are shortest paths in the physical graph, without any promise of eventual payment.

| Edge | First action | A legal equality, read in the indicated direction |
|---|---:|---|
| $0,x$ | 33 | $2164243+2786835\to2115091$ |
| $0,y$ | 30 | $2868755\to2983443+3163667$ |
| $x,y$ | 33 | $181779+2164243\to3163667$ |

Here $x=2164243$, $y=3163667$. The first two readings would force both columns to be one and the third response to be zero. If we require that the exit immediately advances the fixed calls, the surviving graph has just 116 edges and is bipartite. Thus a test on the full graph can overstate the information needed on a selected subset.

## A balanced decision game

Keep the [130-action program](fiftysix/_paid538.json) intact. At a slot after $j$ actions insert an available exterior action and its inverse, with no greedy advance and with restored live stock, debt and ledger. Either order is eligible. Screen all such local choices by the ordinary guards, including the missing inputs on the opening, the occupied columns, and the absence of a possible intervening fixed call. The replay verifies full programs for the three displayed edges. The screening finds 3,885 positions across 1,171 actions, with 18 singleton terms. Only one triangle occurs, the very same $0,x,y$.

| Service | Slots in the unedited program |
|---|---|
| Record $x$ alone | 76 |
| Record $y$ alone | 31, 32, 75 |
| Record $x$ and $y$ together | 76 through 81 |

Consider a request for at least one of the three named services, identified at date $k$. Each offered loop earns the associated service. The operator can prepay others. Repetitions are legal. The request is made after $k$ actual auxiliary actions, counting insertions. Then

| Date of disclosure | Minimum worst total joins |
|---|---:|
| 0 through 75 | 66 |
| 76 through 78 | 67 |
| 79 through 132 | 68 |

With one purchase we can wait through 75 but must then choose. With two, buy $y$ at 75. At actual time 78 the old program has reached 76, and either other purchase is possible. Any longer common prefix preserving both options would have to contain the $y$ purchase and leave the old program at or before 76. It cannot consume the second purchase until the request is known since some third service would then be impossible. A prefix ending inside a loop already commits its service. Three purchases can be completed in advance. The dynamic test also allows repeated loops at one slot. Thus the delay cost comes from the order of the service windows, with no change in final inventory.

If the date in the old program stays public, a single changing linear test flags all three services, using the $y$ column through 75 and the $x$ column thereafter. Forgetting the date and retaining a common test on both sides of that boundary costs a second bit. This concerns detection of a departure. Identifying which of three departures occurred with unknown date is another task. The loop analysis concerns these specified edits and gives no necessity result for a cheaper program.

## Sending the triangle to the sixteen-site board

[Projection and traversal](fiftyseven/twinloss.py) · [Words for all fourteen endpoints](../artifacts/campaign57/twinloss.json) · [Single losses](campaign57_erased.md)

Delete $B_3$ and $B_{11}$ together from the readings of an optimal 32-move rational word. In the notation $z(v)=2vB^{-1}$, the remaining quotient is free of rank two with coordinates
\[
 u(v)=(z_3(v)-z_{11}(v))/2,\qquad v'(v)=z_3(v).
\]
Indeed both deleted indices lie in $J$. Their images can be any same-parity pair. The kernel consists of even vectors supported on the other coordinates, exactly the surviving rows. Thus we can use **actual integer readings** for the triangle. Take as the two unknown perturbations the columns $(C_3-C_{11})/2$ and $C_3$ of the indicated combinations of $C=2B^{-1}$. These two and their sum represent the two singleton incidences and the double incidence. The unperturbed state represents the anchor. This comparison maps binary incidence observations to signed perturbations. It does not interpret tensor program instructions as swaps.

From each of the 14 actual ends, keep the same cap 13 and pay for every swap. The client can request detection of one named perturbation against the origin, modulo two. A fourth client requests full integer recovery. Breadth-first traversal retains the physical order and the set of acquired coordinates up to sign. Two coordinate rows generate rationally if their determinant is nonzero and integrally if its absolute value is one. On larger sets test the gcd of all minors. A separate unmerged traversal through depth three records every shortest first and second choice.

| Endpoint orders | Detect $x,y,x+y$ separately | Restore both coordinates | Last common move at all prices |
|---:|---|---:|---:|
| 12 | 2, 2, 2 | 3 | 1 |
| 2 | 2, 2, 3 | 3 | 2 |

The joint cost is three even over the rationals. A paid pair of readings on the final two steps suffices over the integers at every endpoint. At the first end in the archive, the word $(14,13,5)$ gives $(0,0),(-1,-3),(1,2)$ of final determinant one. Another shortest rational route $(5,4,12)$ gives $(0,0),(-1,1),(0,-2)$ of determinant two. The latter preserves the price over the rationals while missing the double incidence modulo two. The two endpoints with the longer deadline have a *higher* individual price for that same request. Forcing a shared second move at the other twelve costs exactly one extra in the worst case, since every integral three-step answer suffices for all clients.
