# LVI · Can changing the six-block frame ever pay?

[Ordinary moves](campaign54_writes.md) · [LV normalized prices](campaign55_threeframes.md) · [Scope](campaign56_plan.md)

## Choice before the check

Take the same twenty triples of distinct full labels, every local basis and every binary physical frame $X\in GL_6$. The axes travel with the frame. Count changed scalars as in LV, disregarding term order. I expect the cost of making a global change to exceed any local gain in every frame. Test this first by bounding local changes one source row at a time for all potentially optimal paths. Refine by retaining actual pairs of changed rows if the bound is too loose. A positive advantage must be exhibited on physical data with all coincident dual changes charged.

## Every common move loses at least six

At every binary starting frame the local-only price is optimal. In fact each common move adds a penalty of **at least six** on top of that price, even with arbitrary local preparation and an unrestricted number of later common moves. This constant is sharp.

| Number of distinct full-label triples | Least possible penalty per common move | Largest saving bound using only sources | Bound after also using destinations |
|---:|---:|---:|---:|
| 2 | 12 | $-12$ | $-12$ |
| 8 | 8 | $-4$ | $-4$ |
| 8 | 6 | $-2$ | $-4$ |
| 2 | 6 | $0$ | $-4$ |

In the [LV label order](fiftyfive/threeframes.py), take $(0,1,3)$, physical rows $24,8,49,50,51,54$ as least-bit-first masks, and local bases indexed 22 and 23 in groups 2 and 3 (zero-based). Take axes elsewhere. Adding the second output row to the first, with the dual input change, lowers remaining work from $30+21$ to $23+18$. It costs sixteen writes, so the penalty is six. This differs from the normalized penalty of at least ten for the first addition followed by local work alone.

[Paths and reduction](fiftysix/commonmove.py) · [Completion of dual frames](fiftysix/_commonmove.cpp) · [Price witnesses](../artifacts/campaign56/commonmove.json) · [Physical rechecks](../test_composition56_commonmove.py)

### A reusable local calculation

For a fixed label of multiplicity $m$ and any initial local basis $p$, consider a path of binary local additions ending at the axes, up to permutations. Name a scalar row in the unmixed pair basis by its $m$ binary coefficients $h$. For each of the two long legs and every $h\ne0$, record the number of times this row writes along the path. Total path cost at any physical frame is linear in the resulting vector of $2(2^m-1)$ counts. All weights are nonnegative. At each basis retain just the componentwise minimal vectors. Compute them backwards from the axes by prefixing one move and removing dominated vectors until stable. Repeated states cannot improve a profile since cycles add nonnegative counts, so the process is finite. The actual row in basis $P$ is $hP$ on the output leg and $hP^{-T}$ on the input leg. Its source bit gives the local write count on that edge. Sorting terms throughout acts by a common permutation on both legs.

At multiplicities one and two there is just one surviving vector per state. Of the 28 states at multiplicity three only three have any choice, with four vectors each. Thus the dependence on every possible continuation frame needs 37 vectors there. Shortest paths on the original physical lists check the reduced calculation in both multiplicity patterns.

### The bounds

Write $F_0(u),F_1(u)$ for the path cost contributed by the two bit rows on each respective leg when the physical row is $u$. Let $C_0(u),C_1(u)$ count their initial ones. Compute both from the actual LV factors. Let $x,v$ be source and destination output rows and $y,w$ the simultaneous input rows. Duality gives
$$
 x\cdot y=v\cdot w=0,\qquad v\cdot y=x\cdot w=1.
$$
For each label choose a path attaining the optimum **after** the common move. The same path was available before. Therefore the local distance decrease less the common toll is bounded above by
$$
 F_0(v)-F_0(v+x)+F_1(w)-F_1(w+y)-C_0(x)-C_1(y).
$$
A binary linear source read obeys the triangle inequality, so this is at most $F_0(x)+F_1(y)-C_0(x)-C_1(y)$. Maximize over states and surviving paths independently by label, then sum over labels. For each triple only $63\cdot31$ source pairs need testing. Just eight source pairs across all triples allow a tie, and using all 512 legal destinations excludes even those. Thus strict loss already follows without completing any frames.

For the sharp values retain every potentially better row quadruple until its bound fails to exceed an attained saving. Complete the other four output rows by an unordered basis of $\langle y,w\rangle^\perp$. Its dual in $\langle x,v\rangle^\perp$ is unique because the displayed pairing is invertible. There are $|GL_4(2)|/4!=840$ completions. Compute each label's exact cost **separately** before and after the move by minimizing its profiles at that frame. Maximize the difference less toll over starting bases, then add. The procedure tested 6,832,792 completions. Each recorded extremum is also re-evaluated by local shortest paths on the witness. Since a local move decreases remaining local-only cost by at most its own price, summing these inequalities along any route proves the additive penalty.

This is a transfer from decision search to physical writes. A local path's counts on every possible row are sufficient for its price under all future changes. A row selected solely from a large source gain can fail on the joint destination constraints. Even the best such contrast overstates the achievable gain because before and after costs have separate minimizing paths. The proof covers distinct full labels, unchanged grouped products and ordinary additions. Repeated labels, selective changes and prescribed integral endpoints remain separate questions.
