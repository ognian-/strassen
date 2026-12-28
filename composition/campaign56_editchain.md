# LVI · Keeping a choice through two edits, or forever

[Single edit](campaign55_editsignal.md) · [Installation](campaign55_selectorbank.md) · [Checker](fiftysix/editchain.py) · [Certificates](../artifacts/campaign56/editchain.json) · [Independent replay](../test_composition56_editchain.py)

Keep both physical receipt sets, with 216 words on A = 01133454430 and 240 on B = 01022313324. An initial receipt and every intermediate receipt must occur under the two-deletion channel. A later receipt can arise from another message. At each step the public edit is identity, either assigned bit at any of nine positions, copying bit 7 onto bit 8 or removal of any bit and appending a specified bit. All 38 possibilities include bit values. Ignore an edit from a particular word precisely when its image is nonphysical.

The receiver knows the current receipt and can ask the sender for one coordinate. The public controller chooses which coordinate to use. The only possible banks are still $\{2,5\}$ on A and $\{1,5\}$ on B, since identity remains available. A doubly ambiguous receipt accepts exactly the coordinates in the XOR of its two origins. A unique origin accepts either. Changing the sign of the [matching prior](campaign55_momentreads.md) once between the commands preserves all obligations. Each prior has full support.

## Three different prices

| Schedule | Initial bits for two disclosed commands | Linear or raw initial bits | Reusable states with history | Reusable partition |
|---|---:|---:|---:|---:|
| A | 5 | 7 | 88 | 108 |
| B | 6 | 7 | 108 | 108 |

In the first two columns the controller retains an encoding of the old receipt. Public command names can be consulted when deciding. In the last two columns the command must be consumed immediately and the machine must serve any number of further commands. The reusable partition always puts the same physical receipt in the same state. The preceding column lets the state also depend on how the controller got there. It can use **twenty fewer states** on A. This gap disappears if storage is rounded to a whole binary register. All four reusable machines fit seven bits and need that many.

### Initial colour

Mark pairs of receipts forced to use opposite coordinates. Repeatedly add the inverse images of all marked pairs under each single command, including identity. Illegal images contribute nothing. By induction the graph after $j$ steps marks exactly the conflicts after $j$ commands. With two possible decisions a whole class has a common decision if and only if it has no conflict edge. Hence the number of initial states for two commands is the chromatic number after two steps.

The archive gives colourings in 24 and 42 colours. On A pin 16 colours to the recorded clique of size 16. Assign the forced colour whenever a vertex sees all but one assigned colour on its neighbours. The supplied sequence ends with a vertex seeing every colour. On B a clique of 33 already suffices. This settles both **bit** prices. The exact chromatic numbers remain open here. A binary linear encoder must avoid every edge XOR in its kernel. The complements of these forbidden lists, omitting zero, have sizes 15 and 3. Both include $1,2,3$ and neither contains all seven nonzero sums of any independent triple. Thus even a linear encoder needs seven bits. Discarding positions zero and one works.

### Keeping live state

The conflict iteration stabilizes at six. Every reusable machine state can be described by the set of physical words that can currently be there. That set avoids all conflicts in the limit graph. The converse needs one additional check. For every chosen block $B$ and command $a$, **one** chosen block must contain the entire legal image $a(B)$. This is both necessary and sufficient. Initialize in any block containing the receipt and always move to the first possible successor. Any block admits a common coordinate, which can be recomputed at each step. An empty image leaves no obligation.

Enumerate every nonempty independent set of the limit graph by extending in increasing word order. Give each a Boolean variable and impose one covering clause per receipt. For partitions also forbid each pair of intersecting blocks. For each block variable require, conditionally, the disjunction of its possible successors for every command. Singleton images are covered automatically. Minimize the number of selected variables by unit soft clauses against selecting each, using RC2 with CaDiCaL. The lower bounds for the state counts rely on this exact MaxSAT solver. The archive reports candidate count, hard clause count and selected blocks. The tests reconstruct the deletion histories and check coverage, whole decisions and full command closure directly on the selected blocks.

### Literal installation

For a fixed final projection $K$, let
$$
 E(K)=K\cup\{i+1:i\in K,\ i<8\}\cup\{7:8\in K\}.
$$
Retain $E(E(K))$ initially, $E(K)$ after the first command and $K$ finally. These widths suffice by wiring. To test **necessity** even on physical paths, start with all physical receipt pairs differing at one position. Propagate both through the same command, retaining only legal pairs, then repeat. For every old position the union of resulting XOR supports is exactly the set of terminal positions depending on it by the displayed rule. Thus no literal input can be dropped.

For a cap-one sensor keep those $K$ meeting every initially forced edge XOR, since every physical final word can be reached by two identities. There is a complement-folded table at the terminal sensor because complementation preserves every obligation. With $k=|K|$, $r=|E(E(K))|$, installation costs $r+9[k<9]+2^{k-1}$. These are live bits, the mask when necessary and the table. Routing is public. Exhausting all 511 nonempty masks yields the entire efficient set, breaking ties by mask value.

| Schedule | Final mask | Intermediate | Old | Setup | Reads |
|---|---:|---:|---:|---:|---:|
| A | 118 | 254 | 510 | 33 | 8 |
| A | 380 | 508 | 508 | 48 | 7 |
| B | 189 | 511 | 511 | 50 | 9 |
| B | 508 | 508 | 508 | 80 | 7 |

Every record pays one communication bit and one table access. A reliable channel reserves $r$ reads. One transient fault allows $2r+1$ reads and $r+1$ comparisons or resolutions by repeating twice, taking a third on disagreement and thereafter reading once. One persistent bad reading defeats **every** cap-one method. Opposite forced choices already occur one bit apart even without an edit, with pairs recorded under `persistent`.

At $1/32$ bit per access, read or comparison, the seven-read layout ties at **480** total records on both schedules and wins thereafter. With transient protection the common threshold is **160**. Either sign can precede the other at any split. With the half-price tariff both thresholds double. These comparisons concern the literal cap-one sensor. The smaller abstract state machines above do not have free access to a paid transition table. At seven live bits a dense reusable controller would additionally store the initial-state encoder and $38\cdot7$ transition bits per state, before decisions. Whether compressed transitions beat literal routing is open.
