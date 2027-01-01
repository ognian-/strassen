# Paying less than 396 by dropping physical addresses

[Results](campaign62_scroll.md) · [LXI exact minimum](campaign61_scroll_support.md) · [Monomial counts](sixtytwo/scroll_omission.py) · [Receipts](../artifacts/campaign62/scroll_omission.json)

Keep the complete inverse image of each chosen scroll, in the $+$ family. An address means a literal translate of that lift, before taking the primitive correction. At degree 395 at most **nine** omissions are needed. Retaining full rational production changes the experiment. Eleven omissions suffice even while tolerating any one erasure among the remaining addresses. Both estimates admit some slack in degree. I do not have the first possible omission for unrestricted equations.

## Twenty-four addresses

Take any eight out of eleven projected labels and keep all three $w$ phases on each. Use the [LXI counting convention](campaign61_traces.md#from-a-polynomial-on-the-cubic-to-a-regular-section-upstairs) with $D=17$, $v=(40,40,40,40,40)$, and just $y^\beta$, with no $w$. The 3585 monomials with $B_0^{\mathsf T}\beta+v\ge0$ give independent regular sections of degree $11D+200=387$ on the Fermat fourfold. A zero on a projection works on all three graphs. The joint restriction rank is at most
\[
 8H(17)-9\binom82=3564,\qquad H(D)=(3D+2)(D+1)/2.
\]
Indeed each projected intersection has length nine and the [simultaneous rank certificate](campaign61_traces.md#the-finite-interpolation-certificate-on-the-projected-surface) separates all ten such intersections and all five auxiliary cuts on each projected scroll by degree eight. Thus differences across these pairs can be prescribed independently in the target of the restrictions. There are at least 21 independent sections at 387. Multiply by a monomial for 395. The same test with $D=21,v=(33,33,33,33,32)$ directly at 395 has 5639 columns and rank at most 5468. With nine projected labels all the balanced windows tested at $D=17,\ldots,24$ have a deficit, including after the five auxiliary cuts.

This design gives sixteen independent corrected classes. Each full triple has one relation, and eight projection labels are independent over $\mathbb Q(\zeta_3)$ in the [calendar description](campaign61_traces.md#the-surfaces-can-be-chosen-in-pairs).

## Two different calendars of twenty-two addresses

Use $D=20,v=(35,35,34,34,34)$, degree 392. The three $w$ degrees $0,1,2$ give 12991 columns, of which 12697 survive the five cut conditions. Choose $n$ projected labels with all three graphs on $m$ and any two on each remaining one. Each triple uses three independent slots of degrees $D,D-1,D-2$ on the scroll, since the total cover is defined by a monic cubic. A double uses the first two slots. On a triple-triple intersection the full degree-three cover of a length-nine scheme has length 27. For triple-double the length is 18. For double-double it is $12+g$ by the [primitive pairing proof](campaign61_traces_paired.md#the-primitive-pairing-prices-the-omitted-phases), using the two omitted addresses. The independence proof applies at all three coefficients since $D-2\ge8$.

Subtracting 15 per slot for the five cuts, the restriction bound before the $g$ corrections is
\[
 n(H(D)+H(D-1))+mH(D-2)-15(2n+m)
 -12\binom{n-m}2-18m(n-m)-27\binom m2.
\]
By the [single-family Gram row](campaign61_scroll_lattice.md#the-arithmetic-cost-of-one-missing-family) there are at most eleven edges with nonzero $g$, since only label differences $\pm1\bmod11$ in address units contribute, and each contributes at least $-2$. So add at most 22 for **arbitrary** choices. For $(n,m)=(11,0)$ and $(10,2)$ this gives respectively 12683 and 12515, both strictly below 12697. With $(10,3)$ at 395 the bound before these corrections exceeds the count by 109, too much even for the eleven possible bonuses of one.

The two successes have the same address count and span all twenty rational directions. Yet only the eleven-double design survives every single address loss. In that case ten doubles remain intact. In the ten-label design erasing one address from any double leaves at most nineteen independent directions. For eleven doubles two erasures can also break the span. Pick two omitted edges in the three-by-eleven calendar. They fit in a common rectangle whose remaining corners can be erased. This invokes the [forest criterion](campaign61_scroll_calendar.md#the-same-legal-zero-sets-on-the-polygon-and-on-the-surface). These statements concern the specified address lists with rational ambient correction, regardless of other cycles that might also lie in the same divisor.

## The first missing address has two further prices

For any degree up to 395 suppose that just one of the 33 physical translates is omitted. Put $H=\ker a$ in the projective diagonal group. Every required lift is $H$-invariant. Take a nonzero $H$-eigencomponent of the section, using the full preimage on coordinates to allow for homogeneous degree. It still works. Under the full diagonal group it splits into at most 33 summands differing by multiples of $a$. Restrict to the original lift and roll the 33 addresses back to it. Removing the common phase leaves the discrete Fourier transform of these 33 restricted summands. This sequence is supported at exactly one address. It cannot vanish there too by the all-translate lower bound. Fourier inversion forces **all thirty-three** summands to be present with proportional nonzero restrictions. More generally, if $r$ consecutive addresses must vanish then at least $r+1$ summands are needed, by the Vandermonde matrix on their frequencies. The same argument applies to consecutive projected labels after splitting into the three phase frequencies. Thus eight consecutive complete triples require at least nine modes in each nonzero phase row. The $w$-free construction has one such row.

There is also a field obstruction to omitting just one or two. Suppose the coefficient field is $K$ with $3\nmid [K:\mathbb Q]$. The image of $\operatorname{Gal}(\overline{\mathbb Q}/K)$ in $\operatorname{Gal}(L/\mathbb Q)$ has index prime to three, for $L$ the [degree-120 field](campaign61_scroll_descent.md). It contains the unique subgroup of order three since the quotient over the cyclotomic action has order twenty and the kernel is cyclic of order six. By the [geometric calculation](campaign61_scroll_descent_geometry.md#the-two-marked-stabilizers), $(1,2)$ cycles the three $w$ phases without transposing the scroll. Vanishing on a single graph at a projection therefore forces all three. One or two omitted addresses cannot work over such a field. Similarly a section which is an eigenvector for the cubic-phase action needs at least three omissions and one for the eleven-fold action needs at least eleven.

Neither condition excludes a general complex section using all 33 modes. The next comparison needs the actual intersection of the thirty-three restriction spaces, even when each one has a known dimension.
## Why a pair comparison cannot settle the first omission

The pair forecast fails in a strong sense. In one actual degree-395 block, **all 528 pairs of restriction spaces have a nonzero intersection**. Nevertheless at least 154 independent possibilities in one of those pair intersections are lost on adding just one more frequency. This is a linear problem on the actual scroll, before any averaging of the time readings.

Take
\[
 b_t=(32e_4+t a)\bmod 33,\qquad m_t=(395-|b_t|)/33,\qquad 0\le t<33,
\]
with least nonnegative residues. In this block the diagonal summands are precisely
\[
    x^{b_t} P_t(x_0^{33},\ldots,x_4^{33}),\qquad \deg P_t=m_t,
\]
by uniqueness of the remainder of $x_5$-degree less than 33. To compare a collection of these on one lift, form the componentwise minimum $r$ of the exponent rows $b_t W$ in that collection, and put $l_t=(b_t W-r)/33$. These entries are nonnegative integers since $aW=0\bmod33$. The ratio of any two monomial prefactors $x^{b_t}$ equals $y^{l_t-l_s}$ on the torus. Thus, dividing by a common nonzero torus factor, we compare the spaces
\[
            y^{l_t}P_t(y_0^2 y_1,\ldots,y_4^2y_0)
       \quad\text{in}\quad H^0(S,\mathcal O_S(D)),\qquad
                   D=(3\cdot395-|r|)/33.
\]
Use the original graph scroll $S$ including $y_5=w$. Taking the minimum over a larger set only multiplies an earlier comparison by a single common monomial, injective since $S$ meets the torus densely. On using all 33 spaces at once, a nonzero common element is also **sufficient** to omit a single translate in this block. Assign its 33 preimages Fourier coefficients of a delta at the missing address and roll each lift back to the original. The shared factor and the homogeneous phase are common across summands on that lift. Vanishing on the other lifts follows by density.

Each image has exact dimension $\binom{m_t+4}4$, since $8\le m_t\le11$ and the [degree-eleven restriction](campaign61_scroll_support.md#the-actual-rank-at-eleven) is injective. For a pair subtract $H(D)$ from the sum of these dimensions to lower-bound the intersection. The [pair check](../artifacts/campaign62/scroll_omission.json) has minimum **four**, attained for instance at $(1,9)$ in degree 30. At $(0,21)$ it gives $1365+1001-1717=649$ in degree 33. But frequency 22 has $m_{22}=8$, hence dimension 495. After identifying all three spaces in the common comparison, passage from the pair to the triple costs at least $649-495=154$ dimensions. This shows why even an honest shared reading of two addresses can be unusable at the next request. It leaves open whether the entire 33-fold intersection is zero.
