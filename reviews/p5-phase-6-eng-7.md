# Plan 5 Phase 6 engineering re-review — round 7

Review ID: `P5A-P6-ENG-7`  
Reviewer: `/root/phase6_eng_round7`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-008`  
Closes: `P5A6-ENG-007`

## Disposition

`P5A6-ENG-007` is resolved. Independent normal and optimized runs covered all
four required parent-relocation schedules. The two earlier existing-output
boundaries reject, restore the exact old bytes in the moved originally opened
directory, leave the replacement requested parent without an output, preserve
unrelated entries in both directories, and leak no internal name. The final
pathname/descriptor half-boundaries for fresh and existing publication conform
to the revised contract: success leaves the exact canonical new bytes in the
moved pinned directory, does not write into the replacement requested parent,
preserves unrelated entries, and leaks no internal name. The documentation no
longer claims pathname stability through return.

The candidate is nevertheless not engineering-clear. Both fresh and existing
publication can install noncanonical temporary bytes when the temporary inode
changes before the directory event watch is bound. This is a distinct earlier
integrity boundary and opens `P5A6-ENG-008`.

## Finding

- `P5A6-ENG-008` (major): the installed temporary inode is not bound to its
  complete pre-watch snapshot.

  In both normal and optimized Python, the reviewer changed the exclusive
  temporary file to different same-length bytes immediately before
  `_open_install_watch` bound the directory watch. Restoring the prior mtime
  left device, inode, size, and mtime equal to the recorded values, while ctime
  correctly changed. `_write_json` nevertheless returned success for both a
  fresh destination and an existing destination, and the destination contained
  the different temporary bytes.

  The pre-install and post-install comparisons use device, inode, size, and
  mtime at the decisive point but omit the recorded ctime/content binding.
  Because the change precedes watch binding, no directory-watch event can
  reject it. Consequently the exact canonical bytes were not present at the
  documented hard-link or rename publication linearization point.

## Required remediation

Bind the temporary inode installed by both fresh and existing paths to the
complete snapshot recorded after the canonical payload was flushed. At
minimum, every decisive comparison must include the unresettable ctime field
already carried by `_file_identity`; an exact bounded content verification may
be added if used consistently. Preserve the directory watch for changes after
watch binding and retain all current rollback, cleanup, byte-cap, unrelated-file,
and no-leak guarantees.

Add permanent normal and optimized fixtures for fresh and existing publication
that change a temporary file to different same-length bytes before watch
binding while restoring its prior mtime. Both cases must reject without
publishing the changed bytes; an existing destination must retain its exact old
bytes, and a fresh destination must remain absent. The fixtures must also prove
that internal names are cleaned and unrelated entries are preserved.

## Checks completed

The independent ENG006 and ENG007 boundary matrices passed in normal and
optimized Python. `python p5_phase6_checks.py`,
`python -O p5_phase6_checks.py`, `python validate_claims.py`, and
`python -O validate_claims.py` all passed on the reviewed unsigned candidate.
The report, coverage, and historical aggregate hashes remained unchanged.
Phase 6 remained `in_progress` with empty evidence and review IDs; Phase 7
remained pending and empty; `P5A6-ENG-007` was the sole open Phase-6 finding
before this review is registered.

## Exact reviewed hashes

```text
f37e6df8394bf0a040bed8ba76badb8a7a1cff72328821cc0dea3980aea431b5  classification_assemblies.py
ad8fbbc1ff49e16f59b8da4bb80bff255226e68e5423c461bf3b93444f3cec55  classification_assemblies.md
5a1e7b2e1238841824354b76f659df8ac3dcd77a58b9a71b2356adfb8ef17979  p5_phase6_checks.py
c3106809099baebed7ce68eb2caeebdbb406562c02121845816852230bffe73e  validate_claims.py
8a3e062af3349b1cf5a9825719c08dcedff5af4397e26b8b56e70feb8c97aa07  reviews/reviews.json
039d1fe1ee9cc792f115424892ca868c08eb05f9b37bdf80833f0e2afb74aba3  reviews/finding-domains.json
188c079325693bb538aa3648b4354f2fca3f76895cf2ca54d994d9ba0f4a2024  implementation_status.json
98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637  evidence/p5-phase-6-classification-assemblies.json
31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6  classification_coverage.json
012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293  evidence/p5-phase-6.json
```

## Proposed central review record

```json
{
  "id": "P5A-P6-ENG-7",
  "phase": 6,
  "role": "engineering",
  "reviewer": "/root/phase6_eng_round7",
  "outcome": "not_clear",
  "counts": {"blockers": 0, "majors": 1, "minors": 0},
  "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
  "findings": ["P5A6-ENG-008"],
  "closes": ["P5A6-ENG-007"]
}
```

No implementation, registry, finding event, aggregate, or status object is
changed by this review memo. The root agent transcribed this memo from the
reviewer's delivered independent findings after the reviewer's file-writing
turn was blocked; the technical disposition and review identity are unchanged.
