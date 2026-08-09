# Plan-5 Phase-6 classification assemblies

This phase is an unsigned review candidate. Its canonical machine report is
`evidence/p5-phase-6-classification-assemblies.json`; its exact per-taxonomy-
branch ledger is `classification_coverage.json`.

The complete GF(2) A-flattening quotient certificate excludes essential ranks
at most six and records every one of 854,628 residue-spanned candidate quotient
three-spaces. Exactly 36 are feasible rank-7 solutions: they yield seven
independent Segre points. Coefficient solving
turns them into exactly the 36 presentations in the faithful Strassen orbit,
so the cap-free GF(2) rank is seven and the orbit count is one.

The typed square-format action has order 1,296, not 2,592. All 1,296 distinct
linear maps are checked on all 64 ambient basis tensors and fix the typed
matrix-multiplication target. The Strassen presentation stabilizer has order
36. It acts faithfully on the recomputed 23-dimensional Jacobian kernel, with
the recorded fixed-space histogram and 235,112 vector orbits. A concrete
ambient mover transports this kernel to a different presentation fiber and
fails four rows of the original Jacobian, so the two broader single-fiber
ambient-action formulations terminate negatively.

Every classified presentation passes complete generalized-theta rank tables,
the equivariant colored K3,3 reconstruction, the four-chart GF(2) projective
atlas, exact residual witness chains, and the unique all-one scalar solve.
The K3,3 bipartition is unordered; no canonical Hamiltonian rim is claimed.

Over Q, the fixed Strassen chart and the full 3^7 theta sign cube are checked
exactly. Only the fixed-support sign-cube uniqueness closes; the global Q
realization and scalar parents remain inconclusive outside the single admitted
chart. The coefficient-overlap signed Gram has a same-locus sandwich
counterexample, while all correlated product-one sign gauges and all six
factor symmetries are checked separately.

The four N3 source hashes are pinned, but their coefficient payloads are not
redistributed because permission was not found. All source-dependent lifting,
tangent, pairwise, and degeneration rows therefore stop honestly at that gate.
Per source, the untouched finite frontier is preregistered as 2,048 simultaneous
factor-subset records (6,147 factor-rank queries), 621 projective scalars, 27
typed coordinate restrictions, 1,656 distinct factor-minor records, and
6,619,239 restricted seven-slot direct-summand/theta candidates; the GF(2)
sieve and exact-Q tangent certificate each have one declared source-bound run.
The U3 target syndrome is source-independent: the full 91,125-column dictionary
has rank 729 and kernel dimension 90,396, weights one and two are excluded
globally, and each support-profile seed has one bounded p=0 and p=1 information-
set trial. Remaining weights and lift gates are recorded as explicit frontiers.

## Live candidate claim provenance

`P5A-GF2-RANK7-CLASSIFICATION` is the complete GF(2) essential rank-at-most-seven classification: ranks at most six are empty and the 36 rank-seven presentations form one faithful-action orbit.

`P5A-GF2-FAITHFUL-ACTION` is the 1,296-map typed target-fixing action, its transitive 36-presentation orbit, and its order-36 presentation stabilizer.

`P5A-GF2-PRESENTATION-KERNEL-ACTION` is the faithful order-36 action on the recomputed 23-dimensional kernel, including the exact fixed-space and Burnside counts.

`P5A-K33-RECONSTRUCTION` is the complete equivariant unlabeled colored-K3,3 reconstruction on the 36 classified cases, without a canonical-rim claim.

`P5A-Q-THETA-SIGN-CUBE` is the exact fixed-support 3^7 rational sign-cube and seven-pivot substitution result; it does not close either global rational parent.

`P5A-SIGNED-GRAM-RECORDED-ORBIT` is the same-locus, same-orbit signed-Gram descent counterexample for the recorded rational sandwich generator and inverse.

No review IDs, signed phase aggregate, maximal-parent closure, or Phase-6
completion state is asserted by this candidate.

## Frozen JSON publication contract

The report writer accepts only a bounded canonical JSON value, an exact path,
and a real nonsymlink parent. Both fresh publication and existing replacement
run while a fail-closed directory event watch is active, with the requested
parent pathname repeatedly reconciled to the opened directory descriptor. The
successful publication linearization point is scoped to that pinned opened
directory: it is the same-directory no-replace hard link for a fresh destination
and the descriptor-relative atomic rename for an existing destination.

The writer first creates one exclusive same-directory mode-0600 temporary. Its
name is provisional immediately after the successful `O_EXCL` open, before the
first fallible `fstat`; name spelling alone never establishes ownership. Only a
matching descriptor/name regular-file snapshot promotes the candidate. After
writing and flushing the canonical payload, the still-open read/write
descriptor is re-read boundedly for exactly the in-memory payload plus one EOF
probe. Complete regular-file snapshots before and after that readback must agree
in device, inode, size, mtime, and ctime; every byte and the exact size must
match. The verified final snapshot is the authoritative content-establishment
snapshot. Atime is intentionally outside that identity because readback may
update it.

Immediately after the watch is bound and reconciled, and before the destination
identity check or publication operation, the temporary name is re-stated
descriptor-relatively and must still equal that authoritative snapshot. This
second check establishes later continuity; the active watch then rejects still
later temporary modification, attribute, close, or name activity. Post-
publication identity checks do not compare the pre-publication ctime, because
the hard link or rename may legitimately update that field.

Fresh publication uses the hard-link operation itself as the no-replace
linearization point. It accepts exactly one destination-create event and then
requires the source name and destination to remain the same exact regular inode,
content, size, and mode while the pinned directory is flushed and reconciled.
The writer deliberately retains that exact temporary-name hard-link alias on
success: POSIX provides no conditional unlink that could remove the alias only
while it still names the observed inode. Thus one successful fresh publication
has one classified writer-owned alias. A failure before publication retains an
exclusive unpublished writer candidate; a failure after publication can retain
both the destination and its exact alias. Every failure after exclusive creation
annotates the temporary name even if identity capture never completed. No
pathname is deleted in any of those schedules.

Provisional inspection is read-only and capped at three attempts. Each attempt
reopens the exact name without following symlinks, brackets a bounded read
with opened and named before/after snapshots, rejects a declared size above the
global cap, reads exactly the stable declared size with forward progress, and
then requires a separate one-byte probe to return true EOF. Only a byte count
equal to that stable size can receive a SHA-256. Early EOF, a non-byte result,
or a chunk longer than the exact count passed to its individual `read` call,
a phantom byte after the declared size, a read fault, or any snapshot/name
mutation is uninspectable and emits no digest. The result is
explicitly absent, observed-but-unverified, changed from a later captured
expected identity, or uninspectable after the bounded retries. A replacement at
the provisional name is preserved and described as current unverified state;
it is never called writer-owned merely because the writer originally created
that pathname.

For an existing destination, the writer opens the destination directly with no
rollback pathname, pins and boundedly caches that old inode, and accepts only
matched temporary-name-to-destination rename events. A successful atomic rename
consumes the new temporary name. If the transaction fails after replacement,
the still-open old descriptor is refreshed when possible and cached old bytes
are restored through the originally opened directory. A failed publication is
never converted into success merely because restoration succeeded.

Cached restoration is a deletion-free, three-attempt recovery-name state
machine. Every exclusive `.restore` name enters a provisional map immediately
after creation, before `fstat`, writing, mode restoration, flushing, or readback.
It cannot be repaired or reused until descriptor/name identity continuity
promotes it into the owned recovery map. An exact current owned candidate is
reused. A same-inode stale candidate is reopened without following symlinks,
repaired in place to the exact cached bytes and original mode, flushed, and
completely reverified. If the name instead identifies another inode, that entry
is untrusted and is left byte-for-byte and metadata-for-metadata untouched; a
new exclusive candidate is created on a later bounded attempt. Replacing the
destination atomically consumes only the exact active recovery name.

The observation used to accept an owned recovery is not permission to mutate a
later occupant of that pathname. Repair reopens the name and rechecks both the
opened and named device/inode before its first write. A replacement scheduled
after the earlier observation is therefore rejected as untrusted and preserved,
while recovery moves to a distinct exact candidate.

At the terminal boundary, every owned recovery name is reclassified as an exact
owned old-byte fallback, an untouched untrusted entry, an owned stale entry, or
absent because an atomic restoration consumed it. Every provisional name is
also inspected and listed, including uninspectable names and names for which no
identity was ever captured. The exact destination is independently reread and
directory-flushed. An exact fallback is likewise directory-flushed and
reverified immediately before reliance. A deferred fatal object may be
propagated only after one of those exact destination/fallback boundaries, with
the complete artifact classification attached. If neither survives, an
explicit cached-recovery failure is raised with that same fatal as its direct
cause. Without a deferred fatal, bounded exhaustion reports the same current
classification rather than claiming historical safety.

A successful return certifies that the canonical new bytes occupied the
destination in the pinned directory at the publication linearization point and
that the required event reconciliation and directory flushes completed there.
The repeated pathname/descriptor observations are fail-closed race detection,
not a lock. POSIX supplies no atomic comparison between the requested parent
pathname and an already opened directory descriptor, so a parent rename between
the pathname and descriptor halves of even the final observation can pass. In
that schedule the result remains in the moved pinned directory and a replacement
at the requested pathname remains untouched. The contract does not claim that
the requested parent pathname continues to name the pinned directory through
return. Nor does it claim that plain `os.replace` is a conditional
compare-and-swap primitive.

Concurrent changes after an explicit publication or recovery boundary are new
external filesystem actions, not part of the writer's claim.
