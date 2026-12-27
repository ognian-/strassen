# LIV · Delayed commitment and the cost of rewriting a file

[Registered question](fiftyfour/lagproof_plan.md) · [Pilot](campaign54_frames.md) · [Calculation](fiftyfour/lagproof.py) · [Recurrences](fiftyfour/_lagproof.py) · [Certificates](../artifacts/campaign54/lagproof.json) · [Independent replay](../test_composition54_lagproof.py)

**Six bits bound the benefit of changing the incoming state at a common byte offset. Nevertheless every fixed lookahead has infinite worst-case excess length, even with unlimited encoder memory.** On a family of $m$ delayed binary choices the minimum worst excess is exactly $m$ body bits. The construction survives changing the record widths, competing against another predictor and including a raw file. Packing changes the answer to $\lfloor m/8\rfloor$ extra bytes for the calibrated family.

Rewriting a file has a different cost. One byte overwrite suffices for the pilot's two delayed endings. Here a second pair needs $9h/16+O(1)$ overwrites when $h$ intervening literals have to be emitted before the ending is visible. The leading constant is attainable using valid provisional records. These are mathematical worst cases on constructed inputs. They give no estimate of savings on new data.

## Contract

Use the [line and square rules](liv_pilot/frames.py) with state $(i,q)$, initially $(1,2)$. The nine values are $2,3,5,7,11,13,17,19,23$. A record is a literal or a label and a signed gamma correction from its value. Naming the predicted $q$ saves three bits. A literal preserves state, as does a repeated label. The line continues in the direction of the last nonzero displacement. The square uses its dominant signed axis with horizontal ties. Both reflect at a boundary.

Compare two publicly fixed width conventions.

* One byte per record uses the pilot grammar.
* A mixture of one, two and four bytes prefixes each record by `0`, `10` or `11` respectively. Treat the block as a big-endian unsigned integer. The label and correction rule is unchanged. For width $w$ the literal costs $1+8w$ before the prefix. There is no tail.

The body has no restarts or alignment between records. The header uses the pilot's byte groups for $4n+$ mode, where $n$ is the known source byte count and mode means raw, line or square. This convention compares the three modes separately under each public width convention. Finalize by zero padding to a byte. Header lengths agree. Any replacement header of common length leaves every excess unchanged.

Before committing a record starting at byte $i$, a deterministic encoder may see through byte $i+d$ inclusive or the end of the source. It must see all bytes of the record. Earlier decisions are irrevocable except in the rewrite experiment. A mode choice, when allowed, precedes the first record with the same lookahead. Measure excess against the full-information optimum on the **same input**. We first require minimum body bits. We give separate conclusions for minimum complete bytes.

## Comparing histories at and across a cut

Write $V_s(D)$ for the minimum remaining body cost of data $D$ starting in state $s$. At any common offset replay an optimal continuation from the other state. The first nonliteral and the next different label can change price by at most three each. After the first label, repetitions are unpredicted on both paths. After the change of label, states coincide. Widths, correction prices and literals agree throughout. Thus $|V_s(D)-V_t(D)|\le 6$, with no dependence on the number of records already used. This confirms the pilot threshold under mixtures. It applies to future prices. Already accumulated prices can differ arbitrarily.

Here are two actual failures of merging by the current prediction, even when both paths have minimum prefix price. A pair $(w,j)$ means width and label, with 0 for a literal. For each row the last two columns give continuations selecting the respective history uniquely among **all** parses, including those crossing the displayed cut.

| Mode and prefix | Bits | Two-record history | Three-record history | Picks two | Picks three |
| --- | ---: | --- | --- | --- | --- |
| Line $(0,17,24,9)$ | 27 | $(2,7),(2,0)$ | $(2,7),(1,9),(1,0)$ | $(19,23)$ | $(19,17)$ |
| Square $(0,8,20,25)$ | 29 | $(2,4),(2,0)$ | $(2,4),(1,8),(1,0)$ | $(2,19)$ | $(2,7)$ |

The line states $(7,8),(9,8)$ and square states $(4,1),(8,1)$ agree on all next-record prices. Both paths remain optimal through the first appended byte. The second exact prediction resolves the tie. For a strict price gap the line prefix $(0,12,25,17)$ has a unique leader at 24 bits. Its 29-bit rival wins uniquely after $(13,17)$. On $(0,16,24,21)$ the 26-bit leader and a 32-bit rival tie after $(5,7)$. The archive gives all winners and analogous square examples. A gap above six permits pruning for every minimum-bit witness. At exactly six one may discard the more expensive prefix if a single minimum-bit witness suffices. For all paths tying after padding leave up to seven further bits of slack.

### Sharp bounds at different offsets

When cuts straddle a record, one history may have already covered $r$ more bytes. Over all data of length at least $r$ and incoming states the extreme values of $V_s(D[r:])-V_t(D)$ are the following, separately for both modes with mixed widths.

| $r$ | Least | Greatest | Line example attaining greatest | Square example attaining greatest |
| ---: | ---: | ---: | --- | --- |
| 0 | −6 | 6 | $(19,23)$ | $(23,19)$ |
| 1 | −16 | 16 | $(0,0,0,11,7)$ | $(0,0,0,2,7)$ |
| 2 | −25 | 12 | $(13,0,0,0,11,7)$ | $(5,0,0,0,3,23)$ |
| 3 | −35 | 11 | $(0,13,0,0,0,11,7)$ | $(0,5,0,0,0,3,23)$ |

For the least side, prepend literals costing $0,10,19,29$ to a short optimum and use the six-bit comparison. For the greatest side, remove complete records before the new cut. If one or two bytes of a record remain, retain its label or literal at that width. The price cannot rise. Discarding leading zero bytes preserves the integer. Discarding a nonzero high part decreases an integer of at least 256. The correction length cannot increase for any of the nine centres. In fact if the smaller integer lies below the centre, its absolute error is at most 23.

The exceptional case leaves three bytes of a four-byte record. Use a one-byte literal and retain the original choice on the final two bytes. This costs at most ten extra. Complete preceding records then cover $r-1$ bytes for at least $0,4,5$ bits respectively. Finally change the incoming state for at most six. For example, on $(0,0,0,11,7)$ from $(6,5)$ the line pays nine using widths four and one. Dropping the initial zero and starting at $(2,3)$ raises the optimum to 25. The certificate gives the two incoming states and paths for every endpoint. These extrema compare arbitrary starting states. Realizability from the same earlier text is a separate condition, as in the histories above.

The argument extends to any same-offset bound $B$ with the same literal and correction rules, provided the retained choice has the same state transition at the shorter width. Replace six by $B$. For example the [reflected jump rule](campaign54_motion.md#the-sharp-price-of-a-restart) with $B=14$ gives enclosures $[-24,24],[-33,20],[-43,19]$. Sharpness for that rule remains separate.

## A repeated decision with exact loss

Choose $k=4\ell\ge\max(4,d)$. Each block consists of a five-byte head $P$, then $k$ copies of 255, then a four-byte ending $E_b$. Concatenate $m$ blocks with arbitrary hidden bits $b$. There are no transmitted separators. The encoder may know this family and its parameters.

| Mode | $P$ | $E_0$ | $E_1$ |
| --- | --- | --- | --- |
| Line | $3,5,7,11,2$ | $3,9,3,2$ | $2,3,3,2$ |
| Square | $3,2,13,2,2$ | $3,9,13,2$ | $23,2,13,2$ |

Use labels $2,3,4,5$ on the first four line bytes or $2,1,6,1$ on the square. Use label $1+b$ on the fifth. Send the 255 run entirely by literals of maximum width. All other records have width one. Use the ending labels below. Each path returns to $(1,2)$.

| Mode | Labels on $E_0$ | Labels on $E_1$ | Cost $c$ for $b=0$, single | Cost $c$ for $b=0$, mixed |
| --- | --- | --- | ---: | ---: |
| Line | $2,3,2,1$ | $1,2,2,1$ | $39+36\ell$ | $48+35\ell$ |
| Square | $2,1,6,1$ | $9,1,6,1$ | $36+36\ell$ | $45+35\ell$ |

For $b=1$ the cost is $c-1$. Always using label 1 on the fifth byte and adapting the ending labels on its first byte costs exactly $c$ for either ending. This is feasible at every delay for one-byte records and for $d\ge3$ with mixtures.

### Lower certificate accounting for every crossing

In each block mark the first record boundary at or past its start, the first at or past the end of $P$, and the first at or past its end. At each mark keep state and overrun, the number of extra source bytes consumed. Possible overruns are zero through three, or just zero with one-byte records. Charge the records between the first and last marks, **plus** four times the incoming overrun and **minus** four times the outgoing overrun. Adjustments cancel between consecutive blocks.

For a middle mark $(r,s)$ let $A(r,s)$ be the minimum cost to reach it, allowing every incoming mark and charging the incoming adjustment. Let $B_b(k,r,s)$ be the minimum cost from it to the last mark with outgoing adjustment. Grant the last block permission to overrun into the next head too. This relaxation includes all actual paths. The archive stores the full arrays in overrun order with states listed explicitly. For $k=4$ their sums have the following minima and all minimizing middle marks.

| Mode | Minimum for 0 | Marks for 0 | Minimum for 1 | Marks for 1 |
| --- | ---: | --- | ---: | --- |
| Line single | 75 | $(0,(1,2))$ | 74 | $(0,(2,1))$ |
| Line mixed | 83 | $(0,(1,2))$ | 82 | $(0,(2,1))$ |
| Square single | 72 | $(0,(1,2))$ | 71 | $(0,(2,1))$ |
| Square mixed | 80 | $(0,(1,2))$ | 79 | $(0,(2,1)),(0,(1,6))$ |

To check $A$, seed every offset $i$ below the maximum width with cost $4i$ in every state, then relax all records starting strictly before the end of $P$. For $B$ seed the end plus $i$ at $-4i$ and take backward minima over every width and each of the ten choices. At every state and overrun the array at eight copies of 255 is the array at four plus 36 for single or 35 for mixed. This proves the increment for every further four. Prepending four identical bytes applies the same recurrence to these arrays, and a common additive constant passes through every minimum. The independent test computes $B$ forward from each middle mark.

The offline cost is therefore the sum of $c-b$ over blocks. No middle mark minimizes both endings. The record supplying that mark starts at latest on the fifth byte of $P$, so the ending is still hidden. Choose the ending missing the committed mark. Integrality forces at least one excess bit on that block, however the history arrived and however the encoder finishes. For a deterministic encoder this defines an ordinary input of the known length. Summing and using the constant strategy proves exact minimax excess $m$ bits in the stated delay ranges. The lower bound also holds when $d<3$ and mixed records are restricted by insufficient lookahead.

## Other modes, final padding and arbitrary inputs

Append $L$ bytes of the exact-prediction cycle from $(1,2)$, truncating as needed. Its period $T$ is 16 for the line, four for the square. The first three bytes agree with $P$. The tail costs $pL$ where $p=3$ for single and $p=4$ for mixed. Each tail byte costs at least $p$ even with another starting state. In mixed mode a wider record starts with a nonzero byte at least 2, making either a literal or a correction cost at least $5w$ for $w=2,4$. An incoming overrun of $r$ removes at most $pr$ from the lower bound on the tail. The previous adjusted block price has left exactly this credit, since $p=4$ when overrun is possible.

For a competing mode its first exact three predictions in a period cannot be the intended triple. After the first two line predictions, labels $2,3$, the square would predict 2 instead of 4. After the square's $2,1$ the line would predict 2 instead of 6. Every intact period hence costs at least one further bit. Charge each wider record's excess to the bytes it covers if it hits one of the triples. Allow three leading bytes and one period to be lost to overrun. A rival predictor thus requires at least
$$p(L-3)+\lfloor L/T\rfloor-1.$$
For a sufficient explicit choice take $L\ge T(m(c+1)+3p+1)$. Both the rival and raw bodies then cost at least $mc+pL+m$. The intended predictor is forced even in the three-mode comparison.

For byte calibration take $\ell\equiv0\bmod4$ for mixed line and $\ell\equiv1\bmod4$ for mixed square. Increase $L$ by at most seven until $mc+pL$ is divisible by eight. The constant strategy has that many bits. The optimal body removes exactly one bit per hidden 1. This gives worst padded excess at most $\lfloor m/8\rfloor$ bytes. The forced $m$-bit loss gives the matching lower bound after rounding. Header lengths and the unused last state update have no effect on this subtraction. The archive evaluates $d=3,4,17,100$ and $m=1,8,35$.

### Growth on unrestricted data

Hold the inherited predictor and width convention fixed. Let $R(n,d)$ be the minimum worst excess in bits over all $n$-byte inputs. Set $k=4\max(1,\lceil d/4\rceil)$ and $Q=\max(0,\lceil n/(d+1)\rceil-1)$. Then
$$
 \left\lfloor\frac{n}{k+9}\right\rfloor
 \ \le\ R(n,d)\ \le\
 \begin{cases}
 6Q & \text{single},\\
 35Q & \text{mixed}.
 \end{cases}
$$
For the lower bound take as many full blocks as fit and fill the remainder with the prediction cycle. The same overrun accounting applies even to a short final tail. For the upper bound split into chunks of $d+1$ bytes and optimize each independently from the actual incoming state. A forced boundary through a mixed record costs at most 29. Keep its choice on a final fragment of one or two bytes and cover the preceding fragment by literals. With three bytes on the right, use a literal on each side and retain the choice on the final two bytes. This leaves the same state after the split. Enforce all boundaries successively. On the resulting constrained optimum, reoptimizing a chunk for its own cost can lose at most six in future price by replaying the suffix, preserving all later boundaries. The last chunk loses nothing.

Thus the growth is of order $n/(d+1)$ when that ratio grows. The supremum over all lengths is infinite for every finite $d$. For a single compulsory decision followed by unrestricted offline completion, enforcing only the first chunk boundary already gives upper bounds six and 35. The repeated game explains why these constants cannot simply be charged once to a stream.

For a chunk of length $u$ and $S=16$ or 24 states, one concrete backward solver uses $4Su$ witness bits for single or $5Su$ for mixed, indexing ten or thirty choices per cell. The input buffer takes $8u$ bits. For prices, $(1+w_{\max})S\lceil\log_2(10u+1)\rceil$ bits suffice with temporary arithmetic for candidate sums. A literal fallback keeps each stored price at most $10u$. This counts packed arrays, excluding fixed tables, loop counters and the output bit buffer. No resets or extra bits at chunk boundaries are needed. The last state update can be omitted exactly when it has no consumer. The returning paths above have nine label updates per block and one per appended tail byte. Just one final update is unused over the entire nonempty file.

If the optimizer must also choose the global mode up front, a separate obstruction applies on unrestricted data. Give $d+1$ initial bytes 255. If raw is chosen, append an exact-prediction tail. A predictor can pay at most $10(d+1)+p(n-d-1)$ by keeping its initial state through the prefix. If a predictor is chosen, continue with 255. Even the cheapest width costs at least $35/4$ bits per byte, versus eight raw. This yields order $n$ excess for $d=o(n)$, with raw itself a linear upper bound. The calibrated family above instead enforces its losses within the best mode.

## Retrospective writes

Charge one per changed byte already emitted, counting repeated writes again. Flush each complete byte as it forms, leaving at most seven pending bits. A provisional prefix must consist of valid records for the bytes consumed. At disclosure, allow a new parse and direct writes to the encoder's seekable output. The final file alone goes to the decoder. An external patch list would need its own format and price. For example, with $Y$ earlier byte locations known to both ends, a positive gamma code for $1+$ count followed by $\lceil\log_2 Y\rceil+8$ bits per location and replacement is a sufficient extra charge for $Y>0$.

### One byte suffices for the pilot

For $k=4t+3$ use the [pilot pair](campaign54_frames.md#no-bounded-time-to-commit-the-first-record) with $k$ repetitions of 23. Provisionally send label 2 on byte 2, followed by label 9 for every 23. Every repetition emits six ones, under either possible initial choice. At the end of the run the first complete body byte is `97` in hexadecimal, the rest are `ff`, and seven ones remain pending. The other ending needs `c7` first and one more one to flush. Its first tail byte reveals the branch. One overwrite and a normal append suffice. At zero lookahead even a single differing byte is unavoidable by uniqueness of the two minimum-byte files and the compulsory first flush. This example admits constant repair despite an arbitrarily distant deciding byte.

### The sharp leading cost for an interrupted literal run

Use one unpadded block of the new pair in a **fixed** inherited mode with one-byte records. Require a minimum-bit output. Now $k$ can be any integer, $d\ge3$ and $h=k-d\ge4$. Each 255 costs nine as a literal. Naming a label there costs at least 19, so replacing it by a literal saves more than the maximum suffix penalty. Every optimal parse uses literals throughout. Deleting the run and optimizing the remaining nine bytes verifies the forced head in each branch, even though the square has a tie later. The shorter and longer head lengths $(A,A+\Delta)$ are $(18,20)$ for line and $(17,18)$ for square. The shorter price is also the minimum for the head alone.

Before the first ending byte is visible, the writer must have flushed at least $\lfloor(A+9h)/8\rfloor$ bytes. The exact streams repeat `011111111` shifted by $\Delta=2$ or 1. Every eight consecutive bits in their overlap contain a difference since a nine-bit period has two differing positions. By the triangle inequality some branch needs at least
$$
 \left\lceil\frac{\lfloor(A+9h)/8\rfloor-\lceil(A+\Delta)/8\rceil}{2}\right\rceil
$$
changed bytes.

For a matching leading constant begin with the shorter head. Send $\lfloor h/2\rfloor$ literals, then $\Delta$ **predicted labels** each corrected to 255, then literals to complete the compulsory $h$ records. Each substitution costs 19, shifting the stream by ten bits, hence by one modulo nine. The first half agrees with the shorter target and the second half agrees with the longer target. Disclosure permits writing the differing complete bytes and replacing the pending bits. The temporary excess $10\Delta$ fits inside the $9d$ remaining literal bits, so no truncation is needed. The chosen continuation is computed from its correct state.

Either branch costs at most $9h/16+7$ overwrites. For the shorter target, only bytes from the first substitution onward can change. For the longer one, only bytes before the end of the substitutions can change, and the initial byte agrees. Together the bounds give $9h/16+O(1)$ as the minimum worst price. With $h=3000$ the lower bound is 1,687 bytes. The construction uses at most 1,693 for line and 1,691 for square. Two counters for position and run length, a state, and a partial byte suffice to generate the provisional body. The correction can regenerate both streams with logarithmic counter storage. The replay materializes them to verify byte differences.

## Transfer to the Pascal slopes

The [Pascal passage search](campaign54_passages.md#certifying-the-search-over-all-integer-lengths) has an additive relaxation allowing intervals of arbitrary lengths. Take **exact** interval charges there, including four descriptor bytes per interval. Any forced cut costs at most 12 extra bytes when storage alone is priced. At unit price per sweep word it costs at most **40 extra units**, including at odd cuts. Thus optimizing independently on chunks of $d+1$ source pairs loses at most $12Q$ or $40Q$ on this relaxation. The layout restricted to two lengths can forbid the required splits. The conclusion excludes the cost of making arbitrary boundaries addressable.

Use the passage notation $D$ for payload words, $K$ for exceptions, $P$ for primary seams and $S$ for exceptional seams. With $h$ records and primary width $w$, sweep reads cost $R=2h+K+D-1-P-S$. Storage alone follows from one extra descriptor and at most one extra rounded word. The passage result gives 16 units at an even split. At an odd split, isolate one record on each side as a singleton of widths $(12,12)$. Each costs 14 including two reads, since the data fit signed 10 and 12 bits. Keep the original widths on the two remaining pieces.

Here is the bound when both pieces are nonempty. They lose two records and $x\le2$ exceptions. Their combined $D$ increases by at most one. Their combined $P$ drops by at most two, by the floor formula with $\gcd(w,64)\le16$ and a total decrement of three in the two numerators before multiplication by the gcd. The combined $S$ drops by at most $2+x$. Indeed, if $hw$ is even both new primary lengths in bits are even, since the remaining first piece has even length in records and two records were removed. The seam counts each use one residue class modulo 32. If $hw$ is odd, $S$ was zero. Hence the two pieces change $R$ by at most
$$-4-x+1-1+2+(2+x)=0.$$
If just one piece remains, $D$ cannot rise and the $P,S$ drops are at most $1,1+x$, again giving no rise in $R$. Two singletons with nothing left cost only 28 in total. The bound follows from $12+28=40$.

For a control, take 4,096 pairs $(1,0)$ and widths $(1,12)$. All 4,096 exceptions fit. A direct split after 2,047 loses all 128 exceptional seams. The original costs 32,260 and the direct split 32,400. Isolating the two singletons costs 32,277. These are explicit layout prices, with no assertion that the chosen original widths are optimal. The archive counts one descriptor access per pair plus actual aligned payload spans in the three layouts.

## Consequences for the next search

The same two histories may be interchangeable for a single price query and incompatible for a two-step decision. The overrun adjustment makes these obligations additive even when one history covers several source bytes at once. In the other direction, a search using common-decision sets can ask whether delayed disclosure hides a pair with disjoint optimal actions and repeatable returns. Test this on two-length passage plans by allowing transitions across boundaries and solving for a potential on the live resources. In the codec, test that search method by permitting a bounded number of reinstatements of earlier choices and checking whether the required physical overwrites still grow linearly.

The complete arbitrary-length minimax rate at each delay, exact finite overwrite counts beyond the pilot, stochastic encoders, paid resets and checkpoint-constrained delay remain open. The proof uses the inherited predictors. Its fixed-mode bound on future prices needs the same admissible suffixes at the compared states. Input-dependent legalities, model switching, and new restart privileges require a fresh comparison. The adversarial constructions and the pilot replay contain no held-out sources.

Reproduce the calculation with `python -B -m composition.campaign54 lagproof` and the independent checks with `python -B -m unittest test_composition54_lagproof`.
