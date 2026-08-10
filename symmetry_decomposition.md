# Exact GF(2) symmetry decomposition

`symmetry_decomposition.py` computes the action of the verified
16-element cube-induced group on the support-cap-two (U_2) dictionary, the
short syzygy atoms, their fixed spaces, and the GF(2) Brent tangent space.

## Action and point orbits

All 16 paired gadget/tensor permutations satisfy epsilon equivariance on all
1,000 columns. The gadget domain has 82 orbits with size distribution
(4{:}8,8{:}27,16{:}47). The 448 goal-covering columns have 36 orbits with
distribution (4{:}4,8{:}10,16{:}22).

The implementation does not assume this outcome. A caller-supplied action is
first reduced to the elements that pass the full equivariance check, and every
downstream calculation uses that residual group.

## Move atoms and fixed spaces

The action permutes the complete 34,500 short atoms and preserves the
3,000/31,500 weight-three/weight-four strata. It has 2,334 atom orbits:

| atom weight | size 2 | size 4 | size 8 | size 16 |
|---:|---:|---:|---:|---:|
| 3 | 0 | 8 | 65 | 153 |
| 4 | 2 | 20 | 245 | 1,841 |

Every gadget belongs to 9 weight-three and 126 weight-four atoms. The
full-group invariant dimensions are 82 on the gadget module, 76 on the
syzygy kernel, 2,334 on the atom module, and 2,264 on the relator kernel.
The invariant atom-boundary map has rank 70, leaving the six-dimensional
fixed-section defect described in `theory-2.md`.

The 24 weight-four toggles neutral at the naive source are two atom orbits of
sizes 16 and 8. The canonical greedy expression of (d^*) uses 25
weight-three atoms; its support orbit has size 8 and stabilizer order 2. This
does not prove a minimum word distance.

## GF(2) tangent calculation

At the Strassen fixture, the (64\times84) Brent Jacobian has rank 61 and
nullity 23. The declared gauge/sandwich tangent directions also have rank 23,
so the first-order quotient at this GF(2) point is zero. This does not transport
the same conclusion to another field or prove a global moduli theorem.

## Run

```bash
python symmetry_decomposition.py
```

The full JSON report is large and generated only when needed:

```bash
python symmetry_decomposition.py --write-report /tmp/symmetry-report.json
python symmetry_decomposition.py --verify-report /tmp/symmetry-report.json
```
