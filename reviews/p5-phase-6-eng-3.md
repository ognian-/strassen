# Plan 5 Phase 6 engineering review — round 3

Review ID: `P5A-P6-ENG-3`  
Reviewer: `/root/phase6_eng_rereview`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-005`  
Closes: none

## Review provenance

The independent reviewer inspected the current repair and reproduced the
finding below in temporary directories under both normal and optimized
Python.  Its extended audit was interrupted while emitting this memo; this
record transcribes the independently reported result without changing the
review disposition, code, lifecycle, or finding ledgers.  The root agent then
repeated the same two-mode probe and obtained the identical result.

## Finding

- `P5A6-ENG-005` (major): fresh-file publication can report success after
  the requested parent pathname stops naming the opened directory.

  `_write_json` verifies the parent pathname against `directory_fd` before
  creating the temporary.  For an absent destination, `_atomic_install_json`
  then performs the create-only hard-link installation relative to that
  descriptor, but the fresh branch neither watches the parent for a self-move
  nor reconciles the parent pathname with the opened descriptor before
  success.

  A deterministic temporary-directory callback renamed the verified parent
  directory and created a different directory at the original pathname from
  inside the fresh `os.link` boundary, immediately before the real
  descriptor-relative link.  In normal and optimized modes, `_write_json`
  returned successfully.  The requested `parent/out.json` did not exist;
  instead, `out.json` had been installed in the renamed original directory
  through the still-valid directory descriptor.  Thus the API's success
  postcondition is false even though the create-only link itself did not
  overwrite another destination.

  The existing-output branch does not have this exact omission: its event
  mask includes `MOVE_SELF`, and unexpected events reject the transaction.
  The committed fresh-output fixtures cover destination appearance, link and
  cleanup failures, and a directory-flush failure, but do not rename and
  replace the parent during the fresh install boundary.

### Fix and re-review criteria

Bind fresh publication to the same verified parent identity for the complete
fresh link/cleanup transaction.  A repair may use the existing fail-closed
parent event mechanism or an equivalently strict descriptor/path
reconciliation, but it must not report success unless the requested parent
pathname still names the opened directory.  On mismatch, it must reject,
remove any output and temporary entries installed through the old descriptor,
preserve unrelated entries in both directories, and leave no internal link.

Add deterministic fixtures under both normal and `python -O` that rename the
parent and create a replacement parent from inside the fresh-link boundary.
They must prove rejection, absence of the requested output, cleanup of the
old-directory output and temporary, preservation of unrelated files, and no
leaked `.p5-phase6-*` entry.  Retain all existing reader, replacement-event,
cleanup, short/failed-write, interruption, rollback, and directory-flush
fixtures.

## Prior engineering findings

The current code and focused probes materially repair `P5A6-ENG-001` through
`P5A6-ENG-004`: descriptor/path reader reconciliation is present; the
existing-output replacement detects the previously demonstrated name and
same-inode content changes; rollback-backup and fresh-temporary cleanup
failures cannot return success; and `plan-5.md` is pinned in the exact
artifact boundary.  This review is nevertheless **NOT CLEAR**, so the
finding lifecycle must not formally close any prior finding.  A later CLEAR
engineering re-review must close `P5A6-ENG-001` through `P5A6-ENG-005`
together after this new defect is repaired.

## Commands and results

The independently reported temporary-directory probe and the root repetition
both produced:

```text
python     fresh-parent postcondition probe  REPRODUCED
python -O  fresh-parent postcondition probe  REPRODUCED
```

The candidate's already completed verification matrix remains useful but
cannot override this missing boundary case:

```text
python p5_phase6_checks.py                    PASS
python -O p5_phase6_checks.py                 PASS
python validate_claims.py                     PASS
python -O validate_claims.py                  PASS
python verify_all.py --suite full --mode both PASS
```

The candidate remains `in_progress` and unsigned.  Phase 7 remains `pending`.

## Reviewed hashes

```text
9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1  plan-5.md
ee6378c0321fc458f00dbc1c67a20fc3b52d9485c823c745b547e52723cbd1db  classification_common.py
ece67d08a5b59b4508d99ca41fc515df1b309de6ad35e3e6f25a53709dec3d26  gf2_exhaustion.py
1c4c7453f4f12428465b42ac400f2bb5cc7959eb67d129ecdd66c9c4911e617b  classification_assemblies.py
0e84bf71dd99235937c69a77ddb25e1647e3c07b398c9d9cc1e7d2ac02dc7d01  p5_phase6_checks.py
31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6  classification_coverage.json
98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637  evidence/p5-phase-6-classification-assemblies.json
0eff2f89653a2725cc04d960ebdc64cec569b1893776ed6ee05adc10ac1023aa  implementation_status.json
```

## Proposed central review record

```json
{
  "id": "P5A-P6-ENG-3",
  "phase": 6,
  "role": "engineering",
  "reviewer": "/root/phase6_eng_rereview",
  "outcome": "not_clear",
  "counts": {"blockers": 0, "majors": 1, "minors": 0},
  "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
  "findings": ["P5A6-ENG-005"],
  "closes": []
}
```

Phase-6 engineering approval is not granted.  Phase 7 must not start.
