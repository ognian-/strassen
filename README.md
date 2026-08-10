# Gadget calculus experiments

This repository contains two things: the mathematical theory of gadget
decompositions for matrix multiplication, and executable experiments that test
or extend it.

## Read first

- `theory.md` develops the gadget model and records the original computed
  facts.
- `theory-2.md` gives the current reduction theory: complements, seeds,
  ports, incidence buckets, exact $U_2$ classification, and the $U_3$
  search constraints.
- `u3_incidence_proof.md` proves the general cap-two incidence formula.
- `plan-6.md` is the lean execution path for the next $U_3$ search.

## Current experiment entry points

| command | purpose |
|---|---|
| `python theory2_exact.py` | recompute the exact $U_2$ seed/port layer and $U_3$ incidence calibration |
| `python u3_search.py summary` | build the 91,125-column $U_3$ dictionary and report its exact branch capacities |
| `python u3_search.py compile` | compile immutable column records and all eight exact local-state tables |
| `python u3_search.py symmetry-check` | verify the order-1,296 target action, full-dictionary equivariance, and orbit controls |
| `python u3_search.py closure-check` | replay conservative U2 and bounded-U3 closure controls |
| `python u3_search.py moves-check` | verify the orbit-reduced embedded-U2 move catalog and a bounded native prefix |
| `python u3_search.py verify --indices ...` | reconstruct and fully verify a candidate word |
| `python u3_search.py search --weight 23 --z 0 --max-nodes 100000` | replay the measured deterministic tight-branch prefix and retain its exact frontier |
| `python u3_search_check.py` | check branch/residual search, clean realization, dirty export, and scoped-result controls |
| `python -m unittest -v test_signed_incidence.py` | run the fast signed-incidence and exact U3 fixture tier |
| `python -m unittest -v test_u3_phase2.py` | run the fast Phase-2 compiler/symmetry/closure/move regression tier |
| `PLAN6_EXTENDED=1 python -m unittest -v test_plan6_extended.py` | replay the deterministic clean-word census and assertion-bearing extended controls |
| `python gf2_exhaustion.py` | check the cap-free GF(2) (2\times2) classification certificate |
| `python uniform_search.py 1` | reproduce the exact $U_2$ weight-six/seven control |
| `python uniform_search.py 2 60` | run the older 60-second $U_3$ beam baseline |
| `python isd_decode.py` | run split-syndrome decoding experiments |
| `python u3_lift.py` | exercise the exact fixed-support rational lift interface |

The remaining Python files are mathematical libraries or focused experiments.
Large reusable data are limited to the exact GF(2) exhaustion certificate,
the short-syzygy table, the transition witness, and the $n=3$ source
manifest. Generated reports and raw logs should be regenerated rather than
committed.

`n3_experiment.py` is optional external-corpus tooling. Missing third-party
coefficient payloads do not block the structure-first search in `plan-6.md`.
See `u3_search.md` for the bounded modes, cursor semantics, realization gate,
current calibration outcome, and honest remaining limits.

## Result discipline

A useful result is a proof, a compact exact witness, a reproducible bounded
measurement, or a precisely scoped exhaustive exclusion. Review records,
activation state, hash ledgers, evidence mirrors, and lifecycle databases are
not part of the scientific project.
