# How many products must leave the local space?

[Prediction](fiftyeight/exterior.md) · [Earlier restrictions](context/harmonics/recursive.md) · [Exact construction](fiftyeight/exterior.py) · [Ranks](../artifacts/campaign58/exterior.json) · [Tests](../test_composition58_turns.py)

Keep the 49 recursive scalar products for the four-by-four square. Request all of $AB$ and $A(I_2\otimes J)B$ by linear readout over the reals. Let $M$ be the seven-dimensional local Strassen product space and $L$ the four-dimensional local inserted output space, disjoint from $M$. Write $W\subset M$ for ordinary outputs. The installation contains $S=M\otimes M$. It needs $T=W\otimes L$ as well.

## A necessary participation count

Let $q$ denote the number added. In the quotient by the **full** outer bilinear space tensored with $M+L$, let $\ell$ added products have nonzero image and let those images span dimension $d$. Then
\[
                        q\ \ge\ 28+2d-\ell .
\]
In particular a 27-product completion with one independent exterior direction needs **at least three** participants. With two it needs **at least five**. Separate cancelling pairs alone cannot buy the saving.

Indeed choose the local projection $P$ annihilating $M$ and mapping the inserted coordinates to the four standard unit vectors. Group the latter with the outer right input. The [four-point argument](context/harmonics/recursive.md#what-the-conic-adds) implies each of the $q-\ell$ products staying inside has separate factors between levels. Thus each gives at most one scalar product after projecting. Let their projected span be $V$. The $\ell$ participants can contribute at most $\ell-d$ independent combinations after cancelling their exterior components. Projection of the whole new target is the output span of $\langle2,2,8\rangle$. Its dimension modulo $V$ is therefore some $k\le\min(16,\ell-d)$.

Now **choose $k$ actual output coordinates** forming a basis modulo $V$. Each is a length-two dot product, so two scalar products per coordinate suffice to finish. This gives
\[
            28=R(2,2,8)\ \le\ q-\ell+2k\ \le\ q+\ell-2d,
\]
using the same [two-row bound](context/harmonics/recursive.md) as the separated control. Counting participating products only at the end misses a further implication. A prefix with independent exterior images has no contribution from those slots to any exact inserted output. At each date the number of usable joint directions is bounded by the nullity of the **current** exterior list. This is a linear span bound with unlimited retention. Online storage subject to disposal can be stricter.

## Actual mixed inputs with one and two directions

Use the seven old outer addresses and four inner variants from the [installed formulas](../hub_composition.py), as implemented by `rotate` on slots 1, 2, 3 and 6. This gives the 28-product control. For one or both of the first two new slots $uv$ choose a different old slot $xy$ using outer address 2 or 3 respectively and inner address 7. Replace $uv$ by
\[
      (u+x)(v+y),\quad (u-x)(v-y).
\]
Half their sum less $xy$ restores $uv$. Both input coefficient matrices now have rank two across the levels. Install every plus before any minus. Tabulate $X$ as dimension added modulo $S$, $Y$ as dimension added modulo $S+T$. The difference is exactly the dimension of $T$ now available because $S\cap T=0$.

| Replacements | Opposite terms paid | Added | $X$ | $Y$ | Exterior rank | Available |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 28 | 28 | 12 | 0 | 16 |
| 1 | 0 | 28 | 28 | 13 | 1 | 15 |
| 1 | 1 | 29 | 29 | 13 | 1 | 16 |
| 2 | 0 | 28 | 28 | 14 | 2 | 14 |
| 2 | 1 | 29 | 29 | 14 | 2 | 15 |
| 2 | 2 | 30 | 30 | 14 | 2 | 16 |

All tests retain the 256 bilinear coefficients, use rational elimination and check each polarization identity. In the last experiment paying the first minus before the second plus keeps at most one unresolved pair at a time if the completed pair is decoded immediately. The terminal list is unchanged. The distinction between total and simultaneous use is also tested in [the 538 work](campaign58_choices.md).

These are positive tests of cancellation and timing. They cost more than 28. The [unrestricted range](context/harmonics/recursive.md) of 22 through 28 additional products remains open. Next test a minimal three-participant circuit of exterior images for one direction and demand two independent contributions after projection. Even a surviving candidate must pass the unprojected readout test.
