# LIX · Spare bins for two missing readings

[Forecast](fiftynine/addresses.md#before-two-actual-losses) · [One loss](campaign59_binkit.md) · [Integer tests](fiftynine/_binsecond.py) · [Three populations](../artifacts/campaign59/binboth.json) · [Independent checks](../test_composition59_bins.py)

**Seven spares at 132 and ten at 429 are exact. Fourteen work at 1,430.** If the first nine spares on the larger greedy path have been installed, fourteen are necessary too. With new choices from the start we have only the range 10–14. All spares must be real unused physical addresses. Choose the stock before two distinct installed readings disappear. Either of the old entrants can disappear. All surviving readings and all spares may be combined with integer coefficients after learning the names.

## What must remain independent?

Start with the $N$ rows of the physical square followed by the two entrants. Take the two independent integer relations $G,H$ in the [inverse calculation](campaign59_binprices.md), each formed by clearing the same determinant $d$, and fix $z$ with $G_z$ invertible modulo $d$. For any further adjugate relation $R$, including $H$, let
\[
  w(R)=(R-aG)/d,\qquad a\equiv R_z/G_z\bmod d .
\]
Use the extended list of columns, including an entry $-d$ at each relation's own new address before division. Divisibility is checked on every coordinate. These columns together with $G$ are an integral basis of the relation lattice. Indeed, eliminate coefficients on all later rows using the respective $-1$ entries. Only the square and first entrant remain. The unique rational relation there has primitive generator $G$ by the choice of $z$.

Delete slots $i,j$. Starting with any representation of a target, we can clear both missing coefficients exactly when the relation matrix projected on those two slots is onto $\mathbb Z^2$. Necessity follows by asking for the two missing physical readings themselves. Hence the gcd of its two-row minors must be one. This includes every possible new address and needs no convention for naming a worst coefficient. We compute the minors after each added reading. Once the gcd is small, reduction modulo that gcd preserves every subsequent update.

Over the binary field the test asks for distinct nonzero rows. Adjoin a zero sentinel. The original two relation bits split the $N+2$ addresses into four groups. Each spare supplies one bit to split the remaining coincidences. The zero group also has to separate from the sentinel. This gives a cheap capacity bound. An equivalent binary representation is obtained by inverting the original square modulo two, since its determinant is odd.

| States | Sizes before adding the sentinel | Capacity bound | Greedy binary length | Best verified integer length |
|---|---|---:|---:|---:|
| 132 | 31, 27, 33, 43 | 6 | 8 | 7 |
| 429 | 117, 106, 106, 102 | 7 | 11 | 10 |
| 1,430 | 627, 99, 618, 88 | 10 | 15 | 14 |

Greedy minimizes the number of colliding pairs, including the sentinel, at each step. On 132 the first binary solution still loses slots 34 and 120 together at index three. Replacing the last spare 114 by 142 restores integer recovery. The greedy lists on both larger populations already work integrally.

## Exact minima and a held prefix

For every same-group pair include a demand listing all unused physical bins where its bits differ. Deduplicate. The [first enumeration](fiftynine/pairfloor.py) and [second enumeration](fiftynine/tenbins.py) branch on a pending demand. Each branch selects one option and withdraws earlier options on that demand. At two slots intersect all outstanding demands after the first choice. The second program chooses a smallest available demand among the first ten pending ones. This changes branch order only. Sizes are considered upwards from the capacity bound, and every binary winner at the first successful size is returned to the integer test.

* At 132, [2,278 demands](../artifacts/campaign59/pairfloor.json) exclude six. At seven, 62 binary stocks survive and 20 work integrally. One is $142,115,148,167,213,149,160$. The first failed pair of each rejected stock has index three. Index five occurs among later failures too.
* At 429, 23,184 demands exclude seven and eight. The [larger enumeration](../artifacts/campaign59/tenbins.json) excludes nine. Four binary winners remain at ten. Two work integrally, including $436,455,441,457,462,449,463,440,478,470$. The other two retain one and two failures respectively at three.
* At 1,430, after ten greedy spares 1,024,297 of the 1,024,596 actual pairs work. The [299 other pairs](../artifacts/campaign59/fourteen.json) have exactly the predicted split. There are 291 of index two and eight of index three. Append $1509,1512,1651,1511$. At two the successive numbers repaired are $162,75,37,17$. At three they are $6,2,0,0$. The full gcd check gives one everywhere.

The large integer receipt reuses the exact number of successes on the already certified prefix. It finds that many missing pairs by projective collision tests in the two finite fields and checks the actual indices for all of them. A zero row is paired against **every** other row. This is stronger than grouping only nonzero projective classes.

The [prefix test](../artifacts/campaign59/locknine.json) removes demands satisfied by the first nine or ten spares. There are 639 and 291 outstanding respectively. With nine committed, no four further binary readings suffice. With ten committed, three fail. These are exclusions with a date constraint. Improving the unrestricted length to thirteen requires changing a decision among the first nine.

## Which failures require a new family?

Suppose only the families of the two failed addresses are now available, with **every** unused reading from them allowed. If the families differ, their two sum-zero identities recover both losses. For two losses in the same family, the sum-zero identity gives the diagonal direction $(1,1)$. The remaining quotient is cyclic. The gcd of differences of the two projected coordinates on all relations is its index. This one-dimensional test is exact. The [calculation](fiftynine/familypair.py) also checks its parity by an independent inversion in the binary field.

| States | Different-family pairs | Same-family failures by family | Of these visible at two |
|---|---:|---|---|
| 132 | 2,280 | 951, 0 | 627, 0 |
| 429 | 45,628 | 4,357, 0 | 2,787, 0 |
| 1,430 | 682,301 | 24,786, 19,154, 0 | 19,571, 16,951, 0 |

The [indices and examples](../artifacts/campaign59/familypair.json) separate a purchase shortage from a restriction of the legal operations. Even unlimited access within the damaged family can be weaker than a small fixed selection across families. The next comparison is to minimize how many contacts have to cross the family boundary in one stock of the same size, and to test a lost spare as well as two old losses.
