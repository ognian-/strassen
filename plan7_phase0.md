# Plan 7 Phase 0: frozen control and first Lane-A layer

Phase 0 is executable through:

```bash
python plan7_phase0.py manifest
python plan7_phase0.py baseline
python plan7_phase0.py block26-layer
python plan7_phase0.py check
```

`baseline` replays all 100,000 Plan-6 dictionary-order nodes by default.
`baseline --fixture-only` is the cheaper compatibility check: it validates the
stored cursor digest, current dictionary/compiler digests, and reconstructs every
frame of the exact first-unvisited cursor without rerunning the prefix.

## Frozen declarations

The version-1 manifest freezes a planning ceiling of 14 elapsed days, 10,000
aggregate CPU-hours, at most 64 workers, 16 GiB peak RSS per worker, 1 TiB of
persistent output, and six hours for one atomic work unit. These are planning
limits, not a claim that the resources have been allocated. A limit stops an
interval and leaves a cursor; it never changes the mathematical domain.

The minimum scientifically significant exclusion domain is the entire clean,
`clean-signable` weight-23 stratum

```text
(q_goal,z,u,s) = (0,0,19,4).
```

It contains exactly 233,107,875 raw four-pair goal matchings and
15,731,678,979 raw concrete four-seed tuples. The second number is recomputed
without enumerating the first population: the 81 goal pairs with nine
concrete seeds form the distance-one graph on the 3x3x3 target triples, and
expanding each edge weight as `9 = 1 + 8` gives a short weighted-matching
calculation, cross-checked against the current compiled seed fibers. Excluding
one matching orbit or one seed tuple remains an
integration result, not scientific exclusion.

`plan7_records.py` provides a versioned envelope for every record family named
in Plan 7 section 4. Each envelope binds the mode, target and proof scope plus
the dictionary, compiler, target action, active domain, closure contract,
ordering, decoder, projected-sign contract, move catalog, and enabled search
configuration. Rejecting rules have a typed reason, scope, and replay
evidence. `WorkInterval` enforces that completing a resumed suffix cannot be
reported as completing its root interval.

## Exact Plan-6 control

The replay still visits exactly 100,000 nodes, reaches no terminal, returns no
hit, and records 93,764 `residual_hamming_lower_bound` prunes with every other
structural counter zero. Its first-unvisited cursor is the full depth-21 path,
choice stack, and cursor digest `372c12f8357e5307c4500241bd9b5afd0868ba17bbf66c3e80e7a1a9228583c2`.
It is bound to dictionary digest
`668fac92ddfc480a827f6e6cd75e1e435f8f2f4122fbfdedfc9bdaebc9c8ca9f`
and compiler digest
`94e6ed4c39af510225c27f94f9a7db41e2cadb5aac9cd5be229c6c6feb9a5e7b`.
This remains a bounded ordering control, not an exclusion.

## First block-26 move layer

The frozen widening-ordinal-zero caps are:

```text
atom depth                 1
maximum path weight       26
|current support - start|  2
zero-goal cap              disabled
dirty-cell cap             disabled
```

One state expansion scans all 931,500 declared embedded-U2 source moves as an
atomic operation. Before the queue is built, the fixed start is independently
re-XORed to the target and checked against every root-applicable cap. Under the
caps, 931,140 source embeddings fail the weight
barrier. The remaining embeddings contain 270 repeated corner sources and 90
distinct admissible null moves. Canonicalization by the exact order-12
setwise stabilizer of the fixed block-26 start leaves 8 new full-support
visited keys. Every state has an exact parent edge and all 8 depth-one states
remain in the serialized widening frontier. The deterministic outcome record
has ID
`2146c84157a80c831e996601934b36a9c62d5516a8b9014a52deb076125f22c8`.

All 8 endpoints are clean and independently pass the exact signed-incidence
and 729-equation integral realization gate. This establishes endpoint
realizations only. Signed atom transport was not used, so no rational path is
claimed. The embedded catalog is complete only for its declared embedded-U2
source family; the layer is catalog/start/barrier scoped and excludes no chart
branch or weight.

The focused acceptance suite is:

```bash
python -m unittest -v test_plan7_phase0.py
```

The next Lane-A widening may consume the retained depth-one frontier. The
remaining Phase-0 limitation is mathematical rather than clerical: this
catalog is not the full native U3 kernel, so even a fully exhausted widening
can only report its declared catalog/start/barrier scope.
