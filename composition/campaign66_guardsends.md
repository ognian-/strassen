# Fourteen fixed suffixes or eight adaptive ones

[Forecast](campaign66_guardsforecast.md) · [Earlier bounds](campaign65_guards.md) · [Exact cylinders](sixtysix/guardsends.py) · [Witnesses](../artifacts/campaign66/guardsends.json)

Use the same nonempty reduced input $W$, absolute trace, hidden end letters and truthful legality flag as in LXV. Among legal probes allow two missing in total including proper powers, plus one arbitrary wrong surviving value. A protocol has to control the automatic powers itself. In particular it cannot reject a subject by deliberately causing three automatic failures. Charge **attempts**, with no bound on length.

## A reflection that cannot act on the two ends

In the [old fifteen](campaign65_guards.md) drop `ghGG`. The fourteen positions give distinct legality masks for all ends and at least seven usable junctions. The proper-power bound survives deletion. In each mask with eight or more legal positions four common truthful readings determine the matrix projectively as before. In each seven mask there are at least three. As before all suffixes have the same length so signs lift up to simultaneous reversal by reduction modulo seven. Use the actual signs for one input and adjust the other lift. Their lower-left entries have the same sign by the [old interval argument](campaign64_guards.md#why-three-clean-readings-suffice) applied to any common legal suffix, since it sends the attracting interval of the first letter into the interval of its own first letter, disjoint from the excluded interval of the input.

Here is the obstruction to using the old certificate unmodified. At some triples the determinant derivative can have both signs within one coarse end rectangle. The two solutions on a secant then lie across a possible fold. But the reflected solution must itself have **both ends**, including a possible second letter on each side.

For a signed input matrix $M$ put $c=M_{21}$, $x=M_{11}/c$, $y=-M_{22}/c$. Then
\[
             M/c=(x,-xy-1/c^2\,;\,1,-y).
\]
The two projective coordinates are $M(\infty),M^{-1}(\infty)$. For a prefix $w$ enclose its coordinate in the interval spanning $w(\infty)$ and the images under $w$ of the two endpoints of every allowed next letter interval. Use inverted final letters in reverse order for the second bound. At depth $d$ take all prefix pairs, even incompatible ones. For $|W|\ge d$ one has $|c|\ge21\cdot13^{d-1}$ by prepending letters, since every denominator on an allowed interval has absolute value at least 13. Include shorter words by their exact matrices. Thus the eight corners in $x,y,1/c^2$ enclose each normalized matrix in their convex hull by multilinearity.

Given the common three probes let $D$ be the transpose of the alternating cofactor matrix as in LXIV. Put $\delta(M)=\operatorname{tr}(\mathrm{adj}(M)D)$. A strict common sign of $\delta$ on a whole rectangle or union rules out two solutions there, since at two distinct intersections with determinant one the signs must be opposite or zero. Otherwise the only possible distinct second solution when $\det D\ne0$ is
\[
                      M-\delta(M)D/\det D .
\]
This linear reflection must preserve the sign of the lower-left entry. Apply it to each source corner. For every other possible target box, exclude nonpositive denominator, a violated lower or upper projective coordinate inequality after cross multiplication, or equal strict derivative signs. Each violation must hold on the entire source box. All triples pass, using depth at most three. In particular zeros of the derivative on a larger region do not justify identifying its two sides. With thirteen positions some junction leaves only six, excluded by [the previous delimiter proof](campaign65_guards.md). Thus fourteen is exact at total appended length 56 for this witness.

## An adaptive procedure with unbounded length

Try three suffixes in different rows and columns, stopping at the first legal one. Use those same outer letters $a,b$ thereafter. Purchase six **legal** attempts including that first one. At any time take the union of the sets of reduced words compatible with **one** earlier surviving report as a truthful trace at its legal junction. This union is finite. Indeed for cyclically reduced $V$ the trace equals $V_{21}(x-y)$ and the first and inverse last intervals are separated. The denominator growth above bounds the length from the reported value. No assumption of honesty is needed in assembling the list.

Choose each new suffix separating the absolute traces of every pair on this finite list. Two candidate subjects still consistent after six legal attempts have at least two common truthful positions. After the first both are on the list, contradicting the second. The first legal attempt counts even when missing.

For completeness here is an existence rule that controls the powers even for subjects outside the list. Use suffixes
\[
              a\,u\, h^j g^r h^s g^k h\,v\, b
\]
where $u,v$ are single positive letters making the ends legal, $j$ increases strictly with each legal attempt and all exponents are positive. Choose $k$ so large that its run contains the entire central substring of the length of any earlier suffix (when parities agree) and exceeds six times every earlier length plus ten. Require it also to be longer than the other runs. Take $r,s\ge2$.

For any pair, the two forbidden trace equalities are nonzero linear functionals of the suffix matrix, by projective freeness and trace nondegeneracy. As functions of $r,s,k$ they are Laurent polynomials in the associated expanding eigenvalue powers. None vanishes identically since even for fixed $k$ the matrices $g^r h^s$ span all four dimensions as $r,s$ vary. Indeed the four products of the two spectral projectors on each side are nonzero outer products in the two eigenbases, by disjoint fixed points. A finite product of these nonzero polynomials is nonzero. Vary $r$, then $s$, preserving a nonzero polynomial in remaining variables, then choose $k$ arbitrarily large avoiding its finitely many roots. This argument also allows exhaustive selection using just integral traces.

If two suffixes $P,Q$ in increasing order both give powers with $|W|\ge 6|Q|$, take their displayed repetition periods. Unless both exponents are two, their sum is at most $(1/2+1/3)(|W|+|Q|)<|W|$. The [period argument](campaign63_guards.md#only-primitive-returns-can-be-read) forces $Q$ to start with $P$, impossible by $j$. For two squares the longer first half is the shorter followed by $d=(|Q|-|P|)/2$ letters. Both halves finish with this same longer string. The common initial word contains both first halves, so the last $|P|$ letters of the shorter half appear just before the final $d$ letters of $Q$. This would put $P$ centrally inside $Q$, impossible by the pure $g$ run. If $|W|<6|Q|$, every **later** suffix has a unique longest $g$ run in its closure, hence cannot give a power. This proves at most two automatic failures.

## Why seven adaptive attempts fail

Force two initial illegal junctions. The last letter can invalidate the first attempt and the first letter the next. Fix those ends. This leaves at most five legal attempts. Disregard any further illegal ones. At the first legal suffix $P$, supply a common truthful value for a family of at least eight different $W_i$, with these ends and equal large length $L$, such that the following hold.

* All $W_iP$ are primitive cyclic rotations.
* Each $W_i$ has no proper border of length at least $C<L/4$. The words are pairwise distinct even on their middle halves.

To build them take a cyclic sequence of eight equal-length blocks, each a pad starting at the required first letter, a distinct marker, a long common filler, another copy of the marker's **index** in a short code, a pad ending in the required last letter, and $P$. Start at each block and omit the final $P$. One explicit marker is $hg^{m+i}h$ with $m>|P|+10$ and distinct indices $i=1,\ldots,8$, padded to equal length with $h$ after the run. Use only $h$ as filler, and a short positive index code with no run as long as $m$. Use one-letter connectors to the end letters and take the filler sufficiently long. Each marker occurs once, so the initial segment through its marker cannot recur. This gives the border bound and primitivity. Every middle half contains further complete markers.

For **any** later legal suffix $Q$, at most two family members yield a proper power. A power period is at least $L-C$ by the border bound. For $|Q|<2L$ this permits only squares and cubes. Among squares the final suffix determines at least the last $L-2C$ letters of the first half even if shorter than a half (equivalently only an initial segment of length at most $C$ of that half could be unknown). This fixes the middle half of the input. Among cubes the suffix covers a period and fixes everything. For $|Q|\ge2L$ two powers would agree on a suffix containing two thirds of the whole length, forcing equality by the old period argument. These bounds allow repeated addresses.

At the second legal attempt select one family member $X$ for which it is primitive and supply its truth. On the remaining at most three legal attempts erase automatic powers for $X$ until reaching a primitive one. Three automatic powers would already violate the instrument contract on the fully honest $X$. Choose a different $Y$ in the family primitive on both the second and this new attempt, possible by the two exclusions per position. Supply the truth for $Y$ here, then erase everything left. Each subject uses at most two losses and one false surviving value. If play ended before the new primitive attempt, $Y$ need only be primitive at the second. This proves the matching lower bound of **eight attempts**, or six when the ends are known. The fixed seven-at-known-ends obstruction used two simultaneous truthful collisions. Adaptation removes one by using the numeric trace to choose the next probe. Nothing here bounds the length or practical cost of those list-dependent probes.
