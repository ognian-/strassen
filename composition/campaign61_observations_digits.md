# How long an integer prefix, how much polynomial stock?

[Experiments](campaign61_observations.md) · [Disclosures and forecasts](sixtyone/observations.md#exact-prefixes-shared-polynomial-stock-and-later-readings) · [Verifier](sixtyone/observations_digits.py) · [Paths, prices and row obstructions](../artifacts/campaign61/observations_digits.json)

## The exact distance to an empty real continuation

Keep the two [LX strict witnesses](campaign60_observations_digits.md#a-joint-support-cuts-thousands-of-continuations-yet-every-rotation-can-miss-an-impossible-one). Continue the recorded signed letters from 208 down to $m+1$ by $l$ **integer** letters, then admit arbitrary real letters in $[-1,1]$ in the five retained equations. This is equivalent to passing all real linear support tests at the last residual. Use the same moments $3,9,26,89$ minus the omission and both parity counts. The old modular and count filters are retained through their earlier cutoffs.

| Omitted | $m$ | First empty $l$ | High moment alone | Width at the last success | Four free columns there |
|---|---:|---:|---:|---:|---|
| 26 | 168 | **40** | 60 | 129 | 8,58,63,129 |
| 89 | 44 | **5** | 12 | 40 | 18,24,25,40 |

For success the signed path in the archive and the [radial determinant check](campaign56_facetreset.md) give $t>1$. Dividing all unassigned letters by $t$ gives a real completion. Reinserting signed letters proves all shorter successes. For failure first propagate the exact high-moment range, retaining each path and all five residuals. The number of survivors agrees with the previous high-moment counts all the way. On those survivors evaluate a linear price perpendicular to four retained columns by signed minors. For residual $w$ at width $j$ the requirement is
$$
          |p(w)|\le\sum_{i=1}^j|p(V_i)|.
$$
The four prices on omission 26 take 418 to 20, 10, 7 and zero. One price on omission 89 takes two to zero. This proves first failure without relying on a tolerance. Floating optimization helped find the prices. An apparent earlier failure during exploration did not survive exact checking.

**Earlier by extending the old modular conditions.** At each new width also keep the best signed normal price at each high-moment residue, independently for the two historical moduli. This uses exactly the three choices per letter in the residue recursion and both signs. With 26 omitted the moduli are 89 and 13. At depth 24 a stored path still passes and has a strictly feasible real suffix, while depth 25 is empty. With 89 omitted the moduli are 29 and 13. The old prefix itself first fails this longer test on exposing letter 56. Retreat to width 56, where its signed suffix to 44 and the original witness still prove real feasibility. All three next letters fail the combined necessary tests. Thus the two rows of the first table describe the original scope of the historical filters. Extending them changes the experiment. No existence question on the entire projected system follows. The six-row width-208 control still has radial value less than one, with range 225–623 unchanged.

## One order can supply many alternative marks at one common price

Use the [one-mark price](campaign60_observations_divided.md#a-matching-price-for-one-marked-reading). Buy linear factors on a subset of zeros $Z$ before learning the requested mark $t$. One charge per distinct factor. After learning $t$, permit any subset $A$ of the stock and a scalar. Require each alternative to achieve its individual **least valuation**, even if the physical target can tolerate more. A stricter variant fixes $A$ and the scalar valuation in advance. The unit may still adjust after disclosure.

For uniform precision $p$ and a single residue modulo five, assume all zeros and candidate marks distinct modulo 125. Group the zeros by their residues modulo 25 with counts $n_j$. Put
$$
 R=\max_j n_j,\qquad k(r)=\sum_j\min(n_j,r),\qquad
 r=\max\{i\le R:k(i)+i\le p\}.
$$
The largest count of an empty family is zero. Write $n_t$ for the count in the mark's class. Then the exact individual values are
$$
 \rho_t=\min(n_t,r)+
 \begin{cases}
 |Z|&r=R,\\
 p-r&r<R .
 \end{cases}
$$
The **least common stock**, even under the stricter variant, is zero if all $\rho_t=p$, and $k(r)$ otherwise.

Buy $\min(n_j,r)$ factors in each class. These form a prefix of the greedy order, since each step chooses a least represented unexhausted class. Each unbought zero has valuation $k(r)+r$ on the product. If any remain, add scalar valuation $p-k(r)-r$. This proves simultaneous attainment.

For any other subset write $a_j$ for its class counts. If there are unbought zeros put $m=\min_{a_j<n_j} a_j$. The valuation at the mark is at least
$$
          \max(|A|,p-m)+a_t.
$$
For $m\le r$ use $a_t\ge\min(n_t,m)$ and the monotonicity of $p-m+\min(n_t,m)$. For $m>r$ the size is at least $k(r+1)\ge p-r$. A full purchase satisfies the same size bound when $r<R$, and is already optimal when $r=R$. If a mark's price is strictly below $p$, then $m<r$ gives a strict loss on it. Indeed for $n_t<r$ the preceding inequality is strict at every smaller $m$, and otherwise a price below $p$ requires a full purchase. Thus even a stock allowing deferred subsets must have size at least $k(r)$. The individual polynomial lower bounds follow from the LX divided-difference theorem, which identifies the minimum over scaled products with that over arbitrary integer polynomials.

### The two disclosure dates

Use every $c_5=2\to3$ edge in the [four physical rings](campaign60_observations_digits.md#precision-and-the-timing-of-a-hidden-move). The alternative mark is site 2 at 101 or 141. On every subset of zero sites in its class, the purchased factors above work before disclosure. The verifier independently enumerates every subset of available factors, every greedy prefix and the smallest union of successful subsets. With physical multiplicity there are 12,960 cases per precision. Here are the least common stock counts.

| Precision | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| 1 | 12,960 | 0 | 0 | 0 | 0 |
| 2 | 11,845 | 1,115 | 0 | 0 | 0 |
| 3 | 8,740 | 1,115 | 3,105 | 0 | 0 |
| 4 | 5,565 | 825 | 3,645 | 2,925 | 0 |
| 5 | 3,705 | 825 | 2,515 | 5,105 | 810 |
| 6 | 1,995 | 825 | 2,330 | 3,955 | 3,855 |

After the fixed packet $7,12,17,6$ the same conclusion holds on every continuing branch. Sites 7,12,6 lie outside this class. Site 17 enters it at 321 when $c_8\ge3$. Then a positive answer already rules out selecting the mark, by reduction modulo five at either position. A negative answer adds no zero. These are local installation prices given the active zeros. They do not replace the cost of finding which zeros are active. In that earlier read tariff $c_5$ has zero surcharge at both dates, while $c_7$ has zero before the packet and 155 costly moves after it.

### A different depth gives an unbounded price for one fixed product

For $d\ge2$ let $z_i=5^i$, $n_i=(i+1)d^2$ for $0\le i<d$. The alternatives are $t_i=z_i+5^{n_i+1}$ and $2$. There must be **$d+1$ product choices** to attain the $d+1$ individual optima. Yet a stock of exactly $d$ factors suffices if subsets can wait.

Congruence forces price at least $n_i$ on $t_i$. Use the factors $z_j$ for $j>i$ and scalar valuation $n_i-i(d-i-1)$, which still suffices for every earlier zero. This attains $n_i$. Attainment forbids buying $z_i$ in that product, and requires every $z_j$ with $j>i$. Otherwise the scalar valuation is at most $n_i$ and factors at the missing $z_j$ can contribute at most $d(d-1)<n_j-n_i$. The alternative 2 attains zero with all factors and requires all of them. These incompatible requirements prove the claim. The menu search verifies $d=3,5,8$. The lower bound concerns scaled products of purchased factors. Arbitrary precomputed sums are a different installation.

## Tying two readings, combining two different returns

Keep all six original table words and their 3,404 settings on [lists 189 and 190](campaign60_observations_digits.md#two-lists-disclosure-and-memory). After the first list, retain the response for **all** delayed table choices and all still free bits of the second reading. Tying the first two bits reduces simultaneous memory from five to four. The following are the actual table words on the tied variables, in order of the original six. For two ties the first bit names the class containing $a$.

| Ties | Words |
|---|---|
| $a=b$ | 128,128,192,200,200,254 |
| $a=b,c=d$ | 8,8,12,12,12,14 |
| $a=c,b=d$ | 8,8,8,8,10,14 |
| $a=d,b=c$ | 8,8,8,8,12,14 |

Each double tie also needs four simultaneous states, now with no free bit after 189. The integer multilinear expansion commutes with the tie only after reducing repeated powers by idempotence. The checker groups monomials by their images under the tie and compares every coefficient against the direct Boolean differences. For example $a+b-ab$ becomes a single copy of $a$ under $a=b$. The contrast counts cannot be added independently across those labelled sites.

In the opposite direction keep the eight [nine-switch tails](campaign60_observations_digits.md) and all twenty allowed first letters. For one tail word $w$, a selected low bit and a low letter $q$, the shifted output is
$$
     q\mathbin{//}2+\sum_{j=0}^8 2^j w_j x_j\pmod {1024}.
$$
Each of the 160 shifted degree-four obstructions is rechecked as an XOR on the actual rows. However **two different observations**, 111 and 263, on the same nine inputs suffice on every tail. Combine the two separate degree-four monomial systems by addition over $\mathbb F_2$. Their span contains all nine input columns. Hence no single XOR witness works across the two shifts.

Return this discovery to the entire ten-bit input, with the low bit free and each output computed modulo 2048. Now the two zero-selector slices must be served by the same decoder as the shifted slices. Every two-letter prefix $111,263$ fails. For each successive prefix of the sorted low-letter list the checker inserts the corresponding squarefree monomial columns of degree at most four, then reduces all ten input columns. The first successful lengths in archive order are **4,3,4,4,3,4,6,4**. This prices a fixed ordered family with multiple observations, separate polynomials and a final XOR. It gives no minimum over other orders or mixed monomials. The two-list and two-shift experiments thus provide opposite tests of premature identification. The next comparison is to price a common choice on both selector slices before allowing several new observations.
