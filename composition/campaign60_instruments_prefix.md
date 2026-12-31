# LX · An index due before its orientation

[Forecast](sixty/instruments.md) · [Construction](sixty/instruments_prefix.py) · [Words and column tests](../artifacts/campaign60/instruments_prefix.json) · [Previous simultaneous price](campaign59_spirallimits.md#when-the-orientation-bit-is-also-due-before-reading)

Use the original terminal tasks on the [18- and 21-step spatial count tables](campaign58_preview.md#an-index-with-losses-at-18-and-21-steps). Eighteen needs three menus at size 75 and admits the three installed menus of 74. At 21 the price jumps from four to three menus when capacity rises from 109 to 110. Each message specifies an actual menu index and an independent orientation bit. Both orientation values occur with every index. Physical copy losses, a mode change and retiming the paid site order are separate interventions. Here we retain the installed menus and vary the date of the two answers on the same binary channel.

For $a$ reported erasures and $b$ substitutions in total, let $d=1+a+2b$. Distinct index groups need prefix distance $d$, and within each group the two rows need full-word distance $d$. These conditions are necessary by erasing up to $a$ differences and splitting the rest between the two possible truths, and sufficient by bounded-distance decoding at the two deadlines.

## Exact staged law

Put $n=\lceil 3d/2\rceil$. Three different indices require that many bits by summing their three distances. The ordinary two-bit and three-cut constructions attain this for three and four indices. Suppose the index must be known by prefix length $n+h$ with $h\ge0$. The exact **additional suffix length** is
\[
 s_4(d,h)=\max(0,d-4h),\qquad
 s_3(d,h)=\lceil z/2\rceil+[z\equiv2\bmod4],\qquad
 z=\max(0,d-6h).
\]
If a shorter prefix suffices, pad to the stated date. A simple example is distance six.

| Prefix deadline | Extra bits for three menus | Extra bits for four menus |
|---:|---:|---:|
|9|4|6|
|10|0|2|
|11|0|0|

At the earliest index deadline, moving from 109 to 110 sites saves two bits. If instead orientation must be known first at its earliest possible date $d$, the first $d$ bits for opposite orientations must be complements. All rows of a given orientation therefore agree there. The exact suffix for the index is $n$ in both cases. This deadline reversal eliminates the difference. With both answers simultaneous, the first sufficient total lengths reproduce the [LIX six- and eight-word prices](campaign59_spirallimits.md#when-the-orientation-bit-is-also-due-before-reading).

### Necessity

In a prefix column a group **varies** if its two orientations differ. Write $v$ for its number of varying groups. Over the whole prefix let $u_i$ count varying positions in group $i$. Thus $u_i+s\ge d$.

Pick any three distinct groups and one row independently and uniformly from each. Each column contributes either zero or two to their three distances. Hence **every** such triple agrees throughout at most $h$ columns, since it needs at least $n$ nonconstant columns.

* For four groups sum the monochrome probabilities over the four triples. In a column this is at least $v/4$. For zero through four varying groups the respective minimum sums are $0,1/2,1/2,1,1$. These follow by choosing the number of fixed ones among the $4-v$ fixed groups. Consequently $\sum_i u_i\le16h$. Some group varies at most $4h$ times.
* For three groups the monochrome probability in a column is at least $(v-1)/8$. The four minima are $0,0,1/4,1/4$. Therefore $\sum_i u_i\le n+9h$. For $d\ge6h$, some group varies at most $6h+\lfloor(d-6h)/2\rfloor$ times. This gives the ceiling term.
* When $d-6h\equiv2\bmod4$ is positive, attaining the last bound would require equality in the sum and every $u_i$ equal to the same **odd** number. Every orientation triple then uses all $h$ monochrome positions. As $d$ is even, the three distances sum to $3d$, so all cross distances are exactly $d$. The two members of one group are equidistant from an outside row and hence have even mutual distance. The contradiction gives the additional bit.

### Attainment

Use a suffix consisting of identical repeated orientation bits. It only remains to realize the needed prefix distances. In the following, an index-only block of price $d'$ means repeated triples of cuts on two bits (both bits and their XOR) and the two individual bits for an odd remainder.

**Four groups.** For every block of four distance units, spending one extra prefix bit changes six index-only positions to seven positions evaluating every nonzero linear form on the two index bits and the orientation. This carries four units on every within-group pair as well. If the remaining distance is 1, 2 or 3, one extra bit over its index-only length carries it simultaneously by the three bits, those bits with their parity, or six of the seven nonzero forms. Use as many such improvements as the prefix allows.

**Three groups.** Spend one extra prefix bit per six units by taking all ten balanced cuts of six rows up to complement. Every pair differs in six. If all full blocks have been bought, an extra bit carries any remainder from 1 through 5, using the preceding three constructions, the seven forms or nine of the ten balanced cuts. Otherwise it suffices to handle the remaining distance $z$ with **no** extra prefix positions.

At $z=4q$ give each group $2q$ positions to vary. On these positions the other two groups are fixed oppositely throughout. The varying rows are complementary alternating words. Each cross distance is $q+q+2q=4q$ and each within-group distance is $2q$. For $4q+1$ or $4q+2$ append the index-only remainder. At $4q+3$ use variation lengths $2q+1,2q+2,2q+2$ instead. For a cross pair incident to the odd group the contribution in its variable block is at least $q$ and in the other two blocks $q+1$ and $2q+2$. For the even pair the total is $(q+1)+(q+1)+(2q+1)$. The smallest within-group distance is $2q+1$ as required.

The check constructs actual codewords for every $d=1,\ldots,32$ and verifies the two distances for all prefix breakpoints. The proof covers all distances. These are index prices with a fixed truthful index target. The lower bound would need reconsideration for a receiver allowed to output a different useful menu depending on its damaged transcript. The [directory experiment](campaign60_instruments_service.md) exhibits the contrasting cost of choosing between two permissible outcomes after the first response.
