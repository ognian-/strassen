# A second scale of the zeta experiment

Before running the angular test, retain the original [32-pair comparison](covariance_design.md) separately. The new input is David Platt's [LMFDB data](https://www.lmfdb.org/zeros/zeta/Source), first 100,000 positive ordinates from the [download](https://www.lmfdb.org/zeros/zeta/list?N=1&limit=100000&download=yes), 4,378,075 bytes with SHA-256 `af8ca55fa1cca4d07d42e9e93511c91760d07d96d2053aa673d5c6b8e29451f1`. Check the first 33 against the previous register. Do not fit the heights to the integers. Retain the supplied order and use every repetition.

For $M=32,256,1024,4096,16384,100000$ use $\tau=4\pi/\gamma_M$ and the first $M$ ordinates. Use $\beta=1/2,1,3/2$. Weight frequency $\gamma$ by $w=(1-\cos(\gamma\tau))/(1/4+\gamma^2)^{(1+\beta)/2}$ and compare two increments separated by $h$. The complex normalized overlap is the weighted mean of $\exp(i\gamma h)$. Forecast that its real part times $-\log(1/\tau)$ approaches $\Lambda(n)/\sqrt n$ for $h=\log n$, with zero off prime powers. Also report the height-calibrated value using $-2\pi\sum w\cos(\gamma h)/(\tau^\beta I_\beta)$ where $I_\beta=\int_0^{4\pi}(1-\cos y)y^{-1-\beta}\,dy$. Expect the calibrated value to converge sooner. Expect sensitivity to low frequencies for $\beta=3/2$.

Use all integers $2,\ldots,256$, with the same equal-weight no-fit score against a zero baseline. Report errors on nonzero and zero responses separately. Compare the adjacent midpoints wherever one more ordinate is available. The density control solves $g(\log(g/(2\pi))-1)/(2\pi)+7/8=j$ for each $j\ge1$. For each control use its own last ordinate to set the width. The density alone should miss the effect. Midpoints can retain some arithmetic structure. As a detached negative control use $e^h=3/2$.

At the largest cutoff inspect $h=\log n+s\tau$ for $n=2,6,9,97$ and $s=-2,-1,-1/2,0,1/2,1,2$. Compare both components of the calibrated output with the truncated integral against $\exp(isy)$, keeping its odd imaginary part. The **infinite-height** real shape predicted for a different order of limits is
$(|s+1|^\beta+|s-1|^\beta-2|s|^\beta)/2$.
Only the middle exponent should give an exactly compact triangular response. The finite window need not have compact support.

These are checks of spectral consequences of the classical Landau formula and the zero-density estimate, not separate verifications of the zeta zeros. The raw zero file remains external. An arithmetic label in this test denotes a marked time separation. No claim follows for locating a feature without its markers.
