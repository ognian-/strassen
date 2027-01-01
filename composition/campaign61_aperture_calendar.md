# LXI · Can the cheapest split survive widening?

[Transport geometry](campaign61_aperture_transport.md) · [Earlier three-client walk](campaign57_nivenwalk.md) · [Calendar](sixtyone/aperture_calendar.py) · [Exact purchases](../artifacts/campaign61/aperture_calendar.json)

With one early legal placement due at tick one, the cheapest bill is three. The cheapest answer at tick three costs seven. Keeping the same physical placement makes that second bill twelve and requires four at the first tick. Even infinite patience cannot repair every **already chosen** first optimum. Postponing the second decision to tick five restores total price seven if the first purchase is redesigned.

## An angular placement from a physical probe

Use the [Niven receiver](campaign57_nivenwalk.md#physical-receiver) with $a\in(1,5,11,7)$ indexed by $(x,y)=(0,0),(1,0),(0,1),(1,1)$, a hidden operation $u\in\{0,1\}$, and one advancing primitive point. The probe at 55 is physically at $5^u a$ on tick one. Supply this **raw**, oriented angular position as the displacement against the marked reference 1 in the [two-aperture experiment](campaign61_aperture_transport.md#a-discrete-positioning-constraint-in-the-measured-theory). This application of the probe to the orbit is an extra coupling. No resetting, buying a second tap on the same tick, or choosing a fresh origin is allowed. The receiver gets only the paid readings.

One physical displacement is $(5^u a-1)/24$ turns. Modulo the order-three motion this gives the sector
\[
 \theta=(5^u a-1)/2\bmod4=y+2(x\mathbin\oplus u).
\]
The four rows in the geometric table thus occur equally often among the eight histories. The selected orientation matters. Folding the transported representative before positioning would require a new table.

The first decision is a whole sector carrying the common real idempotent at active width $1/12$. The final decision must use the largest feasible width among $1/12,2/12$ and exhibit a legal sector there. Optional retention forbids changing the first sector. The final geometry is

| $\theta$ | First legal sectors | Largest width in twelfths | Sectors there |
|---:|:---|---:|:---|
| 0 | 1, 2, 3 | 2 | 2, 3 |
| 1 | 2, 3 | 2 | 3 |
| 2 | 1, 3 | 1 | 1, 3 |
| 3 | 1, 2 | 2 | 2 |

As a separate client let the attachment of the [parallel multiplication test](campaign61_aperture_transport.md#equal-heat-at-every-scale-and-different-attainable-products) be $F_u$. This additional use of the operation bit is announced. That client must say whether the full quaternion multiplication travels as well as deciding the width and sector.

## The first collision and its reversal

Keep the physical levels of the [integral probe](fiftyseven/nivenwalk.py). With $e$ the exponent of two in the fixed multiplicity, the cheapest prices $(a_0,b,c)$ are $(2,3,4)$ for $e=0$ and $(e+3,e+3,e+4)$ otherwise. Use the actual calibrated bits $A=x,B=y,C=x+y,D=x+y+u$ over the binary field. Odd dates have types U,Q,U repeated. At U one may buy $A,B,D$ at $a_0,b,c$. At Q one may buy $C,D$ at $c$. Even dates 2 and 10 modulo 12 offer only $A$ at $c$. Other dates supply no information. Purchases are fixed before reports. Decisions may use all reports received so far.

At the first urgency, $A$ alone allows every phase. With $B$ one can choose 1 for even phases and 2 for odd phases at the narrow width. But $B=1$ leaves phases 1 and 3. They force opposite singletons after widening. No later signal makes an earlier sector suitable for both. In contrast $D=0$ groups 0 and 3, which share 2. $D=1$ groups 1 and 2, which share 3 even when the ultimate widths differ. This is the unique first row allowing guaranteed retention.

The individually cheapest late policy buys $B$ on tick one and $D$ on three. If tick one instead buys $D$, the remaining uncertainty requires $B$ or $A,C$. Only the latter is available by three. At odd multiplicity the price with one relocation charged at $k\ge0$ is therefore $\min(7+k,12)$. With two-valued feedback disclosing the **actual optimum width** by the final decision, one earlier $D$ suffices for retention at total cost four. This is a separate side observation, realizable by asking whether the wide common splitting mass vanishes. It is not a free tap in the seven-level protocol. The one-bit announcement of $u$ from marked heat instead allows $D$ on one and $A$ on two for a retained bill of eight. These announcements have different uses even though both are binary.

With the cost-optimal retained schedule, prefixes can also be priced adaptively. At odd multiplicity after buying $D$, response zero already certifies the wide sector 2. Response one requires the width bit. Both tick-two $A$ and tick-three $C$ are then needed in the absence of a side observation. For the uniform eight histories this costs eight on average with worst bill twelve. This last comparison alone allows purchases contingent on a received bit.

## Erasures and a periodic delay

Take up to $h-1$ erased taps at known positions, $h\ge1$. The first act is due at the earliest tick at which a narrow sector can be guaranteed. Write $(i,j,l,d)$ for counts of the four rows. The necessary and sufficient tests are

| Task | Required counts |
|---|---|
| First legal sector | $j+d+\min(i,l)\ge h$ |
| Sector safe through later widening | $d\ge h$ |
| Final width and sector | $d\ge h,\quad j+\min(i,l)\ge h$ |
| Final width, sector and transported algebra | $d\ge h,\quad i+j,i+l,j+l\ge h$ |

Without erasures the first row needs $B$, $D$ or the pair $A,C$. Without $D$ the operation can flip freely at an odd phase, forcing incompatible final sectors. With $D$ alone retention is safe but width still needs $B$ or $A,C$ on some histories. The algebra additionally needs $u$, hence $C$ when $D$ is known. These rules also follow by intersecting the actual lists on all sixteen possible subfamilies. Erasing a row requires erasing every copy. The cheapest way to violate each rule gives exactly the displayed inequalities. For a retained policy test the second row on the early prefix and the appropriate final row on the full word. This suffices even with a common erasure pattern, since each early cell already has a single sector suitable at the optimum of every history in it.

Among the first $J$ odd dates put $V(J)=\lfloor(J+1)/3\rfloor$ and $U(J)=J-V(J)$ for the counts of Q and U. Let $T_J=2J-1$. The first legal urgency is $T_h$. Its minimum is $bU(h)+cV(h)$, attained by $B$ at every U and $D$ at every Q. Indeed $j+d+l\ge h$ occupies every odd date. $C$ in place of a $D$ would need an extra $A$. At the same urgency future retention needs **all $h$ odd purchases to be $D$**, so the early premium is $(c-b)U(h)$. In particular no cheapest initial purchase list can guarantee future retention.

The earliest final urgency is $T_{2h}$. With a move the minimum there is $h(b+c)$. The individual first optimum extends to this bill because $U(2h)\ge h$. With retention, for any $J\ge2h$ the exact price at $T_J$ is
\[
 h(b+c)+(2c-b)\,[h+U(h)-U(J)]_+ .
\]
The first $h$ odd dates are already used for $D$. Missing $B$ positions in the suffix must be replaced by pairs $A,C$. Using an odd U for $A$ instead of $B$ cannot improve the price. It increases the required pair count by one, and that extra $C$ alone costs more than the removed $B$. Each existing $A$ moved from an even date to a U can save at most $c-a_0$, strictly smaller than $2c-b$. More explicitly, with $m$ missing $B$ positions and $z$ odd $A$ purchases, at least $m+z$ pairs are required before discarding redundant rows. Their total extra cost is at least $(m+z)(2c-b)-z(c-a_0)$. When $m=0$ the lower bound is the unrestricted minimum.

At $J=2h$ the missing count is $r=V(2h)-V(h)$. There are exactly $r$ new Q dates, and at least $r$ even dates $2k$ with $h\le k<2h$, $k\equiv1,5\pmod6$. The excess over $r$ is one for $h\equiv5\pmod6$ and zero otherwise by counting the two residue classes. Buy those pairs. Later U dates replace pairs and free positions, with schedules chosen for the specified deadline. Thus the formula compares designs for each final deadline. Extending an already paid design can cost more.

**The reverse test using the algebra.** At $T_{2h}$ the retained schedule must have $h$ early $D$, $h-r$ late $B$, and $r$ late $C$ if it answers the stronger request. It also needs $\max(h-r,r)$ purchases of $A$ on even dates, now allowing those before the first act. The number available is the count of $k\equiv1,5\pmod6$ in $1\le k<2h$. Counting residues gives a shortfall exactly for $h\equiv2\pmod3$, always one. In that case the next tick offers no $A$. At $T_{2h+1}$ a new Q allows one $B$ to be replaced by $C$, making the required $A$ count available. Hence this **marked multiplication** moves first feasibility two ticks precisely on that residue class. A late issued heat bit changes the rule because the answer no longer has to come from the tap schedule.

| Erasures | First tick | Narrow / safe cost | First final tick | Width with move / retained | First retained algebra tick |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 3 / 4 | 3 | 7 / 12 | 3 |
| 1 | 3 | 7 / 8 | 7 | 14 / 14 | 9 |
| 2 | 5 | 10 / 12 | 11 | 21 / 26 | 11 |

These rows use odd multiplicity. For one erasure the final width surcharge disappears even though the early purchase still must change. The algebra breaks that coincidence. At even multiplicity with $e=1$ the clean price change at three is 9 to 15 and the one-erasure final width costs 18 either way.

The [enumeration](sixtyone/aperture_calendar.py) recalculates the physical rows through tick 24, keeps the cheapest schedule by capped counts, filters the initial lists and recurses on each survivor. It verifies all four predicates directly on the eight raw starts and operations. It records full dated witnesses for the stated erasures, supplied and hidden marks, and the two multiplicity regimes. The formulas for arbitrary $h$ assume continuation of the periodic calendar. Run `python -B -m composition.sixtyone.aperture_calendar --out /tmp/aperture_calendar.json`.
