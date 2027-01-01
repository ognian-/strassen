# Which Jones reading should be saved for last?

[Gallery comparison](campaign60_broken.md) · [Prediction log](sixty/broken.md#a-second-date-on-the-return) · [Checker](sixty/broken_return.py) · [Full pair and timing evidence](../artifacts/campaign60/broken.json)

Keep the [70 degree-zero dimension readings](context/irreducibility_proofs.md#3-what-the-70-fixed-dimension-readings-cost). Allow the [Jones roles](campaign60_joint.md#the-contract) as the only supplements. The old readings cost 70 in every row of the next table. Require integral linear recovery of the whole population after any losses, including losses of the supplements. Charge one reading per additional role. The address of each loss is public at its stated date. The last column prices the number of different **last roles** one must be able to install, given the specific initial 21 below.

| Announced losses | Date of final purchase | Minimum supplements | Minimum final menu on the 21 |
|---:|---|---:|---:|
|0|in advance|20| |
|1|in advance|21| |
|2|in advance|23| |
|2|after the first loss|22|7|
|2|after both losses|22|2|

At either delayed date install the final reading only if a loss reaches that date. After the first loss the new reading can itself fail. After the second loss there is no remaining damage. We allow all 840 ordered roles including repeats. If the person making that last purchase needs a message from someone seeing the damage, the two menu sizes give fixed-width costs of three bits and one bit respectively with a public purchase request. Decoding still knows the failed addresses.

## A nested installation

Use lexicographic support order, then these 21 roles with the two final alternatives on the next line.

```text
0567 6714 0236 5146 0526 7412 4201 6015 4067 2637 4501
3614 0745 5614 0746 4207 0723 1704 2167 3504 6417
5217 3725
```

All 21 work against any one loss, hence any 20 work without damage. Buying both alternatives in advance covers every pair among 93 addresses. If we wait for both losses, just one alternative is needed. Among the 4,095 possible pairs in the first 91, choosing 5217 would fail for 23 pairs, choosing 3725 for 27, and **none fails for both**. One of the 27 is a pair of the old dimension readings, positions 28 and 41 counting from zero. The test on the supplementary quotient alone misses it.

For the lower bounds, project to the twenty-dimensional missing space modulo seven. All old readings vanish there. At least twenty supplementary readings must survive. With 22 supplements chosen in advance a successful projected matrix would have a two-dimensional space of relations. Its check columns must be nonzero and pairwise nonproportional to survive any two deletions. The projective line has only eight positions. Thus 22 in advance fail and even a single final role fixed independently of the two failed addresses fails. Allowing a late choice improves the price by one.

## Seven possible final settings if the second loss is still unknown

Let $r_i$ be the 21 projected rows, now indexed from zero. Their unique relation $\sum \lambda_i r_i=0$ has no zero coefficient. For a candidate $q=\sum b_i r_i$, the values $b_i/\lambda_i$ are determined up to a common translation. If the first two losses strike $i,j$ of these rows, then $q$ repairs this projected test exactly when the two values differ. Thus after loss of $i$, any purchase still guarding every possible second loss must give $i$ a singleton value.

| Number of singleton positions | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Legal roles |258|416|144|18|4|

The four roles attaining four are 2605, 3201, 6305 and 7504. The last three all include position 12. Six different roles could only reach 21 by using at least three of the four largest. Three largest lose at least one position to overlap, giving at most $12-1+9=20$. Four lose at least two, giving at most $16-2+6=20$. This excludes even a six-setting menu. The uniform residue count without the physical roles had given only four.

Here is an integral seven-setting policy. Every listed option is also safe if the first loss was an old dimension reading. Each row handles every second loss including a loss of the replacement itself.

| Last reading | First loss among the 21 |
|---|---|
|2605|0, 14, 19, 20|
|3517|9, 15|
|6305|1, 2, 3, 12|
|3401|6, 10, 17|
|3215|5, 11, 13|
|5246|7, 16, 18|
|4107|4, 8|

## Whole-lattice check

In the [earlier notation](context/irreducibility_proofs.md#3-what-the-70-fixed-dimension-readings-cost), call the dimension matrix $B$, the Jones list $J$, and put $d=34937$. Form $L=dB^{-1}$ in the span of the identity, the pair and vertex intersection matrices and the constant matrix. The checker verifies $LB=dI$ exactly. At every prime outside $7,23,31$ a basis of all relations on the stacked list is therefore given by the rows of
\[
                        [JL\ \ -dI].
\]
For each pair of lost columns form the gcd of their two-row minors. Remove powers of those three primes and require a unit. The raw gcds on the 93-address list are 161 for 2,380 pairs, 34,937 for 1,645, and $34937^2$ for 253. For a single loss the same argument takes the gcd in one column.

At each excluded prime compute the full relation space on the actual rows, require full original rank, then test independence of the erased columns in those relations. This condition is equivalent to being able to eliminate the deleted rows. The checker uses the entire joint test for both delayed purchases too. Spanning after reduction at every prime gives integral spanning because a nontrivial finite-index quotient would survive at some prime. No rational decoder alone enters the price.

A trial of 23 roles was screened first by projected checks at seven, then by the full test. Removing two of those roles gave the 21, and an exact cover of singleton positions suggested the intermediate menu. The displayed lower proof replaces that search. The seven-option minimum is for this particular list of 21. Whether another list allows a smaller intermediate menu is open.

**Return to the galleries.** Both the four conics and the twenty missing coordinates charge a surplus beyond the two losses themselves. In the first problem it comes from a constraint on product directions. In the second the obstruction already holds for arbitrary projected readings over the given residue field. In both, one purchase after the first named erasure restores the lower bill. The new comparison to try is an independently chosen menu for that single late purchase, first on the actual seven products with two failures, then on another legal 21-role list. The residue test shows why counting missing dimensions alone can underestimate the number of choices that must remain available.
