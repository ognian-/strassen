# One scheduling bit saves unboundedly many tests

[Prediction](campaign65_observations_forecast.md) · [Earlier unit saving](campaign64_observations_banks.md) · [Policies](sixtyfive/observations_banks.py) · [Branch counts](../artifacts/campaign65/observations_banks.json)

**Two banks suffice, even when the interleaving is chosen just once, after the first reply.** For every integer $u\ge4$ there is an adaptive policy of length at most $6u-1$ and every fixed calendar needs at least $8u-7$. A fixed calendar of length $8u-3$ suffices. Inside any calendar the names tested can depend freely on the replies. The number of bits for choosing the calendar and the number of dates saved have no constant exchange rate.

One name is hidden independently in each bank. A query tests equality to a single name and one answer per bank may be false. Write $n=2u-2$, $d=2u+1$. The entries are the last **global** dates an act can be paid. A dash means never. The third act requires that this bank has spent its error. Payment is allowed immediately after the answer. Names within a row are distinct.

| Bank and names | First | Second | Spent only |
|---|---:|---:|---:|
| I, $q$ | 2 | — | $\infty$ |
| I, $n$ names $R$ | $\infty$ | — | — |
| I, $n$ names $S$ | — | $\infty$ | $\infty$ |
| II, $n$ names $A$ | $d$ | — | $\infty$ |
| II, $u$ names $B$ | — | $\infty$ | — |

## Why a fixed calendar pays twice

Follow truthful $q$ in I. It must pay the first act by date two. Any $S$ name surviving then contradicts payment. To distinguish $q$ twice from each of at least two such names **both slots must test $q$**. In particular slot one tests $q$ on every branch. A fixed calendar leaves at most $2u-1$ calls in II by $d$.

Answer no in both banks. A name tested once is spent but still possible. In I at least $2n$ tests beyond slot one are necessary. As long as an $R$ and an $S$ remain, no common act works. In II no ordinary first act can be paid by $d$ because that needs two tests on every $B$. Before or after $d$, either the second act requires testing all $A$ twice or the spent act requires testing all $B$ twice **and** all $A$ once. Both counts are at least $2n$. Thus the lower bound is $1+4n$. This adverse prefix is legal up to the respective counts, as each surviving name needs at most one lie. Once one bank has run that far the other can continue independently, even if a further all-negative answer in the former would be illegal.

## Two preinstalled calendars

Ask $q$ first. After yes, ask it again immediately. Two yeses settle I. Otherwise every name is spent and a scan of the $R$ once each suffices to select the first or the spent act in I. Defer that scan until after II.

With this busy opening ask each $A$ once. Upon a first yes repeat immediately, still by $d$. Two yeses settle it. Disagreement spends every survivor, so a single scan of $B$ selects the second or the spent act. If every $A$ answer was no, any true $A$ is spent. Ask each $B$ twice until a yes. Even one yes rules out every $A$, and all negatives permit the spent act. This uses at most $n+2u$ slots in II and at most $2+n+(n+2u)=6u-2$ in total.

After an initial no, give the next $2u+1$ slots to II. Ask each $B$ twice. Two affirmatives settle the second act. All negatives permit the first act just in time at date $d$. A disagreement spends everyone, so retest this name and scan later $B$ names once apiece to select the second or spent act. Even a disagreement at the final pair fits the reserve. Then in I test the $R$ names twice each. Two yeses pay the first act. On disagreement retest and scan later $R$ names once each to pay first or spent. If all $R$ answers were negative, ask $q$ once. A yes permits the spent act and a no eliminates $q$. Thus I needs at most $2n+1$ additional calls. The total is $1+(2u+1)+(2n+1)=6u-1$.

For a fixed upper use the busy calendar with the larger I reserve of $2n+1$ after II. The second slot can be ignored on an initial no. Ignoring an answer enlarges the alternative histories, and a forced spent act from retained replies is still safe. Unneeded slots may be padded. The checker explores every surviving reply branch in each local block at $u=4,6,9,16$. It preserves the old independent and pooled controls. Neither an unbounded supply of bank choices nor parameter-dependent error budgets are used.

## The reverse comparison

The two calendars distinguish identical names by **time left before a shared expiry**, just as the [four-digit adviser](campaign65_observations_gates.md) distinguishes identical charts by the residue still needed. Replace the first yes/no decision by one common schedule. On $u=16$ the price rises from at most 95 to at least 121. Going in reverse, suppress all public digits before choosing the decoder. Seven messages then fail for the same reason that testing one response at a time misses here. The adverse comparisons can take place on different inputs while the preinstalled decision must remain the same. In the calendar the obstruction translates to a growing number of dates, whereas the fixed eight-tail stock limits the table loss to one.
