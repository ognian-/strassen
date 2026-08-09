# Plan 5 Phase 6 final signed-state engineering review — round 5

Review ID: `P5A-P6-ENG-5`  
Reviewer: `/root/phase6_eng_final`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-006`  
Closes: none

## Final signed-state disposition

The provisional completed Phase-6 state is not engineering-clear.  The
aggregate, signing reviews, frozen report bindings, and current lifecycle
objects are internally consistent, but the production JSON writer still has
an existing-output pathname postcondition defect outside its committed
mutation matrix.  This review opens exactly `P5A6-ENG-006` and closes no prior
finding.

The provisional Phase-6 completion must be withdrawn until the defect is
fixed and independently re-reviewed.  `P5A-INTEGRATION` (Plan 5 Phase 7) must
remain exactly `pending` with empty artifacts, evidence, and review IDs.

## Finding

- `P5A6-ENG-006` (major): existing-output publication can return success
  after the requested parent pathname stops naming the opened directory
  immediately after the final replacement-event reconciliation.

  In the existing-destination branch of `_atomic_install_json`, the writer
  calls `_require_install_watch_events`, closes the event watch, flushes the
  opened directory, removes and flushes the rollback link, and returns.  It
  performs no `_require_parent_path_identity` check after the final event
  reconciliation.  A parent rename at that boundary is therefore outside the
  observed event set even though the writer still has transaction work left
  to do.

  I reproduced this in a temporary directory under both normal and optimized
  Python.  The fixture first created `parent/out.json` through `_write_json`,
  then wrapped `_require_install_watch_events`.  The wrapper called the real
  reconciliation and, immediately after it returned, renamed `parent` to
  `renamed-parent`, created a replacement directory at `parent`, and placed an
  unrelated file in the replacement.  `_write_json(parent/out.json, new)`
  returned normally.  At return, the requested `parent/out.json` was absent;
  the new JSON existed only at `renamed-parent/out.json`.  Unrelated entries in
  both directories were byte-preserved and no `.p5-phase6-*` entry leaked.

  This is the same local pathname-success failure shape as the fresh-output
  parent relocation repaired under `P5A6-ENG-005`, but it occurs on the
  existing-output replacement and rollback-cleanup path.

### Exact reproduction

Run the following once as `python` and once as `python -O` from the repository
root (the executed probes also set `PYTHONDONTWRITEBYTECODE=1`):

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import classification_assemblies as a

with TemporaryDirectory(prefix="p5a6-eng5-existing-parent-") as directory:
    container = Path(directory)
    parent = container / "parent"
    parent.mkdir()
    moved = container / "renamed-parent"
    output = parent / "out.json"
    (parent / "old-unrelated.txt").write_bytes(b"OLD UNRELATED")
    a._write_json(output, {"version": "old"})

    original = a._require_install_watch_events
    injected = {"value": False}

    def rename_after_final_event_drain(
        watch_fd, watch_id, temporary_name, destination_name,
    ):
        original(watch_fd, watch_id, temporary_name, destination_name)
        injected["value"] = True
        parent.rename(moved)
        parent.mkdir()
        (parent / "new-unrelated.txt").write_bytes(b"NEW UNRELATED")

    with patch.object(
        a, "_require_install_watch_events",
        side_effect=rename_after_final_event_drain,
    ):
        a._write_json(output, {"version": "new"})

    leaks = sorted(
        str(path.relative_to(container))
        for path in container.rglob(".p5-phase6-*")
    )
    print("RETURNED_SUCCESS", True)
    print("INJECTED", injected["value"])
    print("REQUESTED_EXISTS", (parent / "out.json").exists())
    print("RELOCATED_EXISTS", (moved / "out.json").exists())
    print("RELOCATED_BYTES", (moved / "out.json").read_text().strip())
    print("OLD_UNRELATED", (moved / "old-unrelated.txt").read_bytes())
    print("NEW_UNRELATED", (parent / "new-unrelated.txt").read_bytes())
    print("INTERNAL_LEAKS", leaks)
```

Both modes produced the same decisive result:

```text
RETURNED_SUCCESS True
INJECTED True
REQUESTED_EXISTS False
RELOCATED_EXISTS True
RELOCATED_BYTES {
  "version": "new"
}
OLD_UNRELATED b'OLD UNRELATED'
NEW_UNRELATED b'NEW UNRELATED'
INTERNAL_LEAKS []
```

### Fix and re-review criteria

Keep the requested parent pathname bound to the opened directory through the
remainder of the existing replacement transaction: event reconciliation,
watch closure, directory flush, rollback-link cleanup, its final directory
flush, and the success return.  A detected mismatch must fail the operation,
restore the pre-install canonical artifact through the opened directory,
remove every writer-owned temporary or backup entry, and preserve unrelated
entries in both the renamed original directory and the replacement directory.

Add a deterministic fixture in both normal and optimized modes that performs
the rename/replacement immediately after the existing-output event
reconciliation callback returns.  It must prove rejection, absence of the new
output at the requested replacement pathname, restoration of the old bytes in
the renamed original directory, preservation of unrelated entries, and no
`.p5-phase6-*` leak.  Retain the complete current fresh/existing writer,
reader, cleanup, rollback, interruption, and flush-failure mutation matrix.

## Signed-state audit completed before the finding

A strict read-only closeout audit accepted the current aggregate and lifecycle
objects and independently established:

- exactly 32 unique, regular, nonsymlink authorized Phase-6 artifacts;
- exactly eight registered Phase-6 review objects through `P5A-P6-ENG-4`,
  with all eight memo hashes matching the signed checker;
- exact finding-domain events 57–64 and zero remaining Phase-6 findings;
- the frozen attempt-time report still says `in_progress`, has empty
  `review_ids`, `aggregate_evidence_created=false`, and no waiver; and
- Phase 7 is exactly pending and no `.p5-phase6-*` or symlink exists in the
  controlled repository tree.

The normal and optimized focused parent-relocation probes above are the
commands that fail the requested engineering boundary.  I did not continue
with long acceptance or full-manifest reruns after reproducing the decisive
major in both modes.  Previously recorded passing acceptance runs do not
exercise this post-reconciliation boundary and therefore do not close the
finding.

## Exact reviewed hashes

```text
9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1  plan-5.md
ee6378c0321fc458f00dbc1c67a20fc3b52d9485c823c745b547e52723cbd1db  classification_common.py
ece67d08a5b59b4508d99ca41fc515df1b309de6ad35e3e6f25a53709dec3d26  gf2_exhaustion.py
af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720  gf2_exhaustion_certificate.bin
6f18a0280c10f28384f67753d66a1bf1b865cf49bb6f3680a769b97720817049  classification_assemblies.py
40b3136a3624cd932b438978a303b972e05463dc9426b32f737d3c8c5cae9dba  classification_assemblies.md
31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6  classification_coverage.json
98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637  evidence/p5-phase-6-classification-assemblies.json
7e20438b71dcce9e42b90e320b7ccd7c62d33b562f3506bb233d0ef0318d57c2  frozen report canonical payload digest
012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293  evidence/p5-phase-6.json
94bde56064750728a5b9dea709c007c7ce9e6bd39349d2ceade817370cbe3b1d  p5_phase6_checks.py
4a8714a2b9b894899265faafaf5180ae72da6070468ce740fc01ee743b02ef32  implementation_status.json
f7b5721b0aa0b2ed18f7e2abde62f4b6d8e018389d58bf119fa3177e616a4c51  validate_claims.py
56af65d48d8d7ba2cef96a007132ebf263094ecb6d8a5913081d958f31337e5d  verify_all.py
1012bfed537dc80330cac42ca3ea94012f228739e14ff33138722edc98f259af  reviews/reviews.json
ea07b535d28e66a5a242f03072e29676dfcbea00a5131eea97f0f4327f78dc78  reviews/finding-domains.json
d67a5d8b47e9d0d11dee197c675fe539a324f9a7d6552ac45bd5565d5d0052e2  reviews/p5-phase-6-math-1.md
136d293e28b1f8eda2ee65141b3850c17f200b5082999e7bf74f2ecaf9533fa2  reviews/p5-phase-6-cert-1.md
e6944fd73834074c9d4600d2a2cdbd83012e420c3c1d319027e0c4e0326a5909  reviews/p5-phase-6-eng-1.md
297d257cdba8f39aed92f29a2b974f11158b7183ad1ca288278363da26642b3a  reviews/p5-phase-6-math-2.md
45246652fbcbfe3fc52c0d4fa1b0e101cf0635052e7054b965dd067322d15174  reviews/p5-phase-6-cert-2.md
5a04a5ebe4d654fc864ec6f4559b9f960cd7b0c049d11fc9f64f3f8230718d33  reviews/p5-phase-6-eng-2.md
483d577ac9c4afa28c8f734faa9c9e8b198939e98d0dfce685cab31c6f08105f  reviews/p5-phase-6-eng-3.md
ab3046f5eacd746e9d4d1fb0ef7996fcb88274840f13dc552f3799483614d054  reviews/p5-phase-6-eng-4.md
```

## Proposed central review record

```json
{
  "id": "P5A-P6-ENG-5",
  "phase": 6,
  "role": "engineering",
  "reviewer": "/root/phase6_eng_final",
  "outcome": "not_clear",
  "counts": {"blockers": 0, "majors": 1, "minors": 0},
  "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
  "findings": ["P5A6-ENG-006"],
  "closes": []
}
```

No central registry, finding event, aggregate, status row, or Phase-7 artifact
is changed by this review memo.
