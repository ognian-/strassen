# How precise must an early reliability alert be?

[Original contract](campaign60_fourteen.md#physical-contract) · [Calculation](sixty/fourteen_alert.py) · [Evidence](../artifacts/campaign60/fourteen_alert.json)

This is a timing control. Fix the erasure externally before the encoder transmits. Give the first sender a single bit saying whether it lies in a fixed public set $S$ of the $n+1$ early positions. The bit gives no position within that set. An intact message also counts as no alert. The receiver can distinguish the branches from the indicated gap before choosing move five. The late block and the independent physical H losses keep their original rules.

Count the alert separately. On fourteen boards, with fifteen early bits and nine late, the following amounts of coverage suffice.

| No-alert installation | Number of early positions monitored for the alert | Early positions still susceptible without alert |
|---|---:|---:|
| Affine labels of the extremes | 13, sharp | 2 |
| Used opposite words with disjoint ambiguous neighbourhoods | 11, sharp | 4 |
| Crossing neighbourhoods with varied axes | 7, sufficient | 8 |

An alert that reaches the sender only **after** committing the prefix cannot improve the original optimum. The compatibility test at an early erasure is already compulsory at move five. When the prefix is intact, a late erasure is still possible, with exactly the original seat bound. Thus the same necessary assignment applies, and the original parity construction meets every such assignment without this alert. Here the alert supplies no information identifying a late bit.

## The branch with an alert

There is exactly one early erasure and all late bits arrive. Send the even address of a compatible corner and recover the bit by parity. All $2C$ suffixes at each address are now usable. Splitting each request fairly among its corners gives a uniform load $(3/2)^n\le2C$, so an integral assignment exists. In particular at fourteen every one of the 512 suffix values is available. The branch does not need to know the exact erased position in advance.

## Affine labels

In the no-alert branch let $m=n+1-|S|$. A lost bit may be any one of these $m$ early positions or any late position. For affine injective naming of the binary extreme requests, a total of $B+1$ possible transmitted bits is sufficient and necessary at the counting bound precisely when

$$
                        D\le3^{\,n-\max(0,m-1)} .
$$

Indeed the $2^n$ extreme words occupy an affine hyperplane. Its normal must be one on every uncertain early coordinate, or two extremes differing by that single bit would collide. Every address outside the hyperplane therefore sees $m$ possible neighbouring extreme labels. When $m>0$ these points are affinely independent. After subtracting a fixed one their differences are the inverse images of $m-1$ independent two-position vectors. This difference space is the same at every outside address. Its support contains at least $m-1$ physical coordinates. All clients assigned outside must ask for Z on that common support. At least $D$ such clients are required because a late erasure remains possible.

Conversely, choose an ordinary parity coordinate among the uncertain positions if there is one. In the systematic labelling the common required support has exactly $r=\max(0,m-1)$ coordinates. For $m=0$ simply ignore parity when selecting a corner from an intact prefix. Route a fraction $D/3^{n-r}$ of each client freeing those coordinates to outside addresses, and the rest of the demand to the even class. Use uniform splitting among compatible addresses of the chosen type. Translations of the physical cube show that the loads are uniform within each parity. They are $D/2^n$ and $C$ respectively, both at most $C$. Hall gives integral assignment, and one final parity protects the whole message. This proves the criterion.

At seven the maximum $m$ is three, at twelve it is four, and at fourteen it is two. On the last board, leaving three early bits uncertain would allow at most $3^{12}=531441$ outside clients, against 588,665 required.

## Why eleven monitored positions are sharp under disjointness

In the no-alert branch fix the $15-m$ known-reliable bits. Within that slice the extreme addresses have to fill one parity class of the remaining $m$ bits. Each slice can hold at most half the extremes relative to its size, so all attain equality. The parity choice may differ across slices. Delete one uncertain coordinate to project the opposite words in a slice to an $(m-1)$-cube. Disjoint ambiguous neighbourhoods require distance at least three there.

For $m\ge5$, fix all but four of those projected positions. At most two selected words remain in each four-cube. Translate one to zero, then every other must have weight at least three and any two such words are at distance at most two. The total is thus at most $2^{15-m}\cdot 2^{m-5}\cdot2=2048$ opposite words. They supply at most 524,288 seats, too few.

At $m=4$, in each three-cube take opposite projected centres 000 and 111. Their closed balls partition it. The resulting 4,096 disjoint neighbourhoods each have four labels. Assign the labels to two-faces by fixing ten ordinary bits and using the four remaining coordinates $(u,a,b,c)$. Leave $u$ free and take

$$
                  (a,b,c)=(0,*,j)\quad\text{or}\quad(1,j,*),
                  \qquad j=0,1 .
$$

This returns the [variable-axis experiment from twelve boards](campaign59_shiftcaps.md#twelve-boards-by-changing-just-one-more-axis) to a different error law. The local four-cube has eleven requests containing a whole leaf. The calculation enumerates all 81 local requests. Split each of the eleven uniformly over contained leaves and all remaining requests over their corners. This gives loads $44/16$ per leaf and $70/16$ per corner before the ten extra coordinates. They multiply by $(3/2)^{10}$ afterward. Both totals are below 256. In particular there are $11\cdot3^{10}=649539$ opposite clients. Integral matching supplies the actual table.

## Seven monitored positions by crossing four primary neighbourhoods

Take $m=8$ and monitor the other seven early positions. In each of the 128 slices translate the first uncertain bit if necessary to put the extreme addresses in the even class. Index the eight uncertain positions from 0 to 7. Take the sixteen odd centres with XOR of occupied positions equal to zero. Their eight-element neighbourhoods partition the even class. Add the four odd centres at integers 2, 87, 168 and 253 in low-bit-first indexing. Each has XOR one. Their four lists of primary partners obtained by toggling pairs $(0,1),(2,3),(4,5),(6,7)$ partition the sixteen primary centres.

Each of the 512 resulting groups has one secondary and four primary centres. Allocate each group a physical five-face from nine binary tests on the fourteen axes. Choose three of its five remaining directions. Test two of the three adaptively, producing four disjoint three-faces for the primary centres. Give the secondary the three-face varying all three chosen directions and fixing the other two at zero. It meets each primary face in an edge. Assign the two shared neighbours to that edge and the six remaining primary neighbours arbitrarily to its other corners. The [literal construction](sixty/fourteen_alert.py) checks the global bijection and all 2,560 hulls. The groups within a reliable slice need not occupy nearby physical positions.

For each opposite centre in construction order use distinct clients containing its three-face, examining subsets of its fixed positions in descending binary order. Keep only clients with at least six Zs. Skip already used clients and stop at 256 for each centre. This simple assignment gets **652,057** clients. Of the 2,560 words, 2,508 are full and the minimum load is 80. The assignment is a lower witness. No optimality of the greedy choice is required.

Keep any 588,665 of these clients. The [even-seat proof](campaign60_fourteen_hall.md) now uses the untouched dimensions zero through five. At every dyadic endpoint through 4,096 corners $T_5(s)\ge256s$. For the intervals from 4,096 through 16,384 use $T_{14}(s)-588665\ge256s$ instead. The endpoint margins for both tests are nonnegative, so all even seats can be filled. This part of the proof does not assume fifteen neighbours in the no-alert branch. The receiver completes a damaged prefix to its even neighbour and otherwise chooses a permitted corner. The ninth late bit again completes total parity.

Seven monitored positions suffice with this single early reliability bit. The least coverage with arbitrary labels remains open. Coverage zero is precisely the original 24-versus-25 question. If the external alert itself is charged as one more transmitted bit, this control already costs 25.
