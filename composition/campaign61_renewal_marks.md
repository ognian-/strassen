# LXI joint 6 · When a phase reference loses its name

[Renewal](campaign61_renewal.md) · [Prediction log](sixtyone/renewal.md) · [Sensor search](sixtyone/renewal_marks.py) · [Witnesses and exclusions](../artifacts/campaign61/renewal_marks.json) · [The old named readings](campaign60_movement_phase.md)

Buy a fixed multiset of sensors. Each sees the same unknown gain $g\in\mathbb F_p^\times$. The acquisition step can erase one reading before calibration. The decoder sees only the multiset of surviving exponents, with no wire names. Repeated positions are legal purchases. Count every scalar including each known pilot. Distinguish three targets.

* At 13 keep [the four 202-crossing knots](campaign60_movement_phase.md), using their original marked presentations and the regular $Q_i$ with the original trace denominator. Columns $0,\ldots,12$ are $(q,1)$, column 13 is $(1,0)$. Identify the knot in the list.
* At 17 keep [the actual eight links](campaign60_movement_phase.md#eight-physical-links-at-17), both traversal senses and every hidden origin. Column $2j+a$ is input $a+1$ at relative offset $j$. Two separate tasks ask for the forward/reverse label or the unique zero offset on input one.

The pilot $P$ has reading $g$. Here are shortest lists in the two disjoint menus, with and without a required copy of $P$.

| Target | Loss | Physical only | Include $P$ |
|---|---:|---|---|
| 13 knot | 0 | 0,1 | 5,P |
| 13 knot | 1 | 0,0,1,1 | 0,1,8,P |
| 17 label | 0 | 0,2,4 | 0,2,P |
| 17 label | 1 | 0,4,8,12 | 1,3,P,P |
| 17 offset | 0 | 0,0,3,6 | 0,3,12,P |
| 17 offset | 1 | 0,0,1,1,2,6,7 | 0,0,1,3,10,12,P |

For the first two columns of the original 13 plate, the four pairs before scaling are $(11,1),(5,10),(3,10),(5,1)$. Their ratio classes under reciprocal are $\{11,6\},\{2,7\},\{12\},\{5,8\}$. Thus even forgetting orientation and gain simultaneously leaves the original clean comparison. In contrast the named five-probe robust offset at 17 has become a seven-probe task. These are fixed packet minima. Feedback between separate packets would change the experiment.

### Verification with a physical lower control

For each candidate list, history and allowed deletion take the lexicographically least sorted surviving vector over $g\ne0$. Some nonzero entry will be made one unless all entries vanish, so it suffices to normalize by each distinct nonzero value. A list fails exactly when one key occurs for two different targets. Testing exactly one erasure suffices since a collision before deletion survives a matched deletion. Enumerate multisets in increasing length without extrapolating from a failure at a larger length. At 17, quotient by the dihedral relabelings $j\mapsto\pm j+k$ of the positions, which permute histories and relabel offsets bijectively.

A sharper exclusion for the 17 offset uses **known gain** as a relaxation. If an erasure can hit a physical position, no pilots can help with ambiguity between two equal physical bags at this gain. One and two physical positions cannot locate the zero even cleanly. The only clean triple up to relabeling is $(0,3,12)$. Thus three with a loss cannot suffice. No four work with a loss, and at five the only physical list with a loss, up to the same symmetries, is
\[
                        (0,5,5,7,11).
\]
The checks enumerate all four- and five-position multisets. This justifies pruning every longer candidate involving an ineligible physical list of size at most five. The displayed list can handle a missing pilot since the five clean physical values already identify the offset up to gain. Even so, adding **any** one fixed nonzero pilot fails if a physical observation can be erased. The archive stores a clash for each choice.

### Changing the pilot before purchase

Permit a marked input of known amplitude $a\ne0$, giving $ag$. This is an extra calibration right. Without erasures the 17 label now costs two. In column 1 the two possible sets are $\{3,4,6,8,15,16\}$ and $\{0,1,7,9,11,12,13,14\}$. They are disjoint. Hiding the pilot's name additionally identifies any two positive values with product $a^2$. The exact good amplitudes are **3, 8, 9 and 14**. With an erasure the price stays four. A pilot in a three-list can itself be erased leaving at most two physical positions or one with a remaining pilot. In the latter case one must also survive erasure of the sole physical position. The physical-only comparison already requires four with a loss. At 13 all $12\cdot105$ lists with two physical inputs and any one amplitude fail under deletion. Two pilots leave too few physical positions. At 17 for the zero, the known-gain exclusion leaves only the preceding exceptional five-list for a six-list with a pilot. Thus allowing several pilots with separately chosen nonzero amplitudes changes none of the erasure minima.

Now **announce whether the one pilot survived**, still hiding its position in the bag. For the exceptional list plus amplitude 5, put an edge between gains $g,g'$ if two different offsets can give the same surviving bag with both pilots present. The complete edge test gives
\[
                        g'/g\in\{3,6\}\pmod {17}.
\]
It enumerates the 32 histories, five physical deletions and sixteen gains, comparing all keys before normalizing. The same test for every nonzero pilot amplitude leaves at least one edge. Even the survival flag therefore fails in isolation. But $3$ has order sixteen, $6=3^{-1}$ and both are nonsquares. The gain graph for this pilot is a single even cycle. **One further bit is necessary and sufficient** for the six-list once survival is announced. Record the quadratic character of the pilot exponent while its wire is still named. This gives the quadratic character of $g$ since the pilot's own character is known. Every clash reverses this bit. When the pilot alone was erased the five clean physical readings suffice. The bit must come from the named wire before scrambling. An extra anonymous function of the reported multiset cannot implement it.

### Where to put the extra bit

Drop the free survival flag. Keep the six positions fixed, five physical and one pilot, with at most one erasure. Charge the alphabet of one reliable side message. For amplitude 5 the three minimal alphabet sizes are

| What the encoder can use | Alphabet size |
|---|---:|
| Pilot alone before erasure | 6 |
| Pilot alone after erasure, with absence visible to the encoder | 3 |
| Whole named packet after erasure | 2 |

For the first experiment, different offsets can now clash with the pilot surviving on just one side. Scaling both histories proves that one pair of gains with ratio $r$ forces all gain pairs of ratio $r$ to have different messages. The extra ratios are $3,4,6,11,13,14,16$, including the two earlier ones. Thus within one colour any distinct exponents of gains written as powers of 3 differ by one of $\pm2,\pm3,\pm5,\pm6$ modulo 16. After translating one exponent to zero there can be at most two others. In fact for a fixed positive exponent $2,3,5,6$ respectively, the allowed further exponents are
\[
 \{5,-3\},\quad\{5,6,-2,-3\},\quad
 \{2,3,-5,-6\},\quad\{3,-5\}.
\]
No two in any one list have an allowed difference. Negative choices give the reflected lists. Hence at least $\lceil16/3\rceil=6$ messages are needed. In **gain values** the six classes
\[
 \{1,2,7\},\{3,4,6\},\{5,8,11\},\{9,12,16\},\{10,14,15\},\{13\}
\]
suffice. This argument prices a message derived from the pilot alone, sent before knowing which reading disappears.

After erasure an absent pilot must send a different message from every surviving gain. Indeed scaling any mixed clash places an arbitrary gain on the surviving side. Such a clash occurs for **every** amplitude. In addition every amplitude has a pair of clashing surviving gains, proving the lower bound of three even across pilot designs. With amplitude 5 the absence message and two quadratic characters attain it. In this experiment a bit alone can never suffice.

For a whole named packet the encoder can identify the offset. With a surviving pilot it knows the gain, deletes the pilot and applies the calibrated four-position comparison. Without the pilot it uses the five clean physical inputs. For each anonymous bag order the possible offsets and send the rank of the true offset among them. This is optimal since the decoder must distinguish every possibility in that bag. The maximum is two for amplitude 5. Thus a single bit suffices here precisely because it can depend on the other readings too.

The [gain comparison](../artifacts/campaign61/renewal_marks.json) reports the full three experiments for each amplitude. For gain-only messages it tries palettes in order, assigning gains in order and opening a new class only at first use. A ratio of one in the conflict set is an impossible requirement even with the whole gain disclosed. Exactly one erasure suffices for the comparison. Two equal full bags admit a common matched deletion physical on both sides, since the two pilot positions exclude at most two of six matches. For the whole-packet tag, deleting any one common value preserves the entire candidate set as a subset. For this last deletion the surviving pilot status need not agree across histories.

### A change of amplitude reverses the preferred deadline

| Pilot amplitude | Before, pilot alone | After, pilot alone | After, whole |
|---|---:|---:|---:|
| 1 | 8 | 4 | 3 |
| 2 | 6 | 5 | 3 |
| 3, 14 | 2 | 3 | 2 |
| 4, 9 | 4 | 3 | 2 |
| 5 | 6 | 3 | 2 |
| 6 | 4 | 3 | 3 |
| 7 | 8 | 7 | 2 |
| 8 | 8 | 4 | 2 |
| 10 | 8 | 3 | 2 |
| 11, 13 | 6 | 5 | 2 |
| 12 | 8 | 7 | 3 |
| 15 | 4 | 4 | 2 |
| 16 | 4 | 5 | 2 |

With **amplitude 3**, combining both kinds of clash gives precisely
\[
                 \{3,5,6,7,10,11,12,14\}.
\]
These are all eight nonsquares. Thus every pair of opposite quadratic characters must have different messages and those are the only constraints. The conflict graph is the complete bipartite graph $K_{8,8}$. A single protected bit sent from the named pilot **before** the erasure succeeds. Its value is forced up to a swap of the two bit names. At amplitude 14 the ratio set is the smaller $\{10,11,12,14\}$ but still contains a generator, hence is connected and has the same unique two-colouring. No other amplitude admits two pilot-only messages before erasure. In particular of the four choices restoring the clean two-probe label, exactly the opposite pair $\pm3$ also has this property for the robust six-probe offset.

Consequently one can predict the best pilot-only message directly from the geometry of permitted clashes. At 3 it must be sent early to fit in one bit. At 5 the later sender needs only half as many symbols since the fact of loss itself has become observable. Neither pilot-only sender can reconstruct the other's input. Finally a sender with the whole named packet can use the anonymous bag as side information, attaining two even in the latter case.

The [moving aperture](campaign61_aperture.md#can-the-bit-be-sent-without-feedback) gives the continuous return test. Every reported list there has at most two admissible widths, yet the width-only encoder needs a continuum of messages. The geometry of first returns selects a different binary reading that can be sent without seeing the decoder's data.

This returns a different calibration law to [the shifted bands](campaign61_renewal_references.md). There a designed amplitude took the place of the wire name. Here the obstruction itself identifies the requisite harmonic, even though changing the pilot amplitude alone fails on the harder task. Conversely, testing an anonymous pilot at 17 explains why the band comparison must allow histories with different surviving sides. Separate gains, a changed braid suffix and corruption of the side bit are further interventions. The modulus names the actual prime measurement. No unmarked knot invariant is asserted.
