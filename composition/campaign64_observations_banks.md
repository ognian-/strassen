# A private reply prices a public slot

[Prediction](campaign64_observations_forecast.md) · [Earlier schedule bound](campaign63_observations_dates.md#variable-bank-scheduling-has-polynomial-size-witnesses) · [Policies](sixtyfour/observations_banks.py) · [Schedules and replies](../artifacts/campaign64/observations_banks.json)

**Adaptation of the interleaving itself saves a test, even with separate error budgets.** Keep two independently hidden names, with one possible false answer per bank. Each test names one candidate of one bank. The answer says whether that bank has that name. Keep the two ordinary acts and the third act usable only if the error was spent in that bank. Commit an act after any reply on that branch. Each table entry is a last acceptable global date. A dash means never and infinity means throughout.

| Bank and name | First | Second | Spent only |
|---|---:|---:|---:|
| I, $q$ | 2 | — | $\infty$ |
| I, $r$ | $\infty$ | — | — |
| I, each of $s_1,\ldots,s_m$ | — | $\infty$ | $\infty$ |
| II, $a$ | $\infty$ | — | 3 |
| II, $b$ | — | $\infty$ | 3 |

For every $m\ge2$ the adaptive price is **six**, the fixed-calendar price **seven**. The second player may adapt which name to ask within a prescribed calendar in either comparison. After the first reply one scheduling bit is sufficient. Sending it before the reply gives the higher price.

1. Ask $q$. On yes, ask it again immediately. Two yeses permit act one by date two. On disagreement all surviving names in I are spent. Ask $r$ to choose the first act on yes and the spent act otherwise. Reserve the last three dates for an ordinary majority on II.
2. On no, use dates two and three on $a$. Two identical reports settle II, disagreement permits the spent act. Return to I, where $q$ is spent if true. Ask $r$ twice. Two affirmatives settle it. On disagreement the survivors are all spent and $q$ is impossible. Test $r$ again. On two negatives only $q$ and the $s_i$ remain. Ask $q$. A yes permits the spent act since a false positive spends the error of the actual $s_i$. A no permits act two.

For necessity follow a truthful $q$ in I. It must take act one by date two and every $s_i$ must be absent then. No single test can eliminate one of them. With two tests, each name must have been distinguished twice from $q$. Since there are at least two such names, **both tests have to be on $q$**. In particular every policy starts on $q$. On a first no, $r,s_1$ remain with an unspent error and no common payment. Distinguishing them takes three more tests in that bank. Indeed each informative test can be answered to keep both after two by spending the two alternative errors in opposite tests. This uses one per possible history. On II at least two are required, so some branch needs six. A fixed calendar must reserve the first two slots to I, hence II cannot receive both its first tests by date three. With disagreement its two candidates both survive and can no longer share the spent act. It needs three. Four slots on I followed by three on II work.

The archive tests every calendar through seven on the two small cases and retains entire adaptive reply paths. At $m=1$ the first two tests can instead name the only $s$, leaving four fixed successes at length six. Thus **one duplicated act with a distinct physical name** changes the price. Compressing equal payment rows before scheduling loses this effect. In reverse this supplies a control for a hidden sensor identity. Equal observed charges need not make two named tests equivalent. The no-expiry two-by-two pooled and independent prices still split at five. The four-by-two no-expiry control fails through six under either budget. The new six-test policy uses its real expiry windows and a genuinely independent spent action.
