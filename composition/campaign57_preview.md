# When one more byte is visible

[Forecast](fiftyseven/ahead.md) · [Immediate game](campaign56_ticking.md) · [Code](fiftyseven/_ahead.cpp) · [Byte tables](fiftyseven/preview.py) · [Certificate](../artifacts/campaign57/preview.json) · [Editable suffix](campaign57_pending.md) · [Mixed widths](campaign57_zerofour.md)

On the original single-byte line chart one uninterrupted byte of preview **strictly improves** the worst asymptotic excess. The former rate was $49/26$ body bits per byte. The new rate lies in $[5/4,3/2]$. On the square the corresponding interval is $[3/2,7/4]$, also a strict improvement over the [old rate of two](campaign55_motiondelay.md). These are upper and lower certificates for a deterministic encoder with known length, actual last step and no internal resets. The forecast of a line rate strictly below $3/2$ remains unproved.

## The missing piece of context

How much easier would the problem become if the encoder could inspect the current state of a competing encoder? Disclosure gives an exact smaller game and a lower bound. Conversely the upper certificate must prescribe one action and one continuation for **all** competing states consistent with what the encoder sees.

For $n$ remaining bytes retain a bank $B_n(a,x)$ for each local state $a$ and already visible byte $x$. Its entries are minimal guaranteed bounds, one coordinate per possible rival state $b$. At zero use a single zero vector. For $n>1$ a new byte $y$ becomes visible. For action $j$, the continuation strategy has an entry $z$ in $B_{n-1}(N(a,j),y)$. The required corner is
\[
 c(a,x,j)+\max_k \big(z_{N(b,k)}-c(b,x,k)\big)
\]
in coordinate $b$. Here $c$ is actual bit length and $N$ is the [state change](liv_pilot/frames.py). Union the upward orthants over choices of $(j,z)$ and intersect over $y$. For $n=1$ the final action has no $y$ and uses the terminal bank. Minima can be taken separately after $y$ is known. Intersecting two orthants forms the componentwise maximum of their corners, and removing dominated corners is exact. The rival maximum is taken inside each common choice. A maximizing word and action sequence provides a lower witness even against a deterministic offline optimizer, since on that word offline pays no more than this sequence. Conversely a guarantee against every competing path covers offline.

Disclosing $b$ at every decision permits the componentwise minimum over the choices before intersecting over $y$. That operation can use different strategies at different $b$. It gives the correct lower comparison by enlarging the encoder's information. In the actual hidden game the initial coordinate alone is read after the bank is built. Both players start at $(1,2)$ and the first visible byte is adversarial.

For the other direction, multiply costs by two. With $h=3$ on the line and $4$ on the square, **raise** each bound at length $n$ to at least $nh$ componentwise. This only weakens a guarantee. A stabilized bank after subtraction of $nh$ supplies a strategy for all subsequent lengths by induction. At the initial state the certificate even gives $R(n)\le\lfloor nh/2\rfloor$ at every length.

| Chart | Disclosure repeat from → to | Gain in bits | Raised bank repeat | Corners at the repeated bank | Exact hidden horizons checked |
|---|---|---:|---|---:|---|
| Line | 16 → 20 | 5 | 10 → 11 | 53,324 | 0–12 |
| Square | 18 → 22 | 6 | 9 → 10 | 1,690 | 0–3 |

The solver checks equality of **all sorted vectors of the normalized banks**, including the identity of the next visible letter. The totals alone would not prove recurrence. For example, on the line the hidden values at 7 and 9 are 9 and 12, while public inspection gives 8 and 11. The finite separation is genuine and does not prove a strict gap in slopes.

## The square responds to a different clock

The constant square envelope alone gives no strict improvement. Change the successive increments to $2,2,2,1$ bits, repeating. The floor for horizon $n$ is now $2n-\lfloor n/4\rfloor$. The [phase-aware calculation](fiftyseven/previewcycle.py) compares normalized banks only on the same phase. The banks at 11 and 15 agree exactly, each containing 34,056 corners. The [full prefix](../artifacts/campaign57/previewcycle.json) attains the envelope as an upper guarantee in the initial state at each length. Thus
\[
      R_G(n)\le 2n-\lfloor n/4\rfloor=\lceil 7n/4\rceil .
\]
An observation that is free to change once per four steps in this proof is the permitted *error*, never a new predictor reset or an extra disclosed byte.

## Controls and computation limits

The [six-bit simulation bound](campaign56_ticking.md) applies when the same labels are replayed from another starting state. Hence labels above 15 may be clipped to 15. Even at that cost they can be replaced by a nine-bit literal and a simulation of the remaining policy. The same applies to the optimizing rival. The implementation checks the clipped tables' own simulation inequality before removing locally dominated label choices. All 256 bytes collapse to 39 distinct complete price tables in each chart. In the SIMD recurrence each unnormalized cost is translated by $16$ times the scale to keep it nonnegative. Before another iteration, the largest normalized component plus 31 times the scale must fit in one unsigned byte. A resource limit ends a trial and cannot assert a period.

With the constant floors set at the two *lower* rates the search stopped after four complete horizons in both charts. The first free square calculation also stopped before completing horizon four. These are size limits. To establish a sharp positive-preview rate it remains to close the two intervals using a certifiable continuation strategy or a stronger lower adversary.

A second periodic test on the line raised the scaled floors by $3,3,3,3,3,2$ repeatedly at scale two. It reached 74,415 minimal corners at horizon seven and stopped in the next transition. The candidate slope $17/12$ is unproved. To repeat the partial test use `trial(exe,L,[(6,2,3,28)])` from the [driver](fiftyseven/preview.py).
