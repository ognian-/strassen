# Two ways an average can erase the eighth coefficient

[Predeclared contrasts](fiftyseven/mixtures.md) · [Construction](fiftyseven/mixtures.py) · [Exact counts and signs](../artifacts/campaign57/mixtures.json) · [Single-record obstruction](campaign57_nocancel.md) · [Tenth coefficient](campaign57_tenth.md)

Choose a complete physical walk once and measure its dimension, averaging the **answers** in the stated proportions. Every constituent sign word is balanced and ends at $-1$. The prices below are integer weights implementing the distributions. No independent sampling at individual dates is permitted. Observing the selected word itself would give more information.

## Three records with one ordinary power list

At length twenty code 23255 and the following mixture have identical ordinary powers and mean dimension through order nine. Codes read low bit first as in [the census](campaign57_tenth.md).

| Other record | Multiplicity |
|---|---:|
|38575|390352832033131466743410242582345249|
|44845|58282861338349020435935967317235414|

The code chooses two independent changes from the same ordinary power class. If their nonzero eighth differences are $x,y$, take coefficients $(y,-x)$, clear denominators and reduce to coprime counts. The three individual eighth readings are distinct. Hence the mixture is unique for this designated target and the two named alternatives. Both probabilities are positive. One alternative alone cannot do it. The product correlation at lag three differs in the averaged records. The fixed guard likewise distinguishes the two distributions.

Let $F_i(s)$ be the difference of the expected mean pressure coefficients at trial dimension $s$, and let $G=n\log2$. Then $F_8(1)=0$ but $F_8'(1)\simeq-0.00885844$. The general-$s$ weight in LVI is a polynomial of degree at most eight, so exact integer nodes zero through eight recover the derivative by interpolation, checked against a ninth node. The tenth dimension difference satisfies
\[
 G^2\Delta\overline{d_{10}}
       = G F_{10}(1) + \frac n4 F_8'(1)
          +\frac{2187}{2048}\Delta\mathbb E[B^2].
\]
Here $B$ is the consecutive triple sum. The second coefficient is $n/4$ at one, and an additional term proportional to $F_8(1)$ vanishes. All comparisons use complete physical records separately. The sixth harmonic at nonzero compass frequency deserves care when neighboring powers differ. Its four-site contribution involves $D_2$ only, and the common fourth harmonic cannot couple to its frequency four. The order-six terms at frequency two involve only pair correlations, by the four-against-two argument. In this example $D_2$ vanishes as well. Thus the remaining lower contributions cancel. With the counts divided by their total, $F_{10}(1)\simeq15.47657$ and the two correction terms sum to about 68.29946. The signed difference is strictly positive by the exact enclosure in the verifier.

## Erasing the whole eighth-order dependence on trial dimension

At eighteen take seven independent measured product-correlation differences, each between two records of **equal ordinary power**. Their span contains the nonzero symmetric coefficient vector at period eighteen of
\[
               z^4(z-1)^2\prod_{b=2,4,8,16}(z-b)(bz-1).
\]
Solve in those seven columns over the rationals. Clearing the coefficients, reversing the sides of negative terms and combining repeated words gives 31,788,365 copies per side. The two distributions of ordinary powers agree. They may take several values. The difference vanishes at lag two and its polynomial vanishes at all four geometric bases. The general-$s$ formula therefore kills the entire eighth coefficient. In particular the derivative above is now zero. This confirms why varying only the trial dimension cannot always recover the observation.

Yet at lag four the unnormalized difference is $-16,384$ and the summed guarded second moment differs by $-1,385,480,800$. Both effects occur on the actual records with the same weights. The exact census and these constructions together distinguish cancellation in distributions from cancellation on a single pair. The amplitude theorem uses the integral spacing of the possible differences on the latter.
