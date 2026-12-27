# Campaign LV · One coordinate space under changing orders

[Hypotheses and earlier bounds](campaign54_lifts.md) · [Prediction](fiftyfive/interlock.md) · [Checker](fiftyfive/coflags.py) · [Integer certificates](../artifacts/campaign55/coflags.json) · [Program controls](../test_composition55_coflags.py) · [Quartic continuation](campaign55_offaxis.md)

Use the signed polynomial identity problem with fixed $k$. A program must give all fourteen readings after substituting its ordered definitions, on every input. Signed rational coordinates are allowed for lower bounds. The known upper bounds retain their own nonnegativity conditions. The [translated slices](campaign54_lifts.md) and [degree-five construction](campaign53_atlas.md#why-degree-five-needs-exactly-three-extra-coordinates) remain in force. The tests below use algebraic projections of these identities with no search for inputs.

## Three degree-nine quadratic leaders are impossible

Suppose nine quadratic auxiliaries suffice. Use the twelve-axis projection and the eight compulsory reading terms of [LIV](campaign54_lifts.md#a-nine-coordinate-quadratic-program-would-have-small-substituted-degrees). Write words in alphabetical spelling. Among nonlinear coordinate pivots under total degree with lexicographic priority `udynptsblera`, none of
$$
      a^3r^2y^4,\quad a^2u^4y^3,\quad d^2u^7
$$
can occur. The proof does not reduce the overall degree bound of nine.

Here a pivot is a leading exponent of the coordinate span modulo affine functions. Under the assumed budget its dimension must be nine, since any dependence would eliminate a definition at linear cost in the formal variables and contradict the eight-coordinate exclusion. Along an ordered installation the pivot set of each prefix is contained in the next. Subtracting older coordinates to echelonize the new one preserves its definability. Expanding linear terms recursively after affine removal expresses each new coordinate and nonlinear reading as a linear combination of **pair products** of the inputs and earlier coordinates.

### A necessary transition test

Call the initial order $O$. The transitions use the following weights, chosen retrospectively to price the pure quadratic terms on $p,s,t$. Break ties by the original lex priority. For the middle row use total degree before the lex tie in $B$.

| Pivot $v$ | Start $A$ | End $B$ |
| --- | --- | --- |
| $a^3r^2y^4$ | All 1000 except $r$ at 1003 | Same with $p,s,t$ at 3002 |
| $a^2u^4y^3$ | $O$ | All 100 except $p$ at 299 and $s,t$ at 302 |
| $d^2u^7$ | $O$ | All 1000 except $u$ at 1003 and $p,s,t$ at 3008 |

On all words needed here use integer scores as in the checker, appending counts in radix 32. The scores are additive and separate distinct words in the degree range, including products. Interpolate the scores linearly. The eight compulsory reading terms lead at both ends, hence throughout. Every positive interpolating weight gives the same [volume ceiling](campaign53_atlas.md#integer-certificate-of-the-volume-tests) for its coordinate pivots.

For each of the three named degree-nine pivots $v$, enumerate every possible nine-set in order $O$ by the LIV integer volume, product cancellation and installation filters. A missing leader must fall from a repeated larger product. Its contributing factors must be able to carry its split word, and distinct missing leaders need distinct spare products. The search tries a last installed pivot recursively, accepting any possible order. Among candidates with at least eight volume-compatible neighbors **none** of the possible neighbors of $v$ contains $p,s,t$. All surviving sets consist of $v$ and eight words of degrees at most six.

For the first row $A$ slightly favors $r$. No degree-nine word below $v$ in $O$ but above it in $A$ has eight possible neighbors. Thus $v$ still leads somewhere. Indeed the largest pivot is the largest term present anywhere in the whole space, so a change of largest term would have to be one of these words. For this row allow all eight-subsets of its nine possible neighbors for the other pivots in $A$. For the other rows $A=O$.

In the transition from $A$ to $B$ if the pivot set ever changes, the first change introduces at least one special-letter word, since the ordering on all other words stays fixed. It therefore loses $v$. At this first crossing, the departing and entering words can be matched at equal interpolated score. To see this, row reduce the original coordinate coefficients on the old pivot columns so these columns are an identity. A nonzero entry in a row lies in a column no higher than its pivot under $A$. The new pivot columns form another nonsingular minor. A determinant term pairs its columns with the old rows. Both pivot bases maximize the total score at the crossing by greedy elimination in decreasing score. Since every row comparison still holds just before the crossing, every matched comparison is equality there. This also handles simultaneous changes. Each common pivot column stays paired to itself.

If $v$ is paired with $w$, set $a=A(v)-A(w)>0$, $b=B(w)-B(v)>0$. Every other pair $q,z$ must satisfy
$$
 (A(q)-A(z))b=(B(z)-B(q))a,\qquad A(q)\ge A(z).
$$
The code checks every such $w$ with at least eight neighbors and original LIV weight at most ten (the LIV proof excludes higher weights even as terms), every old set and all possible matches compatible with $w$. In each trial at least one old row has no possible match. Thus the original pivots persist to $B$.

| $v$ | Initial candidates for eight other slots | Complete sets after original filters | Possible individual replacements for $v$ | Sets with a simultaneous transition | Sets surviving the next test |
| --- | ---: | ---: | ---: | ---: | ---: |
| $a^3r^2y^4$ | 9 | 5 | 14 | 0 | 0 |
| $a^2u^4y^3$ | 11 | 6 | 19 | 0 | 0 |
| $d^2u^7$ | 10 | 10 | 21 | 0 | 0 |

### Reading the two missing cubics

Use an echelon basis for $B$, removing affine parts. Consider the first and third rows. The high pivot weights are respectively 9006 and 9021. The other coordinates have weights at most 6003 and 6012 respectively, strictly below two special letters. Hence every other coordinate vanishes on the restriction to $p,s,t$. To get either cubic $-sp^2,-tp^2$ on the restriction from pair products, the high coordinate has to be multiplied by a special input. Those product weights are 12008 and 12029. They exceed twice the corresponding low cap and the weights of the targets. No product of two low factors can interfere there. Among products involving the high coordinate the leaders are all distinct, since the partners have distinct leaders. Taking the largest such nonzero product shows that none of the required high times special terms can participate.

For the middle row the only possible nonlinear term in a low coordinate on that restriction is $p^2$, at weight 598. Every pair product supplying one of the two cubic terms must therefore involve the high coordinate or a weight-600 coordinate multiplied by $s$ or $t$. All have leading weight strictly greater than 900. Yet both target readings have weight 900. The coefficient vectors on the products above the threshold must cancel down, with two independent cubic projections. This space of cancellations has dimension at most the number of excess copies of leading words above the threshold, since one product per distinct leading word is independent modulo weight at most 900. Across all six sets there is just **one** excess copy each, the word $a^2u^4y^4$. To count these, inspect all input and coordinate pairs of ordinary leader length above nine. The additional products of weight above 900 are degree-six coordinates times special letters, with no collisions. This proves the final exclusion. The verifier retains the higher repetition counts for the other two rows as controls. Counting only coordinate-coordinate products would incorrectly discard some repeated leaders.

## The cubic gap

Suppose four cubic auxiliaries suffice. On the [seven-axis projection](campaign53_atlas.md#integer-certificate-of-the-volume-tests) for the five readings 5, 6, 7, 9 and 11, four independent nonlinear coordinates are necessary by LIII. Every substituted coordinate has degree at most **15**, improved from 81 by the following finite proof. This bound also applies before projection. An omitted variable can be an arbitrary linear form in the seven, without changing these five leaders. The omitted $n$ in 11 enters below $dy$ and the remaining substitutions affect lower terms only. If a highest homogeneous part is nonzero, some such rational specialization preserves it, by polynomial identity on the dense choices with one retained input nonzero.

Use the same exact placing triangulation scaled by three. The volume ceiling in scaled coordinates is $3^{7+4}$. A single added point for a word $v$ has coordinates three times its exponent vector. In the search for an exponent of given length, on each facet lower bound the contribution of the remaining letters by their count times the smallest eligible entry of that facet normal. This permits negative entries. Summing the resulting lower bounds over the simplices gives a safe pruning test. Of 9,575 possible words in degrees two to 81 just four have degree 16 and none is higher. None of the four can coexist with a pivot of degree two or three. The first nonlinear definition must supply just such a pivot.

At degree 15 a total of 45 top candidates remain. Nine can coexist with some first pivot. Insert a first pivot, a second of degree at most three times the first, and one remaining pivot, checking the same volume at every stage. A degree-15 pivot cannot be installed first or second. Allow it in either remaining position. This gives 157 sets. Under the two graded priorities `udynptsblera` and `yudnptsblera` test every installation permutation, retaining the spare-product test on every prefix, now including all unordered pairs and triples. One obtains 61 and 66 ordered flags respectively.

A single sequence of definitions must realize both flags. At each prefix, remove common pivot columns. Compare the remaining lists sorted in the first order. Every first-order pivot must dominate its corresponding second-order one, by greedy elimination or the nonsingular-minor argument above. Reverse roles under the second order. This leaves 64 pairs. This is stronger than testing the final spans only. The dimension in every degree at every prefix agrees as a consequence.

There is one more obstruction. If the other three pivots have degree at most five, let $V$ denote the actual high coordinate in an installation basis echelonized on successive prefixes. In any later cubic definition or final reading the coefficients on $1,V,V^2,V^3$ evaluate to polynomials of degrees at most $15,10,5,0$. The highest power present cannot be three or two by degree separation. The coefficient of $V$ must be constant, or its product would have degree greater than 15. Substitute the cubic definition of $V$ in these constant terms. This removes $V$ without raising any formal degree, contradicting the three-coordinate lower bound. After this test 44 compatible pairs remain, recorded individually. The four possible degree-15 leaders are $u^{12}y^3,u^{11}y^4,au^{11}y^3,au^{10}y^4$. None is a construction.

The control reduces actual fifteen-coordinate quadratic, six-coordinate cubic and four-coordinate quartic programs by prefix and verifies the greedy compatibility tests and signed readings. The smaller budget questions stay open. A promising next step is to enforce coefficient identities at the first simultaneous transition, using the common minor to tell which reversals can occur together. The same issue arises in the [ordered execution](campaign55_orderbank.md) problem. Independent minima do not certify a single common decision.
