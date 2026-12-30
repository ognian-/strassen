# One comparison buys three decisions

[Try the two geometries](context/driver/disclosure.html) · [Inverse theorem](campaign57_flatmenus.md) · [Fixed question](fiftyseven/contextdate.md) · [Rotation proof](context/driver/pappus.md) · [Census](../artifacts/campaign57/contextdate.json) · [Early messages](../artifacts/campaign57/notices.json) · [Implementation](fiftyseven/contextdate.py) · [Cover proof by enumeration](fiftyseven/_notices.py)

The [physical walk](campaign57_crossing.md) asks how long a task can stay hidden. Here we can specify *exactly which part of the task to reveal*. Even when every choice of vulnerable sites is possible, the sign of a single difference of two counts suffices for three optimal purchases. The fourth needs at least three distinguishable messages.

## Fix the allowed products first

Use the nine real rotation sites $a$ through $i$ and their $D,E$ components in the linked proof. Columns $adg,beh,cfi$ are the three radii. Keep the two installed scalar products $(D,E),(iD,E)$ at **every** site. A helper purchase adds a single product $(qD,E)$ here. No repeats, rearrangement of the sites or replacements are allowed. A site set $S$ specifies where one erasure may occur. The installer learns $S$ by completion. The decoder learns the actual erased address and must deliver all rotations including the case of no loss. The cost is 18 plus the number of helpers. A disclosure date counts irrevocable helper purchases.

The pilot used $q=-1$. Lose the middle product at a protected helper and the two surviving $D$ directions lie on one real line. No other site can supply the missing coordinate since the nine $D$ matrices are complex independent. In fact no nonempty $S$ is possible at this phase. **The ordinary helper matroid misses this obstruction completely.**

Instead set $q=(-3+4i)/5$. Multiply the two local complex linear forms by $1+2i$ and $1-2i$, respectively, dividing the resulting scalar product by five. Each surviving pair now projects onto two independent real directions. Any three distinct phases on the unit circle are affinely independent. Thus a full triple supplies a pure $E$, and a pair supplies none. By independent $D$ coordinates, the installed products can cancel arbitrary nuisance terms precisely when the intact triples span the entire six-dimensional $E$ space. Necessity follows also by dimension. The projection onto $E$ always has rank six while a successful kernel there has dimension eighteen.

Let $H$ be the helper set, $P$ the committed prefix as a set, and $\mathcal L$ the nine Pappus triples in the proof. Then
\[
 P\cup S\subseteq H,\qquad
 r_E(H)=6,\qquad r_E(H\setminus\{j\})=6\quad(j\in S).
\]
The two surviving products assumption is necessary separately at every site in $S$. This criterion proves sufficiency for every choice of erased phase. The [expanded calculation](fiftyseven/contextdate.py) checks all 36 seven-helper installations, 25 deletions apiece and both phase rules in 36 real monomial coordinates specialized at 349. The real argument does not infer a real rank defect from a modular one.

## The exact price from a complement

Write $C=(P\cup S)^c$. If $S$ is empty try six helpers first. This succeeds iff $C$ contains a triple outside $\mathcal L$. Otherwise seven helpers work iff some pair $u,v$ in $C$ satisfies
\[
     \{u,v,j\}\notin\mathcal L\quad\text{for all }j\in S .
\]
Failing that, use eight for $C$ nonempty and nine for $C$ empty. These tests are exhaustive by taking the complement of $H$. A pair at the same radius lies on no exceptional line. Every pair at different radii lies on exactly one. This is the geometric information needed by the rule.

First disclose $s=|S|$ for free. Minimize over a *single* prefix, allowing a different completion after each announcement and matching each individual advance price. The [full table](../artifacts/campaign57/contextdate.json) also minimizes the worst excess at **every** date, including counts and a witness.

| $s$ | Advance prices in helpers with multiplicities | Last free date | Number of best prefix sets there | Example |
|---:|---|---:|---:|---|
|0|6 × 1|6|75|abcdeg|
|1|7 × 9|6|75|abcdeg|
|2|7 × 36|5|72|abcdg|
|3|7 × 84|4|18|abdg|
|4|7 × 126|3|3|adg|
|5|7 × 126|0|1|empty|
|6|7 × 66, 8 × 18|0|1|empty|
|7|7 × 9, 8 × 27|0|1|empty|
|8|8 × 9|0|1|empty|
|9|9 × 1|9|1|all|

Both short forecasts held. Simple subtraction breaks first at five. For $S=bcdhi$, omitting $a,g$ works. Buy $a$ first and only $e,f,g$ remain available for omission. Their three pairs complete lines at $d,c,b$ respectively, all protected. Price rises from seven to eight. Permuting entire rows and columns preserves the lines and transports this obstruction to every first choice.

Even an **ordinary nestohedron vertex** can be insufficient. Use the same accepted basis $abcdeg$, the same ordered rejections $fhi$ and swap adjacent purchases $a,e$ after $bcdg$. Every ordering of this leading basis gives the same vertex by the [priority proof](context/driver/hierarchies.md). After five purchases $abcdg$ preserves every two-site price. The rival prefix $bcdeg$ already costs an extra helper for $S=ai$, since the only available omission pair $fh$ completes a line at $a$. Thus the information discarded by the hierarchy includes the answer to a question about timing inside its accepted basis.

## Reveal an early message and postpone the rest

Now even $s$ is hidden. Send one message, commit $k$ helpers, then reveal $S$. The exact minimum message alphabet is

| Committed helpers $k$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Messages | 1 | 2 | 2 | 2 | 3 | 4 | 6 |

For three purchases compare $|S\cap adg|$ with $|S\cap beh|$. Buy the **whole radius with more protected sites**, breaking ties toward $adg$. To see why, put $R=S^c$. If $R$ has a pair on a radius, one such pair remains outside the purchase, since the purchased radius has no more unprotected sites than its rival. If there is no such pair and seven works, $R$ must contain a complete exceptional line. At least two of its sites remain, and the third is outside $S$ even if already purchased. If the informed price was eight, a nonempty $R$ cannot be exhausted by the chosen radius. For $S=\varnothing$ one may omit another entire radius. This proves the rule simultaneously for all 512 cases.

Conversely, a menu of prefixes must leave each of the nine same-radius pairs entirely free in some menu entry. Take that pair alone as $R$. Two prefixes of length four would each meet at least two radii, hence both meet some common radius. A pair there meeting both prefixes defeats them. This proves the fourth-purchase jump without computation.

For the whole table only **19** obligations are needed. Use $R$ equal to each same-radius pair, each exceptional line, and the whole set. For a line, leave at least two of its sites free in some menu entry. For the whole set require an ordinary completion. These tests are necessary by the price formula. They suffice by the same cases as in the radius proof. In particular leaving a pair free somewhere also lets a specified singleton be omitted somewhere. For $k<6$ every prefix extends to an ordinary basis since the smallest circuit has size six. The checker branches on one uncovered obligation, tries every distinct maximal response containing it, and deletes the covered obligations. This gives both bounds by induction on the remaining size. It tests the resulting menus against **every** set using the independent upward completion calculation. The seven minima are separate. A single progressively disclosed code attaining them all is a further question.

The arithmetic and geometry tests go in both directions. The original signed-board deadline suggested the protection experiment. The rotation result in turn suggests replacing a date alone by a menu of prefix choices on the board. The procurement rule uses labelled radii. No comparison of complex coordinates or factorization of a stored measurement is charged, and no assertion is made for unrestricted bilinear algorithms.

## Successive optimal alphabets are incompatible

The [follow-up](fiftyseven/stagednotice.py) resolves the question above for progressive refinement. A message selects a branch. Later messages can subdivide that branch, with no change to products already purchased. Count distinct histories of messages at each date. The installer learns all of $S$ whenever asked to stop early and complete. The count of active histories is the resource here. It differs from adding the lengths of fixed-width binary codes.

**The one-date optima cannot be realized simultaneously.** In fact if just two histories survive after the third purchase, at least **seven** are needed after six. The independent six-purchase answer was six. The following nested menus attain the new bound while retaining each of the earlier optima.

| Date | Prefix sets, read from left to right with each parent specified by containment |
|---|---|
|3|adg · beh|
|4|abdg · acdg · befh|
|5|abdeg · acdfg · acdgh · befhi|
|6|bcefhi · acdfgi · abdegi · abdefg · abcdgh · bdefhi · acdegh|

Choose any displayed parent contained in its child. At the first two dates take ordered prefixes of the two triple choices. A sender knowing $S$ can designate an acceptable final entry, then reveal just its successive ancestors. Containment preserves acceptability at every earlier date. The first message in this construction is determined by the chosen branch. We do not require it to use the particular count-comparison encoder above.

For the converse enumerate the unordered pairs among 84 triples. Exactly **57** pairs meet all 19 obligations. For each pair restrict the six-purchase choices to extensions of one of those two prefixes. The same covering recurrence gives seven for **every** pair, even allowing dates four and five to be unconstrained. This lower bound allows histories with identical purchased sets, since identifying such histories only enlarges the permitted refinements. The [archive](../artifacts/campaign57/stagednotice.json) lists all 57 results. The constructive search for a nested example uses the specific pair $adg,beh$ and finds 432 choices of intermediate menus admitting completion. Its global optimality uses the independent all-pairs bound.

This is a return to the search and fold questions. A smallest sufficient response family can lose the ability to refine optimally, even though its decisions are individually correct. A test of contextual equivalence for a purchasing process has to retain the allowed refinements.
