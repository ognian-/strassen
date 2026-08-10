# The epsilon matroid and its code shells

For the fixed $U_2$ support-cap-two dictionary, gadget evaluation is a binary
linear map

```text
epsilon: GF(2)^1000 -> GF(2)^64.
```

Its 1,000 nonzero labeled columns define a simple rank-64 binary matroid
$M(\varepsilon)$. The bit-packed rank oracle and the independent routines in
`exact_linalg.py` agree on that rank.

Let $S=\ker(\varepsilon)$. The represented-matroid identity

$$
\dim\{c\in S:\operatorname{supp}(c)\subseteq B\}=|B|-r_M(B)
$$

and Möbius support extraction determine the first syzygy-code shells.
Independent column-XOR enumeration and `u2_syzygies_w4.json` agree:

$$
(W_0,W_1,W_2,W_3,W_4)=(1,0,0,3000,31500).
$$

## Enumerator scope

Greene's theorem pairs the row code $S^\perp$ with $M(\varepsilon)$ and the
syzygy code $S$ with the dual matroid $M(\varepsilon)^*$. The affine target
coset is a different object and belongs in the signed
MacWilliams/Krawtchouk calculation, not in either homogeneous matroid
enumerator.

Only $W_0=1$ is completed for the row code, and only $W_0$ through $W_4$ for
the syzygy code. A bounded $G16$ orbit run expands 268 complete orbits
containing 4,089 of the $2^{64}$ characters; it does not determine either
full enumerator. Likewise, the 43,744 low-support inputs scanned by
`coset_macwilliams.py` are input-character data, not output-weight shells.

## Exact $F_7$ obstruction

An exact minor computation contracts 61 elements of a 64-column basis,
deletes the 932-element complement, and retains representatives

```text
[0, 11, 44, 101, 404, 441, 444].
```

Their quotient coordinates are the seven nonzero vectors of $GF(2)^3$, and
all 128 subset ranks match $F_7$. Therefore $M(\varepsilon)$ is not graphic
and not regular. Since $F_7$ is not representable in characteristic zero,
this dependency matroid has no representation over $\mathbb Q$.

This settles only the proposed graphic/Tait interpretation. It says nothing
by itself about cographic structure, signed lifts, embeddings, link
polynomials, knot classes, or Reidemeister moves.

Run `python matroid_polynomial.py` to recompute the finite results and the
bounded enumerator frontier.
