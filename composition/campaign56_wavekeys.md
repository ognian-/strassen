# Frequency lists fixed independently of the marks

[Protocol](fiftysix/integer_contract.md) · [Generator](fiftysix/wavekeys.py) · [Frequencies and hidden orders](../artifacts/campaign56/wavekeys.json) · [Checks](../test_composition56_wavekeys.py) · [Blind trial](campaign56_waveblind.md)

Use the first eight positive ordinates and, on each band with radius midpoint $R$, the first ordinate above $\pi jR/4$, $j=1,\ldots,8$. The second choice keeps phase differences on separated sites of a ring of constant order as its size increases. The phase at label $x$ is $\gamma\log(x+1/2)$. The shift by a half here refers to a cumulative observation.

| Radius range | Indices in increasing order for the scaled test |
|---|---|
|4096–4351|2784, 6297, 10087, 14056, 18159, 22368, 26665, 31038|
|5120–5375|3601, 8108, 12959, 18034, 23272, 28645, 34126, 39702|

For each frequency retain the three equally spaced interior gap points to the next ordinate. Permute those three and the true candidate independently at each of eight positions using PCG64 seeded with 560056. Reuse this ordered array for all fields and both scales. Score one candidate at a time under this mask. Then unmask to score the four whole panels as well as a linear grid joining the endpoint ordinates and the entire list translated upward by $1/100$. This is a fixed numerical blind label test, with positions decodable from the published key. The pass rule is set before testing.

At thirty working decimal digits the panel obtains the indices by the zero count and checks each computed zero, including each right endpoint of a gap, by substitution with residual below $10^{-22}$. Values stored to 25 significant digits, or 23 for translations, feed double precision scores. This procedure is a numerical verification. It gives no interval theorem about ordinates.
