# LV scope assessment · Reading parity populations on spiral diagonals

[Earlier six-label experiment](campaign54_bridge.md) · [Primitive lattice](campaign54_hodge.md#correcting-the-primitive-identification) · [Checker](lv_pilot/diagonals.py) · [Evidence](../artifacts/campaign55_pilot/diagonals.json) · [Tests](../test_lv_diagonals.py)

**On the specified square spiral, the $X+Y$ diagonal counts recovers the entire primitive population through five pairs. Both families together do so through seven. These two cutoffs are sharp.** Each positive result gives an integral linear inverse. Beyond each cutoff there is a rational kernel. At three pairs, just the mass strictly north of the horizontal axis already reveals a code choice that all cyclic offset averages in the given order miss.

## The common experiment

Use $2p$ chronological positions numbered from zero. A $p$-subset $S$ specifies the ones in a digit message, the odd steps in a shortcut Collatz record, and the index of the monomial $\prod_{i\in S} h_i$ on $(\mathbb P^1)^{2p}$. These are identifications of **coefficients**. A population difference $g$ preserving all $(p-1)$-marginals satisfies $\sum_{S\supset A}g(S)=0$ for every $(p-1)$-subset $A$. Such differences form the equal-area primitive lattice of rank $C_p=\binom{2p}p/(p+1)$. Use the integral basis of noncrossing matching products from LIV. The 20 entries when $p=3$ thus have five unknown primitive coordinates. Subtract a reference with the given lower marginals before reading.

For each $S$ use its unique start $n(S)$ in $1,\ldots,4^p$. In each step divide an even number by two and send an odd number $x$ to $(3x+1)/2$. Record parity before stepping. The [parity cylinder argument](campaign54_centroid.md#a-positive-theorem-and-a-smallest-strict-failure) gives uniqueness and the checker enumerates the starts. Put $(X,Y)=\operatorname{point}(n(S))$ on the [square spiral](liv_pilot/shells.py), starting at 1 at the origin, then east and north. Each diagonal reading sums $g(S)$ at a single occupied value of $X+Y$ or $X-Y$. Charge one scalar per bin. This is an exact population experiment with a chosen placement and no prime markings. It makes no claim about asymptotic trajectories or estimating a law from a finite sample.

## A decision, and a control that misses it

Use the [five matching columns](campaign54_bridge.md#a-tie-in-the-interior) $01\,23\,45$, $01\,25\,34$, $03\,12\,45$, $05\,12\,34$, $05\,14\,23$ with smaller endpoints positive. Write $z$ for the first column. On the schedule `01122303324` use the two positive laws $(4\pm3z_S)/80$. The six cyclic offset differences vanish, as do all pair differences. The exact masses with $Y>0$ are **$29/80$ and $35/80$**. Under these two alternatives that single statistic selects the appropriate supplementary code and attains $116/80$ bits per message instead of the common minimax $120/80$ from LIV.

In fact the two open half-planes $X>0$ and $Y>0$ have rows
$$
 (-1,1,1,-1,0),\qquad (-1,0,0,0,0).
$$
Append them to the first three cyclic offset rows $-e_5,e_2,-e_3$ after the [common division by 16](campaign54_bridge.md#which-coordinate-does-an-offset-read). The determinant is $-1$. Thus five scalar readings suffice for the whole lattice without moving the order. The earlier swap lower bound prices an offset-only menu.

Two controls clarify what matters. Placing the same masses at $1+\sum_{i\in S}2^i$ gives the north row $(0,0,1,0,-3)$ and both masses become $32/80$. Keeping the actual starts but retaining only maximum-norm ring totals leaves rank four. Every ring row annihilates $(1,1,0,0,0)$ and the first four rows after removing column one have determinant of magnitude two. The assignment of records to sites and the direction of the measurement both matter.

## The two exact cutoffs

Entries show occupied bins and rational rank. The last column gives the number of bins needed from the second family for rational recovery if the entire first is known, in the indicated order.

| $p$ | $C_p$ | $X+Y$ bins / rank | $X-Y$ bins / rank | Plus first / minus first |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 2 / 1 | 2 / 1 | 0 / 0 |
| 2 | 2 | 6 / 2 | 3 / 1 | 0 / 1 |
| 3 | 5 | 11 / 5 | 11 / 5 | 0 / 0 |
| 4 | 14 | 24 / 14 | 25 / 14 | 0 / 0 |
| 5 | 42 | 58 / 42 | 56 / 42 | 0 / 0 |
| 6 | 132 | 117 / 114 | 119 / 117 | 18 / 15 |
| 7 | 429 | 247 / 244 | 245 / 243 | 185 / 186 |

**Why the losses of three and two rows?** Both diagonal labels have parity $n-1$. For $p\ge2$ the two parity totals vanish separately on differences, because the first parity marginal is fixed. There is a further distinction for $X+Y$. On ring $r$ put $j=n-(2r-1)^2$. Over its four sides $X+Y$ runs through $j,4r-j,4r-j,j-8r$, respectively. Consequently $X+Y\equiv\pm(n-1)\pmod4$. Even diagonals split into residues 0 and 2, distinguishing the two odd starting residues modulo four. These are precisely the odd starts whose next parity is even or odd, respectively. Their separate totals vanish for $p\ge3$. Thus the three groups of plus bins and two groups of minus bins each supply disjoint row relations. Use just the total at $p=1$. In every row of the table, elimination modulo two reaches the smaller of $C_p$ and the remaining number of bins, proving the rank. Extending an independent family to a basis proves the last column once the combined rank is established.

**Integral recovery.** Form one column per [matching](planar_pilot.py), with even endpoints positive as in [the pilot](liv_pilot/cycles.py). Sum its signed coefficients on each line. Sort occupied bins by increasing diagonal label. For $p=1,\ldots,5$, the first and last $C_p$ plus rows give absolute determinant pairs
$$
 (1,1),\ (1,1),\ (0,1),\ (16,3),\ (49013624,9876930143).
$$
For $p=6,7$ concatenate plus then minus bins and repeat with the families exchanged. In each pass keep the first rows increasing rank modulo two. Each pass selects $C_p$ rows. The [archive](../artifacts/campaign55_pilot/diagonals.json) gives both signed determinants exactly. In every case the pair has gcd one. Each adjugate reads the unknown vector multiplied by its own determinant. An integer linear combination therefore reads the vector itself. A binary rank test alone would leave a possible odd index.

The union of the two certificates uses 231 and 487 distinct readings at six and seven pairs. These are sufficient integral counts. No minimality is asserted for them. At four and five one may omit one plus bin per known group, leaving 21 and 55 scalar readings. A rational basis always needs just $C_p$ scalars when the available rows span.

**Obstruction at every larger size.** The coordinate magnitudes through site $4^p$ are at most $2^{p-1}$. Each family has at most $2^{p+1}+1$ bins and one known sum. Already $C_6=132>128$ and $C_8=1430>1024$, exceeding the one-family and two-family bounds respectively. The ratio $C_{p+1}/C_p=(4p+2)/(p+2)$ exceeds two thereafter. A rational null vector scales to an integer one and adding a sufficiently large constant population on each side gives actual indistinguishable populations.

## Return tests

The parity chronology predicts which aggregate spiral classes must vanish. In reverse, the spiral experiment finds an alternative to rearranging the digit measurements. At eight pairs, test which new directions such as $X+2Y$ and $2X+Y$ add missing rank while keeping every start fixed. Compare with moving the chronology, which generally changes the integer assigned to a mask. At six and seven, seek a single unit minor or a lower bound on the extra scalar readings required for an integral inverse.

Run `PYTHONPATH=. python -B -m composition.lv_pilot.diagonals` for the JSON and `python -B -m unittest test_lv_diagonals` for the independent spiral traversal, parity reconstruction, column expansion and modular determinant checks. This is an exploratory assessment for the next scope.
