# Can a single bit be carried to the next packet?

[Guide](campaign60_calibrations.md) · [Prediction log](sixty/calibrations.md) · [Directed calculations](sixty/calibrationsreset.py) · [Every paid reset and pilot](../artifacts/campaign60/calibrationsreset.json) · [Independent eight-symbol check](../test_composition60_calibrationspacking.py)

Keep the [two unequal chronological priors](campaign59_renewals.md#a-paid-flush-on-the-two-unequal-streams). At total length $n$ the two polarities have stationary counts $x$ and $n-x$. Write $p=x/n$, $q=(1-p)2^{-e}$, $s=1-q$. Thus $q$ is the probability of leaving the present polarity. These are models for the stream conditional on an installation, with no conditioning on final empirical counts. The historical persistence exponents are $7,8$. Keep exact geometry and record prices, including the losing alternatives.

| $n$ | First count | Second count | Geometry | Record | Base excluding flags |
|---:|---:|---:|---:|---:|---:|
|732688|279496|453192|1|1|22653424|
|732688|347392|385296|1|0|22659989|
|376832|138184|238648|0|2|11621964|
|376832|152168|224664|1|1|11621299|
|376832|187312|189520|1|0|11625909|

Geometry and record numbers are zero based. Compare the total with 22,698,103 and 11,631,046 respectively. For each present run use $k+1+\lfloor(l-1)/2^k\rfloor$ bits for length $l$. Denote $2^k$ by $d$. Every packet pays $n$'s original bit width for length, two dictionary bits, one starting polarity bit, and $k+1$ bits to install the unary parameter. In the split experiment charge **both** polarities' unary fields even when their values agree. Compare the [ten-bit script](campaign60_calibrationspascal.md) for a prescribed change paid once or at every packet, including the final partial one. Keep the parameters fixed across packets at each trial.

## Two lawful interventions

**Carry.** Only for the first packet send a starting polarity bit. Thereafter use the last flag from the preceding packet and code how many copies continue at the start. Only this first run allows zero. Pay $k+1+\lfloor l/d\rfloor$ for it, then use ordinary tokens, starting with the other polarity if any symbols remain. This is self-delimiting from the next packet length and the one carried bit. The price difference for a length-$L$ packet, in expectation, is minus one plus the sum over polarities of
\[
  p q\left(k+1+\sum_{jd<L,\ j\ge1}s^{jd}\right)
              +p\mathbf1_{d\mid L}s^L .
\]
An immediate change pays for the zero run. A continuing run crosses a quotient boundary if its length is an exact positive multiple. At $L$ it need not end in a change. That last term can make carrying particularly unattractive at shorter exact multiples.

**Observe.** Keep independent headers but inspect the boundary before committing the split. Work in groups of $2D-1$ with $D\ge2$ and a final remainder. For a group of length $D+L$ with $1\le L<D$ normally take lengths $D,L$. If the two flags at positions $D-1,D$ differ, take $D-1,L+1$. Any remaining group of at most $D$ is a single packet. The length field already sends the decision. Cut selection costs one look at an available pair in the encoder. No channel for the flags themselves is added.

Compared with the default split within each such group, subtract the sum over polarities of
\[
 p q\left[s(k+1)-q\sum_{jd<L,\ j\ge1}s^{jd}
                     -\mathbf1_{d\mid L}s^L\right].
\]
The event of jumping into this polarity on the inspected pair has probability $pq$. Its singleton token on the first packet disappears. Prepending it to the second packet costs the same if the first flag there has changed again. Otherwise it costs one bit exactly at a quotient crossing. This expression accounts for every possible tail, including $L=1$.

## Certifying a first win

Start with the exact ordinary expectation on a single polarity for fixed $L$,
\[
  p(1+(L-1)q)(k+1)+
  \sum_{1\le jd<L}\big[p+(L-1-jd)pq\big]s^{jd}.
\]
It follows from counting run starts with room to survive $jd$ further positions, allowing the left endpoint as an initial start. Each mode's expected cost but the separately trained decision uses only these finite sums and the displayed changes. The implementation uses directed integer bounds scaled by $10^{30}$, repeated squaring and concatenation of geometric sums. The two roundings separate every reported first strict comparison. The [test](../test_composition60_calibrationspacking.py) enumerates all binary streams of length eight for two persistence regimes, including modulus one and the last partial group.

To skip impossible deadlines let $y=s^d$. A lower bound on each ordinary packet's expected run cost for this polarity is
\[
  Lpq\left(k+1+\frac{y}{1-y}\right)
 +\max\left(0,\;ps(k+1)-pqd\,\frac{y}{(1-y)^2}\right).
\]
The rate part follows by joining arbitrarily many stationary segments. A boundary merger saves a token and adds at most one quotient bit. For the other bound, keep the fixed-token surplus and drop all positive $ps$ terms in the quotient sum. Extend the remaining quotient coefficients $pq(L-jd)$ to infinity. Every added term is nonpositive. This step avoids assigning fictitious positive contributions to exact packet boundaries.

Discount one bit per packet in the lower bound. This suffices for carry and also for the inspected split since its saving per pair is bounded by the jump probability times one maximum token header, below one for both exponents. At independence the limiting run rate already loses for every tested count pair. Adaptive boundaries cannot evade this bound by concatenation and the positive packet overhead. Try all unary parameters up through the original bit width, above which every quotient is zero already. The lower bound caps the possible number of packets and implies a first possible $D$ per parameter pair. Enumerate the remaining deadlines in increasing order without assuming monotonicity of the tariff. All reported first wins occur by 60,000.


## First winning deadlines

Each triple gives **no script**, then the ten bits **once**, then the ten bits **every packet**. A split unary code pays both unary parameters. In particular two given equal parameters cost more than a single common one.

| First count | Unary | Independent reset | Carry | Observe |
|---:|---|---|---|---|
|279496|one|1521,1521,1914|1484,1484,1879|1521,1521,1914|
|279496|split|1837,1837,2234|1801,1801,2194|1837,1837,2235|
|347392|one|2599,2608,3286|2536,2536,3214|2599,2608,3272|
|347392|split|3145,3145,3817|3079,3079,3758|3146,3146,3817|
|138184|one|8565,8565,10767|8375,8375,10468|8565,8565,10768|
|138184|split|10185,10185,12156|9917,9917,12156|10186,10186,12157|
|152168|one|6730,6852,8565|6612,6612,8375|6730,6852,8565|
|152168|split|8375,8375,9917|8192,8192,9917|8375,8375,9918|

The first two count pairs use $k=7$. The next two use 8. The only split exceptions are $8,9$ for 138184 and for the repeated script at 152168. For 187312 the infinite-length rate bound already exceeds the budget by more than 2,619 bits. The same lower test at independence exceeds the budget by over 360,000 bits for every pair. The [archive](../artifacts/campaign60/calibrationsreset.json) includes the installation geometry, record rank, packet count, tail (remainder of the pair group under Observe), and surplus saved in millionths of a bit rounded down. At twice each first winning deadline, even the repeated ten-bit field is affordable with the same installed parameters. For instance at 279496 the carried single-parameter winner without a script first uses 494 packets, last length 1,076. At $2\cdot1484$ it uses 247, last length 2,560, with 6,840.392005 bits of saving rounded down after every script is paid. The corresponding independent-reset control at $2\cdot1521$ saves 6,894.438918.

Memory improves all eight first deadlines without the script, enough in these cases to take the once-only script at the same deadline. Memory can also hurt. At $k=1$ and packet length two the carry surcharge on a later packet is exactly $\sum p q^2>0$. Observation helps with repeated scripts at 347392, reducing 3286 to 3272 with one parameter. It can delay a win too. The change in the number of packets and lengths of their tails matters as well as the expected conditional saving at the cut.

## Who pays for learning the regime?

Keep a fixed deadline and installation. The deployment stream is drawn either with its indicated persistence or at independence with the same stationary proportions, each with probability one half. Before deployment, buy independent stationary two-flag pilots under that same hidden regime. Each costs two bits. The deployment has one further format bit for the choice between the installation and the old fixed unequal code. The comparison is to that fixed code without pilots or this format choice.

A first rule commits only when all $m$ pilot pairs stay unchanged. Let $G>0$ be the expected saving under persistence and $H>0$ the expected loss under independence. If the stay probabilities are $b,a$ respectively, the excess cost is
\[
                        2m+1+(H a^m-G b^m)/2 .
\]
Search $m$ until $2m+1-G/2$ exceeds the incumbent. At the first independent-reset, single-unary, no-script deadline in each of the four rows the optimal pilot lengths are $20,19,20,19$. Even these increase expected cost by 37.430089, 40.298123, 29.001363 and 38.689570 bits respectively, rounded down.


### An unlimited adaptive pilot still misses all 72 first wins

[Stopping proof](sixty/calibrationspilots.py) · [Upper and lower values](../artifacts/campaign60/calibrationspilots.json)

Let the buyer inspect each pair fully, then deploy, return to the baseline or buy another pilot. Retain the selected unary settings and script price at each first win in the table. The two orientations of a jump have the same probabilities, so merge them. The other responses are the two stays, kept distinct. At depth $m$ let $u,v$ be the probabilities of a particular observed history under independence and persistence. Let $a_j,b_j$ be the next three response probabilities in those regimes. Before paying the format bit use the unnormalized value recursion
\[
 V_m(u,v)=\max\left(0,\;vG-uH,\;
       \sum_j V_{m+1}(u a_j,v b_j)-2(u+v)\right).
\]
Use histories with the same three response counts together. Their likelihoods coincide. For a lower bound terminate at depth 32 with the first two alternatives. For an upper bound grant **free exact knowledge** of the regime there, setting $V_{32}=vG$. This dominates any continuation, however long, since no future action can improve on perfect choice with free information. Multiply the initial value by one half and subtract one bit. The two prices $H,G$ are rounded in the buyer's favor with total effect on any policy at most one millionth of a bit. All history weights are exact integers after multiplication by $(2^e n^2)^{32}$.

Even the upper bound is negative at all 72 first wins. In 71 cases the format bit alone accounts for the optimum excess of one bit. The exception is 279496, split parameters, Observe, repeated script at 2235. Its optimum saving lies in $[-0.249451,-0.200740]$ bits. If the format choice is free this becomes a strict win, unlike the other 71. A protocol deriving the choice publicly from the transmitted pilots could exploit precisely this distinction.

Reopen the deadline while keeping the paid bit. On this exception no stopping policy suffices through 2241. At **2242** the number of packets drops from 328 to 327, and the 32-pilot policy saves at least 27.385942 bits. On the first count's one-parameter Carry with repeated script the analogous boundary is **1884**, five later than its untrained 1879. The 389-packet plan then saves at least 15.476626 bits. Earlier deadlines below the untrained win already lose even with free knowledge of persistence. These two stopping boundaries retain the displayed $(7,7)$ setting, the given deployment alternatives and a constant deadline. Changing the code or deadline as a function of the pilots would create a larger decision set.

The return to the installation problem is sharp. A one-bit context has positive value as the previous flag at deployment and can cost the entire advantage as a mandatory declaration after training. A useful next test would replace the two-flag pilots by charged consecutive samples, then feed the same stopping rule the real conditional search witnesses before exposing the client.
