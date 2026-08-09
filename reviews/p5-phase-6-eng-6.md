# Plan 5 Phase 6 engineering re-review — round 6

Review ID: `P5A-P6-ENG-6`  
Reviewer: `/root/phase6_eng_round6`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-007`  
Closes: `P5A6-ENG-006`

## Disposition

The exact `P5A6-ENG-006` reproduction is fixed.  In both normal and optimized
Python, relocating and replacing the existing-output parent immediately after
the real `_require_install_watch_events` reconciliation now raises
`AssemblyError`, restores the exact old bytes in the originally opened (moved)
directory, leaves the requested replacement pathname without `out.json`,
preserves unrelated entries in both directories, and leaks no
`.p5-phase6-*` name.  The new cached-rollback path also rejects the analogous
relocation immediately after the detached rollback descriptor is closed and
restores the exact old bytes with the same preservation and cleanup
postconditions.

The candidate is nevertheless not engineering-clear.  After rollback-link
removal, its directory flush, and rollback-snapshot closure, the final parent
pathname check is still a non-atomic pathname `lstat` followed by an opened-fd
`fstat`.  A rename between those two system calls passes the comparison using
the stale pathname result, after which the writer returns success.  This is a
later, independently reproduced boundary and opens `P5A6-ENG-007`.

## Finding

- `P5A6-ENG-007` (major): the existing-output writer can return success when
  the requested parent pathname is renamed and replaced inside the last
  `_require_parent_path_identity` call.

  On the exact reviewed candidate, the thirteenth `Path.lstat()` of the
  existing-output transaction is the pathname half of the final parent check,
  after the rollback link has been removed and flushed and its pinned snapshot
  has been closed.  The deterministic fixture below lets that `lstat` obtain
  the original directory metadata, then renames the parent, creates a
  replacement directory, and returns the now-stale metadata.  The following
  `fstat(directory_fd)` still describes the original directory, so the check
  accepts.  No recovery path runs and `_write_json` returns normally.

  In both normal and optimized Python, the requested `parent/out.json` was
  absent at return, while `moved/out.json` held the new rather than old bytes.
  Unrelated entries in both directories were preserved and no internal name
  leaked.  Thus cleanup is tidy, but the documented last-success-boundary and
  exact-old-byte failure contract are false at this schedule.

### Exact reproduction

Run this once as `python` and once as `python -O` from the repository root:

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import classification_assemblies as a

with TemporaryDirectory(prefix="p5a6-eng6-final-lstat-") as directory:
    root = Path(directory)
    parent = root / "parent"
    moved = root / "moved"
    parent.mkdir()
    output = parent / "out.json"
    (parent / "old-unrelated").write_bytes(b"OLD-U")
    a._write_json(output, {"v": "old"})
    old_bytes = output.read_bytes()

    path_type = type(parent)
    original_lstat = path_type.lstat
    state = {"calls": 0}

    def relocate_inside_final_lstat(path):
        result = original_lstat(path)
        if path == parent:
            state["calls"] += 1
            if state["calls"] == 13:
                parent.rename(moved)
                parent.mkdir()
                (parent / "new-unrelated").write_bytes(b"NEW-U")
        return result

    error = None
    try:
        with patch.object(path_type, "lstat", new=relocate_inside_final_lstat):
            a._write_json(output, {"v": "new"})
    except BaseException as exc:
        error = exc

    leaks = sorted(
        str(path.relative_to(root))
        for path in root.rglob(".p5-phase6-*")
    )
    print("PARENT_LSTAT_CALLS", state["calls"])
    print("ERROR", type(error).__name__ if error else None)
    print("REQUESTED_EXISTS", output.exists())
    print("OLD_RESTORED", (moved / "out.json").read_bytes() == old_bytes)
    print("MOVED_BYTES", (moved / "out.json").read_bytes())
    print("OLD_UNRELATED", (moved / "old-unrelated").read_bytes())
    print("NEW_UNRELATED", (parent / "new-unrelated").read_bytes())
    print("INTERNAL_LEAKS", leaks)
```

Both modes produced:

```text
PARENT_LSTAT_CALLS 13
ERROR None
REQUESTED_EXISTS False
OLD_RESTORED False
MOVED_BYTES b'{\n  "v": "new"\n}\n'
OLD_UNRELATED b'OLD-U'
NEW_UNRELATED b'NEW-U'
INTERNAL_LEAKS []
```

### Required remediation

Do not represent a sequential pathname `lstat`/directory-fd `fstat` pair as a
return-time pathname guarantee.  The writer must either:

1. provide an enforceable exclusion/coordination mechanism that prevents
   parent-path rename/replacement through the success return; or
2. define and document an honest publication linearization point, keep the
   event watch and cached rollback recoverability through that point, and
   weaken the current through-return postcondition accordingly.

Whichever contract is selected, add a deterministic normal/`-O` fixture that
relocates the parent after the pathname half of the final identity check and
before its fd half.  The checker must prove either rejection with exact old-byte
restoration in the opened directory or conformance to an explicitly revised,
reviewed linearization contract.  Preserve unrelated entries, bound recovery
reads/writes by `MAX_PHASE6_JSON_BYTES`, and leak no internal names.

## Other checks completed

The normal and optimized exact ENG006 probes and detached-snapshot-close probes
passed.  `python p5_phase6_checks.py` and `python -O p5_phase6_checks.py` both
passed the full Phase-6 certificate, action/tangent/K33, rational/finite,
source-gate, taxonomy/lifecycle, hostile JSON, atomic-writer, rollback,
interruption, and flush-failure matrix.  `python validate_claims.py` and its
optimized counterpart also passed.  The frozen report and coverage regenerated
byte-for-byte in the checker and retained their signed hashes.

The unsigned lifecycle is correctly held in rework: Phase 6 is `in_progress`
with empty evidence and review IDs; Phase 7 is `pending` with empty artifacts,
evidence, and review IDs; event 65 leaves exactly `P5A6-ENG-006` open pending
registration of this review.  No lifecycle object was modified by this memo.

## Exact reviewed hashes

```text
9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1  plan-5.md
ee6378c0321fc458f00dbc1c67a20fc3b52d9485c823c745b547e52723cbd1db  classification_common.py
87155d44a25f57e36df7e868279c36fe22a947a1e516139478cb1638ede6a8d6  classification_assemblies.py
4da340cbbea01360c0b957ab3cfafeb9d08f973352b055c9b38941455da84117  classification_assemblies.md
47aeff450b7c5829a0fd001ed5097c4798075f6831ec0582541a2bf5fc094dc4  p5_phase6_checks.py
af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720  gf2_exhaustion_certificate.bin
31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6  classification_coverage.json
98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637  evidence/p5-phase-6-classification-assemblies.json
012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293  evidence/p5-phase-6.json
4c9c7f93d1dc7ef29cf23a9fd2f68f454736c654965c9c8338b2d9c26a764d9f  implementation_status.json
a0d33b39c0bd9aa77425794cba052c6c28af7fa853f188bd8ebb6eb6f76d681c  validate_claims.py
56af65d48d8d7ba2cef96a007132ebf263094ecb6d8a5913081d958f31337e5d  verify_all.py
6f24df54a7bb6c9ad388f976bed1b91f66adb989496e29ae326762dfe4eea641  reviews/reviews.json
096d1ebd42b8bb2602551442554e12b334693969c6d63b7a41d9e8e5ceacbc9c  reviews/finding-domains.json
313451b1a71061bf5de8b9f56e239d3ff96d2a024da9bae863c74d009d6cba03  reviews/p5-phase-6-math-3.md
40b31158162b6cbb0e5d5faabe0080d364d2773be19b8b5c3dfb7279a99fc552  reviews/p5-phase-6-cert-3.md
b77b1d9e9c192939983e758628a6f5fe4cf73a8297a9bd6835793366a27f0046  reviews/p5-phase-6-eng-5.md
```

## Proposed central review record

```json
{
  "id": "P5A-P6-ENG-6",
  "phase": 6,
  "role": "engineering",
  "reviewer": "/root/phase6_eng_round6",
  "outcome": "not_clear",
  "counts": {"blockers": 0, "majors": 1, "minors": 0},
  "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
  "findings": ["P5A6-ENG-007"],
  "closes": ["P5A6-ENG-006"]
}
```

No implementation, registry, finding event, aggregate, or status object is
changed by this review memo.
