# Must replacement preserve a whole visit?

[LXII word experiment](campaign62_atc_context.md#4-a-cost-preserving-replacement-and-nine-tests-that-forbid-it) · [Guards](sixtythree/guards.py) · [Every minor](../artifacts/campaign63/guards.json) · [Physical products](sixtythree/gallery.py) · [Prices and knot probes](../artifacts/campaign63/gallery.json)

## Only primitive returns can be read

Keep the free marked reduced words on the two historical matrices $g,h$ from LXII. Capital letters denote inverses. A reading requires a cyclically reduced return and supplies absolute trace. Now **ban every proper power**, with unavailable readings reported as missing. For a nonempty reduced input with known end letters buy one guard on the right, a five-letter core, and one guard closing on the left. The two guards must be common to the whole panel. They always exist, avoiding at most two letters apiece. Thus every attempted probe costs seven appended letters, even when it fails. The following eleven cores suffice.

`gHHGh gHggh gHghh ggHGh gghGh gghhh ghGGh ghGhh ghhGh ghhgh ghhhh`

**At most one probe is a proper power.** For two different cores the two cyclic strings of length $m\ge8$ agree on $m-3$ consecutive letters. If both were proper powers their periods $a,b$ would be proper divisors. For $m\ge9$ one has $a+b-\gcd(a,b)\le 2m/3$. Indeed either both are at most a third, or one is half. In the latter case the only other denominators below six are 2, 3, 4 and 5, which give ratios $1/2,2/3,1/2,3/5$ respectively. At eight the periods are nested and the bound of four suffices.

On an overlap of length at least $a+b-d$ with $d=\gcd(a,b)$, the $b$-steps starting in the first $a-d$ places identify residues modulo $a$ within every class modulo $d$. These are cycles of adding $b$ with one edge omitted per class. So the first periodic string is $d$-periodic. The overlap also contains all $b$ residues, forcing the second string to coincide everywhere. This contradicts the cores.

Squaring the measured trace and subtracting one gives the trace of the symmetric square. Every nine of the eleven core matrices in that representation form a basis, by all 55 determinant residues modulo 1009 in the archive. Common guards act invertibly. Nondegeneracy of matrix trace pairing recovers the subject's symmetric square, hence the matrix up to sign and the original reduced word by projective freeness. Thus even a further erasure is harmless. Alternatively, with all eleven readings legal one incorrect scalar can be corrected since two candidate answers must agree on at least nine. We do not infer simultaneous tolerance of one erasure and one error from this argument.

## Returning the test to knots

Use $A,B$ of the integral [braid representation](campaign26.md), letters $g=A^2,h=B^2$ and their inverses. In the pure alphabet use the very same two guards, before and after each of

`ggggh ggghh gghgh gghGh gghhh ghGhh`.

Append $BA$. The permutation is now a three-cycle. Read the knot determinant, then a second determinant with the central full twist also appended. The two outputs are $D_-=|2-\operatorname{tr}R|$ and $D_+=|2+\operatorname{tr}R|$ because the twist acts as $-I$. They give the signed trace $(D_+^2-D_-^2)/8$. These are two genuine closures per reading, with **16 and 22** additional ordinary braid letters each counting both pure guards. Every four core matrices span, certified by the 15 nonzero residues in the second archive. The guard factors and $BA$ again preserve span. Four complete pairs suffice. Six pairs allow two missing pairs or a wrong pair. There is no primitive condition in this second experiment.

The projective action of these two shears is already free on the reduced two-generator subgroup. Every nonzero power of $g$ takes $|x|<|y|$ strictly across to $|x|>|y|$, and every nonzero power of $h$ does the reverse. For a reduced syllable word starting and ending on the same generator, apply the opposite open cone. For different ends conjugate by a power of its first generator avoiding cancellation there. This also proves the same-ends case suffices. Outside the subgroup the panel recovers a matrix and cannot see even central powers. The extra twist purchases linear trace readings where the first experiment used quadratic ones.

## Returning the guards to the seven purchases

Use the LIX [Cartan gallery](campaign59_gocstep.md) with $s=(-1,1\,;\,0,1)$, $t=(1,0\,;\,1,-1)$ in row order. Start with the seven actual Strassen forms on $A,B$. At every step update $V$ by the named right reflection. Supply all seven products on $AV^{-1},VB$ and retain their rational linear span. This requires the rank increment in fresh products, since each multiplication adds at most one dimension and an independent sublist from the actual forms realizes it. The identity of the assembled answer is checked on every pair of matrix units. Charge each step including both guards, with no free simplification of repeated reflections.

| Surrounding guards | $sts$ inside | $tst$ inside | First differing prefix |
|---|---:|---:|---:|
| $s,s$ | 5 | 6 | 2 |
| $s,t$ | 6 | 6 | 2 |
| $t,s$ | 6 | 6 | 2 |
| $t,t$ | 6 | 5 | 2 |

These are new multiplications in addition to five charged moves. For $s,s$ the prefix increments are $(2,0,2,1,0)$ and $(2,2,1,1,0)$. For opposite guards the last step restores equality in price, leaving the discrepancy at the earlier deadline. **Losing any one of the seven initially stored forms adds exactly one to every total**, leaving the table of preferences intact. The saved pivot lists realize each bill. In reverse a budget of five fresh multiplications and equal but undisclosed guards forces one bit by the choice of the inside word. With any initial erasure use budget six. Both words give exactly the same endpoint matrix. The context changes the sign of a strict preference even when the response to erasure is constant.

In the separate recursive unshared tariff experiment, tie the leaf prices at $M=14A$. Both child routines then cost $116A$. The next block addition costs $4A$, so a parent now saves $60A$ by using the seven. Thus substitution by an equal-price formula at one scale needs a new check even before there is retention.

## Which depths lower growth?

With only the additive observer replace the larger of `ggghh` and `gghgh` by the smaller. They have equal endpoints and the same three readings. Replacements at any prescribed starts preserve legality and terminate by lexicographic descent. If even starts are legal, pack six-letter blocks with one connector followed by the forbidden core at an allowed start, discarding bounded end effects. Of $3^6$ continuations at least two are forbidden regardless of the previous letter. Hence the upper exponential rate is at most $\log(727)/6<\log3$ for the equivalence generated by these substitutions, also for the unrestricted rule. More generally a positive lower density of legal starts suffices by greedy disjoint packing.

Conversely, if only $o(n)$ starts are allowed, they touch $o(n)$ coordinates even after arbitrary substitution sequences because lengths are fixed. Every class then has size at most $4^{o(n)}$, so the rate is $\log3$. Under the primitive guarded observer there is no replacement of distinct equal-end reduced words. The knot experiment illustrates another way for additive agreement to fail in a surrounding word. The charged gallery shows why endpoint equality alone cannot predict a drop for a retained-product observer. Finally under the full bilateral difference map $y_i=x_{i+1}-x_i$ modulo $b$, every output has $b$ lifts but the full shifts have the same entropy and periodic counts. A constant unit output has only lifts with period $b$. Growth equality gives no primitive lifting theorem.
