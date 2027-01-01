# Paying for consecutive flags

[Forecast](sixtyone/calibrations.md) · [Earlier independent pilots, stream prices and deadlines](campaign60_calibrationspacking.md) · [Calculation](sixtyone/calibrationsflags.py) · [Every first deadline and deployment menu](../artifacts/campaign61/calibrationsflags.json) · [Short stream checks](../test_composition61_calibrationsflags.py)

## The same format bit now permits 25 first wins

Keep the five actual installations, dictionary and data fields, every packet and final remainder, unary installation, reset, carry and inspected-boundary policies from LX. In each trial persistence exponent $e$ is the old 7 or 8, or zero under independent flags. Choose each regime with probability one half. Deployment is independent of the pilot conditional on the regime. It has the same stationary proportions as before. Keep the mandatory one-bit choice between the reference and an installed code, even when choosing the reference immediately. Pilots come from **a single stationary chain** in the hidden regime. Each flag costs one bit, including the first.

The old independent, freshly started two-symbol pilots failed to pay at all 72 first winning untrained deadlines, even with arbitrary adaptive stopping and an oracle at 32 pilots. Consecutive flags win on **25** of these 72 deadlines with at most 32 symbols. On all other deadlines even an unlimited consecutive stopping rule loses. If only the changes are observed, paying the same bit per symbol but suppressing the identity of the initial flag, 17 wins remain. This distinguishes the price of overlap from the extra information about which polarity stayed.

For compactness a digit in the table indexes a tariff within a unary class. Indices 0,1,2 are independent reset with no script, ten bits once, ten bits per packet. Indices 3,4,5 are Carry under the same tariffs, and 6,7,8 are Observe. Each index refers to its own earlier first strict deadline.

| First count | One unary, full | Split, full | One unary, changes only | Split, changes only |
|---:|---|---|---|---|
|279496|5|2,3,4,8|–|2,3,8|
|347392|1,2,7|5,6|1,2,7|5,6|
|138184|0,2,3,6,8|5|–|5|
|152168|1,2,5,7,8|0,3,5,6|1,2,5,7,8|0,5,6|

The fifth count 187312 still loses under persistence even at the infinite-length rate bound, so no regime observation can make this a gain. At each displayed deadline we also allow **all** unary parameters of the prescribed class to be selected after training. The packet's own fields transmit the selected values. The reported intervals for the full flag histories remain unchanged. Examples with a second admissible option occur at 152168, including the split Carry with repeated script at 9917. The alternative $(8,8)$ has smaller loss under independence than $(8,9)$, but also gives up over ten bits of gain under persistence. On the computed 32-symbol policy all deployments there still choose $(8,9)$.

## Two exact trained boundaries move differently

At 279496 retain the repeated ten-bit field. Savings are bits relative to the old fixed unequal code, including all training and the format bit. Positive lower bounds come from a policy with at most 32 paid flags. Upper bounds allow free regime information after the 32nd and apply regardless of the actual stopping horizon.

| Code | Deadline | Full interval | Change-only interval |
|---|---:|---:|---:|
|Split Observe|2235|$[9.129894,9.573411]$|$[6.881390,7.122775]$|
|Split Observe|2242|$[36.908513,37.526631]$|$[34.632744,35.066645]$|
|One Carry|1879|$[1.643051,2.015572]$|$[-.611970,-.429690]$|
|One Carry|1883|$[1.665980,2.038751]$|$[-.589029,-.406596]$|
|One Carry|1884|$[24.942334,25.497385]$|$[22.684007,23.039908]$|

Before 2235 and 1879 respectively, even free knowledge of persistence cannot give positive deployment gain in the corresponding experiment. Hence the trained boundaries with complete flags are now exactly **2235 and 1879**, previously 2242 and 1884. The change-only control catches up at 2235 on the first. On the second all five earlier trials are losses, preserving 1884. A change statistic sufficient to price some events has lost the context for the next observed transition.

## Exact recursion

Let $p_0=x/n,p_1=1-p_0$. Under exponent $e$ the probability to leave polarity $i$ is $2^{-e}p_{1-i}$. Let $u,v$ be the probabilities of a particular pilot history under independence and persistence. Let $G_c,H_c$ be the expected gain under persistence and loss under independence for installation $c$. They use the full earlier directed price calculation with the physical base and tariff unchanged. Discard codes that cannot gain at persistence by the earlier per-packet lower bounds, then discard strictly dominated offers. Independence already loses for all candidates. The value in units before the half-prior factor and the format bit is
\[
 V(u,v)=\max\left(0,\max_c(vG_c-uH_c),
             \sum_{\text{next}} V(u',v')-(u+v)\right).
\]
The root pays for the **first** flag as well. A visit with both orientation histories merged uses their summed weights in the terminal charges and child edges for stay or change. No orientation is sampled afresh when computing that sum.

For each possible initial flag retain the two stay counts on even and odd jump parity. At depth $t$ symbols the number of jumps is $t-1$ minus those counts. The direction of each jump alternates, so these data fix both likelihoods and the current polarity. Equal states have equal **individual history** probabilities and continuations. This justifies memoization without multiplying the future value by a prefix multiplicity. Multiply all probabilities by $(2^e n)^{32}$ to make them integral. The lower recursion stops at 32, the upper replaces continuation there by $v\max G_c$. No further observation can beat free perfect choice. Deployment gains round up, losses down in millionths. At most one deployment is used, so subtracting one millionth after the lower recursion covers the full possible error, irrespective of how many choices or stops were offered.

### Buying the decoder selection too

A separate experiment allows the three packet policies **and** both unary formats after sampling. Keep the repeated script. When selecting a non-reference code, charge three extra bits before its packet fields for the six format choices. At 279496 the larger paid menu still attains $[.642298,.672051]$ bits at deadline 1879. At the single-packet horizon 732688 the lower policy uses three genuinely different unary settings. In the archived order of initial polarity, number of symbols, even and odd stay counts, examples are $(0,32,15,13)$ for the common 7, $(0,32,24,3)$ for split $(6,7)$ and $(0,16,15,0)$ for split $(7,8)$. Equivalent packet reset policies can tie at that horizon. These are attained uses on the finite-horizon policy, without a claim that the unrestricted optimum must use all three.

**Return.** Learning the first polarity has no direct regime information, but deleting it preserves the old losing 1879 test while full information wins there. Apply the same erasure to the first held search address in the Pascal test. In reverse allow a disclosed prior layout to fix the polarity before training. Compare free orientation to paying for one extra starting flag, preserving the exact script and deployment announcement.
