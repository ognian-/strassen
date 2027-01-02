# LXVI · Partial erasure and a second golden lift

[Predictions](campaign66_calibrations.md) · [LXV fixed panels and matrices](campaign65_calibrationsgold.md) · [Records](../artifacts/campaign65/calibrationsgold.json) · [Checks](../test_composition66_calibrations.py)

## Every overlap of marked diagonals

Keep the twenty actual ordered first variations and the four paid positions per placement. Use the marked diagonal $00,11,22,33$ up to independent cyclic row and column shifts. In different placements identify **any** of the five row names and any of the five column names, never identifying two names on one side within a placement. Row and column faults remain distinct. The purchaser knows the identification and preselects the panels. The encoder has the placements before one named physical fault is disclosed. Recover the whole first response matrix on every placement.

**For any such panels the exact number of advance bits equals the largest number of panels using any single register.** This includes participating placements with arbitrary additional incidental intersections. It can cost fewer bits than assigning fixed parity columns to the panels would suggest.

Indeed the old single-panel graph gives more than bipartiteness. Its eight edges form a **matching** and at each of the four marks two pairs agree away from that mark. Thus after any one loss, the receiver always knows each matrix's component (singleton or pair) even without the message. An ambiguous pair has one distinguished marked entry. Keep its unresolved binary orientation. For this component pattern make a bipartite multigraph on the physical row and column names. A paired component contributes an edge at its distinguished entry. Singleton components contribute nothing. A missing register hides only orientation bits on incident edges.

The maximum degree $\Delta$ is at most the proposed price. Color the graph with $\Delta$ colors by bipartite edge coloring. For completeness pad the two sides equally with isolated vertices, fill the degree deficits by arbitrary edges to obtain a regular bipartite multigraph, and remove perfect matchings successively. These exist since counting edges from any subset gives at least that many neighbors. Fix a deterministic choice rule. Send the XOR of all orientations within each color, padding unused bits. The encoder and receiver independently know which graph to color without receiving any side information. Each parity loses at most one bit and recovers it. Conversely focus the choices on a register meeting the most panels, with a pair at its corresponding mark in each. After that loss all combinations give the same visible replies, proving the bound.

For an exact interpolation share $q$ designated row labels across $m$ placements, keeping all other labels private. The optimum over translated diagonals is
$$
                 \max(1,\lceil m(q-1)/q\rceil)\qquad(1\le q\le5).
$$
Omit a shared label in each placement as evenly as possible. Each placement uses at least $q-1$ of them. Sharing $r$ column labels as well takes the maximum of the two prices since shifts are independent. At $q=0$ use just the one-bit baseline. For example among three placements with three shared rows the minimum is two. At two placements, **even arbitrary preselected four-position panels** allow a one-bit price exactly if at most two rows and at most two columns are shared. Indeed with one bit a repeated row or column on a panel leaves at most two ternary responses on its loss, insufficient for twenty possibilities even with a bit. Every used row and column has a two-element ambiguity by the [product bound](campaign65_calibrationsgold.md#one-advance-bit-on-physically-separated-or-shared-registers) ($256$ with at most eight nontrivial factors each at most two). No used label can therefore be shared across the two panels.

**Return to the choice of installed code.** Give four panels one shared row for each of the six pairs, with distinct private labels elsewhere. Each uses three shared row names and its fourth row privately. The price is two. Assigning a fixed binary column to each panel independently of its component would need four distinct nonzero columns since every pair could lose both bits. This needs three coordinates. The component recovered from the intact responses is what makes two work. This also identifies why merely pricing a coloring of the static gallery conflict graph could be too expensive. The result uses one physical loss and a fixed stock. For larger partly shared families it does not optimize over arbitrary four-position panels that individually require more than one bit.

## A golden direction missed by the first three multipliers

Use the [previous signed identities](campaign65_calibrationsgold.md#three-integral-identities-at-the-prescribed-normal), with $A,B$ the two coordinates of the product of four inputs in the $1,\varphi$ basis, $\varphi^2=1+\varphi$. As there take $C=\bigotimes(s_i,t_i)$ primitive on every factor and $\prod_i(s_i+t_i\varphi)=u+v\varphi$. On the common kernel of $B,C$ the price of $hA$ is **exactly five integral terms** whenever a positive odd $h$ is divisible by any nonzero member of
$$
                    u,\ v,\ u-v,\ 13u-8v,\ 21u-13v,\ 8u-5v .
$$
The last three represent an additional choice of lift. The previous binary lower bound applies unchanged.

For each input first multiply by $(s_i+t_i\varphi)\varphi^{-2}$ and then apply the ring automorphism $\sigma(\varphi)=1-\varphi$. These maps have integer coefficients. The new first coordinate on this input is the required $(s_i,t_i)$, so the exact normal is unchanged. The product becomes
$$
         \sigma\big((34-21\varphi)(u+v\varphi)(A+B\varphi)\big).
$$
The two coordinates have $A$-coefficients $13u-8v,21u-13v$, respectively. Substitute in the three five-term identities and rescale a factor as needed. For example take three factors $(1,0)$ and the fourth $(3,5)$. The previous three integers are $3,5,-2$, none a unit. The first and third additional choices are units up to sign. More generally $u=3+8j,\ v=5+13j$ works at one for every $j\ge0$. The choice of action on the four inputs is global. Conjugating only one factor need not yield an action on the product. For instance the ordered first two inputs $(\varphi,\varphi^{-1})$ and $(1,1)$ give the same product but different products after just the first conjugation. No assertion is made for unit price outside these sufficient conditions.
