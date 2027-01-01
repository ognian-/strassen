# LXI · A sign forced by the representation

[Forecast](sixtyone/transport.md) · [Swept periods](campaign61_sweep.md) · [Installed outputs](campaign61_lifts.md) · [Construction](sixtyone/transport.py) · [Facet comparison](sixtyone/transport.cpp) · [Data](../artifacts/campaign61/transport.json) · [Checks](../test_composition61_transport.py)

The earlier comparison could assign a sign to a period and ask what the sign cost. **Does multiplication itself force any such sign?** Under stationary orthogonal frame changes on four controls, yes. It cannot force *which* particular pair. The freedom to choose among three permanent axes makes hiding the frame much more expensive.

In the 16 chambers of the [real pencil](campaign60_periods.md) every one of the 14,704 simple cycles is visible to some admissible lift. The number here counts undirected cycles once each. If the calibration is known, four to eight sign edits suffice to allow all square fillings without holonomy. A common list must provide **17** places to edit if it is bought first, despite the fact that the sign factors through just six binary measurements on each closed path. Opening a fifth control introduces a further difference, with a shortest simple cycle invisible even to all ten pair measurements.

## What is stationary?

Write $E_i=L_{e_i}$ for the seven generators of the real octonion table. A control flip reverses one of the four distinguished axes $4,5,6,7$, fixes the other three individually and preserves the span of $1,2,3$ (imaginary axis labels). The origin is a signed chamber. Choose one orthogonal involution $D_i$ on the seven-dimensional generator space for each control, the same at every forward crossing in that direction. They must commute. Extend each by fixing the scalar. Require an orthogonal lift $U_i$ on eight coordinates with
\[
                U_i E(v) U_i^{-1}=E(D_i v),\qquad E(v)=L_v .
\]
Use the inverse on a backward crossing. We do not require the lift itself to be an involution. This is a rule of transport on the graph. The commuting involutions downstairs are our contract. We have imposed no relation between the **lifts** at a square.


The table gives $E_iE_j+E_jE_i=-2\delta_{ij}I$. The 64 even words with no repeated labels are independent. Indeed conjugation by $E_i$ multiplies such a word by minus one exactly when $i$ occurs, so the characters differ. They therefore span all real matrices. The sevenfold volume commutes with them and is a nonzero scalar. On changing orthonormal frame it picks up the determinant, by alternation on mutually orthogonal vectors. Consequently **each $D_i$ must preserve total orientation**. Fixing the permanent axes individually is impossible.

The permanent parts are commuting orthogonal involutions. Diagonalize them in a common orthonormal basis. Each now reverses a set $r_i$ of odd size among three labels. In that basis take
\[
           U_i=\left(\prod_{a\in r_i}E_a\right)E_i
\]
with a fixed order on the permanent indices. This acts correctly by conjugation. The even-word argument shows the only alternatives are its two signs. In particular
\[
       U_i U_j U_i^{-1}U_j^{-1}=(-1)^{M_{ij}}I,\qquad
       M_{ij}=|r_i\cap r_j|\bmod2 .
\]
Regard the sets as binary vectors. The Gram matrix has diagonal one. If every square were positive it would be the four-dimensional identity, impossible in three coordinates. Conversely choose any **one** negative pair by using the same single label for those two axes and the remaining labels once each. No particular pair is compulsory.

This reasoning allows real changes of orthonormal basis. Every sign pattern obtained in this way already has an integral representative in the coordinate basis. Indeed the lift is a word in multiplications by units. The signed coordinate action $D_i$ preserves each of the three orders since their coordinate cosets are half-integral and signs vanish on the gluing code. The program also checks these actions in all three actual lattice bases. It obtains 36 distinct masks on the six pairs from the 256 diagonal laws. The counts measure labelled choices of signs in one fixed basis. They make no assertion about a preferred distribution on orthogonal bases.


## Which paths and which outputs see the sign?

On a closed path all exponents of every generator cancel. Reorder the lifts by commuting letters and recording the central signs. With $x_j$ the current chamber bit, the answer is
\[
          (-1)^{\sum_{a<b}M_{ab} h_{ab}},\qquad
          h_{ab}=\sum_{\text{crossings of }b}x_a\bmod2 .
\]
Indeed multiplying the normal word by one more lift gives precisely the indicated crossing count with one choice of ordering. Forward and inverse have the same swap sign, and the two counts $h_{ab},h_{ba}$ agree on closed paths by telescoping $x_ax_b$. These are the six size-two [integral gate periods](campaign60_periods.md#integral-duals) modulo two. Reflection of any chamber bit adds an even count on a closed path. Thus each individually invisible path has all six parities zero. Even with all lifts available the resulting measurement has rank just six on the 17 binary cycles. For example traversing one face twice or taking the commutator of two closed loops defeats it.

Permit two control zeros. The real square of two flips is now filled and the old winding dies in the larger real space. The stationary transport with negative sign around this square cannot extend over it **as a flat lift**, since a contractible loop would have identity transport. This is the first enlargement from the scalar-commutant region and still allows real irreducibility. Extending a nonflat connection is a different question. Changing the sign of a lift everywhere on a single axis, or changing the module frame at each vertex by a fixed sign, has no effect on a closed loop.


**Three triality labels.** Write $C$ for conjugation. The [tensor identities](campaign61_lifts.md#a-triality-test-where-the-common-action-fails) lift these motions on the three labels as $(U,D,CUC)$. The closed result is $(\sigma I,I,\sigma I)$, with $\sigma$ the displayed sign. All three projective labels and the fully transported trilinear reading lose it. A marked spin vector retains it. Use the same input $y$ in the two different right roles below, transporting each separately. For column vectors $x,y$ request
\[
 \tfrac12\big[(Ux)^\top J(Dy)+(Ux)^\top H(CUCy)\big]
                 =x^\top(\sigma J+H)y/2
\]
on return. Here $J=E_4E_5$, $H=-E_6E_7$. This is $A$ or $-B_0$ in [the rectangular installation](campaign61_lifts.md#three-different-kinds-of-signs), with supports on opposite halves. For instance $x=e_0,y=e_1$ separates them. A single bit tells which coefficient block to finish. With known sign one channel needs two extra purchases. With the sign withheld until linear readout it needs four. If the receiver gets no bit even at readout, identical inputs can require distinct answers. The transport derives the sign. Requesting the displayed mixed contraction remains an external choice. A similar choice sends the marked scalar $\sigma$ to $z^2+\sigma$, with critical orbits $0,-1,0$ and $0,1,2,5,\ldots$. This uses the ordinary complex family.


## On braids the same central element occurs

On the ordered axes $(1,4,5,6,7)$ use the four successive rotations
\[
                        W_{ab}=(I+E_aE_b)/\sqrt2 .
\]
Disjoint rotations commute. On adjacent pairs the bivectors $X,Y$ square to $-I$ and anticommute. Both products $(1+X)(1+Y)(1+X)$ and $(1+Y)(1+X)(1+Y)$ equal $2(X+Y)$. Thus these are actual braid operations. A square of a generator is the corresponding bivector. Conjugate the first square by successive neighboring rotations to get exactly $E_1E_i$ for each of the four controls. Consequently the negative square of the chamber transport is the commutator of two **pure braid** images. The adjacent pure commutator has vanishing abelianized record but acts by $-I$. Both the three-strand and five-strand full twists also act by $-I$, as checked by exact multiplication with the powers of $\sqrt2$ cleared. The rotations live over the real square-root field. Their designated pure transports already act on the integral orders. This is a result about the marked braid representation. Closing a braid or asking only for its projective action can lose information, and no Markov-invariance claim about this sign is required.

## Pricing flat transport

Allow an extra sign choice at a specified undirected chamber edge, using the inverse consistently on the reverse traversal. A list of editable locations is bought before the path. After calibration choose settings there, once for all paths. The aim is trivial loop action, equivalently always receiving the first half on the marked contraction. The same edits on $U,CUC$ preserve all triality identities. They keep the involutions $D$ unchanged. They relax stationarity. There is no need to change the unmarked trilinear reading.

For known calibration start with the scalar edge label $g(x,b)=\sum_{a<b}x_aM_{ab}$ on the edge in direction $b$. Every successful pattern of edits has the form $g(x,b)+f(x)+f(x+e_b)$ because a sign assignment with zero periods integrates to a vertex function along paths. Enumerating all $2^{15}$ choices with one value fixed gives the following exact numbers.

| Least edits | Number of distinct masks |
|---:|---:|
| 4 | 10 |
| 6 | 4 |
| 8 | 22 |

The four parallel faces for one negative pair are disjoint, forcing four. With a single shared permanent label all 24 squares are negative and each edge meets three, forcing at least eight. The checker gives eight minimizers for this mask and records one. Assigning a sign at every vertex before the motion would cancel around the loop and could never achieve these repairs alone.


**Hidden calibration.** On the subgraph of edges that must stay untouched, all periods must vanish for every calibration. Conversely if this holds, integrate the edge labels on each component, then set the editable edges by the same vertex function. Thus one needs exactly the complement of a largest subgraph in which every cycle is invisible. This is a question about simultaneous physical locations, distinct from the rank of the observable space or the worst size of a correction.

For four controls each of the six pair tests is available individually. The [cycle search](sixtyone/transport.py) starts at the least vertex of the cycle, visits a new larger-numbered vertex at each step (larger than the starting vertex) and accepts one of the two orientations by comparing its first and last neighbors. The counts for lengths $4,6,8,10,12,14,16$ are respectively
\[
             24,\quad128,\quad696,\quad2112,\quad5024,\quad5376,\quad1344 .
\]
All have nonzero parity vector. Hence the untouched graph is a forest. A spanning tree attains 15 edges out of 32. The required cost is **17**, although the unseen cycle subspace has dimension eleven.

Only the last length needs an exhaustive check for this conclusion. Indeed a direction appearing twice on a simple cycle with all pair parities zero forces all intervening counts to be even. That segment would repeat a vertex. Thus every used direction occurs at least four times. In a $d$-face this requires at least $4d$ edges and at most $2^d$. For $d\le4$ the only possibility is a Hamiltonian cycle on the four-cube.

**One extra dimension.** With five controls, number the directions 0 through 4. A simple cycle with all pair parities zero appears at length twenty, the smallest possible by the same argument. Starting at the all-zero chamber, toggle in this order.

`0 1 0 2 0 3 1 2 4 1 2 3 1 4 0 3 4 3 2 4`

Each coordinate occurs four times, the twenty visited vertices before returning are distinct, and for each ordered pair the number of toggles with the other bit set is even. This proves sharpness also for artificial receivers with every pair available, separately from the actual restrictions on the permanent span.

## Exactly half the five-cube

With two permanent axes left, every admissible diagonal compensator flips one of the two. Label the choice at direction $i$ by $s_i\in\mathbb F_2$. Thus
\[
                         M_{ij}=1+s_i+s_j .
\]
All such laws are allowed. The tests on a cycle now demand even total pair parity and even row parity at every index. In the program the edge label is a vector with one constant bit and one bit for each axis. A pair contributes the constant and its two endpoint bits. A subgraph can be kept exactly when these labels are differences of vector potentials on the vertices. Only the sum around cycles matters, so the test is invariant under every permutation and reflection of axes.

On a four-face the same rule applies with four indices. The earlier list now has 48, 192, 192 and 192 invisible simple cycles of lengths 8, 10, 12 and 14, respectively, and none of other lengths. Starting with the empty graph, add any of these cycles introducing a new edge and check the whole union by propagation of potentials. Reduce each stage by all 384 symmetries. The first stage has four orbits, each of cycle rank one. The second has three orbits, each of cycle rank two, with 13, 15, 15 edges. No third addition passes. This suffices because the union of the cycles contains every nonbridge. In particular every four-face retains at most 17 edges.


Suppose at least 41 edges can be retained. By deleting edges take exactly 41. Choose a direction with fewest retained edges and call its edges vertical. At most eight are vertical. The two opposite four-faces together contain at least 33, so one contains 17 and the other 16 or 17. A 17-face is connected with cycle rank two, a 16-face has either rank two with two components or rank one and is connected.

* **Both ranks two.** From each of the three possible unions add bridges in all ways to the required size, including isolated vertices in the component count. For the bottom 17-face keep one representative per symmetry class by quotienting the added edges by the stabilizer of the cycle union. This gives 135 possibilities. Above retain every relative placement, 48,064 choices at 17 and 45,504 at 16. For each pair propagate potentials. The displacement freedom is one vector for each top component relative to the connected bottom. For each vertex in such a component take the XOR of its two potentials and its vertical label. The largest multiplicity of one value in the component is exactly how many verticals can be retained there. Sum these maxima. The [join](sixtyone/transport.cpp) gives at most six with 17 above, seven with 16 above. Both are attained, giving 40 edges. The 15-edge rank-two faces in the same archive are an additional control.
* **Connected 16-face above.** It would need all eight verticals. The bit of the potential belonging to the vertical direction is constant on each of the two faces. At a vertical edge its required change is the parity of the four horizontal coordinates. Thus all eight verticals must occupy an entire parity class. This fixes the top potentials at those vertices up to a common translation. Each remaining vertex independently chooses the most frequent value allowed by its four neighbors. The resulting maximum top-edge counts across the 270 bottom and parity choices are $10,11,12,13,14$ with frequencies $59,29,104,71,7$. Even the best is short of sixteen.

Hence exactly **40** of the 80 locations must be editable. The [independent tests](../test_composition61_transport.py) check the witnesses for each of the 32 individual calibrations, without relying on the vector encoding of the join. The four-control cost 17 used the entire cycle rank. At five controls the rank is 49, and nine of those cycles can be left intact together. The number of nominal measurements alone predicts neither price.

The switch from three permanent axes to two matters independently of adding a control. Already on a four-face, the reduced set of available characters changes the optimal number of fixed edges from 15 to 17. Conversely returning to the three permanent axes forces the full 17 edits. These tests hold the order fixed and vary the transport allowed by the representation. A next question is how the optimum changes when the frame really changes along a path and only part of the list of available edges is known by the time the first sign must be chosen.
