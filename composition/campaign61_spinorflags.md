# When one fewer circuit placement costs an extra observation

[Prediction before the reindexings](sixtyone/spinor.md#retain-the-product-change-only-its-internal-address-order) · [One-bank game](campaign61_spinorgames.md) · [All address transforms](sixtyone/spinorflags.py) · [Evidence and witnesses](../artifacts/campaign61/spinorflags.json)

Keep the same product on the same pair of matrices, with one known grade surviving. Now ask for the orientation $d$ and the whole unordered positive pair $p$. Their sum determines the special shift $u$. Supply the original scalar addresses of the installed recursive bank and permit further **placements** by applying the same invertible three-bit linear permutation to all input and output indices. Each placement computes the full original product after transporting all three legs back. A price counts selected scalar observations across the available placements. We do not price a whole new bank as one scalar.

| Available placements | Cheapest fixed observations | If the original six were already paid |
|---|---:|---:|
| One or two | Impossible | Impossible |
| Three | 9 | 11 total |
| Four or more | 8 | 10 total |

These are optima over all allowed choices of placements, held fixed before the hidden history. The first six probes in the last column are the previously optimal sign probes, **not** optimized anew. With just permutations of the three coordinate bits the full demand remains impossible even with all placements.

## Why the thirteen classes came out of this circuit

For each of the seven nonzero binary shifts $u$, the three unordered pairs $p$ are the three lines through $u$ in the Fano plane. Indeed the three nonzero points on the line are the two members of $p$ and their sum $u$. Project $u$ onto the low two bits, with value $l\in\{0,1,2,3\}$. In the original recursive bank,

* $l=0$ separates all three lines.
* $l=3$ separates none.
* For $l=1,2$ exactly one line is singled out. It contains the missing low basis vector $3\mathbin{\oplus}l$.

This rule is recovered by [evaluating every address](../artifacts/campaign61/spinorflags.json) on the 21 possible signed-permutation inputs. It can also be read from just six products. The three for the active high bit give, up to the hidden orientation, the following lists. The other three vanish.

| $u$ | $p$ singled out or specified | Triple | Other pairs |
|---|---|---|---|
| 1 | 2,3 | $(-1,0,-1)$ | $(1,0,-1)$ |
| 2 | 1,3 | $(0,-1,-1)$ | $(0,1,-1)$ |
| 3 | None | $(0,0,1)$ | Same |
| 4 | 1,5 | $(-1,1,1)$ | See next two rows |
| 4 | 2,6 | $(1,-1,1)$ | |
| 4 | 3,7 | $(-1,-1,1)$ | |
| 5 | 2,7 | $(1,0,-1)$ | $(-1,0,-1)$ |
| 6 | 1,7 | $(0,1,-1)$ | $(0,-1,-1)$ |
| 7 | None | $(0,0,1)$ | Same |

For a fixed shift each scalar product restricts either to a constant on its three pairs or to a binary split separating one pair from the other two. Thus one complete placement meets eleven of the 21 within-shift pairwise obligations. Reindexing acts by permuting the Fano flags before the very same rule. For coordinate permutations the shift 7 always projects to 3. At a shift of weight two the only singled-out line through it, when present, uses the one missing bit. This leaves six comparisons unresolved.

## A short obstruction to seven or eight purchases

An *informative* position for a shift gives a nonconstant triple after fixing the orientation. There are only the following local possibilities, obtained from the seven actual products in both levels. The [archive](../artifacts/campaign61/spinorflags.json) records their incidence at every shift, including always-zero positions.

* Each address is informative at at most two shifts. If it is informative anywhere, it vanishes on all its other shifts.
* Type $A$ distinguishes by sign, all three magnitudes one. The other type distinguishes by vanishing with nonzero magnitude four. Write $B$ if two entries survive and $b$ if just one survives.
* A double address has the same broad type, sign or vanishing, on its two shifts. In a single placement the double addresses have only **two distinct** sets of separated within-shift pairs. Of the five different nonempty separation masks, two have weight four and three weight two.

A direct verification is to substitute $X_{xy}=s_x[y=x\oplus u]$ and $Y=X^\top$ in each left and right four-square linear form and multiply their values. If an address has no informative shift, it can still carry orientation. That case is kept separate.

At least two different informative splits are needed at each shift even for known $d$. Thus seven probes would have to be double, contributing exactly fourteen incidences. With eight probes from at most three placements, there are at most six **distinct** double masks and the fourteen necessary incidences again require equality. Repeated masks cannot help on this count. In either equality case every shift has exactly two informative addresses, no constant observation helps and no other entries on that shift are nonzero.

The three local two-entry words must be nonzero and distinct up to simultaneous sign. A type $b$ is impossible. The other two pairs would have just the second entry, of common absolute value or zero. Two type $A$ probes are also impossible, since they give only two projective sign words. This leaves only
\[
                               A,B\quad\text{or}\quad B,B .
\]
In the first case one pair has only its $A$ address active. In the second two pairs have just one active address each. A double type $A$ therefore fails immediately. At each of its two shifts one pair shows just that address with magnitude one, giving a cross-shift collision when orientation is unknown. Every $A$ must now be a single. With seven probes there are none, and with eight on three placements there are at most two singles. Hence at least twelve pairs have just one active probe. They need different addresses since the nonzero magnitude at an address is fixed. This is impossible in both cases. This proof includes a possible reordering of the installed list before selecting the probes.

## Attainment on the original three legs

A placement is specified by the images of bits $1,2,4$, in decimal notation. Read a term of the original bank after taking all three matrices $U,V,W$ of that term to the matrices with entries $U_{Sx,Sy},V_{Sx,Sy},W_{Sx,Sy}$. This reads the original positive pair as the pair $S(p)$ in the local bank and changes the resulting output back into physical coordinates. The [verifier](sixtyone/spinorflags.py) checks this action directly. The recorded answer matrices have 21 rows, all nonzero with none equal up to sign.

| Number of placements | Images of 1,2,4 | Selected global addresses within the placement |
|---:|---|---|
| 3 | 1,2,4 | 5,133,250 |
| | 1,4,3 | 5,250,280 |
| | 1,3,7 | 36,110,134 |
| 4 | 1,2,4 | 110,280,138 |
| | 3,4,1 | 110,280 |
| | 4,1,3 | 134,250 |
| | 1,7,5 | 280 |

For necessity of three placements even without charging probes, normalize the first placement to the original by relabelling the unknown pair. The 168 possibilities give 84 distinct masks of pair separation, each twice. The best two placements meet **eighteen** obligations. The table above proves sufficiency of three.

## What if the sign was bought first?

The original six already determine $d$ and all seven shifts, so for the remaining ten obligations only pairwise distinctions within each shift are needed. Take the bitwise union of the current obligation mask and any one further available mask. With zero through four new probes the numbers of reachable masks are $1,37,244,389,400$ and their best weights are $11,15,17,19,21$. Thus four new probes are necessary even allowing arbitrarily many placements. They can come from just three additional placements.

When only two additional placements are allowed, test all unordered pairs of different new masks of the 84 possible complete masks. Placements with the same mask have the same menu of five nonempty separation masks. Exactly 190 pairs suffice for eventual recovery. For each of these, starting from the original mask, either include or skip each of the two menus' individual probes. Keep the cheapest price at each resulting mask. The minimum additional charge is five on 66 pairs, six on 94 and seven on 30. The following purchases attain both resulting bounds.

| Total placements | New images of 1,2,4 | Additional probes |
|---:|---|---|
| 3 | 1,5,2 | 348,257,106 |
| | 1,2,7 | 257,287 |
| 4 | 1,2,7 | 257,287 |
| | 1,5,2 | 257 |
| | 5,1,3 | 257 |

As a return to the controller, knowing the multiplication signs in addition to the pair identifies the **whole frame**. All 168 combinations of eight tables and 21 pairs occur once. Consequently the selected 8 or 9 scalar observations with that receipt recover all six transported settings, including the first table with its last edit set. The classical multiplication, even after simultaneous binary reindexing, has diagonal products determined by $u$ alone. The table and $u$ together leave three distinct controller possibilities. The extra distinction came from the internal sums in the actual circuit.

The [next intervention](campaign61_spinortiming.md) restricts the transformations to automorphisms of the original **marked** table. The optimum survives that restriction. The price changes when a second placement can depend on the first measurements.
