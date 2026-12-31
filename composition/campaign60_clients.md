# LX · The fourth proof client moves every interval

[Before inspection](sixty/clients.md) · [LIX](campaign59_supports.md) · [Name census](../artifacts/campaign60/clients.json) · [Price table](../artifacts/campaign60/cuts.json) · [384 installations](../artifacts/campaign60/cuts_witness.json) · [Verifier](sixty/cuts.py)

At one wrong reply the optimal number of names remains eight when we go from three clients to four. But **retaining the eight named measurements actually bought in LIX raises the price to twelve**. Choosing new names with the same old six-bit readings can matter. Paying only for the first kind of name available in an original file raises the optimum to ten. Hiding the five endpoints or changed declarations as well raises it to eleven.

## One more pair

Keep the six dependency sets of [the earlier study](campaign59_supports.md) at vertices 0 through 5. Append the `qb` client of `SolubleTowers.N.sep1` at 6 and the selection from its replacement at 7. The [fourth original export](fiftynine/protocol.md) has independent acceptance evidence. The second new input is `qbalt.keep`, independently selected again by closing the package and dependency relations in the **raw graft table** using [the LVII reader](lvii_pilot/gln/reach.cpp). This measures the 130,440 names selected by the graft, compared with 130,212 in the original. It makes no claim of kernel acceptance for the replacement. File membership, expression comparison and checking the proof constants remain separate observations.

Price a distinct name once. Its membership is one bit. Put bit $i$ at vertex $i$. The original six masks are recovered by restriction to the low six bits. A paid old name must meet mask $21$, the three original vertices. A paid internal name must additionally avoid the four original special declarations and the new endpoint. Also try expanding $21$ to $85$ to allow the fourth original file to supply names.

## The first interval failure

Insert vertex 6 just before 0 on the first old pentagon $0,1,5,3,2$. Mask 21 (`IsOfFinOrder.pow`) and mask 240 (`AddEquiv.piUnique`) each cross four edges. On the second $0,2,3,5,4$ the full menu has 19, 21 and 51 crossing four edges there. Every one of the ten gaps fails, even using only internal old names. In fact no six vertices admit any cyclic interval order. The full, old and internal menus have respectively 11, 20 and 24 interval pentagons up to reversal and starting point. We check all orders of all five- and six-vertex subsets. Restriction then excludes all longer cycles.

The return to the original sets imposes an important constraint. Adding files cannot change the restriction of any single name to the old pentagons. **Every old five-cycle inequality still holds.** Combining answers or changing which names are available can have a different effect.

## Exact price at every feasible distance

Request both the client and which proof was selected. At $s$ announced erasures and $e$ wrong replies require Hamming distance $d=s+2e+1$. As in LIX, two files with smaller distance can have all but $2e$ disagreements erased and the remainder split between them. The condition also suffices.

| Menu | Greatest $d$ | Exact number of names |
|---|---:|---|
| All | 204 | $\max(\lceil5d/2\rceil,3d-10,4d-136)$ |
| Old | 90 | $\max(4,\lceil7d/2\rceil-1,4d-12)$ |
| Internal old | 90 | $\max(\lceil7d/2\rceil,4d-11)$ |

Both restricted formulas are unchanged if the fourth original supplies names. Distance is a positive integer in these formulas.

Here is a short dual certificate. For a list of pairs $P$, including repetitions, let $c_m$ be the number of listed pairs separated by mask $m$ and $N_m$ its supply. A panel of size $q$ satisfies
$$
 |P|d\le 2q+\sum_m N_m(c_m-2)_+.
$$
Only occasional names are more effective than a single interval. The next table gives the pair lists and the corresponding subtractions **after** division by two.

| Menu | Pairs in order | Subtraction |
|---|---|---:|
| All | 01 02 17 26 67 | 0 |
| All | 02 06 23 35 57 67 | 10 |
| All | 02 06 23 35 57 67 45 45 | 136 |
| Old or internal | 13 17 37 45 45 67 67 | 1 or 0 |
| Old or internal | 02 17 35 45 45 57 67 67 | 12 or 11 |

For a clean label three binary replies on eight objects would require all three columns to be balanced. Every balanced column in the restricted menus gives the same bit on 0 and 1, proving the remaining lower bound of four. The ceiling of feasibility follows from the actual number of names separating 0 from 1. Each upper bound is a list of mask counts in the [installation file](../artifacts/campaign60/cuts_witness.json). For each distance the verifier checks integrality, membership, supply, price and all 28 pairwise distances. The same lists also work on the two expanded menus. Generation used integer optimization. The proof uses only integer inequalities and the census.

The full-menu prediction first failed at 22. The common edit column 170 (`LVII.Twists.determined`) occurs 91 times. It lasts much longer than the ten available mask-51 names which must help the second pair list. This is a joint packing constraint. At distance 126 the third bound catches up.


## Keep the actual names or buy fresh

For the small noise levels the LIX study stored the actual names of every purchase. The table gives the **number of additions**, in order at $d=1,2,3$, after keeping those names. We charge a newly available client before any replies and use the same menu at both dates.

| Requested label | All | Old | Internal old |
|---|---:|---:|---:|
| Client | 1, 1, 2 | 1, 1, 2 | 1, 1, 2 |
| Edit | 1, 2, 3 | 1, 2, 3 | 1, 2, 3 |
| Both | 2, 3, 4 | 2, 2, 4 | 2, 2, 4 |

For each old list the verifier looks up the identical names in the new census. It subtracts these purchases and computes the unpaid distance on each requested pair. It exhausts extensions in increasing size, grouping measurements only when they cover **exactly the same unpaid pairs**, retaining distinct name capacities. There is no assumption that a new optimum contains the old one.

For a fresh purchase of just the client, the prices at these levels are $2,3,5$ in every menu. Restrict to a triangle for the lower bound. On four clients any two of $51,60,240$ identify all four. Balanced repetitions give the upper bound. For the edit alone the full menu costs $d$ using 170. The restricted cost is $2d$ for these levels. No allowed cut separates both 45 and 67, and $d$ copies each of 21 and 186 attain the result. In these statements a copy means a different name of the given mask.

## Change what the receiver pays for

On the eight files, $51,60,170$ give a complete three-bit address. On the first six use the old $51,60,21$. In either case take the three address columns and their three pairwise parities. The last two new parity cuts cross **four** edges of both old pentagons. Each resulting code has distance three. Six replies are optimal even on the first six files. Five at distance three could be extended by a parity bit to length six and distance four. The sum of distances across the fifteen pairs would then be at least 60, but six columns separate at most $6\cdot9=54$ pairs.

This is a price for an **atomic parity report** where a fault affects one output. The two new parity cuts use the same edit reference. They can be installed from one reference, the three client columns (240 complements $51\mathbin{\mathrm{xor}}60$) and the permitted comparisons. An upstream error in that shared edit reference flips all answers involving it, turning the codeword into the one for the opposite edit of the same client. If the faults act on paid name readings before any calculation, postprocessing cannot improve their necessary distances. The eight-name bound continues to apply. This is the same distinction between a late report error and an earlier common change of frame as in the [physical receiver](campaign60_receive.md).

## Reproduction

The census uses the [LVII tables](lvii_pilot/gln/client/reproduce.md) in `$J`. Compile the current reader with `g++ -std=c++20 -O1 composition/lvii_pilot/gln/reach.cpp -o /tmp/lx-reach`. The older scratch binary rejected the selection option. For a fresh selection use `/tmp/lx-reach --pick "$J/qb.pick" <"$J/qbalt.raw.tsv" >/tmp/qbalt.keep` and `cmp /tmp/qbalt.keep "$J/qbalt.keep"`. Run `python -B -m composition.sixty.clients --source "$J" --out /tmp/clients.json`. The program checks the earlier seven table digests and all restricted mask counts. The small certificates suffice to run `python -B -m composition.sixty.cuts --out /tmp/cuts.json` without the large inputs. To try alternative primal lists use `--synthesize --out /tmp/other.json` with SciPy, then run the ordinary verifier using `--purchases /tmp/other.json`. Optimal counts can admit different witnesses.

For another client, predict the first binding weighted pair list before opening the selection. Buy panels **knowing** the old targets and a class of possible future clients but no particular membership pattern. Compare a purchase minimizing worst additional cost with one minimizing today's price, and report which acquisition dates must be protected.
