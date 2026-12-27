# LV · A paid answer on the unlabelled chart

[Chart and cost model](campaign54_unlabelled.md) · [Miss traffic](campaign54_reuse.md)

## Before the new keys

A binary pass/fail policy sees only a single continuing branch. Add the option, only after an operator passes, to pay for the answer to “was the operator zero?” for that tested direction. Permit asking later. The idempotence probe costs one. Fit the decision policy on all $2^{36}$ keys by exact counting. Freeze its deterministic tie order with probe actions first, then flag actions, in increasing direction order. I expect savings for a sufficiently small surcharge, but losses at a whole additional probe.

Test the policy at fee $1/16$ on an independent order of chart keys. Use Python `Random(550843)`. Start with the exclusion set of all old shear keys and both LIV fresh cohorts. Draw 4,096 new uniform 36-bit addresses by `getrandbits` with duplicates skipped. Add 4,096 addresses with a scheduled binary direction forced into the kernel. Cycle the direction from 1 through 7, clearing the first set bit's operator by the linear relation. Use the same random source and exclusion test. Interleave the two cohorts, nearest ordinary key first. Include natural order, uniform optimum with binary probes only, the shear-trained order and direct product verification. Keep every paid question and distinguish the fitted distribution from the two test distributions.
