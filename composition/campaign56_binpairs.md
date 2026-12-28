# Campaign LVI · Expensive readback on the spiral

[Prediction](fiftysix/measurement_protocol.md) · [LV basis](campaign55_diagonalorders.md) · [Replay](fiftysix/binpairs.py) · [Evidence](../artifacts/campaign56/binpairs.json) · [Tests](../test_composition56_binpairs.py)

**Any square integral solution on the seven-pair physical diagonals must make at least one other physical bin cost a coefficient of 411 or larger.** On eight pairs the corresponding lower bound is 30. Even permitting two simultaneous changes of the LV selections leaves all three integral optima open by one reading. The 132, 429 and 1,430 cases each require at least three changes from those specified selections to close the gap.

## Acquiring a real bin

Keep the [original experiment](campaign55_diagonals.md#the-common-experiment) with all lower marginals fixed. The $p$ marks among $2p$ slots use all positive shortcut representatives, repeated separately with raw binary address plus one. The coordinates on differences are the noncrossing products. Form one scalar row for each occupied intercept of $X+Y,X-Y$ in order, and at eight pairs append those of $X+2Y$. Bins are indexed from zero. The first independent rows modulo two define $A$. The remaining rows form $V$. Both original diagonal families span modulo two through seven, and the third supplies the missing 436 at eight on actual addresses. In the raw control they need 433 at eight. Unweighted ring totals alone have binary ranks $32,64,127$ physically and $18,44,89$ in the raw control. The calculation replays all these counts.

| Pairs | Available | Basis | Cheapest nonzero drop with LV appended bin | First failed reduction | Candidate pairs of exchanges | Passing 16 bits | Passing 60 bits |
|---:|---:|---:|---|---|---:|---:|---:|
| 6 | 236 | 132 | 31 for 228 | 3 | 46,307,976 | 1,117 | 0 |
| 7 | 492 | 429 | 269 for 486 | 3 | 179,297,118 | 3,567 | 0 |
| 8 | 1,756 | 1,430 | 395 for 746 | None through 19 | 54,126,411,625 | 1,143,878 | 0 |

The reductions are on the initial physical basis, using primes through 19. At six and seven the new basis in the indicated drop passes at 3. At seven it now fails already at 2. All three exchanges make the return denominator smaller by more than two orders of magnitude, and each determinant is coprime to the original. Thus the original square and the new square still supply an integral decoder together, using the same single additional physical bin as LV. Nothing in that decoder makes the smaller determinant a unit. The table counts the price of asking an additional physical bin as one scalar. There is no charge here for retiring a previously chosen row or moving a clock.

### Testing both replacements at once

Use the [LV bound and primitive relation](campaign55_eightorders.md#reproducible-large-minor-proof) to verify $d=|\det A|$ anew. For the appended row the primitive relation $yA=dw$ gives absolute exchange prices $|y_j|$. A coordinate with $\gcd(d,y_j)=1$ forces the full denominator $d$ for this row. In particular with just the original square no integral combination synthesizes the additional physical bin. At each of the three sizes all $y_j$ are nonzero.

For all candidate rows use $Y=dVA^{-1}$. On exchanging two rows the absolute determinant equals the absolute corresponding two-by-two minor of $Y$ divided by $d$, by expressing the new rows in the old basis. Test for $\pm1$ modulo $2^{60}$. Starting with the [forty-bit calculation](fiftyfive/_oddminor.py) $Q=dA^{-1}\bmod 2^{40}$, put $R=(AQ-(d\bmod 2^{60})I)/2^{40}$. Subtract $2^{40}(A^{-1}R\bmod 2^{20})$ from $Q$. This gives the needed sixty bits. The [helper](fiftysix/_twominor.py) splits exact small products before summing and uses unsigned wraparound for the final multiplication. The [native comparison](fiftysix/_twominor.cpp) first scales one row of each pair by the inverse of $d$ modulo $2^{16}$, comparing both signs in parallel. Every survivor is tested again at sixty bits. Padding and repeated positions are excluded. [Direct tests](../test_composition56_binpairs.py) recompute small simultaneous determinants and a larger example spanning the vector block boundary. Swaps reinserting a discarded original row reduce to the previous one-change test or a permutation.

## Any square inverse incurs a large coefficient

This restriction holds over the **entire** physical catalogue, independently of the search neighborhood. Suppose $B$ consists of $d_0$ physical rows with absolute determinant one. Write the remaining $q$ rows as $E B$ and normalize the whole matrix to $[I;E]$. There are $c$ disjoint relations, each summing its class to zero. Use intercepts modulo four grouped as $0,2,$ odd on the first family, parity on the second, and the total on the third when present. The catalogue calculation checks the relations exactly. Let $s_i$ be the class sizes.

By Cauchy–Binet, $d^2\le\det(I_q+EE^\top)$ since the old minor is present. In the omitted rows let $v_i$ indicate the part of class $i$ there. Each is nonzero as $B$ is independent. The orthonormal directions $v_i/\|v_i\|$ have diagonal entries $s_i/\|v_i\|^2$ in $I_q+EE^\top$ because $v_i E$ is minus the indicator of the retained part. With $k=q-c$, compression to the orthogonal complement and the determinant bound by diagonal products give
\[
  d^2\le\left(\prod_i s_i\right)
      \left(1+\frac{q R}{k}\right)^k,\qquad
  R=\max_i\|E_i\|_2^2.
\]
Here the compressed trace is at most $k+qR$. The three class-size lists are $(29,58,30,60,59)$, $(63,123,61,124,121)$ and $(127,253,125,249,247,755)$. Integer comparison yields $R\ge6,72345546,1240540$ respectively. Since $E$ has integral entries, $\lceil\sqrt{R/d_0}\rceil$ gives the respective price bounds $1,411,30$. With an integral square and a coefficient cap lower than the latter two prices, at least one further physical question must therefore be asked for full catalogue service. One direct question supplies any individual omitted answer. This argument allows unrestricted choices of the original square. No such square has been constructed here.

The inverse for the primitive coordinates itself also has a cost. At seven pairs let $R_0$ be the $q$ omitted physical rows and $P$ an orthonormal row basis of the $k$-dimensional complement. The sum of the singular values of $PE=P R_0 B^{-1}$ is at most $\|R_0\|_F\|B^{-1}\|_F$ by applying Cauchy–Schwarz in singular vector bases. The sum of the largest 63 squared physical row norms is 32,045 by direct enumeration. Thus if $|B^{-1}_{ij}|\le6$, the determinant on the complement is at most
\[
 \prod_j(1+\sigma_j^2)\le
 \left(1+\frac{180\cdot429\cdot6}{58}\right)^{116}.
\]
Even multiplying by all five class sizes gives strictly less than $d^2$. The full inverse must use an entry of magnitude **at least seven**. A small coefficient fit on the extra rows alone cannot decide the price of the inverse.

**Open test.** At 132, 429 and 1,430 measurements the [LV extra-bin construction](campaign55_diagonalorders.md#how-close-to-a-smallest-integral-panel) remains the best unconditional integral guarantee. The two-change failure holds for every pair of omitted rows in these menus. A different basis could still attain equality. For new selections require both a determinant and a readback norm, and check if choosing a large-response bin in advance cuts the largest coefficient after replacing the receiver. A direct measurement at the identified address is the control for this reverse test.
