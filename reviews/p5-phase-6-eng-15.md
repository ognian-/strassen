# Plan 5 Phase 6 engineering re-review — round 15

Review ID: `P5A-P6-ENG-15`  
Reviewer: `/root/phase6_eng_round15`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-016`  
Closes: `P5A6-ENG-015`

## Disposition

`P5A6-ENG-015` is resolved. Provisional inspection rejects a stable size above
the cap, repeatedly accepts sound short reads with positive progress until the
declared size is complete, and then requires a separate one-byte read to return
true EOF. It emits no digest for early EOF, a phantom byte at EOF, a non-byte
read result, a read exception, or a name/metadata change. Complete opened and
named snapshots still bracket the read, an exact byte-count assertion precedes
SHA-256 construction, and every uninspectable schedule stops after exactly
three attempts. Independently supplied short-but-progressing reads produced the
real stable digest in normal and optimized Python; all of those malformed or
racing schedules were bounded-uninspectable with no digest in both modes.

The full post-open/pre-`fstat` temporary and recovery paths also retain their
provisional names before any ownership claim. Independent `OSError` and fatal
fixtures preserved the original cause or the identical pre-created fatal
object, preserved replacement and unrelated bytes and metadata, reached a
later exact old-byte restoration when one remained possible, and produced the
explicit `_CachedRecoveryFailure` with the fatal as its direct cause in the
no-safe terminal schedule. The acceptance ledger still accounts for all eight
retained-artifact roles and rejects a survivor whose registered immutable
snapshot changes.

A distinct detectable read-shape gap remains, however. A chunk larger than the
count passed to `os.read` is accepted whenever it is no larger than the total
remaining file size. That contradicts the frozen contract's explicit rejection
of an overlong chunk and can still make provisional diagnostics certify a false
digest. This opens `P5A6-ENG-016`, so Phase 6 remains engineering-unclear.

## Finding

- `P5A6-ENG-016` (major): provisional exact read does not bind each returned
  chunk to the exact count requested from the read interface.

  `_inspect_provisional_artifact_once` calls
  `os.read(descriptor, min(65_536, remaining))`, but validates only that the
  returned object is a nonempty exact `bytes` and that
  `len(chunk) <= remaining`. When `remaining` exceeds 65,536, a response larger
  than the requested count is therefore admitted. The loop can still reach a
  zero remainder and pass the separate EOF probe, stable opened/named snapshot
  comparisons, and final total-length check.

  I reproduced this independently in normal and optimized Python with a stable
  100,000-byte regular file and a matching expected device/inode. The first
  read was requested for 65,536 bytes but returned 70,000 fabricated bytes; the
  next returned 30,000 bytes and the EOF probe returned empty. The helper
  classified the file as `provisional-verified-current` and emitted the digest
  of the fabricated 100,000-byte stream,
  `d0ec35a9b87a8545dcb15ac783124174f259e31659daba4c96532d6069273af9`,
  instead of the stable file's actual digest,
  `e6631225e83d23bf67657e85109ad5deb3570e1405d7aaa23a2485ae8582c143`.
  Its device, inode, mode, size, mtime, and ctime remained stable throughout.

  The same result is externally visible in both integrated provisional-name
  paths. In the fresh path, an injected post-open/pre-`fstat` `OSError`
  replaced the temporary name with that exact stable 100,000-byte mode-0604
  inode. The writer preserved the replacement and the original `OSError` as
  the failure's direct cause, but its retained-name note reported the fabricated
  digest above as `provisional-observed-unverified`, not the replacement's real
  digest. In the cached-recovery path, a pre-created fatal replaced the first
  `.restore` candidate with a stable 100,000-byte mode-0604 inode containing
  `R` bytes. Recovery later restored the exact old destination, kept that
  untrusted replacement untouched, and propagated the identical fatal object,
  but its terminal note reported the digest of fabricated `Q`/`P` bytes,
  `3c527911da8f8d11ddc94cfdf14103501582fb2f268b796e483cdaaf4348f051`,
  rather than the retained inode's actual digest,
  `d7fd9814884a20cb9a430122606f1f984a1f44db2836d306c48be293195f1af9`.
  Both integrated reproductions passed identically under normal and optimized
  Python. They isolate the false SHA-256 report: identity, mode, size, bytes,
  exception identity/cause, exact restoration, and unrelated entries were all
  otherwise preserved.

  This is not the already-closed early-EOF or phantom-EOF defect. The aggregate
  byte count is exactly the stable stat size and the final probe is true EOF;
  the malformed condition is that the first positive-progress result exceeds
  the precise count requested. It is directly detectable and is promised to be
  rejected by `classification_assemblies.md`, yet the permanent Phase-6
  fixtures do not exercise it.

## Required remediation

Capture the count for each read call, for example
`requested = min(65_536, remaining)`, and require an exact `bytes` result with
`0 < len(chunk) <= requested` before decrementing `remaining`. Retain the
stable-size cap, repeated short-read progress, separate one-byte EOF probe,
complete opened/named before/after snapshots, exact total byte count, and
three-attempt fatal-safe wrapper. An overlong response must be
bounded-uninspectable and must never receive any SHA-256 or verified/observed
classification.

Add permanent normal and optimized fixtures at the helper boundary and through
both post-open provisional paths. Each attempt should independently return more
than the requested count while staying within the total remaining size, and the
fixtures should require exactly three attempts, no digest, preservation of the
original `OSError` cause or identical fatal object, exact replacement bytes and
metadata, later exact restoration where possible, and the existing no-safe and
final-ledger mutation guarantees. Retain all ENG006–ENG015 race, recovery,
no-deletion, lifecycle, early-EOF, phantom-EOF, non-byte, size-cap, short-read,
and fatal-inspection coverage.

## Checks completed

The reviewed checkpoint exactly matched every supplied starting hash.
`python p5_phase6_checks.py` and `python -O p5_phase6_checks.py` both passed.
`python validate_claims.py` and its optimized mode both passed. Plan-5 Phase 3,
Phase 4, and Phase 5 checks passed independently in normal and optimized modes.
Normal and optimized reconstruction reproduced the frozen report and coverage
byte-for-byte, with hashes
`98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637`
and
`31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6`.

The independent ENG15 helper matrix covered exact empty content, correct and
wrong/unknown identity classifications, absence, sound seven-byte progressive
reads, early EOF, phantom EOF, non-byte results, read `OSError`, read fatal,
size above the cap without any read call, and repeated name and metadata races.
It passed in both interpreter modes before the overlong-response probes
reproduced `P5A6-ENG-016`. Independent integrated fixtures additionally covered
temporary fatal inspection failures, recovery `OSError`, untrusted replacement,
later exact restoration, and three-attempt no-safe exhaustion with direct fatal
causality in both modes.

Static AST and source inspection found no `unlink`, `remove`, `rmdir`, `.bak`,
or other pathname-deletion path in the writer; the intended operation counts
remain one hard link and two atomic replacements. In-memory normal and optimized
compilation passed for all 86 root Python files. All 39 workspace JSON files
parsed, `git diff --check` passed, and no `.p5-phase6-*`, `.restore`, or `.bak`
file leaked outside ephemeral test directories. Rechecking after all probes
showed that every reviewed byte remained unchanged.

The writer, contract, Phase-6 checker, central validator, status, review
registry, finding ledger, and ENG14 memo hashes were respectively
`98bf8cfa7e9e4ebd1b3ddbafe81c288024eba7558b99a2519240750cfa61b188`,
`f82957819233fc2bb17f95ceca99c991e607416a33e415d9d79a877ea3b17e9a`,
`69beff517165d507c5b0dbf1f7e7da4556b55c567fbe32b35be7493652844e09`,
`6cecbaea661ea4da6184fabe259020da04cb8b10bf252807d62d8a6a5c79301f`,
`bdbc9682ebf276e08d14be6646a1dd3f335114ebb10b1bc835a17f421f95e557`,
`c76fab1a98c863a85e8d686ba7d4283cec2e678d5cc34e737bc1fbaf0d24e521`,
`7023e1e5e7f476f00a5b71a4eebc7c99bf507728887f9e059e20085a2d23283d`,
and
`3c682a9dedb1875204e17405d4c1e70164f173ef07c6eedb39d2cd97921aebdb`.
The Plan-5, frozen report, coverage ledger, historical withdrawn aggregate, and
GF(2) certificate hashes remained
`9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1`,
`98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637`,
`31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6`,
`012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293`,
and
`af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720`.

The unsigned lifecycle was exact at review start and remained untouched:
ENG14 was registered `not_clear`; events 82/83 closed `P5A6-ENG-014` and
opened sole finding `P5A6-ENG-015`; Phase 6 was `in_progress` with empty
evidence/review IDs and null waiver; Phase 7 was `pending` with empty artifacts,
evidence, and review IDs; future final IDs were `P5A-P6-MATH-3`,
`P5A-P6-CERT-3`, and `P5A-P6-ENG-15`; and no premature ENG15 review record or
status artifact existed. This memo closes ENG015 but does not authorize Phase-6
completion while ENG016 remains unresolved.
