# The price of fixing a phase on a loop

[Forecast](fiftynine/jacobi.md) · [Assessment §§4A–B](context/liu-local.md#4-recommended-extensions-in-order) · [Exact corners](fiftynine/_jacobiplanes.py) · [Kernels and costs](fiftynine/jacobi.py) · [Archive](../artifacts/campaign59/jacobi.json) · [Independent checks](../test_composition59_jacobi.py)

**On all forty finite polarizations the correction splits in two.** A scalar on each ordered pair suffices for composition. Exact transport of the chosen bases needs a second, detectable sign. In fact one can make every triangular test pass while breaking 608 generator comparisons. On the four marked braids the implementing scalar cancels, but losing the character between readings has a measurable price. The distinction between transport of a law and independent reselection of that law is shared with the [acquisition experiments](campaign58_acquisition.md).

## Closing the finite normalization question

[Historical projective calculation](file:///home/ogi-agent/poly_complex/poly_complex/theory194-polarization-intertwiner-port.md) · [Claim 194.243](file:///home/ogi-agent/poly_complex/poly_complex/theory194-higher-jacobi-residuals.md) · [Stabilizer character](file:///home/ogi-agent/poly_complex/poly_complex/theory196-sp4-determinant-character.md)

Here is a concrete exact model of the historical rank-two action. Use $V=\mathbb F_3^4$ in coordinates $e_1,e_2,f_1,f_2$ with $\omega(e_i,f_j)=\delta_{ij}$, and either nontrivial additive character $\psi$. In the twisted group algebra $A$ let
\[
 W(a)W(b)=\psi(\omega(a,b)/2)W(a+b),\qquad
 E_L=\frac19\sum_{a\in L} W(a)
\]
for each Lagrangian plane $L$. The two-dimensional version of the [Schrödinger formula](context/liu-local.md#from-counting-to-the-phase-of-a-triangle), using dot products on two coordinates, realizes $A$ as the full $9$ by $9$ matrix algebra. Orthogonality follows by summing a nontrivial character or taking the trace of a nonidentity translation. Each $E_L$ is a self-adjoint idempotent of trace one. Further
$\mathrm{tr}(E_LE_M)=|L\cap M|/9>0$.
Consequently $E_L A E_M$ is one-dimensional with nonzero element $E_LE_M$. Left multiplication by it maps the entire nine-dimensional right module $E_M A$ to $E_L A$.

Fix an ordered basis on every plane. For a pair put the same intersection basis first on each side and extend it separately. Write $d=2-\dim(L\cap M)$. Take the quadratic sign $s_{LM}$ of the determinant pairing the two lists of $d$ new vectors by $\omega$, multiplied by the quadratic signs of both changes from the fixed bases. The empty determinant is one. The sign is independent of the extensions by cancellation of squares. With $G=\sum_{t\in\mathbb F_3}\psi(t^2/2)$ set
\[
 C_{LM}=s_{LM}G^d E_LE_M.
\]
**For these forty objects $C_{LM} C_{MN}=C_{LN}$ exactly**, even for repeated and incident planes. To check this by finite sums, before inserting the factors the scalar in the composition is
\[
 r(L,M,N)=
 \frac{\sum_{a\in L,\, b\in M,\,a+b\in N}\psi(\omega(a,b)/2)}
 {9|L\cap N|}.
\]
Indeed take the coefficient at zero in $E_LE_ME_N$ and divide by that in $E_LE_N$. This is legitimate by the corner calculation. The checker enumerates all independent isotropic pairs and identifies equal spans. For each of the $40^2$ pairs of planes, each of 81 pairs of vectors contributes to every possible third plane containing the sum. If the residue counts are $n_0,n_1,n_2$, twice the numerator is $2n_0-n_1-n_2+(n_2-n_1)G$ and $G^2=-3$. The second character reverses both occurrences of $G$. No choice of numerical tolerance enters.

For $h=d_{LM}+d_{MN}-d_{LN}$ the table gives the complete number with $r=\pm G^{-h}$.

| $h$ | Plus | Minus |
|---:|---:|---:|
|0|7,480|0|
|1|9,120|9,120|
|2|6,480|22,080|
|3|4,320|4,320|
|4|1,080|0|

Only 7,480 raw compositions pass. Adding the Gauss powers alone gives 28,480. Of the 19,440 triples transverse in every pair, both signs occur. In particular for the first two planes with indices 0 and 13 in lexicographic sorted-vector order, taking 17 or 18 third gives $(1,4,4)$ or $(5,2,2)$. Even perfect knowledge of intersection dimensions misses the sign.

### What the triangles leave undetermined

For a symplectic $g$, write $\alpha_g W(v)=W(gv)$ and let $\epsilon_g(L)$ be the quadratic sign of the determinant taking the chosen basis at $L$ through $g$ to coordinates at $gL$. Then
\[
 C_{gL,gM}=\epsilon_g(L)\epsilon_g(M)\alpha_g(C_{LM}).
\]
This follows by transporting the intersection bases and extensions. The checker verifies the formula on all 1,600 ordered pairs for each of the seven historical generators. Omitting the two signs gives respectively 800, 800, 800, 792, 408, 408 and 408 failures. Rephase $C_{LM}$ by $b(L)b(M)$, setting $b=-1$ only on plane zero. All compositions still hold, while keeping the old basis transport breaks 152 comparisons on each of the first four generators. A coordinated change of $\epsilon$ restores them.

Fix $L$ and define
\[
 U_g(X)=\epsilon_g(L) C_{L,gL}\alpha_g(X),\qquad X\in E_LA.
\]
The two identities imply $U_g U_h=U_{gh}$ by cancellation of the two $\epsilon_g(L)$ and the determinant chain rule. Also $U_g(XW(v))=U_g(X)W(gv)$. Each map is unitary since $C_{LM}^*=C_{ML}$ by $\overline G=-G$ and reversal of the pairing. We use **right** modules here. For a left Heisenberg action take $X\mapsto XW(-v)$ with the opposite central convention or use the dual module with the appropriate character. Both central characters were checked. This gives honest transport for the historical finite symplectic group and Heisenberg action.

### The return along a flag

Take $U=\langle e_1\rangle\subset L=\langle e_1,e_2\rangle$. A flag stabilizer in these coordinates has the form
\[
 g=\mathrm{diag}(A,A^{-t})\begin{pmatrix}I&S\\0&I\end{pmatrix},
 \quad A=\begin{pmatrix}a&b\\0&d\end{pmatrix},\quad
 S=\begin{pmatrix}x&y\\y&z\end{pmatrix}.
\]
On $E_LW(j f_2)$ the three $U$-invariant basis vectors reduce exactly to the rank-one monomial map $j\mapsto j/d$ with phase $\psi(-zj^2/2)$ and sign $\chi(d)$, **times** $\chi(a)$. Indeed $g(jf_2)$ has coordinates $(bzj+ayj,dzj,0,j/d)$ and projecting away the first two gives the displayed phase by the Weyl law. Direct $L$ reduction on the invariant line sees $\chi(ad)$. Of 324 maps, each combination of signs occurs 81 times. Omitting the first sign fails 162 times, already at $\mathrm{diag}(-1,1,-1,1)$, although composition within the stabilizer still holds.

Conversely every sign character on this flag stabilizer factors through $(a,d)$ because the kernel has odd order 81. Two independent diagonal readings are necessary and sufficient to specify an arbitrary such character. The simultaneous reversal alone cannot separate the two places. If the quotient action is fixed, only the first test is needed. On the full plane stabilizer the two diagonal reversals are conjugate, so one suffices. The two elementary triangular subgroups have odd order and, together with the diagonals, generate the linear part by elimination. This is a return prediction for the [historical order-two local system](file:///home/ogi-agent/poly_complex/poly_complex/theory196-sp4-local-system-order-two.md).

This computation is inspired by the separation of pair lines in [Shurui Liu §4.4](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=60) and the flag sign in Lemma 4.4.9. It tests a finite model independently. It does not identify a preferred geometric sheaf. The manuscript attributes Theorems 4.4.2–4 to work in preparation. Its Theorem A for split type $C_2$ needs $p>4$. The local-field, arbitrary-rank and automorphic residuals of Theory 194 remain open.

## The marked braid under a changing character

On the [four 202-crossing braids](campaign59_closures.md#four-short-simultaneous-witnesses), the [assessment](context/liu-local.md#2-a-finite-consequence-for-the-braid-experiment) predicted that the normalized displacement reading
\[
 R_M(v)=\mathrm{tr}(W(v)U_M)/\mathrm{tr}(U_M)
\]
costs one observation at 13 with known additive character and two with one common hidden character. It also predicted failure even with unlimited reads if that hidden character is renewed freely. The checker recomputes all matrices from the archived words. For $b\ne0$ it uses the displayed kernel in the assessment with entries $a,b,c,d$. For $b=0$ it uses the permutation $x=ay$ and phase $-cay^2/2$. It checks the two generators of the Weyl law entrywise, then every displaced trace by the histogram of differences of its exponents. The nonzero bins are equal, so subtracting one from the zero bin and dividing by the kernel norm denominator gives the exact squared magnitude. At 7 and 11 the identity gives support one and magnitude squared $p^2$, the nontrivial upper translation support $p$ and magnitude squared $p$. No regular inverse is used there. At 13 every squared magnitude is one. The two exponent vectors in word order are $(7,7,7,7)$ and $(4,10,6,5)$. This is a marked measurement on a braid presentation. It does not descend to a new knot invariant.

**With at most $s$ hidden changes of the common character, exactly $2s+2$ normalized readings suffice, even against adaptive competitors.** Charge a reading with a common denominator at its own character. Keep the two settings $(1,0),(1,2)$ and alternate. On any successive pair the ratio of the two exponents before the hidden multiplication distinguishes all four histories. If two histories explained the same transcript, at least one of their two multipliers would have to change at every boundary. There are $2s+1$ boundaries. Conversely all nonzero directions have nonzero exponents on all four braids. On the first query choose both characters to agree at that query. At each subsequent query rescale just one character, alternating sides. This preserves a common transcript through $2s+1$ arbitrary, even adaptive, readings. Zero directions supply no constraint.

The same counting gives an upper bound $2s+2+4e+2r$ on fixed alternating measurements allowing $e$ wrong readings and $r$ flagged erasures. Delete both candidates' error sets and the erasures. At most $2(2e+r)$ boundaries are lost. More directions can protect against this double price. The archive enumerates the fourteen projective directions, joins two when their exponent ratios separate all four histories, and takes the largest complete subset. Every two surviving readings in such a subset still separate at fixed character.

## The held-out eight-link return

Use the [unchanged integral site example](campaign59_edge.md), $L=(1,1;1,2)$, $H_s=L^{-1}(I-sJ)$, product-order signs $++-+-+--$ or their reversal. The product $P$ has determinant 256, and $\det(I-P)=-3500$. Thus 5 and 17 both permit a symplectic product, and 13 does not. At 5 the two homogeneous fixed counts are 25 and 5, with displaced supports one and five respectively. At 17 both have exactly one solution to $(I-P)w=v$ for **every** $v$. All displaced squared magnitudes are equal again.

Allow a single unit residual $-e_i$ in the last physical row at the chosen cut. It injects $v=L^{-1}e_i$ at that cut. The table gives
$Q(v)=\omega(v,w)/2$ for the eight successive cuts in site order. Each column has a fresh injection there. The checker tests all 289 starts, all eight signed rows and both physical inputs at every cut.

| Word | First input | Second input |
|---|---|---|
| Forward | 12, 2, 8, 9, 8, 0, 10, 3 | 4, 16, 15, 16, 6, 3, 16, 8 |
| Reverse | 0, 7, 15, 15, 6, 7, 13, 6 | 1, 9, 13, 11, 14, 7, 12, 0 |

The calibration prediction needs a correction. With the cut known, the first injection at zero separates 12 from 0 under **every** nontrivial character. This time $\mathrm{tr}(P)=0\bmod17$ and $-1$ is a square. The two eigenlines are exactly the zeros of $Q$. A unique affine solution can therefore lie on the input line. Over 13 in the braid family those eigenlines do not exist.

Hide the starting cut, common to every reading, with either travel sense. Charge one reading on either input at a relative offset, ignoring travel. The minimum fixed panel sizes are **1, 3 and 8** for known, common hidden and freshly hidden characters. With known character any second input suffices. For common hidden character compare the two inputs at offset zero and input two at offset two. The enumeration projects all 32 histories to coordinates modulo one common unit, and finds 144 successful triples, none cheaper. With travel sense public the corresponding count is 352. Under fresh characters only zero status survives. Input two at all eight positions works. On an all-nonzero transcript each reading excludes at most one start of either history for a given travel sense. Seven cannot suffice even adaptively. This is the first return to the [radius acquisition question](campaign58_acquisition.md). Renewing a hidden quantity has a finite price when the parameter family meets a zero locus, whereas the braid panel above loses all information.

### A genuine physical edge for the phase

An affine source changes the homogeneous problem. There is also a way to read its predicted phase by changing **one allowed unimodular edge only**. Write $T_v w=w+\omega(v,w)v$. Change the last link at this cut to $LT_v^{-1}$. The new product is $T_vP$. In two dimensions the adjugate identity and trace give
\[
 \det(I-P)-\det(I-T_vP)=\omega(v,Pv)
                       =2\det(I-P)Q(v).
\]
This identity uses no square root or choice of implementing scalar. The left side is an integer before reduction. In particular with $v=L^{-1}e_i$ the two physical markers $T_{e_i}^{-1}L$ are
\[
 \begin{pmatrix}0&-1\\1&2\end{pmatrix},\qquad
 \begin{pmatrix}1&1\\2&3\end{pmatrix}.
\]
At 17 a single second marker, of height three, distinguishes at every cut with a known residue scale. The checker recomputes all 32 signed determinants directly. This checks the reverse prediction on the legal hardware. A hidden additive character is an extra acquisition rule on the phase channel. Known integer determinants already have a fixed scale.

Moving the cut of an existing marked return is different. With $S$ the product of the intervening $i$ site maps the return becomes $SPS^{-1}$ and the displacement becomes $Sv$. Hence the marked area scales by $2^i$, while the character multiplier must travel by $2^{-i}$. At a single step and the first injection of the forward word the transported exponent is 7, from 12, whereas a newly installed injection at that site gives 2. Simultaneous shears preserve area, reflections reverse it and a dilation of one coordinate doubles it. The checker also subdivides the first edge at every cut. A change of basis or subdivision alone has no influence when all compatible data travel.

## How long may a signed comparison wait?

Use the two [physical pure motions and signed octonion settings](campaign57_sharedmotion.md#when-the-reader-cannot-see-the-change-of-chart) $BC,CB$. The two histories in a comparison receive the same motion. One reply consists of both traces at one setting, optionally unordered. A hidden chart change can apply an arbitrary common pure motion. Allow at most $s$ such changes after the initial chart, $e$ false whole replies and $r$ erased replies. Ask whether the two histories are equal or distinct among the two candidates. With a fixed chart [LVIII](campaign58_movement.md#ordered-traces-after-missing-and-wrong-readings) also recovered the entire ordered edge. That stronger request for the **initial** edge becomes impossible with even one arbitrary change. Whatever the first setting, some two edges agree on it. Immediately send both charts to the same chart by suitable pure motions. No later answer can distinguish them. Unordered reports lose orientation even without a change.

For the equality decision the exact prices become
\[
        N_{\rm fixed}=s+4e+2r+2,\qquad
        N_{\rm feedback}=s+3e+r+2 .
\]
Here one change costs one report in either law. The two equality tests matter separately. The finite orbit on the actual meridian assignments has 48 states and contains all six directed edges eight times each, on the three vertices $(-1,-1),(3,-1),(3,3)$. The first history can have signature $(3,-1)$ while the second agrees with it only on setting zero or only on setting one. The two examples differ by the pure square on the first two active meridians. A chart switch in this lower test can be realized by that square or its inverse. Each uses two crossings. The upper bound allows all pure motions at each switch. The fourth powers still collapse. Powers one and two have the same distinguishability.

For fixed schedules alternate settings. In any constant run of length $m$ at least $\lfloor m/2\rfloor$ differences appear when the histories differ. Over at most $s+1$ runs one obtains at least $\lfloor(N-s)/2\rfloor$. Conversely on any schedule spend $s$ single-letter runs hiding the queried coordinate, then hide the majority coordinate on the remainder. The equal central pair and this sequence of directed edges have distance at most that floor. An erasure hides one differing position and a lie on either side hides up to $2e$ more. This proves sharpness.

For feedback repeat after an erasure, switch setting after equality, and keep it after a difference. Stop on $e+1$ differences. If the histories differ, two successive reported equalities with only reported differences between them must contain a change of chart or touch a false reply. Indeed after a truthful equality only the opposite setting can detect, and it remains queried until the next equality. Each false reply can touch at most two such intervals, so there are at most $s+2e+1$ reported equalities. This proves the upper price. For the converse spend the erasures, then hide $s$ settings as above. Either of the two hidden settings can still be chosen for the rest. Answer with central equality until a setting has been queried $e+1$ times in that remainder. Say the other was asked $d\le e$ times. The equal pair has $e$ lies left, and the alternative exposing only the other setting has $e-d$. They can agree for $2e-d$ further questions. This gives the claimed lower price. The exact small game in the archive uses only these two hidden settings and verifies $0\le s\le3$, $0\le e\le2$.

## Three reverse predictions about the next operation

1. **The largest calibration set at 13 is unique up to rescaling each vector.** Its directions are $(q,1)$ for $q=0,1,2,4,11$. The check tests all pairs and rejects every six-set. Thus one can lose any three of this five and still identify the braid under a common unknown character. With $s$ changes the same set succeeds whenever $2s+2e+r\le3$. On the common uncorrupted positions the ratio of two rival exponents differs at every successive pair of surviving probes. The five bound prices the condition that *any two* survive. Repeated settings cannot improve that condition.

2. **At 17 a free direction bit saves exactly one reply only if it arrives in time.** With the cut hidden and travel direction known, take input one at the starting site. For exponent zero choose input two at offset $-1$ (the alternatives give 6 and 0). For nonzero exponent choose input two at $+1$ and compare its exponent to the first, canceling the character. The checker enumerates all possible second choices after zero and nonzero separately. Each nonzero first answer permits exactly the same histories up to a change in the unknown character, so these two branches exhaust the minimax question. With travel direction undisclosed even two adaptive probes fail. Giving the direction after the first reading still works. If it is given only after placing the second, the nonzero branch would require one offset that succeeds in both senses separately. Directly from the table, starting with input one, the only successful physical second settings are input two at $-1$ on zero and input two at $+1$ on nonzero. Starting with input two has no successful second setting on nonzero. Reversing travel negates the required offsets and leaves no common move. Thus the useful bit must arrive by the second placement. This returns a new deadline to the [six-site turn experiment](campaign59_turn.md).

3. **A known pure motion can act on the two signatures jointly without acting on either one alone.** For each historical Schreier generator the checker counts only six transitions on the six possible directed edges, hence a deterministic permutation. But under the first square, each of the three individual starting vertices reaches all three final vertices across the same panel. The assignment orbit is permuted, so one-time uniform spectra stay unchanged. These observations distinguish retaining a common frame from merely retaining its individual readings. They also show a precise limitation of folding a search on each input separately.

## A deletion criterion and exact prices beyond the five settings

There is a useful exact converse to the calibration test. For a fixed schedule at 13, a pair of competing braids $i,j$ and each nonzero direction $v$ put $c(v)=Q_i(v)/Q_j(v)$. Delete any $t=2e+r$ positions. The two braids can explain a common transcript with $s$ changes each, $e$ lies each and the same $r$ erasures **if and only if** some such deletion leaves at most $2s$ changes in the remaining color word. A zero direction always agrees and may be dropped from the available settings.

Necessity follows on the common truthful positions, where the ratio of character multipliers equals the color. For sufficiency, at each color change rescale just one character, alternating sides. Between kept positions extend the multipliers by constancy up to the next change. On deleted positions erase $r$ and report each candidate's correct reading $e$ times, charging a lie to the other when necessary. In particular no pair of separately optimized repairs is needed. A single time-ordered string realizes them both.

Write $D=2s+t+2$, $m=\lfloor t/4\rfloor$. For a schedule fixed in advance,
\[
 D\le N\le D+m,\qquad
 \boxed{N=D+m\quad\text{if }29m\le 2s+t+25.}
\]
This includes **all** $s$ at $0\le t\le7$. The first lower bound even allows feedback. Erase the first $r$ requests, agree on the next $2s+1$ adaptively as above, and split the remaining $2e$ requests between the two histories. For the upper bound cycle the five directions of the unique complete set. Between any two consecutive survivors of the same color at least four probes have been deleted. Thus at most $m$ equal adjacencies can occur, leaving at least $2s+1$ changes.

To see sharpness in the stated region suppose $m\ge1$ and try $D+m-1$ settings. Every six successive settings have a clash for at least one of the six braid pairs. Otherwise there would be a complete set of six. Use length-six windows starting at positions $1,6,11,\ldots$. By the inequality there are at least $6m-5$ windows, so one braid pair has at least $m$ clashes in windows sharing at most endpoints. Keep both positions of each of these $m$ clashes. Delete all between its two positions at cost at most $4m$, then delete arbitrarily away from these endpoints to reach $t$. This is possible since the proposed length leaves $2s+m+1\ge2m$ survivors under the same inequality. The $m$ distinct equal adjacencies leave at most $2s$ changes. The criterion proves failure.

For adaptive interrogation repeat any erased request. This gives exact cost $D$ for $e=0,1$ at **every** $s,r$ by applying the fixed construction with just $2e$ deleted positions after repetitions. With four through seven erasures alone the feedback saving is exactly one. This calculation transfers the [named-deletion rule](campaign59_jacobisearch.md) to a different physical observation. Here a pair of lost positions can even create an adjacency that was absent in the original sequence. Larger unrestricted deletion budgets and two or more adaptive lies remain open beyond these bounds.
