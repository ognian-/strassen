# One log reading before and after averaging

[Board and controls](campaign56_returnlayers.md#a-family-of-minimal-relations-of-unbounded-order) · [Protocol](fiftysix/layer_signal_contract.md) · [Driver](fiftysix/layersignals.py) · [Exact ties and frequency choices](../artifacts/campaign56/layersignals.json) · [Tests](../test_composition56_layersignals.py)

On the ten supplied layers all 45 cross-layer log sums at unit radius are zero. Yet **one observer at $1/21$ distinguishes the other nine layers** with precisely that unit log, keeping its own output. A different experiment keeps the sum but moves the observed layer to radius $1/16$. Now one log distinguishes every distinct unrotated displacement distribution on the same board. In the absolute error model below this task takes exactly 42 bits of precision.

## The full and restricted harmonic observations

Use the ten layer labels $pq$ from pairs of the public marks $2,3,5,7,11$. All points are supplied. For each unordered pair of different layers retain the multiset of turns $x-y$ for $x\in E_m$, $y\in E_n$. A single layer is closed under negation, so reflection already preserves this multiset. The character $e(t)=\exp(2\pi i t)$ at integer frequency $k$ sums over one layer to
$$
 C_{pq}(k)=c_p(k)c_q(k),\qquad
 c_p(k)=\begin{cases}p-1 & p\mid k,\\-1 & p\nmid k.\end{cases}
$$
Indeed, the points are precisely the sums of one nonzero point on each marked prime polygon. Each geometric sum including zero vanishes unless the character is constant. The displacement reading is $A_k=C_m(k)C_n(k)$.

Direct point counts on the grid of 2,310 turns give **35 classes**. Each pair of edges sharing a mark has its own distribution. For four distinct marks their three pairings coincide, since the four character factors commute. Conversely the frequencies in the table separate these 35 classes. Equivalently, each degree $d_p\in\{0,1,2\}$ tells how often the given mark occurs. The odd single-mark frequencies have $A_p=(-(p-1))^{d_p}$. The sum of the five degrees is four. Thus no other equality occurs.

| Number of frequencies | Least possible maximum, signed witness | Least possible maximum, absolute witness |
| ---: | --- | --- |
| 1 | 1155 | impossible |
| 2 | 33,35 | 33,35 |
| 3 | 7,11,15 | 5,11,21 |
| 4 or more allowed | 3,5,7,11 | 3,5,7,11 |

These are minima among nonadaptive lists, with **at most** the indicated cardinality. A positive frequency sees only the subset of supplied marks dividing it. The product of that subset is the cheapest representative in frequency units. Enumerate these 32 possibilities and take the first successful maximum at each budget. No frequency below 11 can compare $(6,10)$ with $(33,55)$, since their 2-factors have equal even parity, their 3 and 5 factors agree and 11 is absent.

A rotation by $s$ multiplies the complex reading by $e(ks)$. Every first harmonic here is one before rotation. Its phase recovers the offset and lets the signed list act in calibrated coordinates. The absolute list needs no orientation calibration, so unrestricted rotations and reflections leave 35 classes. Real parts at frequency one identify an offset only up to sign. No collection of real parts with the same origin can do better since all $A_k$ are real. This comparison concerns rotated displacement multisets. Simultaneously rotating the two input layers already cancels in $x-y$.

## Actual logs recover a phase

For a fixed pair use
$$
 L_r(s)=\sum_{x,y}\log|1-r e(x-y+s)|
       =-\sum_{k\ge1} A_k r^k\cos(2\pi k s)/k,\qquad 0<r<1.
$$
This is the convergent power series for the ordinary log of chord length between the two circles. It also gives the single-observer formula when retaining just one $x$, replacing $A_k$ by $C_n(k)$ and $s$ by $x+s$. The constant term is zero. At $r=1$ the driver uses actual products away from coincidences.

For every pair $|A_k|\le k^2$ since each label is a product of two distinct supplied marks. The same bound holds for one layer. Put $u=\cos(2\pi s)$. The derivative in $u$ of $\cos(k\arccos u)$ has magnitude at most $k^2$ by $|\sin kt|\le k|\sin t|$ and continuity. The derivative of the first term is $-r$. Divide the remaining derivative bound by $r$. At $r=1/16$ it is at most
$$
 \sum_{k\ge2} k^3 r^{k-1} = (1+4r+r^2)/(1-r)^4-1 <1.
$$
Thus the log strictly decreases in $u$. For a **known pair**, one such real output recovers the offset modulo reflection. A second at a quarter-turn shift recovers its sine as well. Two suffice on the circle and every single fixed origin identifies mirror points. The same statements hold for a known single target. Unit radius can fail even modulo reflection. For $6,10$ the displacements are exactly $E_{15}$, with $\Phi_{15}(1)=\Phi_{15}(-1)=1$. Angles zero and a half turn give the same unit log. Neither the finite precision result below nor the known-pair phase theorem claims simultaneous determination of an arbitrary continuous offset and an unknown board row by one scalar.

## One attenuated aggregate on the unrotated board

Compare natural logarithms with an arbitrary bounded additive error. For two distinct classes with offset zero, let $j$ be the first differing harmonic. It is $2,3,5,7$ or $11$, since any other frequency uses just earlier factors. Among the 595 comparisons the first differences occur respectively 304,189,72,27 and 3 times. The leading difference in absolute value is at least $r^j$, by the single-mark formula. A tail starting at $k=t$ is bounded by
$$
 2r^t\left(t/(1-r)+r/(1-r)^2\right).
$$
For $j\le5$ take $t=j+1$. For $j=7$ or $11$ take $t=j+2$, since the very next frequency is made of smaller marks. At $r=1/16$ every such bound is below $7r^j/8$. Thus first differences survive. For $j=11$, degrees at 3,5,7 are fixed and those at 2 must differ by two, hence so do those at 11. The leading absolute difference is $99r^{11}/11$ and the tail is less than $r^{11}$. Together these imply
$$
 8r^{11} < \text{minimum spacing} < 10r^{11}.
$$
The three closest comparisons pair $(6,10)$ with $(33,55)$, $(6,14)$ with $(33,77)$ and $(10,14)$ with $(55,77)$. A separate rational check truncates at 16 with a certified tail on every comparison. The error intervals of radius $2^{-42}$ are disjoint since $8r^{11}=2^{-41}$. At $2^{-41}$ they overlap. This prices uniform absolute error in one real channel. It gives no claim about program storage or general coding length.

## Reverse test on individual observers

At $x=a/m$ read only the sum over $y\in E_n$. For denominator $D$ of the radius, square the product and multiply by $D^{120}$, the same scale for every target. With $t=e(1/m)$ this gives
$$
 D^{120}\Phi_n(t^a/D)\Phi_n(t^{-a}/D).
$$
The polynomial is reciprocal of degree at most 60. Compare the integer polynomial remainders modulo $\Phi_m$ after reducing powers modulo $m$. Equality here is exact. To recall why, take a monic irreducible factor of $\Phi_m$ containing a primitive root. Raising that root to a prime $h$ coprime to $m$ keeps it in the same factor. Otherwise the first factor divides a different factor evaluated at $X^h$, forcing a shared factor after reduction modulo $h$, whereas $X^m-1$ is separable there. Iterating reaches all primitive roots. Thus every primitive observer on a given layer induces the same equality classes across targets.

| Observer layer | 6 | 10 | 14 | 22 | 15 | 21 | 33 | 35 | 55 | 77 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Distinct unit logs on nine targets | 1 | 4 | 6 | 9 | 8 | 9 | 9 | 9 | 9 | 9 |
| Distinct attenuated logs | 9 | 9 | 9 | 9 | 9 | 9 | 9 | 9 | 9 | 9 |

At six every unit log vanishes. At ten the four targets $22,33,55,77$ also vanish on each observer. These are all the constant unit rows besides six. On every other directed pair, the unit log distinguishes all observer vertices up to reflection. The driver multiplies the squared readings over one representative from each mirror pair to verify the aggregate one again on all 90 ordered pairs. For example $6$ observing $35$ and $21$ observing $10$ give the same complete displacement distribution. The former observer has a zero log and the latter has six distinct values up to reflection. Each sum over the full observing layer vanishes. Hence even the entire relative spectrum may lose what is available to an addressed observer. Conversely a unit reading on six loses distinctions retained by an aggregate at positive attenuation. This is a concrete order-of-observation effect on the same supplied incidence system.

Reproduce with `python -B -m composition.campaign56 layersignals`.
