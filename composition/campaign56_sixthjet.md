# LVI · When a common entire family first detects a change of walk

[Protocol](fiftysix/history_forecasts.md) · [Local family](campaign55_julia.md#the-chart-and-the-clock) · [Clock rule](campaign55_pairedstrips.md) · [Exact calculation](fiftysix/sixthjet.py) · [Phase pairs](../artifacts/campaign56/sixthjet.json) · [Independent substitutions](../test_composition56_sixthjet.py)

The [LV closed pair](campaign55_phasepair.md) admits two surprising tests with the original entire maps. At slope two, **one based cubic jet recovers the entire word at every length**, with no power measurement. Under the wave coupling the first closed pair needs **order six** to distinguish every unknown starting phase on the ordinary clock. An ordered product of cubic and quartic terms is decisive. Even the whole germ cannot undo a different ambiguity caused by erasing the alignment between the two clocks.

## Keep the family fixed

Use the translated charts $Z\mapsto c_{j+1}+H_{a_j,d_j}(Z-c_j)$ of the pilot with $h=1/2,\ u=z-h$, and $s=8$. In all experiments the local integer rule is one shortcut step per chart, and all integer derivatives through seven are fixed. The clocks vary the gain labels, as in LV. Write
$$
 K=8+4\pi^2,\qquad C=K(1+\pi/2)-\pi^3/12,\qquad
 B=K(\pi/2+K/8)+\pi^4/6-\pi^3/12>0.
$$
Expanding the Gaussian and $\cos^8(\pi u)$ gives
$$
 H_{a,d}(h+u)-h
 =a u+ad u^2+(C-Ka)u^3+(B-Kad)u^4+O(u^5).
$$
The return is measured at $c_j+h$, in these coordinates. For every comparison of two words, a separating order means that **no pair** of allowed starting phases, one on either word, gives equal jets through that order. Distinguishing the two complete phase distributions can be easier.

## The first lost bit and its exact cost

Use steps $E,N,D$ with velocities $1,i,-1-i$ and signed digits $d=1,-1,0$. Fix any supplied sequence of positive slopes $a_j$. Put $A_j=\prod_{i<j}a_i$ and normalize the successive germ by the accumulated slope. For a word of length $n$ its normalized quadratic and cubic are
$$
 Q=\sum_j A_jd_j,\qquad
 R=\sum_j (C/a_j-K)A_j^2 + Q^2-\sum_j A_j^2d_j^2 .
$$
Each new quadratic contributes $A_jd_j$ and multiplies the old quadratic by twice this amount in the cubic. Summing all cross terms proves the identity.

With $a_j=2$ the last sum reads the support in base four. At fixed support even the sign decisions are unique from $Q$, since the last changed sign weighs more than every earlier one combined. The same proof works whenever $a_j\ge2$ or all $a_j\le1/2$ by going in the appropriate direction. For a constant positive rational slope except $1/2,1,2$ the quadratic alone works by the [rational-root argument](campaign55_julia.md#removing-the-marked-start). Thus only slope one remains exceptional for **whole cubic** recovery among positive rationals. At one any two permutations with the same letter counts agree through cubic. These statements require the same known slope schedule on the compared dates.

At two the first blocked inversion is $EN,ND$, with $Q=-1$ and support values 5 and 1. Appending a common suffix preserves equality of the quadratic and the cubic difference. For the decision to answer any future request for a letter or for the cubic return, retaining $Q$ first, the least worst-case number of auxiliary messages is precisely
$$
                        F_{n+1},\qquad F_1=F_2=1 .
$$
Indeed, let $N_n(t)$ count length-$n$ expansions of $t$, initially concentrated at zero. Then
$$
 N_{n+1}(2t)=N_n(t),\qquad N_{n+1}(2t+1)=N_n(t)+N_n(t+1).
$$
Each adjacent pair $(x,y)$ gives descendants $(x,x+y)$ and $(x+y,y)$. Thus the sorted larger and smaller entries are bounded by $F_{n+1},F_n$ at every depth, with $F_0=0$. Starting at $(1,0)$ and retaining the larger coordinate each time attains equality. Every expansion in a fibre needs a different message, and its index in that fibre suffices. Decoding the index, appending and re-encoding is a legal update if the length and quadratic are supplied. This is a finite-length storage price with unrestricted computation. It does not impose closure on the word.

For an explicit closed comparison use
$$
 W=EENDENENDDND,\qquad V=EENDNDENDDEN .
$$
These are the zero-filler-parameter members of the LV family. At two the two quadratic multisets agree, with 20 tied pairs among $12^2$. The cubic removes every tie. At $1/2$ there is no quadratic tie on those words, and reversing both exchanges the two results. At slope one all phases agree through cubic but **quartic suffices**, also after reversal. To verify it let $x_i=\sum_{j<i}d_j$ and $y_i=x_i^2-\sum_{j<i}d_j^2$. With $c=C-K$ the quartic for a closed balanced word, after removing $nB$, is
$$
         c\sum_i(2id_i+3x_i)+\sum_i d_i(2y_i+x_i^2).
$$
This follows by composing one more step into the running quadratic $x_i$ and cubic $ic+y_i$. For $W$ the possible coefficient pairs are $(-11,6),(1,-2),(13,-10)$. For $V$ they are $(-17,10),(-5,2),(7,-6)$. The certificate includes the two reversed lists. All comparisons use the [LV rational enclosure for $\pi$](fiftyfive/pairedstrips.py).

## Unmarked clocks and the first order-six test

Now take $d_j=0$ in the map and $a_j=2^{p_j}$ with $p_j=x_j s_{j+b}$, where $x_j=\Re v_j$ and the signs $s$ cycle through $(1,-1)$ or $(1,1,-1)$. This is precisely the LV frequency $\pi/\log2$. Keep all relative origins $b$ and every cyclic rotation of the resulting gain stream. The lap has the least common multiple of the two supplied lengths. The original two five-site LV placements still separate at order three on both clocks. Their lengths are coprime to both clock periods, so each relative origin is included by rotation. Moving only a single chart centre vertically, for instance $1+2i\mapsto1+3i$ in the left placement, is invisible at **every** order on both clocks. This is a geometric perturbation control, with no assertion about whether it is an allowed change of parent for the historical index list.

For $W,V$ there are 24 phases per word on the shortcut clock and 36 on the ordinary clock. Among cross-word phase pairs, 288 respectively 432 have equal multipliers. Quadratics vanish. Cubic separates all 288 and **386 of the 432**. All 46 remaining pairs survive through degree five and separate at six. Every surviving pair has relative origin $b=2$ on both words in zero-based notation. If the origin is fixed at zero, cubic suffices even on ordinary time. At LV filler parameters one and two, order three suffices on both clocks even with unknown origin. These are finite phase results.

Here is the obstruction. Normalize the $j$th germ by feeding in $A_j u$ and dividing the output by $A_{j+1}$. These intermediate scalings telescope. Its cubic and quartic become
$$
 c_j=C U_j-K V_j,\quad e_j=B Y_j,\qquad
 U_j=A_j^2/a_j,\ V_j=A_j^2,\ Y_j=A_j^3/a_j .
$$
The normalized cubic is $\sum c_j$. The archive checks both sums $U,V$ exactly and separates every unequal pair at equal multiplier by bounding $C\Delta U-K\Delta V$. For the 46 tied pairs even the **multisets of $(A_j,a_j)$** agree. Hence all single-term sums agree to every order. The extra term at order five is $3\sum_{i<j}c_i c_j$, still symmetric. At order six the interactions are
$$
 \sum_{i<j}(3 e_i c_j+4c_i e_j).
$$
Subtract three copies of the symmetric cross sum. The remaining difference between returns at equal multiplier, after normalization, is exactly
$$
 B\left(C\,\Delta\sum_{i<j}U_iY_j
       -K\,\Delta\sum_{i<j}V_iY_j\right).
$$
For instance at positions zero on $W$ and one on $V$ at $b=2$ the two rational differences are $3639/32,-277/2$. Across all 46 the absolute bracket is greater than 7 by directed rational comparison. This is the first asymmetric interaction of these orders. The test substitutes independent small rational coefficients in the original maps and composes directly, to check the ordering and all integer multiplicities.

The unmarked term in parentheses is the same kind of **ordered second-level sum** used in the [marked route algebra](route_words.py). In reverse one can read this sum by removing symmetric terms from a return coefficient, provided the common multiset is actually available. A disagreement at degree five within one of these fibres would contradict the symmetry argument.

## Exactly which displacement does a measured slope force?

For fixed $d=0$ the difference of the direct strip derivatives at $z=4.5$ is exactly $-255 e^{-128}\Delta a$. Here $u=4$ and the logarithmic derivative of the window is $-16u$. Thus one measured slope per date recovers the whole gain word for this finite family. On $E,N,D$ the least separation is $(255/2)e^{-128}$ and strict absolute error less than half of it suffices, assuming the rule and units are known. With $a$ fixed and variable $d$ the corresponding difference is $-1016 a e^{-128}\Delta d$. Integer derivatives are useless for this distinction. Neither sensitivity statement extends to the unrestricted [simultaneous interpolation theorem](campaign55_pairedstrips.md#is-one-family-enough-for-several-independent-dimensions).

On $E,N,D$, known clock origin now determines $x_j$ and hence the letter. For an unknown origin each candidate gives the single trial reconstruction $x_j=p_js_{j+b}$. Check periodicity and closure on the actual supplied length. Two respectively three messages always suffice to resolve any surviving ambiguity. Both bounds are sharp even on closed walks. At three letters $END$ and $DNE$ have the same measured streams on **both** clocks by changing the two origins. With zero origins for $END$ the streams of powers are
$$
              (1,0,-1,-1,0,1),\qquad (1,0,1).
$$
Use origins one and two for $DNE$. No shorter nonempty closed walk exists. Repeat the two schedules arbitrarily often to get literally repeated gain necklaces. Their corresponding guarded dimension pairs **must be equal** for every single family indexed only by gain, since the maps in local coordinates coincide. Even if the streams are merely cyclic shifts the [phase argument](campaign55_pairedstrips.md) enforces equality. Distinct gain necklaces with finitely prescribed jets can, by contrast, receive the independent dimension assignments proved there.

At six letters the ordinary stream $(1,1,0,-1,-1,0)$ permits $EENDDN,EDNDEN,DENEDN$. Two different nonzero letters must occur for each balanced three-letter walk, so at length three at most two reconstructions can pass once the zero position is known. Thus six is first for three messages. On all balanced six-letter words there are 126, 54 and 12 distinct ordinary readings with one, two and three reconstructions, respectively. Using both clocks on the same dates leaves 36 double fibres and 468 singletons. Revealing one alignment instead removes every ambiguity. This is an exact decision test for [piecewise RDIC](campaign54_maskreplay.md). Distinct reconstructions need distinct retained states because some disclosed date requires a different answer. A present-day decision using only a guarded dimension has no such separation on the first repeated necklaces. The cost depends on the later use.

Run `python -B -m composition.campaign56 sixthjet` and `python -B -m unittest test_composition56_sixthjet`.
