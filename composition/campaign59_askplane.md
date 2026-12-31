# LIX · Learn the plane while checking its signs

[Forecast](fiftynine/triality.md) · [Fixed purchases](campaign59_mixed.md) · [Measured action](campaign59_multiply.md) · [Questions](fiftynine/askplane.py) · [Trees and checks](../artifacts/campaign59/askplane.json)

**The full budget buys more when spent second.** With signed transport and noiseless readings, a fixed list costs nine. An adaptive list costs seven. Under the coordinate restriction, hiding the whole incidence plane costs zero extra even with up to two substitutions. This last result is exact for each listed error count.

Use the same 480 signed tables, external coordinates, calibrated Pascal instrument and integer cost as in the [fixed calculation](campaign59_mixed.md). Every choice may use all replies received. Charge the worst branch. First count the sum of squared lengths, then the number of ordinary coordinate actions.

## The order of the integer charges

| Prices in order | Does an exact noiseless strategy exist? |
|---|---|
| 2, 5 | Yes |
| 5, 2 or 3, 4 or 4, 3 | No |
| 2, 2, 3 or 2, 3, 2 | Yes |
| 3, 2, 2 | No |

After asking $e_1 e_2$, a signed permutation fixing the first two axes can move the response to $e_3$. This reduces the population to 48. A single price-five input pair then distinguishes all 48. Undo the permutation to ask the actual question. The archive gives that pair in the $e_3$ frame and full trees without changing coordinates. For replay a node contains two vectors and, if there are later questions, one index of a representative table for each possible answer leading to the listed child. The answer itself is obtained by multiplying in that representative.

For a prescribed list of prices the recursion tries every allowed question at the head. It accepts if **every** nonempty response class has a successful strategy for the tail. The terminal test compares all replies in each class. We may choose a representative input for each signed wedge. The scalar term and the input lengths are known. Any change in them at fixed wedge can be undone after receiving the answer. Flipping the whole wedge sign also carries no information. For prices two through five the lists after these identifications have sizes 21, 210, 1141 and 4620. A single axis scaled by two gives only a cheaper already available question. Unit coordinates suffice for all other entries here after the [two-input reduction](campaign59_mixed.md#charge-for-choosing-the-directions). The tests of the displayed lists concern the indicated reduced prices.

Here is a separate lower bound allowing prices to vary over branches. A lone question fails through price 13. At budget six the first useful charge on a nonterminal strategy is two, three or four. For each of these first questions the lower receipt finds a response class on which **no** single remaining question of any affordable price succeeds. The only other option is three questions at price two each. After any first coordinate answer pick any compatible plane. There are eight sign choices left on it. Two more coordinate answers on this plane give at most four outcomes even with feedback. This excludes every strategy through six.

## The coordinate question

Here a paid call gives $e_i e_j$ for distinct imaginary units. Name each possible answer by its third point and sign. Replace an invalid response by any valid answer to that question. This cannot increase the error count on any run. For fixed choices the [star and matching calculation](campaign59_mixed.md#the-exact-fixed-coordinate-price) gives the second column. For adaptive choices the last two columns agree.

| Allowed substitutions | Fixed, plane hidden | Adaptive, plane hidden | Adaptive, plane disclosed |
|---:|---:|---:|---:|
| 0 | 5 | 4 | 4 |
| 1 | 9 | 7 | 7 |
| 2 | 14 | 11 | 11 |

Add $e$ to the adaptive columns for $e$ additional known erasures. Repeat erased calls and ignore their answers. For necessity the first $e$ calls can all disappear.

A plane comprises seven triples with a unique triple through any two points. Distinct planes in this population share at most three triples. In a fixed plane write one sign on each line by taking the product of the two lower-numbered units. Relative to any one allowed sign list, the 16 possibilities are a binary Hamming code of length seven. For a direct check, the nonzero differences consist of seven triples with each pair in exactly one triple, their seven complements and the full set. Hence the minimum distance is three, radius-one balls partition the cube, and signs on any five lines suffice in the absence of error. The [calculation](fiftynine/askplane.py) verifies the incidence and sign statements on **all** planes.

With no error, number the points as they are found. Read $12$ giving point 3, take any point 4 off this line and read $14$ giving point 5, then $24$ giving point 6. The unique remaining point is 7. These triples determine the plane. For example $34$ must finish with 7, and the remaining triples are forced by the pair rule. Read $34$ for the last sign. Among the four lines read are the three through point 4. A nonzero change of signs even on just the other three lines would have to be a full pencil through one point, impossible since the three at 4 meet every such pencil. Equivalently, flipping an axis changes the lines through it, and these seven different triples account for all weight-three changes. Four binary answers are necessary already on the fixed plane.

## Read the geometry even through lies

For the first seven calls always choose a pair outside all previously **reported** triples. Each report rules out at most three edges, so a choice is possible. Any candidate incidence plane that misses $j$ reported third points has $7-j$ distinct matching lines. An error on geometry has already spent one substitution, whatever the sign.

With one lie at most one plane is possible. Two candidates would share at least five distinct lines. In that plane either all seven incidences agree and one sign error is corrected, or six signs are exact. Six binary questions on a known plane cannot suffice since $16(1+6)>2^6$.

With two lies, two different candidate planes share at least three triples. They can do so only if both have two incidence errors, with disjoint sets of error dates. There can be at most three such candidates. Five exact signs already specify each. At most two more readings distinguish them, since all errors are spent. If the plane is unique and one incidence answer was false, six signs have at most one error. There are at most two candidates. This also follows by filling the missing bit both ways and using radius-one decoding. One further question separating two candidates suffices, because puncturing leaves minimum distance at least two and both must have spent the sign error. A unique candidate needs no further question. Two incidence errors leave five exact signs as before.

If every third point agrees, all seven signs are present. Either they equal a codeword and the law is settled, or the nearest list $A$ differs at one line $i$. There are exactly three other candidates, each at distance two, obtained from $A$ by flipping one of the three triples containing $i$. Read $i$ again. Agreement with $A$ rules out the other three. Disagreement leaves all four with no errors left. At most three further questions suffice. The total is at most eleven.

## Why ten fail even when the plane is public

Restrict lies to signs. After a given history let $d_y$ count the differences from each possible codeword $y$ on the actual questions. With $t$ calls remaining a necessary condition is
\[
             \sum_y \sum_{j=0}^{2-d_y}\binom tj\ \le\ 2^t.
\]
Distinct future error sets on one word give distinct transcripts by their first different answer, even with adaptive questions. Transcripts for different possible words must be disjoint. We can pad any shorter strategy by ignoring extra observations.

Answer as the zero codeword. After $k$ distinct lines, suppose one is repeated and again give the same answer. The table gives the **smallest** left side over all $k$-subsets $J$ and repetitions $i\in J$, with $d_y=|J\cap y|+\mathbf1_{i\in y}$ and $t=9-k$. It can be verified just by listing the empty word, seven pencils, seven complements and the full word.

| $k$ | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Required | 304 | 152 | 76 | 38 | 18 | 9 |
| Available | 256 | 128 | 64 | 32 | 16 | 8 |

Thus ten calls force seven distinct lines on this history. Give the opposite answer on the seventh. Now $A$ can still spend one lie and each of the three alternatives is exact from here on. Asking any line except the seventh leaves, upon agreement with $A$, $A$ and two other candidates. They require $3+2=5$ transcripts with two questions left. So repeat the seventh, and again give the opposite answer. Four exact candidates remain. No line separates them two against two, since each other line belongs to just one of the three relevant pencils. This contradicts success in two further binary questions.

The adaptive saving uses two different facts. A correct third point can locate the incidence frame while delivering a sign. A detected error in that frame can also certify that later sign readings require less protection. A fixed multiset must protect both the changed planes and the sign changes in advance.
