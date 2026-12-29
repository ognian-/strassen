# Three trace reversals on a single guarded cycle

[Forecast](fiftyseven/traceray.md) · [Earlier stride](campaign56_rayorders.md) · [Moments with the old marks](campaign57_raykeys.md) · [Full enumeration](fiftyseven/strideturns.py) · [All rows](../artifacts/campaign57/strideturns.json) · [Root bounds](fiftyseven/_tracelimit.py) · [Individual price checks](fiftyseven/firstturns.py) · [Root brackets](../artifacts/campaign57/firstturns.json)

Keep the actual two switch energies and final chord of LVI. On a $k$-block list retain $n=4k+1$ sites. Replace only the stride seven in the guard by $s$ and use $V_j=E_{sj+4}-E_{sj+3}$. Run all coprime strides $1\le s\le\lfloor n/2\rfloor$ except seven on every balanced canonical reverse-and-interchange pair. The opposite stride reverses the order, preserving the independent sets. Since $s$ is invertible, the sum of the increments vanishes and reflection gives the reciprocal trace again. These are modified time schedules on the same energies. They are separate from the [fixed seven-step interpolation](campaign56_slotguard.md).

**The old one-crossing behavior fails twice.** At six switches there can be two reversals, so even the near and far signs together can miss an interval of the opposite order. At ten there can be three. The new rows give the following exact counts on $x>1$.

| Blocks | No crossing | One | Two | Three |
|---:|---:|---:|---:|---:|
|4|0|7|0|0|
|6|8|45|1|0|
|8|48|189|6|0|
|10|574|1,451|64|1|

The exact signed third moment still leaves **13 classes with different crossing counts**. For example at stride one `AABBAB` and `BABBAA` have the same $M_3=1228001040$. The first reverses and the second never does. Their adjusted signs at two differ. On the full 2,394 comparisons, **the exact signed fifth alone** gives 2,367 classes and determines the full antisymmetric Laurent polynomial even if the stride and size are not public. Here $M_i=\sum_j j^i [x^j]T$. The stronger identification follows by comparing the full coefficient arrays inside every repeated class. The signs of the third and fifth leave 55 classes with different near-versus-far decisions at known stride and size. These findings are census statements, with the longer stride-seven test [reported separately](campaign57_rayextension.md).

## Certificates

Let $D(x)=T(x)-T(1/x)$, let $d$ be the highest exponent and put $y=1/x$. Form $F=y^dD(1/y)$. Divide out its factor at one by repeatedly taking partial sums of the coefficients in ascending order, dropping the last zero. Each row has multiplicity three at one. Then bound positive roots on $0<y<1$ by the variations of the remaining coefficients. Additional passes may be useful. Multiply the remaining polynomial by $(1-y)^{-1}$ and keep partial sums including the last entry. This represents a convergent series on that open interval with a constant tail of the near-end sign. Another pass has a tail of the same sign provided its partial sum at the last stored entry already has that sign or is zero. This condition is checked after every pass. The code counts the tail as well, even after a zero.

For a real convergent series with finitely many changes of coefficient sign the bound follows by induction. Divide by the monomial at the last index of the first sign run, then differentiate. Negative powers in that run acquire the next sign and the constant term vanishes. The number of variations drops by at least one, allowing a finite Laurent shift. Rolle's theorem bounds the original number of zeros counted with multiplicity on the open interval. The fixed-sign case starts the induction. Every row reaches its lower bound from exact sign changes in at most 29 additional partial-sum passes. Thus no undetected double roots remain.

As an independent polynomial coordinate put $z=x+x^{-1}-2$. Dividing $x^j-x^{-j}$ by $x-x^{-1}$ gives coefficients $\binom{j+i}{2i+1}$ at degree $i$ in $z$, by the second-order recurrence. This supplies another variation test. On `BBABABBAAA` at stride 16, both bounds allowed two zeros while the first sample grid showed no change. Exploratory refinement found a positive reading at $11/8$ between negative readings at $5/4$ and $3/2$. This extra point was included on the final grid. The bounds and exact evaluations certify the two roots independently of how that point was found.

## Decisions on the original energies

Each displayed integer $a$ means one simple zero strictly between $a/4096$ and $(a+1)/4096$. The signs in the penultimate column are at two in order of common denominator, original and primitive. The last column charges consecutive actual energy readings to distinguish the history from its own reflected partner, with the origin hidden.

| Word | Stride | Initial sign | Root brackets | Signs at two | Readings |
|---|---:|---|---|---|---:|
| `ABBA` | 1 | $+$ | 4995 | $---$ | 9 |
| `ABBABA` | 9 | $-$ | 4298, 6479 | $-++$ | 17 |
| `AAABBABB` | 4 | $+$ | 4371, 7017 | $+++$ | 20 |
| `AABBBAAB` | 4 | $-$ | 4512, 9933 | $+++$ | 19 |
| `ABAABABBBA` | 12 | $-$ | 4297, 5917, 6368 | $++-$ | 27 |
| `BBABABBAAA` | 16 | $-$ | 5294, 6063 | $-++$ | 20 |

The forecast of a reversal on the first opposite-end pair succeeds at stride one. The four-block case has just the one crossing before two. For `ABBABA` the adjusted sign is negative again at **every integer** above one and becomes positive in between. At two the realized denominators have exponents 607 and 604, reversing that decision. For the triple crossing the exponents both equal 1642 but the contents are 128 and 8. Dividing by those contents reverses the decision. Across the new census at two the original sign differs from the adjusted one in 1,010 rows, and primitive from adjusted in 1,052. Division changes the realized order in 366. The [individual archive](../artifacts/campaign57/firstturns.json) keeps the first such integer on $2,\ldots,17$ or records absence in that interval.

Every price includes the first reading. A positive forward return adds the remaining movement to complete one physical lap of $4k+1$ dates. On the two-root example `AABBBAAB` the first reversal and the transition between integers two and three are different decisions. The interval tests use the explicit trace. They do not extrapolate the first local sign or its fifth moment.
