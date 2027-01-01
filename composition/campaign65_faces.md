# Three filled squares can defeat every cubic

[One filling](campaign63_directions.md) · [Two fillings](campaign64_faces.md) · [Three-square census](sixtyfive/three.py) · [All placements](../artifacts/campaign65/three.json)

Work over $\mathbb F_2$ with a simple cycle on the five-cube, testing zero modulo the span of three filled square boundaries. Give them three different axis pairs. Keep all seven remaining pair readings and price the individual cubic moment readings after correcting against the three removed pairs.

For each pattern place the first face at zero and the other two at each of their eight possible bases modulo their own axes. These are counts of **ordered placements after translation**.

| Axis pairs | Success with all 20 | Failure even with all 20 | Price on every success |
|---|---:|---:|---:|
| 01, 02, 03 | 56 | 8 | 20 |
| 01, 12, 23 | 4 | 60 | 20 |
| 01, 02, 12 | 40 | 24 | 20 |
| 01, 02, 34 | 4 | 60 | 20 |

The four graphs exhaust three distinct edges on five vertices up to permutation. At zero displacement all four work. Keeping pairs 01,12,23 and moving **only** the last face by bit zero makes a full-price installation fail. A sum of boundaries can be indistinguishable from a genuine simple cycle outside the filled span.

## What descends

For any raw linear form $f$ on the moments subtract $\sum_p f(\partial Q_p)P_p$ where $P_p$ is the pair reading and $Q_p$ its filled face. Indeed $P_p$ on the boundaries is the identity matrix. This projects onto the annihilator of the boundary span. Moving the common reference by $v$ adds $v_jP_{ik}+v_kP_{ij}$ to $T_{i;jk}$ on closed walks. Thus any reference subspace gives exactly the same table if all surviving pairs are free. This prices twenty independent local cubic readings on ten triples. An arbitrary joint coding of them may have a different price.

If the pair addresses are physically charged at a **single** reference, each of the seven surviving pairs is necessary in the individual corrected bank. An unfilled square of that pair at the reference has no cubic signal, and none of the removed pairs occurs. Thus at unit costs the finite prices become 27, assuming removed pairs are wired into the corrected hardware. If buying the calibrating pairs separately, a raw nonzero correction must be supplied too. At the zero reference each removed pair $p$ with nonzero base displacement outside its axes occurs in at least one of the purchased corrections, because the two independent coordinates of that triple span the full response. Hence this literal implementation buys as many extra addresses as displaced faces.

Conversely allow the full cubic bank at every reference in a linear subspace $V$, with shifted readings corrected as above. Differences probe linear functionals on the surviving pair coordinates. A hidden pair pattern is an alternating matrix $M$ with zero entries on the three removed pairs. It is invisible to all these differences exactly when for each $i$ and $v\in V$, the vectors $(M_{ij})_{j\ne i}$ and $(v_j)_{j\ne i}$ have zero exterior product. This is just the displayed translation law. A single shift $e_i$ recovers every pair off axis $i$ by subtraction and no incident one. Two shifts $e_i,e_j$ recover every pair except possibly $ij$. Choose a filled $ij$ and none are missing. For a full-support shift the only possible nonzero invisible matrix has all off-diagonal entries one, forbidden by the fillings. Thus a single full-support shift suffices. This prices pair recovery by differences, without asserting a cheaper physical optimum for the simple-cycle decision.

## Why the enumeration suffices

Restore two pair readings to restrict a successful installation to any one filling. A simple cycle in the filled span with those two restored pair values zero can only be the third face. Hence each omission is legal for all three single-face tests in [LXIV](campaign64_faces.md). To retain only $T_{i;jk}$ on its triple, $i$ must be off all three pairs and $\{j,k\}$ must meet each pair once. Only the path permits this, with $4;02$ and $4;13$. Omitting a whole triple cannot work by the single-face classification.

For every allowed free signature add the xor of the corresponding pairs of translated faces from LXIV and every subset sum of the three filled boundaries. This fixes all uncorrected moment coordinates through degree three. Apply the [affine fibre enumeration](sixtyfour/faces.cpp) to the resulting 1,080 distinct seeds. For each of the first four directions try every affine change of its indicator on four bits. The last is forced by even degree. Require affine change there too, degree zero or two and connected nonempty support. In the zero free signature subtract one precisely when the actual sum of boundaries is simple. No other filled representative has the same pair vector. The table records the number of illicit cycles in each nonempty fibre. In the path successes each possible single omission opens a fibre.

A repeated pair introduces a dependency already on the pair coordinates, so the first projection would be invalid. That experiment requires the [parallel-face quotient](campaign64_faces.md) enlarged to the full space of dependent signatures.
