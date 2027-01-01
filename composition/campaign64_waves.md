# Can a transported product protect the sign of a wave comparison?

[Forecast](campaign64_waves_predictions.md) · [Frozen comparison](campaign63_waves.md#one-transposition-per-arc-chosen-once-for-both-origins) · [Context protocol](context/README.md) · [New evaluator and experiment](sixtyfour/waves_labels.py) · [All pairs](../artifacts/campaign64/waves_labels.json) · [Tests](../test_composition64_waves.py)

## First establish which sign changed

The weakest loss against the matched translated frequencies is already real **in the finite jump model**. At the two origins the new independent evaluations of the translated contrasts have signs certified by absolute errors below $2.2·10^{-7}$ per origin. They give $-1.10909169·10^{-6}$ and $-8.03998395·10^{-6}$. The first is the sensitive one. These bounds pay for field evaluation, projection, summation and subtraction. They do not address truncation to eight ordinates, the validity of the finite jump model as a forecast, omitted higher derivatives or the accuracy of the decimal frequencies as approximations of analytic zeros.

Keep the eleven rings of the third band at radii $15655,\ldots,15665$, both absolute origins, the [historical wheel and spectra](campaign62_waves.md) including the translated and successor panels, and each archived score. Let $M$ be the signed projection within the current origin. A cell consists of one residue modulo 30 within one arc. On each cell take the odd part and remove its slope. At 15660 remove the two additional projected angular rows jointly on each side. The fitted jump constants of the endpoint controls vanish because the wheel is constant within each cell. The subtracted wheel in the target vanishes too. With $Y(v)=(\log v)\mathbf1_{v\ {\rm prime}}$ let
$$
 N(G)=2\langle Y,MG\rangle-\|MG\|^2,\qquad
 G(v)=W(v)\mathop{\rm Re}\sum_\omega -2v^{-1/2+i\omega}
      \left(1+\frac{3/4-\omega^2-2i\omega}{24v^2}\right).
$$
Measure the **numerator** $N(G_0)-N(G_j)$ of the improvement in squared error over control $j$, using the same positive normalization on both sides. A zero control gives $N(G_0)$. The replay agrees with the archived three contrasts per origin to within $10^{-8}$ in these unnormalized units. The shared moves of LXIII still reverse the translated sign simultaneously, giving $.0005965841,.0005881271$. We only change the admissible moves after that test passes.

### Rounding ledger

Use the supplied frequency strings as exact decimals and IEEE binary64 round to nearest in the array operations. The error argument below also allows dot products accumulated in any binary tree and fused multiply-add. The inputs are far from underflow, ignoring zero terms. Let $u=2^{-53}$ and $\gamma_j=ju/(1-ju)$.

* On each ring use $C=4r^2+1$ and the exact binary coordinate $x=(v-C)/65536$, with $|x|<1$. For each of the two exponents $\alpha$ in the formula the coefficients update by $(\alpha-k)65536/[C(k+1)]$. With $C>980000000,\ \omega<41015$, the first 32 multiplier norms are at most $2.75/(k+1)$. Later ones are below $.087$ by the triangle inequality. Initial absolute contributions per panel sum below $.00052$ before the wheel. The degree-31 remainder is at most $.00052·2.75^{32}/(32!·.913)<3·10^{-25}$.
* Compute coefficients at 52 decimal digits. The argument $\omega\log(C)/2^{20}$ is below one and the decimal natural logarithm and square root are correctly rounded. The complex Taylor sum through term 59 has error below $10^{-45}$ including input and operations. Indeed successive term errors satisfy $e_{k+1}≤e_k/(k+1)+10^{-48}$ and adding the 60 terms costs below $10^{-48}$ per addition. Twenty squarings amplify this by at most $3^{20}$, including a further $10^{-48}$ per step. In the coefficient recurrence all consecutive products of the norm bounds are below $e^{2.75}<16$. Even allowing $10^{-45}$ per update, the total coefficient error stays below $10^{-29}$. The evaluator checks the coefficient absolute sum below $.01$. Conversion, Horner evaluation and multiplication by $W∈\{0,15/4\}$ together cost below $4·10^{-16}$ using $3.75·\gamma_{66}·.01$. For $\log v$ the degree-four expansion about $C$ has $|v/C-1|<.00007$, so the remainder, conversion and rounding together cost below $10^{-14}$.
* Raw values have magnitude below $.002$. The odd part has sup norm at most one as an operator, and the rank-one slope projection has sup norm at most $1.51$ by summing absolute centered indices. These indices and their squared sum are exactly represented. With at most 523 terms, $\gamma_{530}·1.51·.002$ covers the added slope error. Thus the odd detrended entries err by less than $2·10^{-15}$.
* At the central ring let $H$ be the two raw four-point rows and $P$ their odd detrended versions. Use $H$ on that detrended input. The exact Gram matrix is
$$
 PP^t=\begin{pmatrix}2&1\\1&2\end{pmatrix}
 -\frac{87^2}{522(522^2-1)/12}
 \begin{pmatrix}2&7\\7&25\end{pmatrix}.
$$
  Its determinant exceeds 2.9. Explicit inversion has entry errors below $10^{-14}$ and row norm below 1.1. Each $P$ entry has absolute value below $.52$ with error below $10^{-15}$ from the sparse half-integer slopes. Each $H$ reading uses four entries, with error below $9·10^{-15}$. Applying the inverse and returning along $P$ therefore costs less than $2·10^{-14}$ more per entry. Use **$3·10^{-14}$** for each projected value everywhere.
* The checker bounds the final magnitudes by $10^{-5}$, the number of labels per origin by 1.4 million and the number of nonzero jumps by 80,000. For the two cross terms take $4·80000·21·3·10^{-14}$ for the field error and $4·80000·(21·10^{-5}\gamma_{80010}+10^{-19})$ for summation and logarithms. For both energies the bound $2·1400000·(2.01·10^{-5}·3·10^{-14}+1.01·10^{-10}\gamma_{1400010})$ suffices. Together these leave room below the stated $2.2·10^{-7}$ even with final additions and subtraction. Each intervention merely permutes the same jump support. Evaluating a fixed set of 88 gains separately costs less than another $10^{-9}$ by the same entry bounds.

## A common transposition after a seam displacement

Mark each **arc position** with an incoming product, advancing one block per position along either of the actual [eighteen-block spiral letters](campaign62_waves_motion.md#one-product-four-movements) $U_8,V_8$ in repeated order. Keep the full action on all eight products. This is a new registered field. The closing step carries no extra letter. Demand the same reading at both ends of a swap even if its starting phase is unknown and either path is used. Each of the two sequences of successive permutations has least period 144, by comparing every cyclic shift of its first return to identity at a block-word boundary. Thus the permitted differences form $144\mathbb Z$. The physical residue constraint intersects this with $30\mathbb Z$ giving a stride of **720**. Testing only the two actual starting products at one known phase would be weaker.

Require a common pair for origins one and two and keep the pair in the same arc after displacing the seam one position either way. For definiteness withhold two positions at each end of the origin-one arc. This is one stricter holdout on the right. The original signed scores at each origin remain the target. For every prime choose the extreme composite in its surviving stride class under the sum of both projected forecast differences. The maximum possible prime-prime change is bounded by the range of prime fees times the range of their summed readings. Both prime-composite extremes beat that bound on every arc in the numerical evaluator. Keep the very same seam holdouts in the free-product control.

| Summed-score choice | Origin one | Origin two |
|---|---:|---:|
| Lowest without product match | −.000597718 | −.000603912 |
| Highest without product match | .000596109 | .000588048 |
| Lowest with product match | −.000492414 | −.000498684 |
| Highest with product match | .000489697 | .000482682 |

Thus even requiring identical action on *all* incoming product classes at every registration loses the sign. Both directions use one common list of 88 absolute exchanges. The sign statement needs only the indicated witnesses, with errors far smaller than either gain. We make no certified ranking claim between numerically near-equal choices. Reversing the transfer, these pairs change a wave sign while preserving every registered product entry, so even complete product readings of this kind cannot be a sufficient statistic for the weighted jump comparison.


## The angular obstruction recurs on a spiral

[Weight and height experiment](sixtyfour/waves_placement.py) · [Receipts](../artifacts/campaign64/waves_placement.json) · [Angular question](campaign64_plan.md#4-what-replaces-the-missing-measurement) · [Prior shared offsets](campaign63_sharedangle.md) · [Switched Julia certificates](campaign63_waves.md#a-cut-inside-one-physical-julia-observation)

Return the two weights $1/4,5/8$ to the actual spirals. Start with a population distributed over transported products $(1,5)$ of $U_8,V_8$. Entire populations undergo the same subsequent cuts. We are given the exact disconnected fraction on a chosen trit state. This is a population measurement. A single random binary observation would be a different channel. The physical receiver is the switched six-window receiver at the eighteen-block length. Its disconnection is an OR on the six certified bits by the common 31 radii and 116 transition checks. Use both words and allow a single $B$ between windows. All 243 zero-sum trit states are retained. Apply $A,B$ to the ordered pair in temporal order. The alternatives are
$$
      (1,5)\xrightarrow{A}(3,7)\xrightarrow{B}(2,6)
      \xrightarrow{B}(3,7).
$$
A common state reveals the weight exactly if it has *unequal* bits at **every** permitted placement. The possible measured eighths are then $\{2,6\}$ and $\{5,3\}$, disjoint even if orientation is hidden. Equal bits give 0 or 8 under either weight. For a list of tests on identically prepared fresh copies it suffices to hit every permitted placement at least once. This is also necessary since two weights at any unhit placement give the same entire list.

Consider three possible placements for that final internal cut, including an alternate preparation with $B$ already undone.

| Incoming products | Cut after window | Number of useful states |
|---|---:|---:|
| $1,5$ | 1 | 14 |
| $2,6$ | 2 | 10 |
| $3,7$ | 5 | 22 |

**Every pair has a common state and the three do not.** In table order the witnesses on pairs $(1,2),(2,3),(3,1)$ are states 38,135,116. The intersection of all three sets is empty by the full mask comparison. Two states therefore suffice, including when the placement is never disclosed. Among all triples from the twenty $B$ placements on the four classes differing by four there are exactly two such obstructions, the other at $(0,4;5),(2,6;1),(3,7;4)$. Here $(0,4)$ is accessible by $B$ on $(1,5)$. For $A$ there are none. This is a discrete counterpart to the search for pairwise admissible but jointly impossible angular offsets. No continuous angular law for these masks was assumed.

The reverse test prices an actual displacement of the seam. Put window boundaries 60 degrees apart, with the nominal cut at the switch between the second and third possible settings. Under any unreported positive allowance below 30 degrees, in particular 11.25 degrees, the cut may take either of those two settings. This is a specified two-position registration rule. On products 1,5 the useful counts as the seam runs from one to five are 14,6,0,2,4. No number of fresh repeats helps at seam three. Yet after the switched measurement the *carried* product pair is 0,4, separated by ordinary state 0. With an internal cut compulsory, the worst case costs exactly two measurements and one cut, since the first is useless at seam three. For products 3,7 the later product pair 2,6 cannot be separated by any ordinary state. Merely moving a purchase to a later date can destroy its value as well as restore it. This is the [reply-timing test](campaign64_movement_rounds.md) on a different physical channel.

## The first harmonic and the return weight protect different coefficients

Keep the [perimeter counts](campaign63_waves.md#two-frequencies-on-the-same-height-count), a quarter of the primitive projective count at each square height, $H(n)=\varphi(n)$. Admit all $4h$ perimeter positions instead at one $h>1$. This perturbs the count by $\delta=h-\varphi(h)$ there only. Recompute the first side-frequency prediction $c=H*(\mathrm{id}\,\mu)$ and the positive logarithmic derivative $t=(H\log)*H^{-1}$. These are forecasts derived from counts, not measured physical angles. The true folded-angle values still obey $A(2)A(3)\ne A(6)$.

Write $e_h$ for the single-position count. The changes are
$$
 \Delta c(n)=\mathbf1_{h\mid n}\delta(n/h)\mu(n/h),
 \quad
 \Delta t(n)=(\log n)[e_n]\log(1+\delta e_h*H^{-1}).
$$
The second formula follows by differentiating the formal convolution logarithm. Its powers are finite coefficient by coefficient. The reciprocal is $H^{-1}(n)=\prod_{p\mid n}(1-p)$ by multiplying $\mathbf1$ with $\mathrm{id}\,\mu$. No coefficients below $h$ or outside its multiples can move. Inside those multiples even a zero can arise for different reasons.

* At $h=5$, $n=180$, the quotient 36 kills the first response. Only the linear term contributes in the logarithm, changing the answer by $2\log 180$.
* At $h=6$, $n=36$, the first response changes by 24. In the logarithm $4H^{-1}(6)-4^2/2=0$ protects the coefficient exactly. The second use of the same installed error restores the answer lost at first order.

The checker builds the physical counts through 180. It independently computes logarithm coefficients by the additive degree $\Omega(n)$ counting prime factors with multiplicity, then checks the promoted heights against every earlier coefficient. Multiplication by $\log n$ gives the reported units. Thus a miss at one height can masquerade as an intact harmonic or an intact return measurement. These stress tests do not revise either of the previously scored wave fields.
