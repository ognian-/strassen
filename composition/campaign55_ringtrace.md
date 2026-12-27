# Weighted guard traces on complete and clipped rings

[Protocol](fiftyfive/incoming_protocol.md) · [Pressure and normalizations](campaign55_radius.md#a-weighted-ring-trace-for-the-derivative-preserving-examples) · [Computation](fiftyfive/ringtrace.py) · [Results](../artifacts/campaign55/ringtrace.json)

## The unweighted arc can miss an exact endpoint signal

Read a ring from its first label $c+(2r-1)^2$, each corner once. Put $N=2^k=8r$. On the shortcut history $w$ of the site use the [linear inverse branches](campaign53_fractal.md#2-what-is-forced-on-the-real-line) $(22+t)/6,(33-t)/5$. At exponent one and $z$ zero bits the absolute inverse derivative is $6^{-z}5^{-(k-z)}$. Multiplying by $30^k$ gives the integer mass $5^z6^{k-z}$. Rejecting the word by the backward guard sets the mass and the count to zero.

Each full period traverses every address once, so the complete sum gives the real pressure sum in the pilot. For any length $L=aN+b$ take $a$ full periods and the remaining $b$ sites. For any nonnegative weights of total $T$ in a period, the residual sum lies between $\max(0,T-(N-b)\max w)$ and $\min(T,b\max w)$. The exact worst deviation from $bT/N$ is attained by a cyclic maximum or minimum length-$b$ window. The certificate computes both by one complete sliding pass. Each count or weight vector stores total, two actual window sums, sliding minimum and maximum, and $N$ times the maximum absolute deviation. These are endpoint tests. A consecutive line of labels gives the identical answer.

Take $L=\lfloor N/3\rfloor$ and the windows starting at offsets zero and $L$. Across the four preselected radii 32, 128, 512, 8,192 the two centres have identical **counts even on both clipped arcs** at both guards. But at radius 8,192 and guard 70 the first window changes from $11\,474\,333\,259\,442\,560$ to $11\,474\,573\,829\,442\,560$ in the scaled derivative. Its count stays 13,700. The second window loses exactly what the first gained.

This cancellation has an exact stopping date. For even $k\ge8$, changing $c$ from one to two gives a first-window scaled gain
$$
     11\cdot 30^{k/2-1}
$$
through $k=18$ at guard 70 and through $k=20$ at 94. Thereafter it gives zero. The second window has the opposite change throughout. To prove this, the three old boundary labels at offsets $jL$ for $j=0,1,2$ equal
$$2-j/3+N(-1/2+j/3)\pmod N$$
in binary integers. Their first $k-1$ letters are those of $2,5/3,4/3$ respectively, with the $k$th bit flipped by exact binary valuation. The three rational histories reach the $1,2$ cycle by
$$
    5/3\to3\to5\to8\to4\to2,\qquad
    4/3\to2/3\to1/3\to1.
$$
This gives $k/2-1,k/2+1,k/2-1$ one bits. All three pass through the stated cutoffs. The verifier applies the guard at every even length through 26, where the three **common prefixes of length 25** already require ceilings 125, 206, 125. Longer prefixes cannot restore passage. Subtract the endpoint masses. The counts agree at both ends for all these even lengths.

## Testing the independent heat predictions

Condition on passing, scale the inverse derivative by $5^k$ and put $t=\log(6/5)$. This gives the conditional expectation of $e^{-tz}$. Without the guard it is $(11/12)^k$. Two further controls match the actual conditional mean $\mu$ of $z$. Independent equal-bias bits give $(1-\mu/(6k))^k$. The [random cube model](retrospective/dimension.md) at clock one and $d=2\mu$ gives $(6/7)^\mu$. These are distinct hypotheses even before the experiment. No time evolution is inferred from a derivative at a single site.

| 16 bits | Unrestricted bits | Actual conditional | Matched independent bits | Matched random cube |
|---|---:|---:|---:|---:|
| 70 | .248532 | .297006 | .306168 | .348115 |
| 94 | .248532 | .288722 | .297092 | .339240 |

The strict ordering holds on all eight tested complete rings with guards. The archive uses outward billionths, with alternating Taylor bounds for the logarithm and exponential in the last column. The first strict increase follows generally for any nonconstant guard on complete addresses. Changing a zero to one decreases the corresponding backward update at every admissible height, so passage is increasing in the bits. The exponential weighting changes the fair law to independent bits favoring one. Coupling by common uniforms strictly increases passage probability because a pivotal edge exists. The other comparisons are finite findings.

## Holding integer jets fixed

For $F(z)=z+1/4-(z/2+1/4)\cos\pi z$ take
$$F_\sigma=F+\tfrac{\sigma}{2}\sin^8(\pi z)\cos(\pi z),\qquad \sigma=-1,0,1.$$
These agree through order seven at every integer. On ring 32 we also measured the anchored sum $\sum_{w\text{ passes}} |L_w'(5)|$ for the selected two inverse strips of each function. Using a common terminal point avoids optimizing the derivative of a long composition. The anchored and supremum sums have the same exponential growth by [bounded distortion](campaign54_dimension.md#why-there-must-be-a-strict-gap). The anchored values at length eight are a separate finite measurement.

| Sign | Guard 70, times $10^6$ | Guard 94, times $10^6$ |
|---:|---:|---:|
| −1 | (4.690, 4.691) | (4.741, 4.742) |
| 0 | (9.275, 9.276) | (9.405, 9.406) |
| 1 | (17.840, 17.841) | (18.174, 18.175) |

The driver inverts each branch over an interval by directed dyadic bisection. It encloses the derivative on the resulting interval with the [LIV second-derivative bound](campaign54_dimension.md#finite-analytic-examples), multiplies the reciprocal with outward rounding, and sums bounds in units of $10^{-24}$. The distinct infinite dimension intervals in the last columns of the archive are carried from the LIV pressure calculation, in units of $10^{-8}$. This checks the reverse implication directly. Even the whole list of integer jets and passing words does not supply the weighted ring readings without an interpolating map. The [infinite calendar](campaign55_ringhistory.md) uses a different weight coming from four rounding phases.

Run `python -B -m composition.campaign55 ringtrace` and `python -B -m unittest test_composition55_ringtrace`.
