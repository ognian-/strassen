# Can an actual braid erase the difference?

[Moving walks](campaign54_punctures.md) · [Earlier marked readings](campaign54_meridians.md) · [Boundary computation](fiftyfive/peripheral.py) · [Word certificates](../artifacts/campaign55/peripheral.json) · [Cut erasures](fiftyfive/lostcut.py) · [Damage census](../artifacts/campaign55/lostcut.json) · [Checks](../test_composition55_peripheral.py)

Among the 1,680 directed nine-step walks there are 972 pairs agreeing on every directed edge count. Exactly 438 still differ as unbased spatial loops. **With all 54 punctures labelled, an independent pure braid on one side erases exactly 90 of those 438 distinctions.** All 90 can be realized by a motion supported around the same four-cell configuration up to an affine change of coordinates. A parity reading protects the other 348. Consequently identifying pure braids matters even after the starting mark is gone.

## The boundary test with a factorization

Choose a disk boundary base point with meridians $x_1,\ldots,x_k$ in boundary order, $P=x_1\cdots x_k$. A proposed change sends the ordered letters to conjugates of distinct positive letters. It comes from an actual disk braid exactly when their product reduces to $P$. For a pure braid also require the central letters in their original order. This is the classical [Artin characterization as stated by Suciu and Wang, §7](https://arxiv.org/pdf/1905.10355#page=14). Our positive adjacent action $(x,y)\mapsto(xyx^{-1},x)$ chooses the inverse convention to the one there. Here is a direct constructive verification that also tests proposed tuples before assuming invertibility.

Write each reduced image as $g_i a_i g_i^{-1}$. In the product first reduce each $g_i^{-1}g_{i+1}$. A central letter can cancel on the right only if $g_{i+1}=g_i a_i^{-1}u$ as reduced words. The positive adjacent action then gives a shorter conjugator $g_i u$ for the next image. A cancellation on the left of the next letter instead needs $g_i=g_{i+1}a_{i+1}u$ and the inverse adjacent action shortens the first. Without either event the product is reduced since consecutive uncovered central letters are positive. Its length $k$ forces all conjugators empty and the boundary fixes the resulting order. Each action preserves the product. Undoing this strictly decreasing calculation factors the input. The code replays on all the generators.

With an unmarked *boundary path* first allow simultaneous conjugation of the tuple, so it suffices to check cyclic conjugacy of its product with $P$ and apply the restoring conjugator. With one erased **image** and the based boundary known, multiply by the inverse of the surviving prefix on the left and the inverse of the suffix on the right. This gives the only possible filling. Test its central letter as before. This operation is distinct from losing an observation cut in a parity word.

A finite jet condition alone is insufficient. Conjugate only $x_1$ by a nontrivial nested commutator on $x_2,x_3$ of depth $d$. For example start at $x_3$ and repeatedly commute with $x_2$. Each new word remains nontrivial by the reduced-word centralizer of a free generator. It has Magnus series one through degree $d-1$ since commutation adds orders. The changed generators agree with identity through degree $d$, but the boundary fails by cancelling the unchanged suffix. The change is invertible since it fixes the conjugator.

## Four crossings on the power pair

Use the [LIV hand calculation](campaign54_punctures.md#a-hand-calculation-for-the-pair-with-identical-fourier-power). In the clockwise boundary order $l,r,m,b$ the product $P=lrmb$ is precisely the outer circuit $ABCDEF A$ on collapsing the stated spanning tree. The first and last words in
\[
 X=lrmbm^{-1}\ \longrightarrow\ Z=lrb\
 \longrightarrow\ Y=lm^{-1}rmb
\]
are the two power partners. Simultaneously conjugating $r,b$ by $m^{-1}$ and leaving the other two fixed gives the correct image of $X$, but changes $P$ to $lm^{-1}rmbm$. It fails the boundary test. Instead the two arrows are $\sigma_3^{-2}$ followed by $\sigma_2^{-2}$, in chronological order. Each is a full turn. This also follows directly by substituting the inverse adjacent images $(y,y^{-1}xy)$.

In these four meridians the shortest pure adjacent word has length four even for a free target. A pure word has even length. Exhausting lengths zero, two and four gives no shorter hit, one based optimum and four free ones. This comparison fixes the ordered cut basis for charging adjacent crossings. The [six-puncture collision](campaign54_twists.md) is a separate calibration. The panel factors every old crossing certificate by the boundary algorithm, verifies the restored action, rejects the independent five-conjugation substitution, and replays the marked difference six on the pure certificate with both point positions and both stabilization signs.

## Why these are all the free collisions

Use the full ray alphabet in the [LIV pilot](campaign54_punctures.md#ordered-crossings-and-the-first-visible-degree). Write $s$ for signed windings and $K$ for the sum of exterior products of ordered signed crossings. For a common $s$ the difference of two $K$ arrays is even since its parity is determined by the individual letter counts modulo two. Write $D=(K-K')/2$.

* On a based word, conjugating letter $i$ by $j$ contributes $s_i e_j\wedge e_i$ in these half units. Arbitrary elementary independent conjugations can change pair $ij$ by precisely the multiples of $\gcd(s_i,s_j)$.
* The two conjugations in a full turn instead give multiples of $s_i-s_j$. These are exact independent tests in the quadratic array. In a pure adjacent sequence the two crossing orders of a given pair occur equally often. Restoring the names therefore gives an integral number of the symmetric changes as in [LIV](campaign54_twists.md#a-shortest-collision). Conversely transporting an adjacent turn to that pair realizes one unit.
* Freeing the starting mark also allows adding $u\wedge s$ from conjugating the whole word.

Every one of the 972 based differences can be matched on this array by independent changes. Only 132 pass the pure test, including 48 whose unbased loops were distinct. This is a quadratic classification for based loops. For the free comparison the following two-sided test answers the actual word question.

In each of the 438 free comparisons there are three nonzero winding coordinates $i,j,k$, all of magnitude one. On them
\[
             s_iD_{jk}-s_jD_{ik}+s_kD_{ij}\pmod 2
\]
is unchanged by a pure braid on either side since all three pair differences are even. The start also cancels since $s\wedge u\wedge s=0$. The panel finds absolute value one before reduction in 348 cases.

The other 90 comparisons lie on just twelve directed supports. For each, the checker finds a bijection of vertices with the displayed triangle graph preserving its directed edges and all three side midpoints. The actual three corners are noncollinear, so this is an affine identification. Its four unit triangles contain precisely the four relevant marked points. Use a slightly enlarged disk avoiding the other points. In this basis every cyclic word reduces to one of $X,Z,Y$ up to conjugacy. The ledger gives the actual adjacent turns joining each pair. A reflected chart reverses the sense of turns but preserves the existence of the supported pure braid. Thus the vanishing parity test is sufficient here by construction. The general product test acts on a specified tuple, while this free-loop classification allows the braid realizing the image to vary.

## Losing a cut in a different observation

Use the [incoming profiles](campaign54_roots.md#observations-and-targets) with public length $n$ and weight $s$. For $s\ge2$ write $g_i$ for the gap across cut $i$, $Q=\sum g_i$, $R_i=Q+n^2-2ng_i$. Use the individual invariant gap or, for the clean displacements, $R_i$. A lower single-stem reading $G_i$ gives zero on a zero and otherwise $n-g_i+g_{i+1}$. Erased dates are known. Allow buying the mark at a surviving date after learning the other answers.

**One or two losses.** A nonconstant profile needs no further mark after one loss, at most one after two. The identities $\sum 1/g_i=s$ and $d\mid\#\{i:g_i=d\}$ follow by grouping the gaps between consecutive occupied dates. With two missing entries the numbers missing at each $d\ge3$ are forced by divisibility. The total and reciprocal sum fix the remaining counts of ones and twos. This determines the missing multiset, hence $Q$. Conversely if the surviving $R$ agree, the surviving $g$ can differ only by a uniform integer $h$. For $k$ erasures the missing differences then sum to $(n+k)h$. If $h>0$ the reciprocal sum forces some missing difference negative, leaving at most one other difference, strictly below $n$. Exchange the profiles to rule out $h<0$. Thus either surviving array gives the same classes.

A nonconstant indexed profile determines the word. Start at a change and split each run of $d$ into successive lengths $d$ ending at the occupied sites. Only two possible orders of the missing pair remain. If both work, choose a differing missing date immediately following a surviving date $i$. At least one completion changes gap there, so has an occupied $i$. The other either has a zero there or gives a different positive $G_i$. This is an actual paid one-stem separation.

For a constant gap $d=n/s$ the ambiguity is the $d$ possible phases, reduced in the incoming model to classes of size at most $\lceil d/(2\cdot3^{s-1})\rceil$. Given a class of size $c$, a surviving mark tests one candidate. At most one phase can have all its occupied positions erased when $s\ge2$ and $k\le2$. Thus exactly $c-1$ tests suffice and are necessary in the worst case, leaving any untestable phase for last. One mark suffices exactly for $c\le2$. The empty word is known. A singleton uses the LIV extra endpoint, and two erased singleton candidates in the same class cannot be separated by any surviving mark.

**Sharpness even on a common endpoint.** Take $n\ge14$, weight two, and place consecutive ones ending at 1, 7 or 13 with zero-based dates. Their only exceptional gap is one at that end. All have $B(w)\equiv5\pmod9$ since the ending dates differ by six. Thus every positive endpoint satisfying $2^n y\equiv5\bmod9$ works for all three. At fourteen take $y=8$ and the tests reconstruct the three starts and their actual paths. Erase those three dates. Both arrays agree and each surviving mark tests at most one candidate. Two marks are necessary and sufficient on this family. Restrict instead to endings 1 and 7 and erase those two dates to force the one mark above. At length twelve the exhaustive nonconstant census has 7,626 two-member classes over the pairs of erased sites, including 193 still tied on incoming residue. It finds twelve classes with just one useful surviving mark.

These conclusions concern erasures at known addresses. For example, compact away the exceptional date of each consecutive pair ending at $1,7,13,\ldots<n$ without revealing its address. Every surviving gap equals $n-1$, with the same displacement. On the compact list only the surviving predecessor has a positive mark, so even adaptive service needs one fewer marks than candidates in this family. Retaining addresses can be more valuable than increasing precision.
