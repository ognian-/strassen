# One circle pair reads the coordinate that costs nine swaps

[Protocol](fiftysix/integer_contract.md#contact-and-radial-slopes) · [Prediction before the new census](fiftysix/physical_contract.md) · [Shared lags](campaign56_lagjoint.md) · [Labelled diagrams](campaign56_physicalodd.md) · [Panel](fiftysix/radiallag.py) · [Slopes, inverses and witnesses](../artifacts/campaign56/radiallag.json) · [Checks](../test_composition56_radiallag.py)

**On fourteen sites the entire fourteen-bit joint histogram of all dyadic lags misses just one direction. It is the same one that no clock within eight swaps of the identity can see. Two primitive lengths at radii close to $38/60$ supply exactly its missing unit.** This statement concerns the signed rotation-invariant reflection-odd lattice with fixed lower marginals throughout. By the [census](campaign56_physicalodd.md) a difference of actual prime populations realizes this direction with just nine records per side.

## Endpoint costs

For each marked word $S$ use the [shortcut polynomial](campaign56_circles.md#put-the-departure-time-back-into-the-offset) $P_S$ including the order of the later odd steps. Write $Q=3^{12}$ and $d=\deg P_S$. For $33\le j\le150$ let $a,b$ be the nearest integers prime to three strictly below and above $Qj/60$. Each measurement uses two primitive polynomials $Q^dP_S(az/Q)$ and $Q^dP_S(bz/Q)$. Their first and last coefficients are coprime. Take the difference of the logarithmic Mahler measures in increasing radius and divide by $\log(b/a)$. If no root modulus meets the interval this gives the number of roots inside, by [the circle identity and the primitive length interpretation](campaign56_circles.md#from-lengths-to-integers).

The two endpoints are charged separately on every record at every start. Absolute error **strictly below** $\log(b/a)/4$ on each endpoint suffices to round that individual count correctly before summation. The uniform bound $1/5400000$ nats suffices since $\log(b/a)\ge (b-a)/b$ and $b<1350000$. This model requires a specified polynomial, every cyclic start and access to those measures. It gives no precision guarantee for an unbounded total formed before rounding.

We checked all distinct polynomials by the [pilot Gaussian integer disc test](lvi_pilot/circles.py), one disjoint simple root per disc. For each rejected interval the archive includes a mask and modulus enclosure in units of $2^{-38}$ wholly inside the interval. All four original wider annuli fail on each board. The nominal $9/5$ survives by narrowing the endpoints.

| Sites | Distinct polynomials | Excluded $j$ | Rank | Slopes certified to span integrally | Slopes with explicit small inverse | Largest absolute inverse entry |
|---|---:|---|---:|---:|---:|---:|
|12|462|49, 51, 90|2|2|2|5|
|14|1716|41, 42, 51, 55, 90|22|28|46|50|

Every accepted row is the sum of the signed diagram rows weighted by these integer counts. The largest absolute forward entries are 68 and 213. The two twelve-site radii use $j=37,80$. At fourteen, adding rows gives a convenient short-coefficient inverse. The measured counts 28 and 46 are sufficient bounds. The rank lower bound is 22 slopes or 44 endpoint lengths when restricted to this linear convention. A common-start lag pair instead costs two residue readings of the stated precision per record, with its complete joint bin counts if requested.

## Why the first bad prime matters

On twelve sites take $j=108$, with $a=956593,b=956594$. In the order of the [two oriented columns](campaign56_physicalodd.md#the-first-response-and-the-reverse-test), combine this slope with bin $(6,9)$ of lags $(1,3)$ at eleven bits. The two rows are
\[
\begin{pmatrix}-3&-5\\1&0\end{pmatrix}.
\]
The cokernel has order five. On the second column, realized among the 6144–12287 prime labels with eighteen records per side, the two readings are $-5,0$. Replacing that bin by $(8,10)$ of $(2,4)$ gives row $(-1,-2)$ and determinant one, as forecast. This costs 22 modular bits and two endpoints at each start for either choice.

In reverse, reduce at five first. A supplement must have second coordinate prime to five. If the original pair of raw residues has been retained, the extra bin $(6,10)$ of the **same pair** already suffices without additional measurement. If a distinct lag is desired, the least added budget is eleven bits, reusing lag one with lag two in bin $(5,10)$. This latter price assumes the old raw readings remain associated with their starts. A stored aggregate cannot supply a new joint histogram alone. These checks distinguish the selected single bin from the complete histogram and from the raw readings.

## Crossing the two thresholds at fourteen

Lags $(1,5)$ at fourteen bits already span a primitive rank-21 sublattice. Its exact annihilator is column 21, using indices from zero. The [prefix ceiling](campaign56_lagjoint.md#all-lags-and-windows-agree-integrally) excludes every joint lag repair at the same precision. Yet exactly seven of the registered slopes give $\pm1$ on that column, at $j=38,69,79,89,93,109,110$. In particular $a=336578,b=336580$ gives $+1$. The old offset sums agree at every unmoved cut and every radius below nine on the same pair. This mixed instrument costs 28 raw modular bits and two endpoints per start. At fifteen bits lags $(1,2)$ alone, costing 30 bits, also suffice integrally.

At fifteen bits the apparently full-rank pair $(2,8)$ instead has cyclic cokernel of order 21. In Smith coordinates a row $y$ supplies the missing residue precisely when $y\cdot v$ is a unit modulo 21 for a generator $v$ of the dual congruence kernel. The menu gives 33 single-slope repairs. Among additional paired bins, minimizing **new** raw bits while retaining the two old readings, lag one at eleven bits with the old lag two truncated to eleven and bin $(4,10)$ is a cheapest repair. We checked every pair and cap through fifteen, including ties. Both supplements were selected after the index calculation.

Take the centered representative $u$ of $5v$ modulo 21 in the archive. Every old bin has signed response divisible by 21. The new bin reads **10**, and the slope at $j=35$ reads **−16**. Thus each sees both lost residues. The witness needs 1,029 records per side. In both new bands and at both centres, shortcut parity at $q+7$ lacks enough multiplicity for this representative, even though the entire named basis is then available. At $q+8$ each band and centre supplies it, with at least six spare records at every middle orbit. The first band's labelled lists at centre one are archived. This is a fixed representative, without a minimality assertion over all lifts of the residue.

The panel reassembles every complete physical basis from the recorded words, including the shifted-centre and parity controls. Reversing the words negates every row of differences. Presenting the same ordered addresses on a line leaves the words unchanged. The next reverse test is to minimize supply and exposure jointly over the residue generators. An earlier physical representative would refute a date lower bound inferred from the inconvenient lift $u$ alone.
