# A fixed move has a second-order cost at eight sites

[Preselected phases](fiftysix/displacement_contract.md) · [Actual shifts](campaign56_siteaddress.md) · [Panel](fiftysix/sitespectrum.py) · [Singular values and exact minors](../artifacts/campaign56/sitespectrum.json) · [Checks](../test_composition56_sitespectrum.py)

Under the registered 128-frequency grid, every bounded displacement in the menu, including no displacement, has
\[
   \sigma_{\min}=\Theta(r^{-1}) \quad(N=6),\qquad
   \sigma_{\min}=\Theta(r^{-2}) \quad(N=8).
\]
All successful macroscopic displacements have $\sigma_{\min}=\Theta(1)$. Their first 5 or 14 rows already have an invertible limit, although the numerical conditioning of those short lists can be extremely poor. The frequency comparison used no prime marks.

## Design

For each diagram use the product over pairs $(i,j)$ of $2\sin((\gamma/2)\log(n_i/n_j))$. This removes a common phase from the full coefficient response and leaves one real row per frequency. Use $h=4r/m$, with $r$ divisible by $m$. Take $n_i=(2r-1)^2+2+hi+\delta v_i$. The two centres give this same first odd starting label. The controls include every single-site move, every increasing pair of independent shifts, every translated terminal segment and the unchanged grid. Use $\gamma_j=16\pi mrj/257$, $1\le j\le128$.

At $\delta=6\lfloor h/48\rfloor$ the normalized linear positions $mr\log(n_i/n_0)$ converge to $i+v_i/8-v_0/8$. Thus the limiting grid evaluates the matching polynomials at 257th roots with exponents $8i+v_i$. The possible sums at weight $m$ have span at most $8m^2+4<257$. The full complex grid recovers their coefficients without wraparound. The zeroth frequency gives zero, and conjugation supplies the negative frequencies. The [coefficient successes](campaign56_siteaddress.md) therefore have a positive limiting smallest singular value. For the **first** $C_m$ rows evaluate the determinant in the field of order 1543 with the primitive 257th root 195. Every full-rank limiting displacement gives a nonzero residue, including 795 for the pair $(2,4)$ at eight sites. A vanishing complex determinant would be divisible by the cyclotomic polynomial before substitution and fail this test. For a deficient coefficient system even the whole grid cannot suffice at the limit.

## A lower bound through the first two perturbations

Write $y=1/r$ and fix $\delta=6$. Up to a common additive function the normalized positions are
\[
     mr\log n_i=i+y W_i/(4m)+O(y^2),\qquad
     W_i=2(2mi-i^2)+6m^2 v_i.
\]
Let $C$ be the signed coefficient matrix of matchings. Group its rows by ordinary integer sum $b$ of the occupied slots, weighting each row at subset $T$ by $(\sum_{i\in T}W_i)^e$ to obtain $A_e$. The exact ranks of vertically stacked matrices are as follows.

| Sites | $A_0$ | Through $A_1$ | Through $A_2$ |
|---|---:|---:|---:|
|6|4|5|5|
|8|7|11 or 12|14|

Indeed a Taylor expansion of the complex matrix through order $s$ involves the vectors
\[
                 (j^e\exp(16\pi i bj/257))_{j=-128}^{128}
             \qquad(0\le e\le s)
\]
for each ordinary sum $b$. They are independent for $s\le2$. The nodes are distinct and there are at most $3(m^2+1)$ columns. Translating the index range to start at zero and using the first square block gives a confluent Vandermonde matrix, since monomials $j^e$ are an invertible triangular change from falling factorials. Apply its fixed left inverse to extract each channel. The channel at degree $e$ starts with a nonzero scalar times $y^e A_e$ and has remainder $O(y^{e+1})$. All discarded Taylor terms give $O(y^{s+1})$ before scaling. Division by $y^e$ therefore yields a bounded perturbation of a full-column-rank stack at $s=1$ or $2$ respectively. This proves the matching lower bounds. For the upper bounds choose a nonzero vector annihilated by all earlier matrices. Through order one the only variable term after removing the common phase is the $A_1$ term, so this vector gives $O(y^s)$. Returning to real products and keeping only positive frequencies changes the Gram matrix by a constant scale.

## Actual frequencies and the numerical control

At the first qualifying ring in the first band the sample 2-norm condition numbers are as follows. In each entry the fixed move precedes the large move. At eight sites the eight-ordinate column measures conditioning on the eight-row side. It cannot certify recovery of fourteen unknowns.

| Sites and movement | Eight scaled ordinates | First $C_m$ controlled rows | All 128 controlled rows |
|---|---:|---:|---:|
|6, move site 0|$8.24\,10^6$ / $2.21\,10^4$|$7.67\,10^{11}$ / $1.07\,10^9$|462 / 4.75|
|8, move 2 and 4|$8.28\,10^{10}$ / $1.49\,10^9$|$3.15\,10^{22}$ / $3.21\,10^{18}$|38,400 / 15.8|
|8, move 3 and 5|$1.43\,10^{11}$ / $1.53\,10^9$|$1.28\,10^{22}$ / $1.87\,10^{18}$|33,100 / 15.8|

The archive includes both bands, all displacement choices and the five alternative scaled lists. At these endpoints the three-quarter gap panel gives the smallest estimated condition number among the six eight-frequency lists in every comparison. The common phase scale and close spacings make these comparisons highly dependent. This numerical advantage says nothing about predicting prime marks. The [blind test](campaign56_waveblind.md) uses actual marks. We compute differences via the logarithm of one plus the relative increment. When the preliminary condition number exceeds $10^{10}$ we recompute at 45 decimal digits for the supplied double-precision frequencies. The exact asymptotic and minor certificates above are independent of these rounded estimates.

A useful reverse test is to optimize a budget of fourteen controlled rows using the smallest singular value on both successful site pairs, then hold those frequencies fixed while comparing actual marks. The full short-grid rank alone gives very little guidance on this choice.
