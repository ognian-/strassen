# LIX · A real realization of the four-class obstruction

[Lower bound](campaign59_cross.md) · [Prediction](fiftynine/participants.md) · [Code](fiftynine/cross.py) · [Record](../artifacts/campaign59/cross.json) · [Checks](../test_composition59_filters.py)

Can six angular readings be enough as soon as we ask for complex linear span alone? Yes. And even complete **real** readout is possible with that same six-dimensional second harmonic if we pay for sufficiently many other directions.

Set $r_z=(1,z)^T$ at $z=0,1,i$ and $r_\infty=(0,1)^T$. Put $P_z=r_zr_z^T$, $H_z=r_z\bar r_z^T$. On $z=0,\infty,1,i$ use the four coefficients
\[
           \lambda_z=-1+i,\ 1+i,\ -i,\ 1,\qquad
           \sum_z\lambda_zP_z=0.
\]
At a single class choose $f\in\{1,i,1+i,1-i\}$ and a nonzero phase parameter $c$. They need not be unit complex numbers. Use four complex angular vectors, each a scalar times $r_z$, with the following scalars in the [cross notation](campaign59_cross.md#a-pair-of-intersecting-restrictions).
\[
      (u,w,v,h)\quad\longleftarrow\quad
      (c|f|^2,\ c\bar f^2,\ \bar c\lambda_z f,\ \bar c\lambda_z\bar f).
\]
These are ordinary real product factors in angular coordinates. They prescribe the forms on two independent input directions at each side and extend linearly to the full input. In the centre and two arms we have
\[
 \begin{split}
 E&=|c|^2 |f|^2\lambda_z(f,\bar f,\bar f)\otimes P_z,\\
 D&=c^2\bar\lambda_z(|f|^2\bar f, |f|^2 f,\bar f^3)\otimes H_z.
 \end{split}
\]
The two real $E$ directions at each class have exactly two joint dependencies by the displayed relation. This gives rank six. The three $D$ coordinates on each class span three complex dimensions and the $H_z$ are independent. Thus the complex rank is twelve from the outset.

| Available $c$ | Products listed | Joint real span | Real rank on $E$ | Imaginary rank on cancelling $E$ | Ordinary outputs recovered |
|---|---:|---:|---:|---:|---:|
| $1$ | 16 | 16 | 6 | 6 | 4 |
| $1,i$ | 32 | 22 | 6 | 10 | 6 |
| $1,1+i$ | 32 | 24 | 6 | 11 | 7 |
| $1,i,1+i$ | 48 | 30 | 6 | 12 | 12 |

These are exact span dimensions. The last column counts independent real combinations, which need not be coordinate entries. One can retain a basis of the listed products. The final row permits pure $D$ and $iD$ by taking differences with equalized $E$. Even the two middle rows with identical purchase count and identical $E$ differ at the real readout.

Here the phases are chosen by the installer. If the phase set is hidden until after acquisition, a receiver only told the complex ranks, second harmonic and number of slots cannot tell whether seven outputs are available on the two middle lists. One bit before promising seven suffices to decide. These data describe the restriction. An arbitrary extension on untested inner directions need not recover **any** complete inserted output in the four-by-four task. The [full coefficient control](campaign59_polar.md) measures that extra condition separately.
