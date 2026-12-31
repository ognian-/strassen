# Buying information before a tap disappears

[Forecast and revision](fiftynine/together.md) · [Receiver](campaign58_weighted.md) · [Physical calendar](campaign59_together.md) · [Missing dates](campaign59_lateknots.md) · [Hidden law](campaign59_hidden.md)

**One fixed product preserving every labelled reading after one known input failure costs 54 taps. Preserving every distance decision costs 11.** On this clock one can protect all the relevant scheduling decisions while losing much of the observation that originally justified them. Even the amount paid to name the failure depends on that distinction.

Keep $U=(1,7,11,13,17,19,23,29)$ and $\zeta$ of order 30. A labelled vector has coordinates
\[
             x_a=|\Phi_n(\zeta^{s+jga})|^2,\quad n\in\{21,22\},\quad a\in U.
\]
There are 371 distinct vectors over the two knots, 30 possible origins, unit strides and the 30 dates. A weight $w\in\mathbb N_0^8$ gives one product $\prod x_a^{w_a}$. The charge is **installed** total $\sum w_a$. A failure removes one input everywhere, thus setting its effective exponent to zero before every read. The intact case is compulsory too. The law is fixed throughout a run. In this chapter the receiver knows the failed position. The installation cannot be changed after failure unless stated. A physical tap failure is different from deleting an output date.

## The earlier solutions reverse order

The [direct punctures](../artifacts/campaign59/punctures.json) use [multiplication in the original field](fiftynine/punctures.py). The old positive optimum at 21 loses full injectivity after every deletion. The cheaper 17 omits four addresses. Those positions can disappear without changing anything. When one of the four used addresses is lost, the 371 vectors give 265, 303, 299 or 279 distinct readings.

The 17 keeps the exact six minimal difference masks in **every** case. The 21 loses them at addresses 7, 13 and 17. Loss of 7 keeps period distance 19 but changes the first three deadlines from $2,3,5$ to $2,5,6$. Loss of 13 keeps both that period distance and the first three deadlines while changing the full set of possible calendars. Loss of 17 reduces distance to 11.

## The smaller decision problem

For every pair of different knot names fix competing starts and strides, and record a bit for each date at which the reports differ. Discard masks containing a smaller mask. The [six original minima](campaign59_together.md#proof-by-the-physical-incidence-table) determine every schedule's minimum Hamming distance, including schedules on more than one lap. If some new difference mask contains none of those six, its complement buys distance at least one on the old clock and zero on the new. Conversely each old minimum has a witness which cannot gain differences when both histories use one common law. Thus we need exactly that every new mask contain an original minimum. This equivalence uses the full set of schedules, including ones with no external client.

The [enumeration](fiftynine/shortmark.py) gives [all minimum representatives](../artifacts/campaign59/shortmark.json) under multiplication of addresses by units.

| Lower bound per address | Minimum | Representatives |
|---|---:|---|
| zero | 11 | $(0,0,0,1,2,2,6,0)$ and $(0,0,0,2,4,4,1,0)$ |
| one | 16 | $(1,1,1,1,1,4,6,1)$ and $(1,1,1,3,5,1,1,3)$ |

My prediction below ten failed. For the first solution, just 195 vectors remain distinguishable after losing address 23. Even that retains the schedule theorem.

The search includes all compositions through the indicated totals, with weak lexicographic comparison so symmetric installations are eligible. Galois conjugation by the inverse first stride fixes that stride to one while moving both origins and preserving all equalities. There remain $30^2\cdot8$ pairs. A second operation rotates the **weights** by a unit. The strides absorb it, permuting the possible failures too. These two normalizations have different effects.

For a failed comparison choose one lost date from each of the six demands. At all such dates the two scalar readings agree. Each equality is an exact homogeneous linear condition on the weights as shown below. Every weight meeting the same group of conditions fails on that comparison. Thus the archive can exclude entire sets with one witness while preserving all successes.

## A faithful integer representation for comparisons

There are just 19 individual field values. Sort their coefficient tuples in the [original real cyclotomic basis](fiftyseven/nivenclock.py). Take as generators $P,Q,R$ the values on knot 21 at exponents $4,8,12$ respectively and the integers $49,121$. The [table](fiftynine/_units.py) expresses all values as monomials in these generators with exponents between $-2$ and $2$. Cross multiplication verifies every identity exactly.

The automorphism $\zeta\mapsto\zeta^7$ sends $(P,Q,R)$ to $(Q^{-1},P,R^{-1})$. All three have norm one in the real field of degree four. Taking a norm in any multiplicative relation eliminates the two rational generators by their distinct primes. Multiplying the remaining relation by its second conjugate gives $R^{2c}=1$, hence $c=0$ by positivity and $R\ne1$. Applying the first conjugation to $P^a Q^b=1$ gives $P^b Q^{-a}=1$, forcing $P^{a^2+b^2}=1$ and $a=b=0$. Thus comparing exponent sums is exact in both directions.

For total weight at most 64 pack the five exponents into one signed integer using powers of 257. The coordinates of a difference have magnitude at most 256. Successive reductions modulo 257 therefore prove zero is unambiguous. The largest possible intermediate dot product, also for signed differences, is below $256(1+257+\cdots+257^4)<2^{63}$. No logarithms or floating-point equality enter the proof.

## The full vector

The 371 vectors include just four pairs at Hamming distance two. Each pairs the all-one vector with an observation of knot 22. The sets of differing addresses are
\[
               (13,23),\qquad (1,11),\qquad(19,29),\qquad(7,17).
\]
They partition the installation. Either member of a pair may disappear, so its partner must have positive weight. Thus even allowing zero weights gives the same answer for a single robust installation.

Split the addresses by $1$ and $-1\bmod6$. Each half alone faces 997 vector comparisons that differ nowhere else. Enumerate all positive four-part compositions. Reject if a protected comparison fails intact or when any one of these four weights is zeroed. No half of total below ten survives. Join only surviving halves. It is now legitimate to require the **strict** lexicographic minimum under units. The intact population has an orbit of size eight, so a stabilizer of the weights would identify two distinct vectors. For each surviving join test all nine laws, stopping on an equal pair. Its exponent difference, with the appropriate coordinate zeroed, eliminates any later candidate giving dot product zero.

The [native search](fiftynine/_omit.cpp) and [original-field verification](fiftynine/markedweight.py) produce the [counts and witness](../artifacts/campaign59/markedweight.json). At totals below 54 there were 74,182,240 joins, 9,271,730 after the strict unit test, and 3,263 requiring a new collision. The first success at 54 was
\[
                             (1,5,1,5,13,3,21,5).
\]
All 371 products differ after every one-place loss and with every input healthy. The upper bound is checked directly by multiplying the old coefficient vectors. At 54 the search stops at a witness. No uniqueness claim is made. The first unsplit implementation was stopped after excluding through 37. The half calculation starts from the original population and supersedes it.

## Buying the orientation instead

The [old 17-tap solution](campaign58_weighted.md#a-finite-exact-encoder) and its translate by 11 use complementary supports. If a controller knows the missing input before choosing the installation, a single bit selects a working orientation. The intact lower bound 17 still applies. Under a fixed alphabet of 17-tap installations one of two choices is necessary by the 54 lower bound. If the receiver knows the failure, it also knows the chosen orientation under a fixed tie rule. If the receiver is uninformed it must be told which orientation was used for exact **vector** inversion. Both intact encoders have exactly the same range under permutation of the population. They disagree on the labels on a free orbit. Yet for the knot **decision** even that message can be omitted. An unknown unit rotation of the weights is absorbed into the unknown stride in each history. The [hidden-law study](campaign59_hidden.md) optimizes that comparison under fixed hardware.
