# LVI · When a better clean tree is the wrong one to protect

[Physical displays and book definitions](campaign55_momentreads.md) · [Protected trees](fiftysix/momentguard.py) · [Archive](../artifacts/campaign56/momentguard.json) · [Literal replay](../test_composition56_momentguard.py)

**On B with the positive prior, installing the four-read clean tree instead of reusing the five-read tree costs one extra read under a persistent fault.** With a transient fault they tie. This concerns the price of protecting a fixed primary instrument, allowing new moment questions after the primary observation.

Use the same twenty messages each on A and B, the two signed matching priors $2\pm z$ over forty and the 25 registers of the [earlier design](campaign55_momentreads.md#buying-digits-instead-of-whole-moments). The output is the sender symbol from a designated prefix book. An announced sign can select the output before reading the registers. A delayed sign requires enough information to give either answer. There is also a control in which a neutral law can be announced late.

## A common primary tree

Start from the joint LV tree, designed with all three outputs. Ask its questions until the words compatible with perfectly honest answers give a common requested output. With early announcement this can prune separate subtrees for the two signs. With delayed announcement require agreement on both outputs. The questions cost one per digit, in high-to-low order within each register.

After this primary leaf, append an optimal adaptive validation policy. A transient fault can invert at most one purchased answer. A persistent fault can invert at most one particular **digit** on every visit to it. Each may strike in the primary tree or during validation. No fault is also allowed. Every answer must work for the whole uncertainty set. The last two rows separately install the LV early primary trees as controls.

| Primary task | A clean | A transient | A persistent | B clean | B transient | B persistent |
|---|---:|---:|---:|---:|---:|---:|
| Positive announced | 5 | 9 | 9 | 5 | 8 | 8 |
| Negative announced | 5 | 8 | 8 | 5 | 8 | 8 |
| Delayed sign | 5 | 9 | 9 | 5 | 9 | 9 |
| Delayed three laws | 5 | 9 | 9 | 5 | 9 | 9 |
| Fresh positive primary | 4 | 8 | 8 | 4 | 8 | 9 |
| Fresh negative primary | 4 | 8 | 8 | 4 | 8 | 8 |

Thus on the common tree early disclosure never improves the clean **worst-case** read price. On B early disclosure saves one read under either fault. For a batch of $H$ positive and $H$ negative records with fault budget replenished at each record, the common tree on B takes $16H$ protected reads given early signs and $18H$ given late signs. If a sign bit must be sent to identify a batch, price it separately. The announcement can be common to arbitrarily many records. For the fresh early trees the B persistent price rises to $17H$.

On B follow the positive primary tree on register indices $0,21,22,1$, taking their leading digits $0,0,1,0$. With no faults the zero-based candidate indices are 3 and 6. With one past error also allow $8,12,14,15,17,19$. The first two demand symbol 1, three others demand 0, and the remaining three demand 2. A transient validator can finish with four more digits while a persistent validator needs five. Reversal of the primary tariff occurs even though the same four digits cost the same under either fault.

## Certification

Track the mask $X$ of all possible messages, its submask $U$ on which the lie remains available, and every register's purchased depth. A new digit answer with truthful support $B$ gives
$$
     X'=(X\cap B)\cup U,\qquad U'=U\cap B.
$$
This is also the rule for a transient reread. A persistent reread is useless because it repeats the same observed value regardless of the hidden message. After suppressing such rereads, every new question is about a fresh physical digit, so the recurrence correctly describes this fault too.

At each primary leaf increase the remaining validation budget until a feasible policy exists. A feasible state either already determines its requested answer or has an affordable question whose two continuations are both feasible. Try every previous digit under transient errors, and every register through its first varying unbought digit. When a constant new digit is needed to reach a varying digit, pay for it. It is safe to ignore an unexpected answer there. The honest branch keeps the whole state and its policy works also if a lie has already occurred. These implied purchases can be deferred to the first split that needs them, with no increase in worst depth.

For pruning let $m(S)$ count different requested answers on $S$. A remaining budget $d$ requires
$$m(X)+d\,m(U)\le2^d.$$
Take one representative per answer, preferring $U$. Each has its honest transcript and those from $U$ have $d$ further transcripts by naming the single false position. Pad stopped paths with fresh questions where necessary. Distinct outcomes cannot share one transcript. The append-only validation problem here has many more fresh digits than required. This argument uses a unique requested answer per word. Its analogue would be invalid on the [Walsh problem](campaign56_refreshlist.md) with overlapping actions.

Each archived task lists clean, transient and persistent entries [worst digit bill, weighted honest bill over forty as numerator, replay count, primary leaves, complete policy]. Each leaf gives [primary depth, $X$, $U$, minimum additional bill]. Policy nodes are [register, zero-based digit, left, right], terminal nodes contain the sorted answer index. The test replays the honest path of every physical word and corrupts each eligible read, including implied digits and all persistent positions. The solver minimizes worst validation depth. The means merely describe the selected minimizers, with a neutral law on delayed rows. Full redesign before the primary leaf could change these bills. A bad register, in which several digits may change together, would be a different fault.
