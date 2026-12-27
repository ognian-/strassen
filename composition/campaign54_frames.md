# Mid-LIV assessment · A small decoder with unbounded decision delay

[Scope](campaign54_compression.md) · [Interactive files](campaign54_compression.html) · [Complete byte grammar](liv_pilot/frames.py) · [Paths and certificates](../artifacts/campaign54_pilot/frames.json) · [Tests](../test_geometric_pilot.py)

**Six bits bound how far behind a useful history can be. No fixed number of input bytes bounds how far ahead the encoder must see to emit the first optimal record.** Both statements hold in the same small model. The delayed choice survives rounding to bytes, explicit mode selection and a competing raw file. These are exploratory examples on fixed public predictors.

## What an invertible coordinate can change

Suppose $I$ is the next physical label and $Z=\phi_F(I)$ its new name in a frame $F$ known to both parties. Require injectivity on the actual legal candidates for each frame. If $C$ is the context actually used to fit a short model, the entropy chain rule gives
$$
 \begin{aligned}
 H(Z\mid C,F)&=H(I\mid C,F),\\
 H(Z\mid C)-H(I\mid C)&=\operatorname{I}(Z;F\mid C)-\operatorname{I}(I;F\mid C).
 \end{aligned}
$$
In particular the ideal difference in the second test is bounded in absolute value by $H(F\mid C)$. A shared frame can make a dependency visible to a smaller statistical model. Estimation on new data, integer lengths and model selection have their own charges. A frame selected from hidden source data must be recoverable.

There is a stronger **bitwise control**, with no probability assumptions. Given a frame-dependent table, put its entry for $\phi_F(i)$ at the linear address $i$ and use the same successor update. Conversely, move a linear table through the inverse map. If states, legality, finalization and setup charges are transported too, every emitted path is identical. This holds for frozen representations and for the minimum over representations and segmentations, including ties. It holds also for the optimum with checkpoint constraints transported by the same rule. A strict difference must come from an actual restriction, for example which entries are shared, an allowed instruction set, or a charged physical layout. Materializing all permutations can be expensive. Such a cost belongs in the resource comparison.

This separates a coordinate change from a different predictor, and both from better search. Individual-string minimization with variable lengths is also the subject of [Ferragina, Nitto and Venturini's bit-optimal parsing study](https://arxiv.org/abs/0802.0835). The finite grammar here has its own decoder and costs.

## Two nine-name predictors

Use single-index records with values $(2,3,5,7,11,13,17,19,23)$ and one signed correction per byte. Let $i$ be the current label, $q$ the predicted neighbour. Start with $(i,q)=(1,2)$. There are three modes.

* **Raw** sends all bytes unchanged.
* **Line** places indices 1 through 9 in order. A move sets the heading to the sign of the displacement. Predict a unit step, reversing at an endpoint.
* **Square** uses the first nine [spiral positions](campaign54_shells.md). A move sets the heading to the signed axis of larger displacement, choosing horizontal on ties. Predict a unit step from the new point. If it would leave the square, reverse the step. In both predictive modes a repeated label keeps the heading and a literal leaves the entire state unchanged. A zero displacement is therefore unambiguous. Reflection here is a public predictor convention. Distances of actual points use the original embedding.

Give these modes numbers 0, 1, 2. For $n$ source bytes send $4n+\text{mode}$ in little-endian groups of seven bits, each in a byte with high bit set if another group follows. Use the shortest form. In a predictive mode send exactly $n$ of these prefix records.

| Record | Data following the prefix | Bits at zero error |
| --- | --- | ---: |
| `0` | One literal byte | 9 |
| `10` | Signed gamma correction from $q$ as in the [two-byte control](campaign54_bytebook.md) | 3 |
| `11` | Three-bit zero-based rank among the other eight labels in index order, then the correction | 6 |

Zero error in the last column means a zero numerical correction. Each decoded result must lie between 0 and 255. Pad the end with the minimum number of zero bits to a byte. A linear address table transported from the square predictor reproduces its exact body and header width. The small line control has fewer live states, so a square win against that control alone is evidence about the permitted predictors.

## How joint choice reverses a comparison

For source $(5,2,7)$ the following are complete files, including the header. Labels name the base values from which we apply signed corrections.

| Mode and choice | Labels | Individual lengths | Body bits | File in hexadecimal |
| --- | --- | --- | ---: | --- |
| Raw | — | 8, 8, 8 | 24 | `0c050207` |
| Best line | 2, 3, 4 | 7, 7, 3 | 17 | `0d8b1a80` |
| Same labels in the square | 2, 3, 4 | 7, 10, 6 | 23 | `0e8b936a` |
| Greedy square | 3, 1, 4 | 6, 6, 6 | 18 | `0ecf1dc0` |
| Best square | 2, 1, 4 | 7, 3, 6 | 16 | `0e8b77` |

The square pays one extra bit at the first byte compared with its greedy choice. It then predicts label 1 exactly, saving three. Both global winners are unique by bit length. The three-byte file ties the unframed original length. On $(9,8)$ the same comparison gives 16, 19, 17, 15 body bits in the last four rows. Both best files then occupy three bytes. One byte cannot reverse the two predictors since they start with the same prediction.

The search tests all $26^n$ strings on values 0 through 25, preserving every minimum bit path. A switch requires that the best square beat the best line but that **every** best line path cost strictly more on the square than on the line. The columns impose successive conditions.

| Bytes | Square wins | Switch | Greedy square also misses | All bytes in the nine values | Unique winners without literals and a strict file win |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 0 | 0 | 0 | 0 |
| 2 | 83 | 2 | 1 | 0 | 0 |
| 3 | 4,166 | 718 | 280 | 3 | 1 |

A greedy tie favours a literal, then the smaller label. The [second check](../test_geometric_pilot.py) tries all ten record choices per byte directly on the short examples. These counts describe the selected alphabet. They give no estimate of the prevalence of a win on text or measured data.

## What the checkpoint must say

The state $(i,q)$ is a directed edge. A common next record can distinguish different $q$ immediately. For equal $q$ every next record has the same decoding and price. After one predicted record the next prediction distinguishes all possible incoming neighbours of $q$. On an interior axis it continues through the point and on a boundary axis it reflects to the only predecessor. These actions permute the incident edges. Two copies of `101`, meaning prediction with zero correction, are enough to distinguish every checkpoint. The same test distinguishes **optimal prices** on the resulting two target bytes. Six bits can be attained only by the two predicted zero corrections.

| Receiver's horizon | Line states | Square states |
| --- | ---: | ---: |
| One next byte only | 9 | 9 |
| Two or more | 16 | 24 |
| Fixed bits for two or more | 4 | 5 |

Every state is reached by a unique minimum-bit path for some prefix of at most three actual source bytes. The archive gives them all. For a square of side $s\ge2$ and distinct values with a uniquely shortest predicted exact word, the same argument gives $4s(s-1)$ states if arbitrary legal histories can be queried. A jump to a chosen point followed by an adjacent move realizes any incident heading. The corresponding line has $2(s^2-1)$. These prices omit the offset needed to find the checkpoint in a file.

For an actual merge error use the square prefix $(0,15,15)$. Two cheapest paths cost 25 bits. They are $(2,\text{literal},\text{literal})$ and $(2,1,6)$. Their states are $(2,1)$ and $(6,1)$. Appending byte 2 leaves both tied at 28 bits. Appending 13 after that selects the first uniquely, while 3 selects the second uniquely, at 31 bits. Neither the decoded prefix nor its length nor the full one-step table can determine which history to keep.

### A sharp pruning threshold

For a fixed list of future choices, move it unchanged between two initial states. A literal costs the same. The first nonliteral record changes price by at most three bits, as the only possible change is whether to pay for its rank. The new centres coincide. Repetitions of that index are unpredicted from both states and keep the centre. The next **different** index changes price by at most three and gives the same displacement and successor on both paths. Every later cost agrees. Reversing the comparison also bounds the absolute difference between the two optimal suffix prices by six.

For minimum bits it follows that one can discard a partial history over six bits behind the least prefix price, or at least six behind if only one witness is needed. Retain the cheapest prefixes for each directed edge and their multiplicities if needed. The thresholds are sharp even on three bytes.

* On $(9,19,23)$ the unique best square path $(7,8,9)$ spends $14,3,3$. Its first cost is five above the cheapest prefix.
* On $(7,7,5)$ the path $(5,4,3)$ spends $12,3,3$, starting six behind. It ties $(4,4,3)$ at 18.

This concerns optimal **bit** paths. Merely tying in rounded bytes can allow additional histories. Keeping an optimal bit path always suffices for minimum bytes with this finalization rule.


## No bounded time to commit the first record

For $k=4t+3$, $t\ge0$, compare the two files
$$
      (2,\underbrace{23,\ldots,23}_k,2,7,7),\qquad
      (2,\underbrace{23,\ldots,23}_k,17,2,7).
$$
They have the same supplied length. In the full three-mode grammar each has a unique shortest **byte file**. The square body has exactly $6k+22$ bits, divisible by eight. The best line body costs one more bit and the raw body costs $8(k+4)$. All headers have the same length. The respective unique square paths are
$$
     (2,9^k,2,4,4),\qquad (1,9^k,8,1,4)
$$
where $9^k$ means repetition of label 9. They use no literal. Their first records start with `10` and `11`. For $k=3$ the entire files are `1e97ffff2d77` and `1ec7ffff898d`. Thus even the **second bit of the body** cannot be settled with any fixed lookahead. This assumes sequential irrevocable output in the given format. A later patch to an earlier byte would change that contract.

### Finite proof for all lengths

At the next byte $x$, extend every retained state $s$ by each of the ten records, take the minimum for each new state, and subtract the least price over all states. Record the subtracted value cumulatively. Delete differences greater than six by the bound just proved. After the first byte 2 the base is 5. After three subsequent bytes 23 it has increased three times by six. The resulting two lists are below. The last columns include the already recorded excess and give the best additional cost for each ending.

| Mode | State | Excess | Ending $(2,7,7)$ | Ending $(17,2,7)$ |
| --- | --- | ---: | ---: | ---: |
| Square | $(7,8)$ | 6 | 24 | 22 |
| Square | $(8,7)$ | 4 | 19 | 19 |
| Square | $(9,2)$ | 0 | 17 | 18 |
| Square | $(9,8)$ | 1 | 19 | 17 |
| Line | $(7,6)$ | 6 | 24 | 24 |
| Line | $(8,7)$ | 3 | 21 | 18 |
| Line | $(9,8)$ | 0 | 18 | 18 |

One more byte 23 reproduces each normalized list and adds six. The two winning square states are supplied uniquely by themselves on each repetition, using label 9. Their first three repetitions follow label 2 or label 1 respectively. The two winning suffixes are unique as well. This proves the formulas by induction. The [archive](../artifacts/campaign54_pilot/frames.json) includes the initial steps and final counts. The independent test retains every state and counts separately by first action, without the six-bit cutoff, through $k=83$. No running-time bound for a complete streaming encoder follows from the cost cutoff alone. A finite price vector need not determine the path to emit.

## Equal local statistics can hide directional persistence

Use a second, shared grammar. Start with $d$ copies of label 2. Make $m$ excursions, each to label 3 or 9 followed by $d$ copies of 2. The two leaves lie one step above and below label 2. On returning to the centre, retain the last displacement through repeated labels. At the next departure, changing leaf means continuing straight. Revisiting the same leaf reverses the direction.

For $4\mid m$ compare leaf choices $(01)^{m/2}$ and $(0011)^{m/4}$. Every contiguous window histogram on the **label tape** through length $d+1$ agrees. Each window contains at most one leaf, every leaf has enough padding, and the two leaf totals agree. This includes all shorter histograms of deterministic functions of the windows, including absolute-index increments. At length $d+2$ one can see successive leaves. Thus no fixed window length suffices uniformly as $d$ grows. One retained sign suffices, equally in the original coordinates.

For $m=32,d=3$ send the positive gamma codes of $m,d$ and a two-bit mode. A binary word of length $n$ can be sent by its weight in $\lceil\log_2(n+1)\rceil$ bits followed by its colex rank at that weight in $\lceil\log_2\binom{n}{w}\rceil$ bits. The three body choices are direct leaf bits, the ranked leaf word, or the first leaf followed by the ranked reversal indicators. There are zero and sixteen reversals respectively.

| Tape | Direct | Ranked leaves | First leaf and ranked reversals |
| --- | ---: | ---: | ---: |
| Alternating | 48 bits / 6 bytes | 52 / 7 | 22 / 3 |
| Paired | 48 bits / 6 bytes | 52 / 7 | 51 / 7 |

The header is included. This is a distinction between the restricted models. A linear model retaining the most recent nonzero displacement reproduces the directional payload exactly. That control should accompany any test of angular concentration.

## Next tests

The sharp price cutoff and unbounded commitment delay occur with a fixed grammar. Adding paid resets, arbitrary entry points, learned probabilities, varying tuple lengths and mixed input widths can change both. The [assessment](campaign54_compression.md) proposes testing which parts persist and how many emitted bytes or temporary storage locations are needed when lookahead is capped.
