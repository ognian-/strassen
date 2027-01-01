# LXI · Nine writes still require four reads

[Forecast](sixtyone/calibrations.md#before-the-complete-recovery-replay) · [Enumeration](sixtyone/calibrationsorbit.py) · [All 703 lists and records](../artifacts/campaign61/calibrationsorbit.json) · [Checks](../test_composition61_calibrationsorbit.py)

**On the first concealed alphabet, with 20 transmitted positions, one erasure and at most nine writes per letter, three reads per requested letter are impossible.** The lower bound holds already over $\mathbb F_3$ and hence for the integral service. [Two writes achieve four reads](campaign57_fourbanks.md). This extends the [eight-write obstruction](campaign58_calibrations.md#eight-writes-still-fail-on-the-first-concealed-alphabet) and removes the initial split hypothesis of [LX](campaign60_calibrationsreserve.md#removing-the-reliance-on-particular-columns). It leaves ten or more writes open. It uses no restrictions on a global integral check layout.

Keep the single linear sender common to the 703 public lists. After one row is lost each requested letter has a linear reading on at most three surviving rows, with all other letters on that same list annihilated. Supports can be chosen separately at each erasure. In the proof all entries and statements about signs, weights and confinement are **after** reduction modulo three. We never infer that a zero here was a zero in an integral sender. A column and its negative are projectively identical.

The new operation is a **signed transposition**. A full five-position bank changing one name has only this operation and a projective repeat available. The operation has to work at the other receivers as well. Shorter lists outside the maximal long lists are decisive. The count of possible five-position banks with two such changes falls from 118 to 32.

## From 20 arbitrary positions to components

Use [the equality classification](campaign57_readloop.md#classification-of-the-checks) on a saturated list of 16 letters. Its four low check lines are intrinsic and carry four letters each. Each check is short (five positions) or long (six). A connected component is a tree with one short check, or a component with one cycle, all long. Distinct checks share at most two positions. A letter's readings are complementary weighted pairs and triples on a short support or complementary weighted triples on a long one. In particular a singleton is impossible, even as an **extra** reading. Its difference from an existing reading would be a check of weight at most four. Each status here describes the entire list.

On another group's short support a letter vanishes. On another group's long support it is a scalar times the check's entry signs. This follows by annihilating the other group's entire direct summand, as in the equality classification. Thus a letter is confined to its own connected component. Each long support needs at least one such nonzero foreign contribution, since its projection has rank five by uniqueness of the supported check but it owns only four letters. The owner of that contribution must be the **only** neighbor of the long check. A second neighbor, if short, would force a shared value zero. If long, it would force the union of two six-sets active, costing at least ten writes.

Consequently any component containing a long check is a pair of sixes, or a short center with long leaves. Each leaf in the latter case meets the center once and has five private positions. Normalize signs to make the central check and the original leaf entries all positive. At each attachment at least two of the four short columns are nonzero. Otherwise a singleton on that coordinate would give a short reading, since their projections span the central zero-sum hyperplane and all leaf letters vanish there. Two different attachments can use no common active letter by the write cap. Hence there are at most two leaves.

## A five-position contribution really can fit

Use the consecutive windows $9,\ldots,24$ through $16,\ldots,31$. Every departing letter $i$ co-occurs with $i+16$ somewhere in the 703 lists, forbidding projective repetition. At each single substitution the new letter must stay in the outgoing component.

Indeed on each untouched component restrict the readings of the surviving letters to its rows. All the old three-position alternatives must still occur under some erasures and use the entire read allowance. Thus the incoming column annihilates the corresponding triples. On each support their kernel is the signed constants. On a long check both complementary triples occur for each letter, giving rank five. On a short check just the four triples suffice by independence of their cosets. A nonzero restriction would propagate across every overlap. A nontrivial component occupies at least ten rows.

On an isolated five-set the resulting signed constant could still cost just **five** writes. Normalize signs there. A pair reading is forced as well, by an erasure in its complementary triple. The pair evaluates a nonzero constant to twice its value up to scale, so would require one outside position to cancel it. This position would have to vanish on all other retained outside letters. Before substitution it would therefore have been unused or a singleton reading of the departing letter. An unused row gives a check of weight one and the singleton was excluded above. Hence the five-position contribution vanishes too. This argument uses the read constraint on the same erasure where compensation is needed.

After this confinement, restrict the next list to the outgoing component. It is saturated on those physical positions again. Components not changed keep their certificates. We next show which components can use the substitution.

## Long letters and stars

For two sixes use [LX's two-check substitution proof](campaign60_calibrationsreserve.md#both-sixes-are-rigid). For a short center with one leaf use [the long-letter proof there](campaign60_calibrationsreserve.md#why-the-long-group-is-always-rigid). These arguments concern arbitrary coefficients. In either case a long departure forces the incoming projective column to be the old one. That is impossible in our shifts.

For a star with two leaves write $P$ for the central check and $Q_i$ for the leaves. On removing a long letter of leaf 1 with triple reading $r$, all new low checks lie in
$$
                 \langle P,Q_1,Q_2,r\rangle.
$$
This is the whole annihilator of the eleven retained columns by rank. Any check with a $Q_2$ contribution must be $Q_2$ itself up to scale. Its five private positions leave room for one more. A nonzero $P$ term adds at least three private central positions, and a nonzero combination of $Q_1,r$ adds at least two private positions of leaf 1. Thus $Q_2$ survives, since its private positions need covering. The four leaf-2 letters live on its five private positions and must be assigned to that check. All other letters have readings wholly on the remaining ten positions. On these positions before and after the shift we have exactly the one-leaf substitution test. It forces the old projective column there. Its short projection vanishes, hence its signed-constant restriction on leaf 2 also vanishes by their shared coordinate. Again the full column repeats.

On removing a **short** letter with pair reading $r$, every new low check lies in the span of the old checks and $r$. Each leaf's five private positions occur together or not at all. Exactly one new check can contain them since checks cannot share five positions. It still has one attachment, since a singleton at the old attachment cannot be in $\langle P,r\rangle$ on the central five. No other leaf can contribute. The remaining check must use the same five center positions. Thus all private positions persist, the unchanged four letters of each leaf stay in their group, and the incoming column is short. The point of attachment and its sign on the center may change.

Seven departures must be distributed among the initial four-letter short groups. A two-leaf star can supply at most four. An isolated group will supply at most two by the next test. This will exclude a two-leaf star and any remaining isolated group, as well as a two-six component plus two isolated groups. The case of two connected ten-row components is already [excluded by six physical lists](campaign60_calibrationsreserve.md#a-six-list-certificate).

## The signed transposition

On an isolated five-set or the center of a star, normalize the check $P$ to all ones. List the four pair supports in letter order as $E=(H_1,\ldots,H_4)$. On the five central rows choose column signs so the four pair evaluations give the identity. Thus the center columns $C_i$ solve
$$
              1_{H_j}^{\top}C_i=[j=i],\qquad 1^\top C_i=0.
$$
The three unchanged projections after removal of letter $i$ span the common kernel of $P$ and $1_H$, $H=H_i$. The new central check must have full support and hence, up to scale, is $P$ or $P+1_H$. In the second case the two entries of $H$ have been negated.

Here is why this determines **all** the remaining freedoms up to column signs.

* For each unchanged letter let $A$ be its old pair. Its new weighted pair must agree on the three unchanged columns up to a nonzero scalar. The difference is in $\langle P,1_H\rangle$, constant separately on $H$ and its complement. If $A$ is disjoint from $H$, its new pair is still disjoint by constancy on $H$ and nonconstancy off it. On the other three positions two distinct pairs cannot agree up to scale and translation. If $A$ meets $H$ once, it must still do so, and the point outside $H$ is unchanged by the same three-position test. That singleton pattern fixes the scale. Hence the point inside $H$ is unchanged for $P$ and exchanged for $P+1_H$, where the weights on $H$ have reversed.
* Consequently the new projected column is determined projectively by these three unchanged readings and the new check. With unchanged check it is $C_i$. Otherwise apply
$$
               R_H:(x_j,x_k)\longmapsto(-x_k,-x_j),\qquad H=\{j,k\},
$$
leaving the other coordinates fixed. This involution fixes the three unchanged columns since their pair sums on $H$ vanish, and transports the whole dual list to the new one. Its action on $C_i$ gives precisely the new projective column. The projected columns can be normalized to these representatives while retaining the other three.

Successive changes therefore act on the right of the accumulated frame. For $r$ departures in order the physical frame is $R_{H_1}\cdots R_{H_r}$ if each exchange was used. Unchanged choices omit a factor. A letter already substituted has the same value in the final frame since later original pair sums on it are zero. On an isolated group every step must exchange. At a star center include the unchanged projection, since the private values may have changed.

For an isolated group the 210 unordered choices of four pairs give 180 nonsingular bases, in three orbits of size 60 under row permutations. Representatives are
$$
 (01,02,03,12),\qquad (01,02,03,14),\qquad(01,02,13,24).
$$
Take all 24 orderings of each. This also checks that any three columns include one with at least four positions, and any single central position appears in at least two columns.


## Simultaneous reads on the actual alphabet

Build all public lists for the [original boards and observations](fiftyfour/_compass.py) at budget 32, error zero, one concealed letter and operations 1 through 3. The 703 distinct lists have **120** inclusion-maximal members. The 31 of size at least nine need not imply the smaller ones. All bit positions in the archive start at zero.

For every four-subset of $9,\ldots,24$ add the translates by 16 of its departing letters. Intersect with each public list. An isolated group can have at most four simultaneous demands. Next test its projected columns in a single fixed frame trajectory on **all** these intersections. On the five rows take every nonzero word of weight at most three up to sign. Mark the set $p$ of letters where its evaluation is nonzero and the set of rows where that word is zero. For a demand $v$ and a required letter $i\in v$ take the union of zero sets over $p\cap v=\{i\}$. It must contain all five positions. These are simultaneous tests because one fixed sender must permit the required separate reading for every letter at **each** loss. Additional rows elsewhere cannot help on a confined set of columns.

| Departures | Capacity on long lists | Reads on long lists | Capacity on all | Reads on all |
|---:|---:|---:|---:|---:|
| 1 | 540 | 487 | 524 | 386 |
| 2 | 397 | 118 | 351 | 32 |
| 3 | 31 | 0 | 29 | 0 |
| 4 | 0 | 0 | 0 | 0 |

Counts are placements admitting at least one choice. Thus even a freely chosen isolated component cannot lose three letters. At this point the only remaining possibilities are the mixed arrangement and four isolated groups.

### One star and two isolated groups

The star has one leaf. Its four long letters stay, so the two isolated groups must lose at least three letters together. Join disjoint passing isolated groups from the table. There are 1,777 different unions with at least three departures. All remaining letters in $9,\ldots,31$ are confined to the same ten positions, with each departing letter and its translate having the same assignment. Exclude lists of nine or more there by the [one-erasure support bound](campaign57_readbanks.md). This leaves 1,494 unions.

Try every possible choice of the four fixed long labels. On the short columns the five private entries of the long leaf can be normalized to one common value $z$ per column. This convention is fixed throughout since the unchanged four long columns span the zero-sum subspace on the private positions. Compress those five entries to $z$. A demand can contain at most five such short letters since the first five coordinates must allow one erasure. By [the five-short lemma](campaign60_calibrationsreserve.md#five-simultaneous-short-demands-force-a-common-four), at least four of any five must vanish at $z$. To recall the reason, the sole check on the compressed six coordinates must use the first five. If it uses all six, alternatives are complementary triples and give at most four independent readings modulo the check. A fifth needs a singleton on $z$. If the check uses only five, any required reading involving $z$ has at most two other positions and no alternative with that same last coefficient. Again it needs a singleton on $z$. On every initial and final short quadruple at most two letters have $z=0$, since at least two use the attachment. Their union includes all short letters under consideration. All size-five demands must therefore contain a common four. These filters leave **42 assignments on 12 short label sets**, each with three short departures.

For a fixed projection the remaining value is $z=\pm x_j$ for some one of the five coordinates $j$ and one common sign on all four columns at that date. Allow all ten possibilities independently at each date, preserving the actual $z$ values on the three unchanged columns. For each new column if $z\ne0$ require at least one zero on the central five by the write cap. Exclude full projective repetitions. On three substitutions this gives 1,168 trajectories with the stated ordering convention and including possible repeated presentations. Test all words of weight at most three on the compressed six, requiring avoidance of **each of the first five**. This relaxes the physical problem by dropping the long demands. Every physical reading restricts to such a compressed reading by adding coefficients on the five copies. **None** of the 12 short sets passes. This settles the mixed split.

### Four isolated groups

There must be three two-departure groups and one single departure. The same joins give exactly three unordered partitions. In each row the third group is $11,14,16,21$.

| First | Second | Fourth |
|---|---|---|
| 9,12,19,22 | 10,15,17,20 | 13,18,23,24 |
| 9,12,19,22 | 10,15,20,24 | 13,17,18,23 |
| 9,12,20,22 | 10,15,19,24 | 13,17,18,23 |

Return to the saturated receiver $7,\ldots,22$. It exchanged 23 and 24 together. **Do not assume the previous partition still holds.**

In the second and third rows two groups lose one letter apiece. On an intact five the only nonzero restriction of a new check is the entire old check. On a group losing one the possible weights of nonzero restrictions are $2,3,5$ from the pair and its old check. Thus the two intact fives stay isolated since there is no singleton elsewhere. On the remaining ten positions either the new checks are pure or both meet both fives. A mixed check with a pure partner would have to cover five positions on the untouched side and at least two on its partner's side, exceeding six. With two mixed checks each restriction has size two or three. To cover each old five these two restrictions must be the old departing pair and its complement. The two new checks would therefore be disjoint, hence two fives, each intersecting either old five in at most three places. Every retained column must live entirely on one new five. This is impossible by the at-least-four support among each old triple. So the two groups stay isolated as well.

Each changed group receives one of 7 and 8. For **each** assignment try both its old column and its signed exchange, in the initial frame at $9,\ldots,24$. Keep the right-shifted columns in the frames already determined. In each of the three distinct affected groups, both choices of new label fail the simultaneous read test even on this single group's projection.

In the first row both departures come from the fourth group. A low check meeting an intact group covers all five positions there. Each such five occurs on one check only. The remaining check must use exactly the five positions of the affected group. Each intact group keeps its four letters since they are supported entirely on its private positions. Thus 7, 8, 13 and 18 are assigned to the remaining check. If every group is still isolated, the actual demand $7,8,18,23,24$ fails by capacity on that five. If there is a new attachment, its long support must receive at least two nonzero contributions from these four. Only 7 and 8 can contribute, and both must do so. No second attachment is possible at nine writes. On this same demand all five columns now compress to six positions, with both 7 and 8 nonzero at $z$. This contradicts the five-short lemma. The archive gives the second demand $7,8,18,23,29$ too.

## Return and limitation

This proves impossibility at nine writes. The two shifts, one replacing a single letter and one replacing two, have different admissible changes of frame. Testing only one-shift persistence would leave all three last rows. The [prefix service](campaign61_calibrationsreader.md) exhibits the reverse effect. One extra conditional reading makes it legal to advance *two* letters even on the first positive. In both cases the useful representation is the action of the spare reading on the remaining answers, including their common orientation. For the next capacity test at ten writes, try a nonzero constant on a **whole connected ten-set** and two simultaneously active long checks sharing two positions. Keep the singleton obstruction for an isolated five whenever only one letter leaves and test the actual smaller lists before enlarging the search.
