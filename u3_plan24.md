# Plan 24 outcome — the suffix diamond resolves to one protected-context entrance effect

## Result in one sentence

Plan 24 completely replays the `3 x 4` noninverse `R1/X` suffix diamond in
both causal orders and as exact atomic composites, lifts all 36 modes over the
seven algebraic entrance arms, and exhausts 118,320 scheduled one-service
join attempts.  No direct route closes, and no scheduled one-service route
closes any of the 216 positive-residual rows.  The experiment splits cleanly
into those 216 rows over the six coordinate-admissible arms and 36 zero-witness
context rows over one exceptional arm whose entrance
consumes the protected `m+` occurrence without restoring it.  Decision E is
therefore forced: Plan 25 should test a protected-`m`-neutral atomic
exceptional-arm lift over the frozen operation alphabet, not widen the suffix
alphabet or synthesize another endpoint.

This is the measured implementation outcome for `plan-24.md`.  It is confined
to the named Plan-21 weight-25 source, the seven alternate-sector `A+`
entrances, direct `A+ -> {X+,R1-}` expansion, three noninverse `R1-`
consumers, four singleton-`X+` charts, their exact atomic compositions, fixed
repair, and at most one member of the inherited 37,030-service shelf at the
declared causal seams.  The original entrance witness remains formal.  No
coordinate algorithm, `M3` closure, rank-23 bound, grammar completeness, or
global obstruction follows.

---

## 1. The exact handoff and the newly visible `6+1` split

The run reconstructed the Plan-23 handoff from live algebra and factor data:

| object | measured count |
|---|---:|
| raw alternate-`A+` producers | 15 |
| one-hole algebraic entrance arms | 7 |
| coordinate-admissible entrance prefixes | 6 |
| protected-context-blocked entrance prefixes | 1 |
| crossed star relations | 21 |
| triangle cocycles | 35 |
| arm audits | 7 |
| companion audits | 21 |
| star equalities | 21 |
| visible cooutputs: `0 / 1` | `1 / 6` |

All seven rows remain genuine algebraic arms.  The distinction is coordinate
applicability after the entrance, not a quotient of the seven-arm star.  The
exceptional cut is

```text
d54076d02ad6fc64f8a94426edd927ef498161ba52818afe4d3ac507125d30d6
```

It consumes the protected `m+` witness

```text
432ac15c9b72506918a6c5235b76b0099fed15bd38c9fb7b84d975dc98c923b3
```

at column 61,933, owned by `seed:0:61933`, and produces no replacement.  The
other six entrances leave that exact witness, owner, and the sealed anchor
unchanged.  This is the first obstruction in the exceptional context; the 36
later suffix coordinates attached to it are comparisons over a formal
algebraic prefix, not coordinate executions.

The suffix operands were also reconstructed literally.  Representative full
witness equations are:

```text
A+ = 8e01a3236eff72dc2065dcdab8815ac15ede93a452453036bcc5b5dc64453457@61213
X+ = 7f8b17c141cae0251a39ad77b53b09e6f1a4afe10e2773743b68fb4e5c694ddb@61258
R1- = 7aa3ff0e5eeb1e17c49a0ea9acb1b0c954a8f3be5ea172627e3d4e8ba2d429a9@61843

1b5d4c84059130fe6e46824e76395ddbb6f26b60ca06efc45235da3602e44108:
    A+ -> X+ + R1-

add1aaab19e9593ca16c7208ef7d8fd5d5b8f6605397e7b47290048a92b4da82:
    X+ + R1- -> A+
```

For example, the replayed factor triples are

```text
A+  ([0,0,0,1,1,0,0,0,0],
     [1,0,1,0,0,0,0,0,0],
     [1,0,0,0,0,1,0,0,0])

X+  ([0,0,0,1,1,0,0,0,0],
     [1,0,0,1,0,0,0,0,0],
     [1,0,0,0,0,1,0,0,0])

R1- ([0,0,0,1,1,0,0,0,0],
     [0,0,1,-1,0,0,0,0,0],
     [1,0,0,0,0,1,0,0,0]).
```

The three noninverse consumers are the exact operations

```text
456dd69d9d76703cf95e8b3917c29de39c01ac26d519cd4c9e4de7a1ac9c104a:
    R1- + 476dcea0...@62158 -> protected m+@61933

7dadf523d0d42485dab9c3e09aa34ba44c64e4949897948587db14efd9e8ee63:
    R1- + d0b9e796...@62158 -> ff4bc135...@61933

bc085e1f30f272d58208ae2ec4c3bf9a73c346c2facd376c41c59f465569fdab:
    1bdda8ff...@61213 + R1- -> 62ea21f7...@61258.
```

The four chart normal forms consume `X+` and produce, respectively,

```text
1cfce39f...: 2618081b...@61348 + 1f050dba...@62145 + a7997099...@62150
82e719d3...: eadc523d...@7483  + ea3d94fe...@9508  + 2618081b...@61348
bba60ca7...: 2618081b...@61348 + c1fabdc1...@62156 + fe1b9def...@62176
e22d0b95...: 2618081b...@61348 + 1b76cecb...@62155 + c85430bb...@62171.
```

The fixed repair is still

```text
86ec7b1ff8f653df2469c934acd82017a4b176b6e5540526a40e7105fb51a704:
  2618081b...@61348
    -> 510fd17a...@37855 + 47e7a7d5...@39880
     + 1bdda8ff...@61213 + R1- + aa2e5faf...@62171.
```

Every abbreviation above is display-only.  The campaign and independent
checker retain complete factor witnesses and replay all 729 coefficients;
columns and `TermKey`s never substitute for endpoint identity.

---

## 2. The complete three-mode suffix chart

The abstract domain is complete:

```text
3 noninverse consumers x 4 X charts                   = 12 pair cells
12 pairs x (R_then_X, X_then_R, atomic)               = 36 modes
36 modes x 7 algebraic entrance arms                 = 252 logical trials
  24 ordered modes x 7                               = 168 ordered trials
  12 atomic modes x 7                                 = 84 atomic trials
```

Of these, 216 trials materialize the coordinate prefix and pair replay; the
36 trials over the exceptional entrance stop before any pair step.  There are
252 route outcomes and 84 separately retained atomic-variant outcomes.  Each
mode contributes 84 arm/pair observations.

The dependency atlas labels all 84 arm-level cells `forced_X_then_R`; 72 of
them are additionally `nonjoinable_with_exact_residual`.  These labels are
nonexclusive diagnostics.  In particular, `forced_X_then_R` identifies the
only locally lawful causal direction; it does not mean that direction closes.

The direct residual partition is exact:

| mode | positive missing-witness rows | protected-prefix zero rows | total |
|---|---:|---:|---:|
| `R_then_X` | 72 `required_exact_source_absent` | 12 | 84 |
| `X_then_R` | 72 `required_exact_source_absent` | 12 | 84 |
| `atomic` | 72 `atomic_required_exact_source_absent` | 12 | 84 |
| **total** | **216** | **36** | **252** |

The ordered modes have atomic-interface arity zero (168 rows); the 84 atomic
rows retain a nontrivial arity-three interface.  No mode reaches the fixed
repair, and none strictly improves its compatible Plan-23 `R_then_X`
baseline.

The inherited inverse control was expanded independently:

| inverse-control population | count |
|---|---:|
| Plan-23 legacy contract failures | 28 |
| expanded inverse modes | 84 |
| coordinate-applicable | 72 |
| algebraic-only exceptional-arm rows | 12 |
| `known_X_loss` | 28 |
| `missing_second_X` | 28 |
| `shared_input_defect` | 28 |

Its failure split is 56 `required_exact_source_absent` rows and 28
`atomic_required_exact_source_absent` rows.  Thus exact multiplicity prevents
the expansion/inverse cycle from masquerading as progress.

---

## 3. Parse diagnostics found order, but no new relation

The chart recorded 252 parse observations, 84 comparison cells, 84
observations in each of the three modes, 35 cocycle checks, and the complete
star transport ledger.  It found zero same-state parse ambiguities and hence
zero derived ambiguity relations.

That is a bounded fact about this exact `R1/X` alphabet and these owner/resource
contexts.  It is not confluence, a complete grammar, or evidence against
parse-derived discovery elsewhere.  Here the chart's useful discovery was a
causal stratification:

```text
algebraic star
  -> six executable entrance prefixes + one protected-context prefix block
  -> forced chart-first local order on the executable stratum
  -> exact positive companion residuals, not closure.
```

The six visible arm cooutputs survive as literal context.  None supplies a
direct closure, but they are retained in every comparison rather than
quotiented away.

---

## 4. The scientific frontier has two different kinds of ties

All 252 residual rows survive both the operational antichains and the
checker-rebuilt scientific frontier:

| frontier stratum | rows | provider readiness | interpretation |
|---|---:|---|---|
| positive exact residual | 216 | `context_blocked` | six arms x 12 pairs x 3 modes |
| zero-witness context obstruction | 36 | `not_queried_zero_witness` | one arm x 12 pairs x 3 modes |

The 216 positive rows are a complete Cartesian family, not a sample chosen by
hash.  They have six literal admissible arm contexts, every one of the 12
consumer/chart pairs, and every mode.  Their endpoint-indexed service
providers were replayed completely.  Their exact family is bound by the
full-frontier row digest
`b2ce03f522415077da2fadae1dae330bcc9eac340aef1b4ccdb70f9750ee1937`.

The 36 zero-witness rows are likewise all retained, but they are repeated
views of one entrance effect—loss of the same protected witness and owner—not
36 independent mechanisms.  Their complete residual IDs are:

```text
05b8ccd692d82f864889b6d54aaa8829b9ee18151ea7e754b6074e01397a8e97
08f5a098f0727e02bf3c00bed0c5df634ee1095beb144f2dfab64cf354d48feb
1030af5ffc7783ef579876d1ca62e4bba0a620fdfbb2c7aa6f8670a6e7853a52
123ac6081745e9c8255fc9f546a06ec63356ebcefd0489984c617cdcde341e0c
138d6f78ae397fa14cd35306154b08dc07b630fe4a4882b77ef2d9d5d9a6dcac
1a1fc766c923490cace97079a1f63cc1b61edee0f9620bee98babed3ce9433cc
2ccfa3e7b3a5ac4aac780dc26a4cdd5a59e697f4dc2b3ce2d7d2599d0ca87be0
2d1577b0e564076ae7086a73b89e039283de7e52de12dd65c70d2ead6e495571
2f599a93e196a20b051ecb1c7b4fcf89544bf1f66f53a252061a15f96a49ef7a
31ec9c076a548da419767c47d44af46135f9c6d24cf65b37dfea27b8c7aaaa8f
3510306c626242179e873d9b27104bf5f1392f9b1b7c74acaef05a690796026c
4b2a0631fd8e1ab91307649e594d17aaa63bbdf67ca6b17dc1341239fd4a03be
4e8145cf8169d505df248bc33b8557787ae43a9901b247962c94adbfbda4658b
6828b5babe6b5ad3763b3f11589d6938df0b43f94906e658b0bcc1e323cf2ed1
76a520f09b45565b7421632de9e1e044cc36fb5388d1f6cde91c6be879889233
905030ed8166dc253baeab838ccf8d4848e03896c073d9f9d66e9915ba61cff0
9977f50dd40c9ee105155eaff8964a1ef25af953ce6fb5abf62433b1dc3509e5
9bd741063640f7b2d2ef43e12a4339dbe3ff280ecb59095796b4bc114745117d
a1b174064daaad7231b2546afaa2dfbc24684bd9000b309849bef0b0742e5f95
a3b2593ad0d7f9461f419f9eca907cfc6a6f99bb38d2696adeb946d32b8b5802
a93e0dd6094ef3317b075e2adb6522f8b4402507054cff8aceea11767b8e2f30
aad9834fc55792604c08efedcab6ba52b6450d969c7368f2501b0416d59cd9dd
c4eb2d813bf9dd3209b7b3bf8cce4ddaa8a47f54236a8aae06ed727d31add917
c98a36b5b866f47bcfffa628302ed16ca3ce007d5fc6b29f0b4a2f882f9eee14
d47f71923bff9513115ce8f0bc82cdcd490e0fac34ff40189d7e0415acbbeb76
d77683f8bd423241ac822792c4063d631cf0196eefe378bc5261640803777714
d9381cbadb92697e74dad67121eb1c563dc43fb8cedde326a8c8fe6818fbef3b
da739b467bbb054d549f4d42e6be7a30ba1efbd90f20d622076e4795de0ee3d2
e2a96755cae39019d396bcc7096aff697f7d4c7c68313b02a31ea1ae8ece3d46
e98041bc1f38c51b3194b2571e61dd00b0a5d14cd6666b0b9f81b250b413cfc2
ea73ae626a264af6f737fbefb34a00446efee4e9632dcdeb898a166534697a42
ed2d7f6a6d81500e26f53115e0e827b779763496931717c6e0c2510e6a38119b
f0784058613a297ba4d8938ed10fce5e5299cfcd7b329bb5fcb98ec5e610267b
f0abaafedac02d0615ff117954579f28a0d95c8a342d9d549acbc2a4d5b891a1
f507f3ef94a383faaa5b08c00dc3c7ab9f217d0f8b0ca7bf4feee9bdb1884c61
ff3cc2f680c8fd1ded989259a1835cc5d8941e2ce9aaa61122ef8b37d1998f5f
```

The independently rebuilt scientific-frontier identity is
`dca0779d1dbb7e722c4fdb40e817571af9c3a4559300abe557d1cac8b320250a`.
The distinction between the two strata matters: the positive family was
searched by produced endpoint; the zero family was intentionally excluded
from that index because it has no missing witness to supply.

---

## 5. The one-service schedule is complete and negative within scope

The inherited inventory was reused without rebuilding its scientific
meaning.  From the 216 positive residuals, Plan 24 froze and exhausted:

| scheduled object | count |
|---|---:|
| positive residual candidate sets | 216 |
| typed insertion contexts | 720 |
| causal seam records | 1,296 |
| bucket-union service incidences | 35,496 |
| full-coverage service incidences | 35,496 |
| full-coverage choice incidences | 35,496 |
| replayed service joins | 118,320 |
| compressed result runs | 18,011 |
| successes | 0 |
| pending rows / cursor | `0 / none` |

There were no partial-coverage candidates.  Complete-side replay rejected
every scheduled join with the following exact first-failure partition:

| causal seam | circular dependency | collision | protected conflict | source absent | extra output | total |
|---|---:|---:|---:|---:|---:|---:|
| before formal entrance | 29,232 | 24 | 900 | 5,340 | 0 | 35,496 |
| before `A` expansion | 29,928 | 24 | 0 | 5,544 | 0 | 35,496 |
| before first pair step | 19,824 | 144 | 0 | 3,696 | 0 | 23,664 |
| between pair steps | 360 | 312 | 0 | 10,896 | 264 | 11,832 |
| before atomic operation | 9,888 | 96 | 0 | 1,848 | 0 | 11,832 |
| **total** | **89,232** | **600** | **900** | **27,324** | **264** | **118,320** |

All six declared seam kinds remain in the causal ledger; only the five rows
above acquire scheduled endpoint-provider failures.  No zero-witness row was
silently treated as tested by this produced-endpoint schedule.

Schedule identities:

```text
candidate census   4e0b20265e565519f59ec747397a3fb754013850983636bffe4388b9ac8df2d0
causal seams       9c36c6ecf15ae13a21727b0247455f0b848d9f8be7f20c8a048a44669c8b127e
result runs        e2f02caa356e7f73409528c1ea87588e89040b5d61332a686ca8c1b95d3c7479
```

The strongest negative conclusion is correspondingly narrow: no exact
direct or single inherited-service route closes any of the 216 positive
suffix residuals at the declared seams.  This does not exclude a
context-effect wrapper, two services, a new relation, a wider chart shell, or
another source.

---

## 6. Decision E and the single Plan-25 scope

The independently checked decision is:

```text
E — Run one effect-indexed context-lift experiment for exactly the tied
    zero-witness obstruction charges.
```

Decision E precedes the provider-failure and no-improvement facts visible in
the 216 positive rows.  The evidence points to one bounded experiment:

> **Plan 25: protected-`m`-neutral atomic exceptional-arm lift over the frozen
> operation alphabet.**

Freeze the exceptional entrance `d54076d0...`, its formal hole, the protected
`m+` witness and `seed:0:61933` owner, the sealed anchor, direct expansion, all
36 existing pair/mode suffixes, fixed repair, and the existing directed-service
shelf.  Enumerate atomic transactions spanning the entrance through the first
exact protected-`m` restoration.  Compute the net `m`, anchor, owner, column,
boundary, goal, formal-hole, and frontier effects of

```text
exceptional entrance + fixed expansion + chosen frozen suffix mode
                     + optional at-most-one inherited service.
```

The consumer `456dd69d...` is a native restoration candidate:
`R1- + 476dcea0...@62158 -> m+@61933`.  Explicitly seed and check the 12
pair/mode coordinates containing it.  Requiring a service to restore `m+`
before the suffix would incorrectly exclude this composition and could create
a duplicate-`m` collision when the consumer later runs.

A lawful atomic transaction may consume the original `m+` internally, but
its external protected boundary must be the identical full witness with the
identical `seed:0:61933` owner.  This must follow from the exact cancellation
and componentwise owner-flow graph; a newly owned lookalike is not a
restoration.  Replay the remaining suffix and symbolic repair only after the
whole transaction is neutral.  Retain every tied transaction and suffix.

No new relation, second service, alphabet widening, or sequential post-hoc
restoration belongs in this scope.  Freeze the 216 coordinate-admissible
positive Plan-24 rows as unchanged negative controls rather than rerunning a
broader search around them.

The experiment stops with one of three measured dispositions:

```text
no protected-m-neutral exceptional-arm transaction;
one or more neutral transactions, but no symbolic repair;
a finite conditional suffix family through a neutral transaction.
```

This is one scope with a finite outcome partition, not three competing next
plans.  Its purpose is to determine whether the exceptional algebraic arm can
become a lawful conditional route through one atomic transaction ending at
the first exact restoration of its protected context.

---

## 7. What Plan 24 does and does not teach about gadget discovery

The useful mechanism is not “chart-first always works.”  It is that exact
typed parsing separates three phenomena which Plan 23 had superposed:

1. the algebraic entrance star;
2. coordinate admissibility of each entrance context; and
3. suffix companion availability after a lawful prefix.

On six arms, chart-first determines the causal direction but leaves exact
positive companions.  On one arm, ordinary sequential suffix reasoning is
premature because the entrance itself changes protected context.  Atomic
composition should therefore cross the entrance/suffix boundary and end at
the first exact restoration.  The frozen `m+`-producing consumer supplies the
native seed; an effect-indexed service is optional within the same transaction,
not a mandatory wrapper before the suffix.

The result does **not** establish any of the following:

- 36 independent context obstructions;
- absence of an effect-indexed wrapper for the exceptional arm;
- failure of two-service, wider-interface, or newly generated mechanisms;
- global optimality from zero strict improvement;
- closure from a `forced_X_then_R` label;
- confluence or grammar completeness from zero ambiguities;
- a rank-23 algorithm or obstruction for `M3`;
- a conclusion about new signings, new atoms, global parsing, or gadget
  classification outside the frozen domain.

Within scope, however, the classification is complete: all direct modes,
all literal arms, all inverse controls, all positive residual service joins,
and every scientific tie have an accounted disposition.

---

## 8. Reproducibility, corrections, and review boundary

The implementation keeps raw operands, cancellation graphs, harmless-gauge
adapters, resource transactions, complete service sides, componentwise owner
flow, cooutputs, and transient columns available to an independent checker.
Review-driven corrections included:

- exposing prefix admissibility and protected-`m` loss instead of reporting a
  later suffix failure first;
- retaining potential-edge IDs separately from relation namespaces;
- making exact-first source-missing multiplicity obey formal-hole and circular
  guards;
- scheduling every declared causal seam and explicitly excluding zero-witness
  obstructions from the endpoint index; and
- making the checker rebuild literal operational contexts, residual-interface
  descriptors, their identities, and the complete pairwise-compatible map
  inventory instead of trusting opaque producer IDs or producer-selected
  edges;
- deriving each attempted prerequisite partition by canonical full-state
  exact-first replay (with directional gauge adapters), independently
  reconstructing every step disposition and exact
  `committed`/`blocked`/`rolled_back` status, and recognizing the earliest
  prefix, terminal-step, pair-clearance, repair-preflight, or success locus;
- requiring the route-level required/present/missing/adapters, failure reason,
  and complete collision/resource charge set to equal that checked locus, and
  rebuilding every baseline from the unique checked `R_then_X` sibling for
  its `(pair, arm)` rather than accepting producer comparison fields;
- separating semantic pair-produced residual extras from the ambient live
  complement: their measured count histograms are respectively
  `{0: 180, 3: 72}` and `{26: 108, 27: 72, 29: 72}`, with hostile tests that
  reject rehashed substitution of one representation for the other; and
- deriving compact steering solely from independently normalized rows, so a
  producer's outer success or recommendation field cannot steer the report.

The selected non-live regression run passes 133 tests in 498.147 seconds.
Two focused synthetic A/E checker tests pass in 218.972 seconds.  The mandated
Environment-A command

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
  python -B -m unittest -v test_plan24_apoly.py
```

passes all 28 tests in 5,189.166 seconds, including the complete producer,
independent reconstruction, hostile mutations, factored schedule, and
decision replay.

The neighboring `/home/ogi/github/poly_complex` checkout and `apoly`
environment were used read-only.  The bound setup object is commit
`eb2d93be4b5a2fbcdcb3268913307048b7aba5e5` with SHA-256
`477ec49d8a6576f75c4df70f4a80d4d5c2bf3f3993cc575c13d390d6d07eb956`.
The live `SETUP.md` has SHA-256
`7f5ae581d1556e0179eb2be1446944f5a00672ac388c1b78727e7e5bc97f03cd`.
The environment inventory, setup binding, and neighboring-worktree snapshot
remained unchanged across the acceptance run.  Plan 24 performed no install,
fetch, upgrade, or neighboring write.

Final result identities:

```text
handoff                   e6fa0fff3cf10dfabdbbf27ef875eeb10a9b0fe24c8fa439a481bd68b4918ae9
producer report           22a1191ab0ad25eb6499996b7f1de574b06ac2ccef043be97fc9705ad3f267f3
independent evidence      744a59a7dcd33b99800ca7d07e5a9337418ba7cd9a8b74d3ea2b94d958f76b8d
independent acceptance    f59a8c2c49e44f3912686b00fca96445de05f03e420bc6fac9975b5f3fd8c25b
checked report            635a61f4140dc15f0e9ed34c0d551108bdb3fb92ccab0bc3360658b0659ecd45
measured extract          12ec2271fc4a447f2479319536c72ad3c6d208c1d8f8fe5e7b6e0b36388fb848
scientific frontier       dca0779d1dbb7e722c4fdb40e817571af9c3a4559300abe557d1cac8b320250a
full frontier rows        b2ce03f522415077da2fadae1dae330bcc9eac340aef1b4ccdb70f9750ee1937
```

Algebraic, implementation, adversarial, and scientific reviewers accepted the
measured interpretation after the checker-independence corrections above.
Their review tested concrete mathematical and implementation claims; IDs and
provenance remain integrity handles for replayed witnesses, not substitute
authority for them.
