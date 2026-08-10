# Cap-two goal-incidence theorem over GF(2)

This file proves the symbolic statement. The executable checks at `n=2,3` in
`theory2_exact.py` are separate regression evidence and are not used as the
proof.

## Statement and scope

Fix an integer `n >= 1`. In each of the three `n x n` coordinate spaces, admit
every nonzero coordinate form whose support has size at most two. A column is
the tensor product of one admitted form from each factor. A goal cell is one of
the `n^3` matrix-multiplication monomials

`A[i,j] B[j,k] C[i,k]`.

Let `N_a` be the number of columns containing exactly `a` goal cells. Then no
column contains more than two goal cells and

```text
M  = n^2(n^2+1)/2,
N2 = binom(n^3,2) + 3 n^2(n^2-1) binom(n,2),
N1 = n^9 - 2 N2,
N0 = M^3 - N1 - N2.
```

The theorem is over GF(2), with nonzero coordinate forms and support cap two.
It does not concern arbitrary supports, arbitrary fields, or unrestricted
tensor rank.

## Number of admitted forms

There are `n^2` coordinate entries in one factor. The admitted nonempty
supports therefore number

```text
M = binom(n^2,1) + binom(n^2,2) = n^2(n^2+1)/2.
```

The full column dictionary has `M^3` elements. Distinct support triples give
distinct nonzero rank-one columns over GF(2).

## A column contains at most two goal cells

View a column as a tripartite graph with at most two `A` edges `(i,j)`, at most
two `B` edges `(j,k)`, and at most two `C` edges `(i,k)`. Its goal incidences
are precisely the triangles `(i,j,k)` in that graph.

Fix an admitted `A` edge `(i,j)`. If it lies in two goal triangles, those
triangles use two distinct `B` edges incident with `j` and two distinct `C`
edges incident with `i`. They exhaust both the `B` and `C` supports. A second
distinct `A` edge cannot then complete a triangle: changing `i` needs a new
`C` edge, changing `j` needs a new `B` edge, and changing both needs both.
Thus this case has exactly two triangles. Otherwise each of the at most two
`A` edges lies in at most one triangle, again giving at most two. Hence
`N_a=0` for every `a>2`.

## Double count for `N2`

Take an unordered pair of distinct goal cells. In each factor, their projected
edges have support size one or two, so their three projection supports define
one admitted column containing the pair. This gives the baseline
`binom(n^3,2)`.

Two distinct goal cells can share at most one projected factor edge. If they
share an `A` edge, choose that edge in `n^2` ways and their two distinct `k`
values in `binom(n,2)` ways. The `B` and `C` supports are forced pairs. The
`A` support may be the shared singleton or may include any one of the other
`n^2-1` edges. The singleton is the baseline column; the other choices supply
`n^2-1` additional columns. The same argument applies independently to a
shared `B` or `C` edge. Therefore

```text
N2 = binom(n^3,2) + 3 n^2 binom(n,2)(n^2-1).
```

Because a column has at most two goal incidences, every column counted here is
counted by its unique unordered pair and no further division is needed.

## Double count for `N1` and `N0`

Fix one goal cell. In a given factor, exactly `n^2` admitted supports contain
its required edge: the singleton plus the `n^2-1` pairs containing it. Hence
the cell occurs in `n^6` columns. Summing over all `n^3` goal cells gives
`n^9` column-cell incidences. On the other hand that sum is `N1+2N2`, so

```text
N1 = n^9 - 2N2.
```

The remaining columns have zero goal incidence, giving

```text
N0 = M^3 - N1 - N2.
```

This completes the symbolic count.

## Word-incidence identity and the U3 floor

For a selected word of weight `r`, let `z,u,s` count its zero-, one-, and
two-incidence columns. Its total goal incidence is

```text
u + 2s = (r-s-z) + 2s = r-z+s.
```

For a target with `tau` one-valued goal coordinates, parity requires odd
multiplicity at those coordinates and even multiplicity elsewhere. Define

```text
q_T = sum over T[w]=1 of (m_w-1)/2
    + sum over T[w]=0 of m_w/2.
```

Then total incidence is `tau+2q_T`. Equating the two expressions yields

```text
s-z = tau-r+2q_T.
```

For the U3 multiplication target, `tau=27`. Since every selected column
contributes at most two goal incidences, `2r >= 27`; consequently every word
in this exact chart has `r>=14`, and `W_0=...=W_13=0`. This is a chart-local
GF(2) conclusion, not an unrestricted rational lower bound.

## Finite regression values

The proof specializes to

```text
n=2: (N0,N1,N2) = (552,384,64)
n=3: (N0,N1,N2) = (72441,17685,999).
```

`theory2_exact.py` independently constructs both complete dictionaries,
checks maximum incidence two, and compares their bucket counts to these
specializations. Any disagreement causes exact recomputation to fail.
