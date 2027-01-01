# The price of a change of schedule

[Forecast](campaign63_observations_forecast.md) · [Code](sixtythree/observations_dates.py) · [Dates](../artifacts/campaign63/observations_dates.json) · [Polynomials](sixtythree/observations_mixed.py) · [Comparisons](../artifacts/campaign63/observations_mixed.json)

## The square-root law with a varying number of quotes

Use [First on 232](campaign62_observations_dates.md), movements at unit cost and no flag price. On the window $4/3\le p\le5/3$, for
$$
          k=48N,\qquad f=7N/2+6,\qquad N\ge64,
$$
the maximum number of strict winning components with the cap and $m\ge1$ extra affine quotes is
$$
                   \Theta(\min\{N,m\sqrt N\}).
$$
Allowing an arbitrary activation on either side cannot improve the order here. Achieving linear growth uses an increasing number of quotes. This statement concerns the given family and window. The upper bound for **all** repeats, price ranges and movement ratios remains open.

### The first activation

The [one-arm fee](campaign60_observations_fees.md) $H$ simply adds $H$ to every First service value at positive horizon on **both** 232 and 233. A starting state without 4 could escape that licence only by stopping immediately. All outsider completions and all interruptions from such a state use 4. Every returned stop has at least as many mismatches as this initial state and retains all purchases. Thus the initial stop is dominated even at zero licence. The checker uses every actual interruption and completion for this claim.

Subtract $6+2f+k+H$ from the service price. For the stated window its exact remainder is
$$
 V(p)=p+\min_{l\ge1}\max(f-4-2l,2+lp).
$$
Indeed use the LXII good-suffix calculation after the last 443 from time one on. With $2l+4$ or $2l+3$ moves remaining, at least one start has been billed and the good continuation requires those moves plus $2+lp$ in the units of that calculation. The stop at 443 gives at least the first term, the odd remaining length charging an extra one there. With at most five moves remaining, that stop alone costs at least $p+f-5$. Without any such bad vertex the common increment $2+p$ every two good moves already exceeds the required bound after subtracting past movement. The last two cases are dominated by rounding $l_*=(f-6)/(p+2)$, which lies between $21N/22$ and $21N/20$. Conversely both adjacent integers fit with even suffix length $2l+4$. Alternate 443 with 442 up to that length, using the original 242 or 433 early completions and then the good continuation. As in LXII every earlier service and completion fits, including the first start. The minimum uses one of those two integers.

The smooth balance $E(p)=p+f-4-2l_*$ has $E\le V\le E+2$ and $-E''=4(f-6)/(2+p)^3\asymp N$. On one active affine quote a change of sign requires the reduced quote minus $E$ to be in $[0,2]$. This is at most two intervals each of length $O(1/\sqrt N)$ by the second derivative bound applied at a midpoint and its ends. There are $O(\sqrt N)$ integer crossings of $l_*$ on each interval. Between consecutive crossings, the minimum of the two relevant affine pieces changes formula at most once. Counting all changes gives $O(m\sqrt N)$ since each outside line is active on an interval. Also each of the $O(N)$ service pieces can be below the concave outside envelope on at most one interval. This gives both upper bounds with arbitrary outside activation.

### Interleaving actual prices

Take $H=0$ and base $5+f$. Dips at $p_j=(f-6)/j-2$, for integers $N\le j\le1.04N$, satisfy $V=E$. At $p_j+2/N$ the balance index has fallen by
$$
 z=\frac{2j/N}{p_j+2+2/N}.
$$
For large $N$ this is between .56 and .63. The price above the smooth value is $\min(2(1-z),pz)>.7$ where $p=p_j+2/N$. Those points lie strictly between the dip prices because consecutive dips are more than $2/N$ apart.

Center an outside line on a dip. Set its reduced value there to $E+1/4$ and round the derivative to the nearest integer. These are allowed slopes between one and the cap. The extra intercept over the common outside base is positive since the service contains $k$ movements and the slope is at most $N$. The cap quote stays above service on the chosen range because $(k+1)4/3$ exceeds $1+2f+k+5/3+2$. Every rounded tangent stays strictly above $E$ on the entire window, as the rounding costs at most $1/6$. Within $\lfloor\sqrt N/12\rfloor$ indices on either side of the centre both tested prices are within $1/\sqrt N$ of it, and $-E''<0.4N$ there. Thus the rounded line is less than $E+.7$ at the intervening tests. Center up to $m$ such lines spaced $3\lceil\sqrt N\rceil$ indices apart, using as many disjoint ranges as fit. The lower envelope preserves every dip and intervening rejection in those ranges. Additional quotes can be dominated. The small test uses six centres 62 through 67 at $N=64$, licence 64 and full Bellman recurrence on all 3,072 dates per price, including the actual early completion branches.

## Variable bank scheduling has polynomial-size witnesses

Keep [two independent banks](campaign62_observations_dates.md#two-independent-clocks), one erroneous answer per bank, arbitrary common calendar of ordinary and spent-only expiries, and the decision to interrogate either bank next contingent on all earlier answers. Commit a bank as soon as a common acceptable payment exists at the current date. These payments use no interrogation slot and that bank has no further obligations. For singleton equality tests on $N$ total distinct markers, every feasible task admits a winning policy of depth at most $3N$ with **at most three affirmative dates per bank** on any path. This yields polynomial-size certificates even for binary-encoded calendar lengths.

At any transcript keep the surviving physical markers with their actual used error counts. The joint possibilities factor since a fixed transcript determines the endpoints tested and the two error budgets are independent. If a marker has two negative answers it is eliminated, and if two positives it is the only survivor. In the latter case either a payment works immediately or the adversary can answer truthfully thereafter and defeat the controller, since maximum permitted dates never increase. After three tests of one name one of these two cases must hold. Asking an eliminated name can be removed by following the negative branch, which leaves all survivors intact. Discard idle slots by moving the rest of the policy earlier. Hence the depth bound holds.

On a bank the first two positives either determine the name or have different targets. In the latter case each survivor has spent its error, and any third positive resolves the bank. This proves the claimed date bound. Index a node by depth and the two ordered lists of positive dates. All unlisted replies on the path are negative. Given its policy, replay from the root recovers exactly the markers tested and any payments made. Thus even the expanded decision tree has $O(N^7)$ nodes with binary branching. A verifier updates the two surviving lists, tests the paid acts, and verifies both nonempty branches at each query. This gives an NP upper bound for this decision problem. It gives no polynomial synthesis claim. The proof generalizes to a fixed number of independent banks with the exponent depending on the number of banks.

Use the same physical time profiles as LXII and truncate at horizons 4 through 7. Recomputing feasible fixed interleavings by compressing the dates separately gives 3,13,33,73. The joint adaptive recursion wins throughout, retaining the positive branches explicitly. On two plus two names with no expiry, the independent answer at five is false and the pooled answer true. Both pass at six. Four plus two names defeat both budgets at both horizons. Those examples do not decide whether some schedule with independent intermediate expiries strictly needs adaptive interleaving. The certificate is valid either way.

## Arbitrarily many settings from a single minimum stock

Use the [weighted Newton inventory](campaign62_observations_digits.md). Purchase distinct factors at the prescribed integer zeros. A setting uses a subset and a nonnegative power of five. Marks are alternatives. Choose
$$
 z_i=5^i,\quad t_i=z_i+5^N,\quad n_i=N-i,\qquad
 1\le i\le r,\quad N>r+\binom r2 .
$$
Require valuation at least $n_i$ at $z_i$, and at the chosen mark minimize the valuation. The minimum stock is exactly $r-1$. The number of preset physical settings needed is **exactly $r$**, costing $\lceil\log_2 r\rceil$ fixed-width bits even with unrestricted extra stock. A single unrestricted integral polynomial of the same degree reaches all the separate optima.

Congruence forces valuation at least $n_i$ at $t_i$. The setting
$$
        P_i=5^{n_i-\binom i2}\prod_{j<i}(X-z_j)
$$
meets every requirement and attains that value. Any optimum setting must omit factor $i$. If it omits an earlier $j$ too, each of its selected factors contributes at most as much valuation at $z_j$ as at $t_i$, since for a selected index $k$ these are $\min(j,k)$ and $\min(i,k)$. This contradicts $n_j>n_i$. Hence attaining $i$ cannot attain any earlier mark, and the last mark requires the entire indicated stock. In contrast $\sum_i P_i$ has a unique term of least valuation at each mark. The later terms include the mark's own nearby zero, and earlier terms have strictly larger required valuations. The data exhaust the settings through eight marks and retain the original $226,116$ refusal with targets 101 and 141. In particular three marks already require two bits. This strengthens the distinction between sufficient installation and sufficient post-installation instructions.

## Two mixed readings, but eight early calibration messages

Keep the [twenty physical shifts and eight tails](campaign62_observations_digits.md#keeping-the-selector). For ten input bits $b_0,\ldots,b_9$ and a fixed ordered tail $w$, $Y_q$ is the eleven-bit reading
$$
         q b_0+\sum_{j=1}^9 2^j w_j b_j\pmod {2048}.
$$
Allow joint Boolean polynomials with total degree at most four, charging the selector as an input to be recovered. The minimum common number of shifts is **two**. The complete list of common pairs is
$$
              (415,585),\quad(415,1785),\quad(1015,1633).
$$
The individual counts among the 190 pairs are $36,52,35,31,40,21,40,27$. All 160 single-shift failures still apply. The old $111,263$ fail even with mixing on every full-input tail. In the first tail their degree-four rank is 873 with missing bit mask 896. The new pairs are common settings of the measuring instrument. The decoding polynomials may depend on the tail.

The checker evaluates every square-free monomial as a 1,024-bit vector and eliminates over $\mathbb F_2$. Use the coordinates of the first observation and the coordinatewise XOR of the two, omitting the identically zero low difference. The linear substitution preserves total Boolean degree in both directions. Every mixed term containing a difference vanishes on the selector-zero slice, so the elimination only needs half a truth table for it. The [archive](../artifacts/campaign63/observations_mixed.json) includes ranks and missing coordinate masks at all 1,520 pairs. A direct unreduced monomial test checks the first pair on each tail.

Even unlimited shifts cannot lower the degree to three. On selector zero they all coincide. With shift zero on both selector states the ten-coordinate masks at degree three are $961,897,897,961,961,961,961,961$. Ignore bit zero itself in those masks. In every case there is a failed **other** coordinate on the slice.

Now withhold the tail. Put $m=\sum_{i=1}^9 b_i2^{i-1}$ and $z=\sum_{i=1}^9 w_i b_i2^{i-1}\pmod {1024}$. At $b_0=0$ every observation is $2z$. The inverse tables $z\mapsto m$ are single-valued per tail since all weights are odd. Every pair of tails admits some common $z$ with different $m$. For example at $z=450$ the first two ask for 494 and 2. Thus **eight** possible messages from a sender knowing only the tail are necessary even with all shifts and unrestricted readout. Naming it attains eight together with the two degree-four measurements above.

If the adviser sees $z$ first and arbitrary final lookup is free, the exact message alphabet is **seven**. Enumerate the different values of $m$ at each $z$. Their histogram for cardinalities zero to seven is $61,180,191,223,186,109,62,12$. At 793 the eight inputs request $101,225,225,373,245,37,213,341$. Transmit the rank in the ordered list without duplicates. One odd shift discloses $b_0$ and hence $z$ even on selector one, so this conclusion holds on the whole input with free lookup. It does not claim the seven readouts all have degree four. In reverse this is a finite example of the precise difference between the common inventory and the common setting in the first experiment. Reusing the same physical pair leaves a real cost for naming the decoding law.
