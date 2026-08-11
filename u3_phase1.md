# Plan 7 Phase 1: positional quotient census

`u3_phase1.py` implements the tight-row positional layer for
`(q_goal,z,u,s)=(0,0,19,4)`. It reuses the compiler's exact seed-pair index and
the verified order-1,296 target action. It does not implement the Phase-2
decoder or invoke the central completion search.

## Exact matching census

The lazy generator first quotients the eight covered goal vertices, then
enumerates the 105 pairings of each endpoint representative only under that
endpoint set's stabilizer. This is canonical augmentation: the raw
233,107,875 four-pair matchings are never materialized.

An independent Burnside calculation packs invariant edge orbits for each of
the 13 target-action cycle types. Both computations give exactly 182,942
matching orbits. Their stabilizer histogram is

```text
order       1     2   3    4   6   8  12  16  48
orbits 177083  5308  15  467  10  49   3   6   1
```

The orbit sizes sum to 233,107,875 and every record satisfies
`orbit_size * stabilizer_order == 1296`. Records carry the shared Plan-7
target-action digest and the dictionary digest as distinct bindings. The
deterministic streamed manifest digest is
`21c791f2e7f04d22d8c636c1b7aa8d46169c6f3256c020f9c7d8306488cb29e9`;
records are generated on demand rather than checked in as a large derived
file.

## Concrete seed tuples

For each canonical matching, concrete two-goal seed choices are quotiented
only by that matching's setwise stabilizer. The exact global census contains
12,238,382 concrete tuple orbits. The 182,942 matching representatives expose
13,328,166 raw Cartesian seed choices, representing 15,731,678,979 concrete
matching/tuple configurations before quotienting. The tuple-stabilizer
histogram is

```text
order          1       2   3     4   6    8  12  16  48
orbits  12040745  194016  54  3397  16  138   3  12   1
```

Enriched tuple records are lazy. Each replays that its four canonical seed
indices realize the exact parent matching and that its stabilizer is exactly
the subgroup fixing the tuple. It then binds the target residual, sparse exact
cell multiplicities, seed-junk multiplicities, all 19 typed one-goal active
domains, dictionary and active-domain digests, exact residual-span rank and
membership, compiler-proven open/closed seed cells, seed-port footprint
distributions, forced odd-cell candidates, and an exact Cartesian positional
count used as a proved completion upper bound. Clean overflow, empty typed
domains, closed odd seed cells, and residual non-membership in the active span
are labelled as exact root contradictions. Port contact remains measurement,
never a filter. The live-work-unit adapter explicitly replays this module's
endpoint-first matching order, which is a different valid representative
convention from the older plain-lexicographic symmetry helper.

## Commands and scope

```bash
python u3_phase1.py burnside
python u3_phase1.py matching-census
python u3_phase1.py tuple-census
python u3_phase1.py pilot --max-matching-records 100 \
  --max-tuple-orbits 100
python -m unittest -v test_plan7_phase1.py
PLAN7_EXTENDED=1 python -m unittest -v test_plan7_phase1.py
```

The deterministic pilot stratifies the selected matching source by stabilizer
and seed-pool multiplicities, then tuple records by concrete seed-junk
footprint. `source_exhausted_for_sampling` reports whether the underlying
stream actually ended (including when a numeric bound exceeds a short tuple
stream). Its output always says `production_exhaustion: false`, even when the
source was exhausted to choose a stable sample. Decoder rates, projected sign
rows, and factor-graph width are explicitly unavailable here; later phases own
those measurements.
