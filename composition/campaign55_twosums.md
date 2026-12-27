# Campaign LV · Both sum limits can have private installations

[Single sum](campaign54_activations.md) · [Prediction](fiftyfive/disclosure_protocol.md) · [Finite templates](fiftyfive/_twosums.json) · [Construction](fiftyfive/twosums.py) · [Archive](../artifacts/campaign55/twosums.json) · [Tests](../test_composition55_twosums.py)

**Any two distinct pairs give the full two-direction bound, even with a common endpoint.** Every finite supply $n>k\ge1$ admits a maximum obstruction in which either sum client, on deletion, unlocks a private installation. Both sum deficits can be prescribed positive integers independently. One-unit waivers still work.

## Bound

Choose $k$ sites with positive integer prices on $t$ ordinary types. Each ordinary client requires a specified set and a cap on one type. Add two clients with caps on pair sums. Failure must disappear on deleting any client. For distinct pairs the maximum size is
$$
 \max\left(k+1,\ \max_{0\le r<k}
    \left[r+\min\left(t+2-\epsilon_r,\binom{n-r}{k-r}\right)\right]\right).
$$
Here $\epsilon_r=0$ for arbitrary caps or allowing even one ordinary client to tighten its type by one. With at most one unit waiver per eligible type and $e$ eligible types use $\epsilon_r=[r>e]$, including fixed caps at $e=0$. The upper bound is the [ordinary counting bound](campaign54_activations.md) applied to $t+2$ types. If the required union exceeds $k$, at most $k+1$ clients already force failure. Otherwise cover its $r$ sites with at most $r$ clients. Outside the cover each client needs its own uniquely tight direction and a distinct private $q=k-r$ completion. If $r>e$ and the cover needs $r$ clients, at least one of their cap directions cannot have a distinct uniquely tighter client outside. At $r=k$ only one completion exists. For $n=k$ the maximum is one and both cannot be indispensable.

For a repeated sum one of the price tests implies the other. The optional upper bound reduces to the [one-sum formula](campaign54_activations.md), attained with that single extra client. Two repeated pure cap clients cannot both be indispensable. Two separate ordinary tightenings stay within the unrestricted ordinary bound, because they add no direction. These distinctions concern price-only clients. A repeated price held by a client with a new mandatory site can matter through the site.

## Construction at all supplies

Use $s=3$ ordinary types on the two incident pairs $01,12$ or $s=4$ on the disjoint pairs $01,23$. Relabelling handles any prescribed endpoints. Write the winning term as $r+d$ where $d$ counts the price clients. If the maximum is $k+1$ use $r=k-1,d=2$. Otherwise $d\ge q+2$. Use $r$ single-site requirements and give each required site a price exceeding the sum of all filler prices in its type. Include these fixed charges in the caps.

Order the $q$-subsets of fillers by increasing binary mask. Put $D=\max(\delta_1,\delta_2)$ for the desired deficits. The following finite certificate is convenient because naive scaling of prices can break a one-unit waiver. Use $g=\max(0,s+2-d)$ and $b=\min(d,s+2)$. The first $b$ sets must witness, in some order, each of the first $s-g$ ordinary caps and both sums. Ordinary caps on unused types are reference levels, available to the requirement clients. Subtract the ordinary reference caps to calculate excesses. Each sum has excess equal to its two constituent excesses plus its prescribed deficit.

The [27 small tables](fiftyfive/_twosums.json) use keys $(s,q',g,c)$ as single digits. Here $c=1$ closes the obstruction at $d=b$, and $c=0$ leaves later sets to more clients. Put $q'=\min(q,s+1)$. For $c=1$ one has $q'=q\le\max(1,s-g)$. For $c=0$ one has $g=0$. Take the smallest site count with at least $b$ subsets of size $q'$. Each table gives two arrays of prices with caps. Combine the first plus $D-1$ times the second. The two components of a resulting excess are its constant and slope in $D-1$.

* On the first $b$ sets the ordinary excesses are componentwise nonpositive except at their private set, where the designated excess is $(1,0)$. Before the deficit, each summed excess is componentwise at most $(-1,-1)$ except on its own private set, where it is $(0,0)$.
* Later sets for $c=0$ satisfy all the nonpositive and negative bounds. For $c=1$ some tested ordinary excess is at least $(1,0)$ or some pair total at least $(0,0)$ componentwise.

These are finite integer comparisons. [The verifier](fiftyfive/twosums.py) checks every row on all subsets in each template. The arrays were found by solving linear integer constraints with a disjunction for which client fails. Verification uses just additions and comparisons. For example $3101$ has first prices $(4,1,3,3,2),(1,4,1,3,3),(1,1,4,2,3)$ with caps three. Its second arrays have entries one or two and caps two. The five singleton tests fail in order $0,1,2,01,12$.

To extend a table, prepend $q-q'$ filler sites at price $H=10(q+1)$ in both arrays and add their charges to the caps. This case occurs only for $c=0$. When $q>s+1$ the first $s+2$ masks omit one of the last $s+2$ sites among the first $q+1$, hence contain the added core. Losing a core site saves more than every possible table increase, since entries lie in $1,\ldots,4$. Give every later site price $-H$ when $c=0$, so sets meeting the tail pass both arrays. For $c=1$ give it $H$ instead, forcing failure. Translate every filler price by $H+1$ and the cap by $q(H+1)$ in both arrays to make all prices positive.

When $d>b$, take each subsequent set through position $d-1$ as an ordinary test charging two on its sites and one elsewhere with cap $2q-1$. The last test uses binary place values and cap one less than mask $d$. It catches the whole tail. These tests have private ordinary excess one. Every price test now has a distinct private installation. Deleting a site requirement permits any $q+1$ fillers in place of its expensive site, satisfying even both decreased sum limits.

Assign the requirement clients an unused ordinary type if available, using its reference cap or a spare flat tariff. If all $t$ ordinary directions have private price clients, either one tighter client is permitted or $r\le e$. Use one ordinary type with the strict client's cap lower by one than every requirement client's. In the waiver regime give each requirement a different eligible type and one unit more slack. The private ordinary excess of exactly one is crucial here. This closes the lower bound.

## A sharp spread, and a return to the search problem

With one filler and every ordinary direction active, an endpoint witness for a sum with deficit $D$ needs at least one excess on its own coordinate and at most $-D-1$ on the other. The opposite endpoint reverses these inequalities. Thus at least $D+2$ price spread on each of those two types is necessary. It is sufficient **for both pairs simultaneously**. Use ordinary reference $D+2$, ordinary witnesses at price $D+3$ in their own type and one elsewhere, sum witnesses at price $D+2$ in their two types and one elsewhere. Even the other incident pair passes. This tests truth of a joint request at a wall, where every proper subfamily still has a legal completion. In reverse, equality of a pair of request directions makes their witnesses coincide or become nested and removes one dimension from the price count. This is a useful control on the [cost of branching summaries](campaign55_arrivalorders.md), where equality of the last-digit kernels can likewise remove a potential obligation.

For supplies through ten sites the two shapes each used both deficit pairs $(1,1),(2,5)$ with ordinary or restricted caps. The checker replayed all 210,704 placements in 4,680 systems plus the one-sum controls. The second direction increased the maximum in 719 of 1,260 incident cases and 607 of 1,080 disjoint cases per deficit pair. The archive retains literal installation witnesses. Reproduce with `python -B -m composition.campaign55 twosums` and `python -B -m unittest test_composition55_twosums`.
