# Plan 27 — paused producer result and compact handoff

> **Status (2026-09-12):** paused after the producer completed and before the
> independent checker completed.  This is a handoff report, not Plan 27
> acceptance.  The implementation and this boundary are frozen in partial
> commit `bb6def84fd6dcb9a062a76675f8f1261ae218994`.

## Result at the pause

The producer-side pipeline completed the schedule, presentation, prefix
replay, and residual analysis populations.  It found no externally
source-ready two-supplier presentation:

```text
D / A / Q / S / M / K / Z / L
15 / 1,156 / 30,917,399 / 0 / 0 / 0 / 0 / 0
```

Here `D` is the exact target-demand population, `A` the reconstructed atomic
target/service presentations, `Q` the exact two-supplier presentations, `S`
source-ready presentations, `M` literal target materializations, `K`
collapsed-`K4` commits, `Z` complete continuations, and `L` nontrivial
same-state ambiguity relations.

The 30,917,399 prefix replays divide as follows:

| authority | rows |
|---|---:|
| sequential | 23,798,982 |
| atomic pair plus service | 3,151,920 |
| fully atomic | 3,966,497 |

Their first failures are exact and exhaustive on the producer side:

| first failure | rows |
|---|---:|
| external source prerequisite absent | 30,302,114 |
| target provenance or multiplicity | 615,285 |

The residual analysis retained 61,834,798 residuals, a 61,473,092-row
co-minimal frontier, and 6,358,965 distinct semantic residual keys.  The
frontier layers are:

| layer | rows |
|---|---:|
| source demand | 61,219,212 |
| occurrence/interface conflict | 253,880 |
| `K4` or continuation | 0 |
| ambiguity | 0 |

The producer also reported a nonempty strict depth-three class: in at least
one strict frontier state, every remaining missing witness has a producer in
the inherited service alphabet but needs one more connected supplier.  That
is a useful, **provisional producer observation**.  It was not independently
checked and the retained analysis metadata does not contain a compact witness
from which it can safely be rediscovered.  Plan 28 therefore uses it only to
motivate a bounded, demand-indexed bridge pilot.

## Frozen storage

The canonical operational directory is:

```text
/tmp/plan27-campaign-_re10egh/
```

| database | lifecycle | rows | logical bytes |
|---|---|---:|---:|
| `schedule.sqlite3` | finalized, generation 7 | 1,914,701 | 1,348,554,752 |
| `presentations.sqlite3` | finalized, generation 1 | 30,917,399 presentations and 30,917,399 residual-index rows | 23,555,403,776 |
| `replay.sqlite3` | finalized | 30,917,399 prefixes; 0 continuations | 13,925,670,912 |
| `analysis.sqlite3` | finalized | populations above | 54,023,585,792 |
| `checker.sqlite3` | **appending/incomplete** | 0 completed rows | 24,576 |

The recovery schedule at
`/tmp/plan27-finalized-resume-schedule-o07u7a73/schedule.sqlite3` has the same
scientific schedule identity and row count; its different lifecycle
generation is operational.

The frozen scientific identities are:

```text
schedule universe      a87bba30a098a9cac2c848c1708850b0de56cf5a88a52ffe3280df7e2ba670ab
schedule atlas         badf149d477609aba1290a1415e55307ff7ffa020009102e89de81146f3c5761
presentation atlas     bb7cf392382628ef26f6dace6e720ffe24caa748774542990f96e5562151eebd
presentation universe  b73cfd761f283b22aa244423d9be87cd341d45cf7b3b1e7a9b2bf98560fc72d7
replay atlas           ea91303c6dcc1a1312afc23842ca25bec67eb40a0a7258250f218949dbcd379d
analysis atlas         1b36cdc78e49607fa89ba248ec85d5c22af8c42c82c20a67a65e21dfeb9cb0af
```

These files are operational `/tmp` evidence, not archival storage.  Plan 28
therefore freezes their metadata and the compact 15-demand/75-selector cut in
a small repository artifact.  It does not copy or hash the database bytes.

## What is and is not established

Established by the completed producer:

- the 15 exact literal target relations and their 75 original selector
  classes;
- the 37,030-service inherited alphabet and exact port multiplicities;
- the 1,914,701 sparse schedules and 30,917,399 exact presentations;
- exact prefix replay of every producer presentation;
- the complete producer-side first-failure and residual populations; and
- zero source-ready paths within the declared two-supplier grammar.

Not established:

- independent reconstruction of all schedule, presentation, replay, or
  residual rows;
- a final accepted Plan 27 report;
- a negative theorem about a third supplier or another gadget family;
- absence of a rank-23 algorithm; or
- completeness of the inherited grammar.

The checker database is `APPENDING`, `complete=false`, and has zero completed
rows.  An empty incomplete checker is never interpreted as acceptance.

## Plan 28 access discipline

`u3_plan28_handoff.py` opens every frozen database using SQLite
`mode=ro&immutable=1`, enables `query_only`, and installs an authorizer that
rejects reads from population tables as well as all writes.  It reads only
schema, metadata, and lifecycle rows.  In particular it never calls the
legacy Plan 27 analysis loader: because the retained analysis database lacks
its newer compact `state` record, that loader would fall back to a
61-million-row scan.

The exact demands and selectors are instead rebuilt once from the compact
Plan 26/27 object graph.  The artifact stores the 37,030 service IDs once and
encodes each selector membership as a checked bitset over that universe.  It
retains full demand payloads, original compressed selector payloads, exact
missing/cooutput counters, and stable identities.  Process-list timestamps,
paths, inodes, and mtimes remain operational metadata and do not enter the
scientific digest.

A process-table inspection at the Plan 28 handoff observed no running Plan 27
producer, checker, or test process.  Plan 28 must keep the large checker
paused; all new searches are bounded and driven by the compact demand/service
interfaces.
