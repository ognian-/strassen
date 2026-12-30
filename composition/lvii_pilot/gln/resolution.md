# How much better than the constant one?

[Review](../../campaign57_gln.md) · [Integrated spiral](zeta_bands.md) · [Integer calculation](resolution.py) · [All scores](../../../artifacts/campaign57_pilot/gln_resolution.json) · [Signed gain](gain.md)

This control was added **after** the scores in [the integrated comparison](zeta_bands.md) were known. For an individual integer $n$ put $y_n=\Lambda(n)$ and let $P_n$ be the inverse obtained by differencing the integrated wave twice as in [the exact formula](covariance.md). A fixed finite list has prediction $1+O_L(n^{-1/2})$. Comparing this with zero gives considerable credit to the constant part. We now compare to one, keeping the same list, amplitudes, sites and centres.

Let $E_0=\sum y_n^2$, $E_1=\sum(y_n-1)^2$, $E_P=\sum(y_n-P_n)^2$. The old uncentred score decomposes exactly as
\[
  1-E_P/E_0=(1-E_1/E_0)+(E_1/E_0)(1-E_P/E_1).
\]
The following gains are $10^6(1-E_P/E_1)$ in parts per million. Columns marked LV use [the earlier single difference of a different truncated sum](../../campaign55_waves.md). The new calculation uses the even binomial expansion of a second difference. The two procedures need not agree at finite $n$.

| Radii | Score of one, centre 1 | First 8, centre 1 | First 32, centre 1 | First 32, centre 2 | Midpoints 32, centre 1 | LV 32 |
|---|---:|---:|---:|---:|---:|---:|
| 32–127 | .097460469 | 83.4773 | 339.344074 | 339.420254 | −187.222579 | 339.344012 |
| 128–511 | .076690294 | 3.14338 | 13.190756 | 13.189442 | −22.930611 | 13.190756 |
| 512–2047 | .063216390 | .17994 | .753717 | .753559 | −.585469 | .753717 |

Both centres give the same displayed baseline because the exchanged endpoint weights vanish on these bands. A separate Eratosthenes sieve and enumeration of the higher powers checks the LV denominator for centre 1 at relative tolerance $2\cdot10^{-13}$. Both sets of uncentred scores agree with the integrated replay when rounded to seven places.

There is an elementary scale bound. On $N\le n\le cN$ for fixed $c>1$ and a fixed list, $\sum(P_n-1)^2=O_{L,c}(1)$. The prime number theorem and partial summation give $E_1\sim(c-1)N\log N$, since higher prime powers contribute $O(\sqrt{N}\log^3 N)$ or less to the second moment. Expanding the square and using Cauchy–Schwarz bounds the absolute relative gain by $O_{L,c}((N\log N)^{-1/2})$. Thus an arbitrarily accurate measurement of the smoothed waveform is compatible with asymptotically negligible relative improvement from any fixed list at individual integers.

Before dividing by $E_1$, the signed difference is an interesting observation in its own right. The [translated triangle test](gain.md) uses it to read spectral multiplicity. There is no inference here that a fixed finite set determines primality.
