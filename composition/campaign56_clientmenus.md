# LVI · Sharing a six-bit recovery menu

[LV loss and reserve](campaign55_savedcount.md) · [Scope](campaign56_plan.md)

## Choice before the run

Use all 153 clients, one common protected site before the loss and all 25 outages of up to three domains. Each menu must make its first read before the loss and support every assigned client. The client address given to the controller can select the installed menu. The final decoder still knows the actual game. Price the reserve as four bits, the saved message and the largest second count separately as in LV. Include two-bit protocols assigning both bits to the first count or both to the second. Compare second commands with the loss disclosed or hidden and with the saved bit disclosed or hidden. Then price an explicit loss address, the minimum client selector and command information separately. I expect at least two menus at six reply plus reserve bits, and expect disclosure of the loss to save at least one menu. Preserve the original four plus three rigid control.

## Exactly three menus at horizon three

At horizon $h$ include all outages of one through $h$ of five domains. The count from a second mask $v$ costs $\lceil\log_2(1+|v|)\rceil$ bits. Pay the saved message separately. A mask is a ten-bit integer, the two positions of domain $j$ being $2j,2j+1$, starting at zero. Keep the two masks different as in LV. A menu fixes its first count and its encoding in advance. Its second mask may use just the disclosed information. A shared menu fixes the policies for all its clients, with the original game known to the final chooser within the game cap. A client is a pair from the 18 games. A selector **before** the first question identifies the menu to use.

At two reply bits the only common protected sites that suffice through three losses are 6 and 7. Both have minimum **three menus** even when the second command has both the saved bit and the loss. **Neither** disclosure is required to attain this minimum. The expected saving under disclosure thus fails at the primary horizon. Without any reserve there is no cover there.

| Horizon | Site 6, neither or just one disclosure | Site 6, both | Site 7, any disclosure | Other sites, both | No reserve, both |
|---:|---:|---:|---:|---|---:|
| 1 | 3 | 1 | 3 | 4 on each | 4 |
| 2 | 3 | 1 | 3 | 4 on site 1 alone | impossible |
| 3 | 3 | 3 | 3 | impossible | impossible |

Entries minimize menu count at the prescribed **separate** two-bit reply tariff. As a result the client information needed at $4+2=6$ reserve and reply bits is a ternary name, two bits in a fixed binary field. This adds two bits if it must be transmitted as well. The one-menu alternative with raw counts on masks $576,128$ uses protected site 7 and $4+2+1=7$ bits, with no disclosures or selector. Thus this alternative wins on total fixed bits against the best six-bit scheme when the selector is charged. The four-bit address here pays to install the reserve. Public command tables and the final game identity are free, as are the identities of the clients at the selector. No bound on joint answer compression or on a variable-length address follows.

## Whole-family proof

All but the six games $22,48,89,135,137,172$ already admit the full live set. Index these six by successive low bits. Each fixed policy serves some set $S$ of these games. It serves a pair exactly when both active games in the pair belong to $S$. This removes 66 unconstrained clients and reduces the rest to six singletons and fifteen pairs. For $h=3$ the maximal sets are

| Protected site | Maximal masks | One minimum cover |
|---:|---|---|
| 6 | $31,47,55,56$ | $31,47,55$ |
| 7 | $31,39,58,61$ | $31,39,58$ |

To check the lower bound directly, no two proper subsets of the six games can cover every pair. Pick a game missing from each. The two missing games give a failed pair, or the same missing game already gives a failed singleton. The displayed covers also cover all pairs directly. At site 6 the three policies in order use first masks $128,132,831$. Save respectively whether the first count equals $1,2,3$. Use mask 64 for the second count in every case. The [archive](../artifacts/campaign56/clientmenus.json) lists the certificates for both sites.

For completeness [the census](fiftysix/clientmenus.py) reuses the [LV count predicate](fiftyfive/_savedcount.cpp) and computes one simultaneous word with a bit for each subset of the six games. Iterate every first mask and every partition of its possible live counts into at most $1,2,4$ parts. In the first case a constant message can always use mask 1023, too large for a legal second command. For each of these three budgets allow a second mask of size at most $3,1,0$ respectively. For every game require each cell of first part and second answer to lie in a union of at most the allowed number of goal sets. The [extension](fiftysix/_clientmenus.cpp) then intersects over games in each subset, unions over allowed second commands and intersects over parts and losses. Move each undisclosed distinction inside the command choice so the same command works for every value. If loss is hidden only the protected position is guaranteed to survive. Finally union over first masks and encoders. Keep maximal masks and recursively cover the first uncovered client. The empty set of obligations costs zero. Charge one more for the chosen mask and minimize over masks covering that client. This proves completeness, including mixtures of the three bit divisions across menus. All finite cover optima in this census can also use one bit on each date.

The `cover` rows contain horizon minus one, site plus one (zero for absent), loss disclosed, saved bit disclosed, optimum counts for the three divisions and their union (zero denotes impossible), maximal sets and selected sets. The `examples` give the set, first-bit budget, first mask, groups encoded by masks of count levels, and second command sequences per branch. Outages are in increasing cardinality and then increasing domain mask. [Tests](../test_composition56_clientmenus.py) check every smaller cover by subsets and the winners directly on the original games.

## Charging just what the second command uses

At shorter horizons one policy works for **every** client. Protect site 6 and first ask 887. Save whether the reply is at least four. Above the threshold ask 64. Below it ask the first available singleton among $1,4,16$, truncating the list after $h+1$ commands. The saved bit must guide this choice, since otherwise the table gives at least three menus. A full loss address uses three bits at $h=1$ and four at $h=2$. This policy needs only the index of the surviving singleton in a list of $h+1$ alternatives, hence one or two bits even if the fault reporter cannot see the saved bit. To address the actual second command across both branches there are $h+2$ alternatives.

This **loss alphabet is minimal** for a one-menu controller. The endpoint bit divisions do not cover the full set. For the one-plus-one division there must be a saved branch having no always available legal second command, or there would be a one-menu solution hiding the loss. On that branch every useful command reads an unprotected singleton. If their domains numbered at most $h$, losing exactly those domains would defeat them. Thus $h+1$ distinct loss messages are necessary even with the branch disclosed. This charges a choice available on that branch under every outage address as required by the independent loss model.

The comparison cuts both ways. A [registered answer](campaign56_registerfee.md) can have no benefit for changing the ordinal of its own installation yet be essential for routing a later question. Dropping either input here turns one policy into three when $h<3$. Conversely, the visible winner among the reserve addresses is not a certificate that the client labels may all be forgotten. At three losses it is precisely the extension to all active games at once that fails. A next test can let a small joint address carry both the loss and the client distinction, keeping the date of the first command fixed.
