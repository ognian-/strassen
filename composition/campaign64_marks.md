# Changing the return norm, interleaving calibration and bounding the wait

[Previous panel](campaign63_marks.md) · [Dimensions](sixtyfour/dimensions.py) · [Exclusions](../artifacts/campaign64/dimensions.json) · [Two longer lists](sixtyfour/pilot.py) · [All alignments](../artifacts/campaign64/pilot.json) · [Lean proof](sixtyfour/Marks.lean)

## Seven reports and two anonymous losses

The sharp least total **27** and least peak **6** persist from $r=1/2$ to $1/3,1/4$. Thus one can change the residue cardinality from four to nine or sixteen at stride one, or keep four and pass to stride two. Both prices are still realized by the same seven reports without any extra mark. Stride here is time $j$ in $r=q^{-j/2}$, distinct from skipping characters of the mark.

Keep the [global affine calibration and three-point elimination](campaign63_marks.md#finite-lower-certificate). For $r=1/b$ count every partition of each allowed dimension through cap $P$. **Allow repeated high marks**. Multiply their last-coordinate contributions by $b^{P-3}$, giving $b^{P-i}$ for dimension $i\ge3$. At cap 15 even two copies of a dimension-seven mark fit. Deduplicate only coincident planes. For completeness replace every occurrence of a point by the same cheapest encoding of it. Repeating an index is allowed. A collinearity rejection caused only by two coincident encodings therefore cannot discard the last representative of a winner.

| Base | Peak at most five, planes and lists | Total at most 26, planes and lists |
|---|---:|---:|
| 3 | 48 and 270,510 | 83 and 712,176 |
| 4 | 45 and 266,694 | 79 and 708,912 |

All fail the [ordered test](sixtythree/markcost.cpp). Project away the final coordinate first whenever legal. Divide remaining coordinates by separate gcds and put the smaller range first. For maxima $X,Y$, the pivot bounds are $2XY$ with both axes present.
 Thus the two-column minors in the compiled expression are bounded by $72X^3Y^2$, the last expansion by $1296(XY)^4$. Both integer width checks run per plane. This extends two prices without any assertion about every attenuation.

## One installation with two uses

Take a leading one and the following triples in order.

`(37,0,0) (1,5,9) (4,9,1) (17,1,6) (1,5,6) (8,10,4) (7,3,5) (3,5,3) (21,2,5) (3,12,1)`

* Use the last nine rows on $(C_3,C_0,C_1,C_2)$. After any two hidden deletions all four coordinates are determined, at total dimension 325 and peak 44. Nine is the [least length](campaign62_atc_loss.md), with no claim of minimum dimension here.
* Use all ten rows on $(g,gX,gY,gZ)$, buying one unit pilot per row in the same direct sum as the data. Total dimension 336 and peak 41. One anonymous deletion and one wrong value together leave at least seven common matched positions between any two explanations. The list even tolerates three anonymous deletions in the absence of error. Divide by the recovered nonzero gain.

To verify, write $M_I$ for seven ordered surviving rows. For each pair $I,J$ the nuisance matrix $M_J-M_I$ has rank at most $d=\min(3,\#\{i:I_i\ne J_i\})$. Append its last three columns to $M_I$. Rank $4+d$ modulo 1,000,003 proves this rank also in characteristic zero and forces equality of the two inputs. The program checks 666 and 7,260 pairs including identical alignments. A smaller trial missed this sufficient condition twice, which alone is inconclusive.

**Sharp timing comparison.** Ten is minimal with one identical pilot contribution in each row. The unknowns contain a real neighbourhood of $(1,0,0,0)$. Any homogeneous collision can be scaled down and both inputs translated by this vector, adding one on every row. Reserve two common positions for splitting the disagreements and apply the one-deletion dimension bound to the remaining four-coordinate problem. By contrast a prefix of separate pilots needs four of them (use zero data and vary gain) and eight pure data reports (keep gain known). Twelve suffice. Use the first three received values for the pilot majority and the last seven for the eight-report data code from LXII. They are in the intended blocks even if the surviving block sizes are unknown. This gain in length costs dimension. It does not price unequal pilot contributions.

**Stability before division.** If the honest errors have modulus at most $\eta$, two feasible explanations differ on each of seven common readings by at most $2\eta$. In the preceding augmented matrix keep four data columns and $d$ independent nuisance columns. Select an invertible square submatrix of order $k=4+d$. Its integer determinant has magnitude at least one, its entries are at most 37 in absolute value. Cofactor expansion bounds the input discrepancy by $2\eta k!37^{k-1}$ in maximum norm. This deliberately conservative uniform estimate does not identify the lost positions. With both gains bounded below by $a>0$ in modulus and both subjects bounded by $B$, division enlarges that bound by at most $(1+B)/a$. No uniform stability holds as the gain tends to zero.

## Time to approximate a compatible phase tuple

Keep the [within-prime reciprocity and exact intersection test](campaign63_marks.md#precision-and-the-timing-of-the-mark). For each of $k$ distinct primes fix a target angle $\theta_p$ realizing all its required powers. For angular error $\epsilon$ on the requested places take $\delta=\epsilon/\max f_v$ with $0<\delta<\pi$. Choose $N$ with
\[
  \cos^{2N}(\delta/2)<c/2,\qquad c=(2N+1)^{-k}.
\]
Such $N$ exists by exponential decay. Every real interval longer than $4(\prod p)^N/c$ has a common usable time. Indeed the product of $\cos^{2N}((s\log p-\theta_p)/2)$ has constant coefficient at least $c$, and total absolute Fourier coefficients one. Every other frequency is $\log(A/B)$ with $A\ne B$ positive integers at most $(\prod p)^N$. Its magnitude is at least $(\prod p)^{-N}$ by integration of $1/x$. The interval mean therefore exceeds $c/2$, impossible if one angle always misses. A larger stride can be charged by including its multiplier in $f_v$. This allows continuous waiting, not an integer clock. Exact realization of the old $(1,-1)$ example is still impossible.

## Formal boundary

The Lean file now starts with the actual finite string kernel, peeling off the term $r^{m+n}$ recursively. One difference gives the upper tail $\mathbf1_{m\le n}r^{n-m}$ and the next gives the diagonal. Summing proves `LXIV.recover` over every commutative ring on an arbitrary finite support. It accepts a mark past the last index, whose tail vanishes. It assumes the kernel model after character decomposition and does not formalize the representation-theoretic integral, the pilot optimization or the estimates above.
