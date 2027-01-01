# LXIII · A visible bill can force a different optimal path

[Forecast](campaign63_choicesforecast.md) · [LXI pointwise bounds](campaign61_choicesdispatch.md#where-the-first-and-last-alerts-can-be-placed) · [LXII common edits](campaign62_choicesrelay.md#an-optimal-route-shared-by-every-longer-horizon-until-the-last-drop) · [Script](sixtythree/choicesroute.py) · [Replayed charges](../artifacts/campaign63/choicesroute.json)

Keep the 1 to 2 transfer under cap 1,017 and peak 26. For each horizon minimize edits first and total service second. Announce a menu of at least two distinct integer horizons with minimum $h\ge15$. Require the same edits **and the same charge on every shared date**, including date zero. The maximum number of edits before disclosure is
\[
  \begin{cases}
  h+21 & \text{all horizons even},\\
  h+20 & \text{some horizon odd}.
  \end{cases}
\]
The usual neutral-delay optimizer fails much earlier on opposite parities. At 15 versus 16 the common actions still work through date 35 but the prices are already different at date 21. A different neutral address can be used to change **where** the charge occurs.

## Which optimizers remain possible?

Take a client with horizon $k$. The LXI length is $L=k+43$ at odd $k$ and $k+44$ at even $k$. Between consecutive opposite G switches put $n$ middle edits and $b=n-k$. At least fourteen edits precede and at least fourteen follow that middle. The last incoming core completion $m$ and the first subsequent outgoing drop below five $j$ on this middle clock satisfy
\[
   m\ge6,\qquad k+7\le j\le n-8,\qquad m\le b-8 .
\]
Thus $b=15$ at odd $k$ and either 15 or 16 at even $k$. If $b=15$ on an even horizon, the one extra exterior date must cost twelve to achieve the optimum. It cannot be at departure. The 26 addresses at the first release must remain present through departure (interrupting an effective address would cost two spare edits), and that release already lies in the horizon. In particular departure always has exactly fourteen edits.

The pointwise LXI lower bounds must all be attained for either choice of $b$. On middle date seven, hence absolute date 21, the load is 24 for $b=15$ and 18 for $b=16$. The borderline $k=15$ has no spare edit and attains the same first schedule. So sharing through 21 requires common $b$. If there is any odd client, all must take 15. The earliest client's drop then occurs at $h+21$ and a later client's strictly later. In an all-even menu even the latest possible first drop at $h+22$ precedes the second client's earliest one. These are observable drops on a common path because the last completions occur by absolute date 22, well before any such drop. This gives both upper bounds.

## Paying for the loose date at the other end

On the base 58-edit path $W$ let $P$ be its first 34 edits. The next adds **755**, an incoming neutral. The remaining suffix $S$ begins with the outgoing drop. At the end of $P$ address 903 is an absent outgoing neutral. Neutral toggles at this point do not change gains or active alerts.

For equal parities take the path $P,755$, then $2\lfloor(k-14)/2\rfloor$ toggles of 903, then $S$. This realizes the usual optimizer. In a mixed menu first use $P$, adding 755 now only if $h$ is odd. Continue toggling 903 until $h+20$ edits have been performed. For each disclosed $k$,

1. Toggle 903 another $k-h-[k\not\equiv h\bmod2]$ times.
2. Toggle 755 once if parities differ.
3. Perform $S$, then add 755 at the very end for even $k$.

The two blocks of 903 have even lengths. The middle now has $b=15$ for every client. Before the drop 755 is present exactly on odd horizons. It can remain absent throughout arrival on every even horizon, where its final installation costs twelve. The alerts on the core, common addresses and paired leaves start exactly as on the LXI $b=15$ schedule. The shorter middle on even $k$ saves 26, gives back fourteen in earlier alerts and pays twelve at the last date. No client loses optimality. This also handles a menu of two neighboring horizons when their lengths coincide. The archive checks both orders of parity, neighbors and gaps up to 80 at starts 15 through 116 in the stated sample. Keeping only the final address set or common price **sum** would conceal the date-21 test.

The [eighth signed payment](campaign63_choicesstock.md) gives a reverse test for this use of local prices. An operand common to all surviving payments can certify separation without synchronizing entire graphs. On the dispatch graph the early local test also excludes a whole family of optima, but a cost-preserving move of a neutral installation recovers most of the delay.
