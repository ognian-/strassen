# Two erased rotations and one calendar without time labels

[Predictions](campaign63_choicesforecast.md) · [Calculations](sixtythree/choicesdouble.py) · [Trees, suppliers and words](../artifacts/campaign63/choicesdouble.json)

## The exact number of bits for two disjoint double hits

Let $d\ge4$ be the number of ordered gaps in the [Heisenberg section](campaign61_choicescurrent.md). Before choosing damage, record a fixed binary flag about the tree. Afterwards the whole Laurent expansion is visible with multiplier $s_I^2s_J^2$, where $I,J$ are disjoint nonsingleton intervals. The two contacts may occur anywhere. They need no common gap. Recover the ordered tree, allowing arbitrary gap interleavings. Put $k=\lfloor(d+1)/3\rfloor$. The minimum length is
\[
                        \left\lceil\log_2(k+1)\right\rceil .
\]
Thus two bits suffice at five through ten gaps. At eleven even arbitrary nonlinear two-bit flags fail.

Clear denominators as in LXI to recover the two contacted intervals. Local division by each remaining denominator still recovers its dominant gap since none divides either contact sum. At a lost interval only its endpoints can exchange, by the untouched proper subintervals. Each immediate outside neighbor must be larger than both endpoints for an exchange to be invisible, since the one-step extensions are also visible. Therefore if both intervals have a choice then **at least one gap separates them**. In particular adjacent intervals cannot both have a choice even among different completions of one observation. The common larger neighbor would otherwise have to reverse its comparison on their visible union. More directly, the winner on that union must belong to one of the two, fixing that interval.

Number gaps from zero. Extend each nonsingleton interval $[i,j]$ on the right to $[i,j+1]$ and label it by the first of $2,5,8,\ldots,3k-1$ that it contains, using ordinal numbers $1,\ldots,k$. Accumulate the bitwise XOR of the labels of all intervals whose **left** endpoint dominates. A changed interval toggles its nonzero label. Two simultaneously changed intervals have disjoint extensions and distinct labels. Subtracting the known summands therefore determines both choices. If one hit is already determined by the visible tree data the same argument applies to the residual one.

For necessity take $k$ disjoint pairs separated by taller gaps, using the last pair even when $3k-1=d$. Put both gaps of each pair below every separator. Fix their depths apart from swapping within each pair. A flip changes exactly one interval's winner and independent flips give a $k$-cube. The origin and each of its $k$ neighbors need distinct messages since every two can be confused by erasing two pairs. For $k=1$ use one separated high neighbor next to the first pair and strike the adjacent pair on its other side as a dummy, for example $[0,1]$ and $[2,3]$. This proves the bit bound.

The verifier visits every order at four through seven gaps. The number of four-tree ambiguities over those interval choices is respectively $0,1,8,47$, involving $0,24,288,3264$ order occurrences. For lengths $r,s$ with a separator the exact count per pair of positions is $C_{r-2}C_{s-2}C_{d-r-s}$. Choose each interior tree and the outside tree after excising both intervals. Choose the excised endpoint heights below their outside neighbors to realize all four orders. The reverse operation is unique, since any interval extending into an excised block from outside sees a larger neighboring gap.

If only the old AB/BC activation on the first two gaps is required, a bit naming their order suffices at every size and is necessary on the first lost pair above. Replaying all physical activations still gives 524 when disclosed before activation and 536 for a surviving ambiguity or late delivery. A tree-wide flag is a stronger service.

## Repeating a marked observation

The [earlier replay](campaign62_choicesrelay.md) has two tasks. Recover the 506 price from $a,a,b,b$ or the sign of the 538 settlement from positive words $0101,1101$ and negative words $1010,1011$. The client is known. The checker returns to every quoted 506 span, with original actions 92 and 97 around position 57 and 116 and 121 around 85, and the 34 marked 538 returns. All 506 price increments are $a\lor b$. For audit require both bits.

Use each of the four dates at least once. Each copy can have a fixed polarity common to the clients. After $f$ withdrawals and at most $e$ flips lose every surviving time label. Only a Hamming weight remains. Put $k=f+2e+1\ge2$ in this section. The sharp copy counts, even allowing replication of several dates, are
\[
             \text{price and sign}\quad 2k+2,\qquad
             \text{audit and sign}\quad 3k.
\]
At one withdrawal, **two extra copies of a single date** suffice for both services and one fails. With two or more withdrawals replicating just one date cannot work at any length since the other half still has only two raw observations.

Write $c_i$ for the number of positive copies minus the number of complemented copies of date $i$, starting at zero. The change in weight is $c\cdot(x-y)$. For different answers its magnitude must be at least $k$, and that suffices. Indeed withdrawals turn weight $s$ into every integer from $\max(0,s-f)$ to $\min(s,n-f)$. Flips expand both ends within the physical range. For 506 require
\[
 |A|,\ |B|,\ |A+B|\ge k,\qquad A=c_0+c_1,\quad B=c_2+c_3 .
\]
For audit add $|A-B|\ge k$. For 538 require
\[
 |c_1-c_2|,\quad |c_1-c_2-c_0|,\quad
 |c_1-c_2+c_3|,\quad |c_1-c_2-c_0+c_3|\ \ge k .
\]

Audit already requires $3k$ from the four distinct weights. Opposite signs of $A,B$ also require $3k$ for price. For equal signs choose both positive by global complementation. A total at most $2k+1$ leaves no opposing copies at either half since each cancellation would cost two. Thus every $c_i\ge1$. But then $|c_1-c_2|\ge k$ requires at least $k+2$ on one half, a contradiction. The respective attainable vectors are
\[
          (-1,k+1,1,k-1),\qquad (1,2k-1,-1,1-k).
\]
At $k=2$ only the second date is replicated in each. All four entries are actual instructions or measured indicators. A word with uncertain sign is separated by the prescribed gap before the time labels disappear.

The first decision remains causal. For the common price construction the first half alone has difference $k$, allowing a decision on $a$ if the two adjacent submitted instructions and their copies are available before commitment. In a retrospective instrument with the second instruction delivered only after commitment, loss of the sole first report defeats this particular schedule. In fact for $k=2$ one may instead triple date two (zero-based indexing), using the reflected and complemented price construction, but the first half then has no extra copies. The end-of-run price bounds require the paid observations by the decision date.

The two settings make a useful reverse test. In the Laurent directory the two erased positions are recoverable as labels. Assigning separate XOR labels saves all but logarithmically many bits. The two calendars erase the surviving positions themselves. Their admissible polarity vectors must satisfy an integer separation condition even if there is only one lost observation. Restoring one labelled first-half observation would let a fixed sign alone reveal $a$ on its arrival, yet that gives no guarantee under withdrawal of that very observation.

## Keep just the class of the repeated date

Here each survivor carries one extra bit indicating membership of a fixed tagged date. The other dates are still pooled. For one withdrawal the sharp common count drops from six to **five**, even for audit. Duplicate date 1 (indices start at zero) and use no complements. Its surviving tagged bit gives $a$ on 506, and the 538 sign directly. In the remaining pool the two possibilities for $b$ have pre-loss weights $a,a+2$, still separate if that pool took the loss. This also supplies $a$ in time when the two neighboring instructions are disclosed together and the second reading is made twice.

For a lower bound with one tagged reading and three others, reverse time if necessary to put the tag at 0 or 1. This preserves price and interchanges the signs. The two $b$ readings must have the same polarity, or when $a=0$ they carry no pooled price information. Complement the entire pool if necessary to leave both unflipped.

* If the tag is 1, lose the tag. Positive 538 words have surviving weights 1 and 2. Negative 1010 has one of those two weights, irrespective of the free polarity at 0.
* If the tag is 0, retain it. Positive 1101 and negative 1010 agree on that tag. Their unflipped pool weights are 2 and 1, and flipping date 1 gives 1 and 2. One lost position makes the two replies coincide.

The [tests](../test_composition63_choices.py) check every tag and polarity, with each copy withdrawn in turn. Six unmarked, five with the repeated class, and the earlier four ordered raw indicators therefore price three different amounts of retained timing information.
