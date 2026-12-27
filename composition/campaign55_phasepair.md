# Cyclic power and the lost starting point

[Pilot](campaign55_julia.md#removing-the-marked-start) · [Calculation](fiftyfive/phasepair.py) · [Exact words](../artifacts/campaign55/phasepair.json) · [Checks](../test_composition55_orbits.py)

Take east E, north N and southwest D with complex velocities $1,i,-1-i$ and signed digits $1,-1,0$. For a word of length $n$ keep all the values
\[
 J_j=\sum_{k=0}^{n-1}2^k d_{j+k},\qquad 2J_{j+1}=J_j+(2^n-1)d_j
\]
with indices taken cyclically. These are the normalized second derivatives in the translated charts of the pilot at slope two. Forget the order of the values. Supply all cyclic autocorrelations of the complex velocities as well.

**The first failure is length 10, or 12 if the walk must close.** The exhaustive search takes one representative per rotation, keeps multiplicities in each list and compares integral real and imaginary lag sums in every collision. At ten there are two pairs among 5,934 necklaces. At twelve there are four closed pairs among 2,896 closed necklaces. At nine two closed pairs passed the multiset test alone and neither survives power. Marking one starting point and retaining full *aperiodic* power is a different experiment.

## No fixed window repairs the reading

Let $r\ge0$, $q=3+3r$, $u=EN$, $v=ND$, $L=E^{r+1}(ND)^r$, $R=D^{r+1}(NE)^r$. Each filler has length $q-2$. Write $H(a,b)=LaRb$. Compare
\[
              H(u,u)H(v,v),\qquad H(u,v)H(v,u).
\]
These length-$4q$ words contain $4+4r$ copies of each letter. All placements use the same gap interpretation as the pilot. As usual the starting origin is forgotten and translating a loop is allowed.

1. On a $4q$-th root $z$ with $z^{2q}=1$, the velocity polynomials agree since the halves add. On the other roots the halves subtract. The evaluations are $z^{q-2}(u(z)-v(z))(1\pm z^q)$ where the letters in a tile are interpreted as coefficients. Now $z^q=\pm i$, so the powers agree. This works for **any** common scalar coding of the three letters, including prime-index phase marks fixed by letter. It does not assert equality with marks varying freely by absolute date.
2. The digit difference of tiles is $2-z$, zero at two. Thus a reading is independent of every tile which it does not cut. Only starts at the second letter of a tile can depend on its type. At each of the two kinds of location, following L or following R, the two halves give the same unordered pair for both words. In fact changing a cut tile changes the reading by magnitude $2^n-1$.
3. Contiguous windows of the **joint** record (letter, reading) agree as multisets through length $q-1$. Each such window sees at most one tile. Translating by $2q$ exchanges the two possible contents there and leaves all relevant other readings unchanged. For the readings alone the result extends through $q$ because the affected single sites are spaced by $q$.
4. At length $q$ the only letter windows not covered by this argument run from a tile's second letter to the next one's first letter. The ones spanning R have endpoint pairs NE and DN on the first schedule, NN and DE on the second. Windows spanning L cannot cancel the difference since $L\ne R$. This rules out rotation equivalence and proves the exact threshold for joint windows. By the recurrence, any $q+1$ successive readings determine the corresponding $q$ letters. Hence the threshold for readings alone is exactly $q+1$.

The ordered jets can therefore correct a record even when every cyclic power of a fixed letter coding agrees. The price in consecutive sites on these examples grows linearly with the lap length. This concerns local windows supplied as an entire distribution. A specially chosen nonlocal probe has a different cost.
