# What an angular Hecke observer loses on the square spiral

[Hecke modes](angles.md) · [Earlier spiral addresses](../../campaign55_ulamfields.md#fields-and-controls) · [Arc and residue centring](../../campaign57_waveinside.md) · [Calculation](square.py) · [Certificates](../../../artifacts/campaign57_pilot/gln_square.json)

This is a rank experiment at the addresses used in the project. It uses no new scoring rule on the wave forecasts. The question is whether *arbitrary values* left after centring can be deduced from all angular moments at these same points, with the radius retained.

## Which addresses coincide?

On radius $r$ the sites are $\mathrm i^s(r+\mathrm i t)$ with $0\le s<4$ and $1-r\le t\le r$. Under the historical convention the integer label is
\[
             n=c+4r^2+(2s-3)r+t.
\]
Use either all sites or just those with $n$ odd. Let $\chi(z)=(z/\bar z)^2$ and $T(z)=\chi(z)^2$. Knowing all nonnegative moments of a field against $T$ recovers exactly its sum at each distinct value of $T$, by Vandermonde. This is equivalent to taking all rotated [first-overlap jumps](angles.md) on the atomic angular measure. We allow complex linear operations and count independent dimensions. Integral inversion of the moment matrix is a different cost.

Both phases ignore the side number $s$. Within a side $\chi$ is injective, since the argument runs through a half-open quarter circle. Two different positions have the same $T$ precisely at angular separation $\pi/4$. They are on opposite half-sides. Writing $t>0$ for the later one, the other is
\[
                  u=-\frac{r(r-t)}{r+t},
\]
provided it is an integer. This follows by the tangent subtraction formula. At most two positions have one phase within the side.

**The missing sign is arithmetic.** For any two nonzero Gaussian integer points $z,w$ with the same $T$, $w/z$ is a nonzero rational times a Gaussian unit, or a nonzero rational times $1+\mathrm i$ times a Gaussian unit. Indeed its argument is a multiple of $\pi/4$ and it has rational coordinates. The two possibilities give equal and opposite square roots $\chi$, respectively. They are distinguished by whether $v_2(Nw)-v_2(Nz)$ is even or odd. Thus the parity of the valuation of the norm resolves the remaining angular ambiguity at known side and radius. This statement concerns the norm of the **coordinate**, not the spiral label $n$.

On the odd-site panel with $c=2$, $r,t$ have opposite parity. Every retained norm is odd, so there is no pair within a side. For $c=1$ the parities agree. At even radius both can be even, and previously hidden cycles can occur.

## Effect of the actual centring

For each side keep the cells given by the sign cut $t\le0$ versus $t>0$ and by $n\bmod30$, as in [the paired trial](../../campaign57_waveinside.md). Within one side, using $t\bmod30$ gives the same partition. The domain consists of fields summing to zero on each nonempty cell. Set $L=$ number of retained positions per side minus number of nonempty cells per side. In the bands below $L=2r-60$ for all sites and $L=r-30$ on odd sites. Smaller radii use the actual cell count.

Construct a bipartite multigraph on the cells of one side. Each coincident pair $(u,t)$ of retained positions gives one edge, preserving parallel edges. Write $\beta$ for its cycle rank including all connected components. Then the ranks on the centred field are

| Available readings | Rank |
|---|---:|
| All side-labelled positions, or all side-labelled $\chi$ moments | $4L$ |
| $T$ moments with the side label | $4(L-\beta)$ |
| $T$ moments summed over sides | $L-\beta$ |
| $\chi$ moments summed over sides | $L$ |

Indeed a field invisible on one side vanishes at singletons and is opposite on the two ends of each edge. The centring equations say exactly that the oriented edge amplitudes have zero boundary. This is the ordinary cycle space. Summing over sides maps the four centred spaces onto one, since the cell partitions agree up to renaming. The formulas follow. This proof works integrally for the kernel after using phase sums as observations. Fundamental cycles from a spanning forest are a primitive basis. One read at the endpoint of each edge outside the forest restores the rest by leaf elimination. Fewer scalar linear reads cannot suffice by rank.

At $r=180$ there are nine pairs on a full side and the kernel has dimension two. The [archive](../../../artifacts/campaign57_pilot/gln_square.json) gives both signed cycles. This is the first failure among $30\le r\le180$. Below 30 every position has its own cell on the side. A collision of two raw phases can therefore be harmless after centring, while a closed chain of such identifications is a real obstruction.

## Same addresses, six historical bands

Each entry is the sum of $\beta$ over 256 radii on **one** side. Parentheses give the number of radii with a positive loss. The two latest windows use the endpoints in [the frozen key](../../fiftyseven/wavekey.py#L10).

| First radius | All sites | Odd at centre 1 | Odd at centre 2 |
|---:|---:|---:|---:|
| 2,048 | 56 (27) | 44 (21) | 0 |
| 3,072 | 62 (26) | 42 (18) | 0 |
| 4,096 | 58 (21) | 48 (16) | 0 |
| 5,120 | 65 (28) | 44 (18) | 0 |
| 5,632 | 57 (26) | 38 (18) | 0 |
| 6,400 | 78 (27) | 58 (19) | 0 |

For example the final full window loses 78 dimensions per side even though there are 854 coincident pairs. Restoring the four side labels leaves 312 missing scalars. The program builds the forest and a basis of cycles, verifies both the zero boundary and the zero phase readings, checks the parity identity, and independently groups the eighth powers of the complex integer coordinates at the small radii and four later examples.

The distinction matters for a prospective experiment. Before comparing the ordinary zeta ordinates to the angular Hecke modes, decompose the actual residual into the side average, rotational differences and the explicit cycle kernel of the folded angle. The last two components are invisible to the summed $T$ observer at **all** frequencies. This predicts a failure of recovery for arbitrary fields. Whether a particular arithmetic residual places significant energy there needs a separate registered test.
