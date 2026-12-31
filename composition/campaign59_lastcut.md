# One protected question to sort four clean from eight spent

[Forecast](fiftynine/carriers.md) · [Policies](fiftynine/lastcut.py) · [Replays and cells](../artifacts/campaign59/lastcut.json) · [Independent checks](../test_composition59_lastcut.py)

## Closing the six-bit surface

Take the [LVIII price list](campaign58_observations.md#six-bit-prices-and-a-placement-obstruction), including its convention $r=\min(p,a)$ throughout and $a=1/2$. Add **one** offer
\[
  \max\{p+4u+2a,\ 3p+u+2a,\ 4p+2u,\ 2p+5u\}.
\]
The minimum is the exact bill for all nonnegative $p,u$ with free stopping, arbitrary adaptive Boolean questions and one hostile ordinary reply or flag. The new offer costs **100** at $(p,u,a)=(18,12,17)$ in scaled units, where the previous list gave 102.

Keep the [crossed balls](campaign57_observations.md#boolean-responses) through the second ordinary question. The first question ordinarily chooses a half. Test its four old balls with protection. If present identify the ball with two more protected questions and guess its centre. Otherwise four clean spares $C$ and the entire opposite half survive. The four crossed balls contain $C$ and 24 members of the opposite half. Eight spent words $T$ are left over. Ask ordinarily whether the word lies in $C\cup T$. A negative leaves only spent words inside the crossed balls, identified up to one wrong bit by two ordinary answers. A positive leaves the advertised $C,T$.

**Test membership in $C$ immediately with protection.** Two protected questions suffice on $C$, three ordinary ones on $T$. The old last bill $3p+4u$ from splitting both lists before asking membership becomes $2p+5u$. All earlier controls are preserved. In particular flags can be interpreted as zero without creating another error. The replay checks every path, flag, flip and agreement between physical questions and decisions sharing a public transcript.

For optimality retain the previous 13 low cells. Above $p=a$, add the new maximum to the [exact clipping calculation](fiftyeight/_observations_six.py). For a hypothetical strict improvement normalize by the minimum offer and cap all normalized coordinates at one. Then $1\ge P\ge A\ge 1/6$ and $U\ge1/10$ by the stopping and ordinary offers. For each maximum some branch costs at least one, producing a union of halfspaces at each step. On any current cell give each leaf the largest allowed diameter at **any** of its vertices with strict cost below one. This includes every possible paying leaf since its cost is linear. A protected split divides both populations. An ordinary split also copies the opposite clean population into each spent population. Even permitting arbitrary placements of each population, no final cell admits 64 initially clean inputs. The certificate stores all **11** cells as homogeneous vertices and capacities. At the example point the bound against beating 100 is 56. Zero fees are settled directly.

## Every placement of a conditional eleven-word list

At the same scaled tariff take disjoint $C,S$ of sizes three clean and eight spent. The forecast of 51 as the first attainable price was too high. Apply these tests in order.

1. **48** if a unit ball contains $C$ and at least three members of $S$.
2. **51** if all eleven fit into two adjacent unit balls.
3. **52** if some unit ball leaves a remainder in one other unit ball or in a two-dimensional coordinate face.
4. **53** if some unit ball leaves exactly four points pairable so each pair is adjacent or entirely spent.
5. **54** otherwise.

In the first case ask ordinarily for $C$ and three selected spent points. A yes costs 46 including the centre guess. A no leaves eight possible words, all spent including any lying clean word, so three ordinary index bits finish. The second test uses one fair coin on the differing coordinate and common centre on the others. In the third case buy one protected answer, then guess the named centre or make two fair guesses on the face. In the fourth case buy protection to distinguish the two pairs on the remaining branch, then use a fair guess on a differing coordinate or a single ordinary index on a spent-only pair. In the last case ask protected membership in $C$, then use two protected or three ordinary index bits.

The [previous obstruction through 47](campaign58_observations.md#six-bit-prices-and-a-placement-obstruction) applies. For any bill through 53 an ordinary opening leaves 41 at most. Each child has size at most eight. If it continues by a protected split there are at most two words per grandchild with 23 left. If it continues by an ordinary split there are at most four words per grandchild with 29 left. Hence a continuing child with $k$ clean words has size at most $8-k$. A stopping child has diameter at most two and size at most seven. The two first children must sum to fourteen, sharing the three clean words. If both stop, they lie in unit balls which necessarily coincide since their intersection has size at least three. If both continue they total at most thirteen. If one continues with any clean words, equality requires it to have seven words, one clean, and the other to stop with seven. In this last case its two grandchildren are forced to contain four words each, sharing one clean. This is impossible. A four-word list with a clean member and budget 29 cannot stop, a protected split leaves 11, and an ordinary split allows two words per child when at least five total are required. Thus the continuing child has no clean member and the stopped child contains all three clean words and at least three spent, forcing the 48 test.

For immediate stopping through 53, diameter is at most three. Separate by parity. Each part has diameter at most two and size at most six. Both have size at least five, so each sits in a unit ball by the star argument in LVIII. The two centres have opposite parity. If their distance is at least five a pair at distance over three is immediate. At distance three, choose two distinct coordinates outside the differing triple, one present as a flip on each side. Each part has at least two such flips. The resulting points have distance five. Thus the centres are adjacent.

A protected opening through 51 leaves 33 or less, hence at most four words per side. At 52 or 53 both sides must have sizes between four and seven. A side with at least five words must stop in a unit ball. Enlarge it to include every present word of that ball. The remaining side has at least four points and includes a clean word, otherwise the 48 test applied earlier. A four-point side stopping now has diameter at most two. Translate one point to zero. The pairs are intersecting, and singletons must lie in all pairs. Besides a ball the only possibilities are a square and a triangle of pairs with zero. The latter costs at least 51 by averaging over its four points, since every active coordinate is balanced. A four-point side that continues ordinarily with a clean member cannot fit into two size-two lists. Continuing with protection leaves 16 or 17. At 16 a two-point sublist with a clean word is impossible. At 17 the sublist with a clean word must be adjacent, while a two-point **spent-only** sublist can also buy an ordinary answer.

Thus in test four the second pair can be arbitrary **if both its members are spent**. The protected split and an ordinary index on this pair fit the same cap. This case is also available even if there is just one clean word on the four-point side.

At 48 the common obligation on clean words is asymmetric. A false report can move a point from a geometrically tolerant decision to an exact but already spent decision. At 52 and 53 the side that still requires protection has a genuine metric restriction on its last pairing. Treating every remaining word as clean would lose the cheaper arbitrary spent-only pairing.

## When does a spare matching suffice?

Retain the eight old centres and their eight disjoint holes. Choose four centres per first side, up to exchanging sides, and assign four holes to each. Require four disjoint crossed balls of full size seven on each side. Borrow the [exhausted star test](campaign58_observations.md#a-star-criterion-at-exhausted-supply). Match each assigned hole to a candidate new centre at distance at most one whose ball misses the old balls on this side. No candidate can see two holes because they have distance at least three. A perfect matching is necessary.

Among the $35\cdot70=2450$ labelled splits, **35** admit matchings on both sides, unique in each case. Only **seven** give disjoint balls on both sides. The seven schedules and first collision are retained. The converse to the borrowed criterion fails as soon as the carrier of a matched vertex occupies other resources. Conversely this suggests testing a simultaneous star construction by charging the full footprint of each assignment, including third-party overlaps. A new star claim would require its original price realizability test.

If the split is hidden from the installer until after the spares must be matched, each successful split has its own pair of ordered lists of four crossed centres. Their new centre sets are pairwise disjoint, giving exactly seven labels for preserving these installations, whereas a single publicly chosen split already attains the optimal bill.

## Research omissions and constraints

### Policy restrictions

None affected this study.

### Interrupted investigations

None.

### Mathematical obstacles

The list proof uses six coordinates, free stopping and one hostile ordinary reply. The corresponding surface with a positive stopping fee or seven coordinates remains open.

### Technical limitations

The split count fixes the old eight centres. No census over inequivalent eight-centre codes is claimed.

### Scope deviations

The star transfer uses the matching condition and retains the actual ball occupancy test. The opposite transfer to simultaneous price stars is a proposal.
