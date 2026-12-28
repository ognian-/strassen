# LVI · Holding public phases fixed and testing the first lost endpoint

[LV join](campaign55_ringhistory.md#a-higher-order-failure-returned-to-rdic) · [Unbounded obstruction](campaign56_radialjoins.md) · [Lifts](fiftysix/publicray.py) · [Archived starts](../artifacts/campaign56/publicray.json) · [Physical checks](../test_composition56_publicray.py)

## An actual common endpoint subspace

At centre two take the first four shortcuts all even. Both clocks coincide here. The public radii modulo four are $3,2$ and the questions $A,B,C$ ask for residues $1,3,0$ on dates two, three and four. Use a basis vector $e_v$ for each complete hidden reading $v$ supported by some start at this public value. Work over the rationals. A question transmits precisely the span of its passing basis vectors. All questions at the same endpoint must use the **same representative**. In these coordinates the common subspace is the intersection, since a vector is supported there exactly when every disallowed coefficient vanishes. This uses the shared-trace test of [the joined loops](campaign55_lapdomain.md) for a finite set of literal readings.

At the original endpoint there are 16 readings from arbitrarily large starts and one extra, $(1,1,0)$. The [finite bound](campaign55_ringhistory.md#one-test-for-all-the-finite-gaps) cuts off exceptional starts at 901. Among multiples of 16 the sole source of this extra reading is 32. The complete subspace dimensions are as follows.

| Endpoint | Full | $A$ | $B$ | $C$ | $AB$ | $AC$ | $BC$ | $ABC$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Four even departures | 17 | 5 | 8 | 5 | 2 | 1 | 2 | 0 |
| After any further legal nonempty continuation in the chart | 16 | 4 | 8 | 4 | 2 | 0 | 2 | 0 |

In particular the first lost line is exactly $\langle e_{(1,1,0)}\rangle$. It disappears on the odd branch because the last integer is two, and on the even branch because the next integer one lies outside the chart. The ambient basis uses observed rows, so when a later test is imposed one must recheck physical existence for that test. The 16 large rows survive any prescribed finite continuation **when the later observations are just the parity address and chart legality**. Indeed an arbitrary extension of the address is a finer starting progression, still allowed by the large-start criterion on the old dates. Taking sufficiently large starts ensures no clipping for a fixed number of steps. A new measured radius could change this conclusion.

For an explicit test append the shortcut block $01$ repeatedly. One through four laps after the four zeros require guard ceilings $32,54,82,120$. A lap uses two shortcuts or three ordinary ticks. Thus 70 accepts the first two, 94 also accepts the third. The fourth tests the unrestricted address only. The archive supplies an actual start per surviving row per branch, including both one-step choices. The raw clipping and branch failures occur even at guards which allow every one of these rows. If separate representatives were allowed for the three obligations, all three nonzero marginal dimensions would give a false positive at both endpoints. Intersections certify simultaneous feasibility here without any assumption that two independently chosen finite starts can later be identified.

## The large failed set with every first reading public

On the [49-date all-odd example](campaign56_radialjoins.md) the first requested residue is 3. Treat this one as public. On the shortcut clock the other first residue in the successive four-class construction occurring before the first sampled recurrence is the one at date one. On the ordinary clock the other first dates are one, two and three. We prescribe **all of them zero**, on both clocks and at both centres.

The same unbounded-arity result holds with these public conditions, losing only the first requested position. On any nonempty sign cell the other real phases can be chosen independently by the [LV density argument](campaign55_ringhistory.md#one-test-for-all-the-finite-gaps). More explicitly, on the ordinary clock the leading phase slopes relative to the starting radius are $\sqrt3,\sqrt{3/2},3/\sqrt2$ at the three added dates. The shortcut date one is the ordinary date two. Together with one these are rationally independent, so restricting the starting radius to its lifted arithmetic progression still gives simultaneous density modulo four. Choose interior values in cells rounding to zero modulo four. The $O(1/r_0)$ changes of centre and rounding the initial label to its fixed progression both preserve the interior choices at sufficiently large radii. The impossible full list stays impossible without those added conditions.

For each hidden deletion the program lifts the actual witness $x$ from the earlier panel. With $L=49$ put $H=2^{12L}+j2^{L+1}$. Replace $x+1$ by the next multiple of $4^L$ strictly above $(\sqrt{x+1}+2H)^2$. This translates the initial real radius by nearly $H$. Its effect on the sampled all-odd dates is an integer multiple of four up to a rounding error. Instead of relying on the error size the checker replays every reported witness directly. Indices $0\le j\le90$ suffice for the entire table. There are **37 hidden questions**, all required for failure despite the fixed public data. A scalar decision to retain any given hidden answer can be correct while any bounded family of such tests misses the simultaneous obstruction.

Run the radialjoins panel first, then `python -B -m composition.campaign56 publicray` and `python -B -m unittest test_composition56_publicray`.
