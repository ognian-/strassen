# LX · Which frequencies are safe to lose?

[Predictions](sixty/instruments.md) · [Integral tests](sixty/instruments_freq.py) · [Ranks and decision certificates](../artifacts/campaign60/instruments_freq.json) · [Conditioning](sixty/instruments_spread.py) · [Numerical diagnostics](../artifacts/campaign60/instruments_spread.json)

At the two original sites **any eighteen distinct frequencies** determine the whole signed frequency response even if the placement stays hidden. In the 34-placement experiment, 28 clean readings are necessary, and 30 chosen together protect against any two losses or one unknown error. With 29 clean readings **every** frequency set works. A single early bit naming the origin alone does not save even one reading in this enlarged problem.

## The object, currency and timing

Use the [LVII common panel](campaign57_commonlist.md). Place $x_i=8i+v_i$, $i=0,\ldots,7$, with offsets 1 and 2 at $(2,4)$ or $(3,5)$. In addition to both nominal placements keep all sixteen single-site shifts $\pm1$ per origin. For a noncrossing matching $M$ use the real reading
\[
 R_M(j)=16\prod_{(u,v)\in M}\sin\!\left(\pi j(x_u-x_v)/257\right),\qquad 1\le j\le128.
\]
We seek the response on all frequencies of **one** unknown placement and arbitrary signed real populations on its 14 matchings. On this limiting grid translating all eight sites is invisible. This normalization fixes the physical phase for each placement, including when total parity changes.

For a pair of placements the possible response differences form the sum of their two linear spaces. If its dimension is $k$, fewer than $k$ clean readings cannot distinguish all pairs, and full rank on this sum suffices. For $a$ reported erasures and $b$ substitutions put $D=a+2b$. It is necessary and sufficient to retain the required rank after every deletion of $D$ positions. Erase up to $a$ differing readings and split the remaining disagreements between two possible truths for necessity. Conversely unique consistency within $b$ corruptions gives the correct response.

A client asking for a coefficient **later** needs all possible coefficients recoverable, since identical transcripts must allow a correct answer to every index. At a known full-rank placement response recovery does this. The [eight rank-defective placements](campaign58_horizons.md#which-frequency-has-been-lost-and-where) remain defective even with 128 readings, two at rank 12 and six at rank 13. At the two nominal sites diagram 5 in the first and diagram 1 in the second coincide. Thus the response guarantee does not give a universal coefficient guarantee. The faulty reading, missing coefficient, unknown position and unknown diagram are distinct questions.

## A surviving low-order coefficient certifies every subset

Set $w=\exp(\pi i j/257)$ and
\[
 F_M(w)=\prod_{(u,v)\in M}(w^{x_u-x_v}-w^{x_v-x_u}).
\]
Since $i^4=1$, this is exactly $R_M(j)$. Obtain integer Laurent coefficients by taking the subset polynomial of [LVIII](fiftyeight/_horizons_freq.py), doubling its exponents and subtracting the total $s=\sum x_i$. The coefficients at opposite exponents agree. Every exponent has parity $s$. In the variable $v=w+w^{-1}-2$ these are integer polynomials, by the recurrence $C_0=2,C_1=v+2,C_j=(v+2)C_{j-1}-C_{j-2}$ for $w^j+w^{-j}$. Count the exponent-zero coefficient once. The common zero at $w=1$ has order at least four, so remove $v^2$.

For each of 595 unordered pairs with repetition, rational elimination on the Laurent coefficients gives $k$ independent columns and an upper bound $k$ on the response rank. Consider the first $k$ coefficient rows after division, modulo 257. Write $\zeta=e^{2\pi i/257}$, $w_j'=(-1)^j w=\zeta^{129j}$, $v_j=w'_j+1/w'_j-2$. The $v_j$ are distinct, nonzero and all vanish modulo $1-\zeta$, whose residue field has order 257 by evaluating the cyclotomic polynomial at 1. The original columns acquire the factor $(-1)^{js}$ under this replacement.

If the two totals have the same parity this sign is common on each row. When all frequencies have one parity the signs are common down each column regardless of the totals. In either case remove these known signs for the rank proof. The determinant on any $k$ frequencies, after the common factors $v_j^2$, is alternating. Divide by the Vandermonde product, obtaining an integer polynomial. Its constant term is exactly the determinant on the first $k$ coefficient rows. A nonzero residue proves a nonzero characteristic-zero evaluation for **any such frequencies**.

The proposed first-coefficient test failed in four cases. Each misses just the last coefficient, having pivots $0,\ldots,k-2,k$ instead. For these the Vandermonde quotient has constant term divisible by 257 and linear term a nonzero multiple modulo 257 of $\sum v_j$. Indeed the first correction replaces the final Vandermonde power $k-1$ by $k$, giving the first elementary symmetric function. Now
\[
 v_j=(1-\zeta)^2(129j)^2\bmod (1-\zeta)^3 .
\]
Since $257=\prod_{a=1}^{256}(1-\zeta^a)$, the constant term cannot disturb this coefficient. Hence $\sum j^2\ne0\bmod257$ suffices. In any $k+1$ rows some $k$-subset passes because the squares for $1\le j\le128$ are all distinct. These four misses are **sufficient-test** failures. They imply no actual vanishing.

| First origin, site, shift | Second origin, site, shift | $k$ |
|---|---|---:|
|$(2,4),2,-1$|$(3,5),4,-1$|23|
|$(2,4),3,-1$|$(2,4),6,-1$|25|
|$(3,5),0,-1$|same|14|
|$(3,5),0,+1$|$(3,5),1,-1$|23|

Both nominal origins separately and their joint 18-dimensional sum pass the first test. Thus every fourteen work at either nominal placement after disclosure and every eighteen with disclosure withheld. At the two-loss prices, this upgrades [the earlier construction](campaign59_spiralfield.md#twenty-before-disclosure) to a list-independent statement. It also recovers the original 14 plus spares 1,9 for every disclosed placement, by the square-sum check on the exceptional single placement.

## The global phase cannot be thrown away

For mixed total parity, separate a surviving $k$-subset into $u$ even and $k-u$ odd indices. Divide by **two** Vandermondes, one in each group. The constant term is the determinant of the stack of

* the first $u$ coefficient rows,
* the first $k-u$ coefficient rows multiplied in each column by $(-1)^s$.

This follows from multilinearity in the two groups. Only the nominal-versus-shifted pairs have different total parities. The calculation tests every split. All single-parity tests pass. Among the interior splits only eight have deficient constant term, always by one. Four have $k=26,u=13$, two have $k=28,u=14$, and two have $k=28,u=9$ or 19. For each fixed pair no adjacent split counts fail. Hence one additional row always suffices by deleting either an odd or an even row. The rational upper ranks therefore agree with the physical ranks in every case.

Pair rank 28 is attained, for example, on $(2,4)$ with either no shift or a shift of $-1$ at site 0. For the minimum two-loss price retain the original installed fourteen and extend to
\[
 (4,6,11,13,16,24,40,51,53,87,100,103,115,117,
 1,2,3,5,7,8,9,10,12,14,15,17,18,19,20,21).
\]
The 30 include 13 even indices. After any two losses, 11,12 or 13 evens remain, avoiding every bad split at 28. Any smaller pair rank has a spare. With arbitrary damage $D\le36$, choosing $28+D$ of one parity also works at the full undisclosed price. After deletion, compare all consistent response spaces. Their intersections need not identify the physical location.

## How many early names replace one frequency?

Let an early name be any **function of placement alone**. Install frequencies before that name is known and hear it by the decoding deadline. For $h$ clean remaining rows, join two placements if their sum rank exceeds $h$. Each name class must be independent. For $D=2$ the first $h+2$ entries of the displayed list suffice on every independent set. For ranks below $h$ use the spare argument. At $h=26,28$ the split checks pass on the surviving counts. At $h=14,23,25$ use the square test. Exactly three individual deletions need a further check, the loss of 40 and 1 at the exceptional single site, and that of 9 and 10 on both exceptional rank-23 pairs. The exact evaluation at $w=-195^{129}\pmod{1543}$ verifies the remaining minors. Here 195 has order 257 and the dropped sign is common for these pairs.

| Surviving rows $h$ |14|15|16|17|18|19|20|21|22|23|24|25|26|27|28|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Fewest names|33|33|30|29|24|20|14|12|10|9|7|5|4|3|1|

The lower certificates are cliques except at $h=24$. There pin the six-clique to separate names up to permutation, select a remaining vertex with most distinct assigned neighbour colours, and try every unused legal colour, with only the first unseen new name allowed. This exhausts the failed six-colouring and finds seven in 41 combined recursion visits. The same search supplies a legal assignment in every column. For $D=0,1$ remove two or one of the proposed rows in advance. The rank lower bound is unchanged. No promise about a **bit string depending on the population** is used.

Disclosing only the origin, the shifted site alone, the signed step alone, or the origin together with just one of these, still leaves a rank-28 pair. The site and signed step together reduce the largest pair rank to 27. Full disclosure reduces it to 14. The arbitrary three-name scheme at 27 therefore does better than one origin bit and uses fewer names than complete displacement labelling.

## Exact uniqueness and numerical loss

The original common fourteen have approximate nominal condition numbers 20.46 and 18.27. The same lists on the shifted full-rank placements reach about 2,425. The first consecutive fourteen can be effectively singular in binary64 even where the low jets certify exact uniqueness. For a pair take $U$ with orthonormal columns spanning its response image on 128 rows. On an installation $I$ of 30 indices use a complete QR factorization $U_I=QR$ and let $V$ be the complement of the first $k$ columns of $Q$. For losses $E$ of two indices,
\[
 \sigma_{\min}(U_{I\setminus E})
 \ \ge\ \sigma_{\min}(U_I)\,\sigma_{\min}(V_E).
\]
Indeed the retained orthonormal factor has squared minimum $1-\|Q_{E,1:k}\|^2=\lambda_{\min}(V_EV_E^\top)$. This estimates all 435 losses at every one of the 595 pairs without repeated large inversions.

Keep 13 even and 17 odd rows. Extend a given start one frequency at a time, maximizing distance from the already installed indices and boundaries 0 and 129, smaller first on ties. The following are **floating-point diagnostics**, including a direct second calculation at the limiting case of the estimated bound.

| Preinstalled | Smallest estimated lower bound | Direct value there | Limiting lost rows |
|---|---:|---:|---|
|None|$2.85\,10^{-12}$|$1.73\,10^{-10}$|121,51|
|Original 14|$2.52\,10^{-10}$|$2.59\,10^{-9}$|11,87|
|Original 20|$3.96\,10^{-21}$|$1.60\,10^{-16}$|53,70|

Differences near working precision have no reliable relative digits. Even the most promising displayed design can have substantial noise amplification. The integer rank certificate does not depend on these estimates. The follow-up below tests a rigorous margin for the extension preserving the trained fourteen. The [four-window problem](campaign60_instruments_windows.md) returns a design question. When separate early actions are permitted, which joint disclosure classes can actually share one installed reader?


## A certified physical noise margin

After seeing the conditioning estimates, freeze the **spread extension of the original fourteen** alone. Any pair of the 34 placements and any two missing readings on those 30 have
\[
           \|F_{\rm kept}\|_2 \ \ge\ 2^{-45}\|F_{\rm all}\|_2
\]
for every difference of signed responses. This covers $595\cdot435$ comparisons. With either two known erasures or one arbitrarily bad reading and additive errors at most $2^{-64}$ elsewhere, any two consistent responses have full Euclidean distance less than $2^{-15}$. Indeed they differ by at most $2\cdot2^{-64}$ on at least 28 common good rows. This is a conservative absolute tolerance. The [certificate](../artifacts/campaign60/instruments_margin.json) is deliberately weaker than the numerical estimates.

Take the same exact basis of $k$ columns for a pair. Let $B$ be the true $30\times k$ response matrix, $E$ the two missing positions and $J$ the 28 retained ones. The full 128-row extension has operator norm bounded by its Frobenius norm, at most $16\sqrt{128k}<1024$. The [preparation](sixty/instruments_margin.py) proposes a rectangular left inverse $R$ and complement $V$ of size $30\times(30-k)$ by floating SVD. Round both to dyadic numbers. Only the following [integer inequalities](sixty/instruments_margin.cpp) are needed, with $h,q$ depending on the placement pair alone.
\[
 \|R\|_F\le2^h,\quad \|I-RB\|_F\le1/2,\quad
 \|V\|_F\le5,\quad \|V^\top B\|_F\le 2^{-h-q-2},\quad
 \|V_E^\top y\|_2\ge2^{-q}\|y\|_2 .
\]
For the last test in each row pair choose the two columns with largest absolute determinant. Any two-by-two matrix has minimum singular value at least its absolute determinant divided by its Frobenius norm. Bound the latter by twice the largest absolute entry of the two rows. In particular this test needs no orthogonality of the rounded $V$.

Now $\|Bx\|\ge2^{-h-1}\|x\|$. Also
\[
  2^{-q} \|B_E x\|\le
  2^{-h-q-2}\|x\|+5\|B_J x\|.
\]
Using $\|B_E x\|\ge\|Bx\|-\|B_J x\|$ yields
$\|B_Jx\|\ge 2^{-h-q-2}\|x\|/(5+2^{-q})$. Thus $h+q+15$ suffices for the stated ratio exponent. The largest certified value was 45 at the first nominal placement against the second shifted $+1$ at site 3.

**Real values enclosed by integers.** Use Machin's identity with 22 alternating terms for $\arctan(1/5)$ and seven for $\arctan(1/239)$. The next partial sums bound the error in $\pi$ by $2^{-80}$. For $0\le j\le128$ floor $j\pi/257$ with this approximation to 80 binary places. Twice the cosine of the resulting argument uses the even Taylor terms through degree 30 in exact rational arithmetic. The argument and remainder errors together are bounded by $4\cdot 2^{-80}+2^{33}/32!<2^{-55}$. After flooring to 55 binary places the total error is less than two last units. Reflect and change sign for the other residues. The absolute Laurent coefficient sum used with these cosines is at most 16 per column. Hence every entry of $B$ has enclosure radius $32\cdot 2^{-55}$.

The integer checker uses $28$ fractional bits for $R$ and $53$ for $V$. It bounds each entry of the two residual products with that enclosure and the explicit size caps $\max |R_{ij}|\le256$ and $\max |V_{ij}|\le1$. For $I-RB$ the cap per entry is $1/64$. For the other product the factor 30 bounds the square root of the number of entries. With $B$ bounded by 32 on the grid, integer accumulations and the factor 30 remain below $2^{124}$. All arithmetic in the check fits signed 128-bit integers. Variation in an SVD proposal cannot authorize a failed residual check. The original twenty carried forward have no comparable certificate here.
