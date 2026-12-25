# Two changes of waiting identity

[Search and exact inequalities](fiftyfour/flags.py) · [Assignments for 156 rule choices](../artifacts/campaign54/flags.json)

Keep [LIII's three jobs](campaign53_information.md#a-changed-waiting-identity) demanding $(2,3,r)$ with $r=2,3$. Arms 2 and 3 cost their labels, arm 4 costs $p$. Each mismatch costs $f$. Arm-time pairs must be distinct and only the eligible job may wait, at price one. All fees are nonnegative. A common fixed assignment costs $R=5+p+f$ and needs no flags.

The initial assignment $q$ must work for either member of a pair $S$. The outsider can supersede $S$ before service. That flag costs $h$ on **both** outcomes. If the outsider was named a second flag costing $g$ on both its outcomes can return the obligation to $S$. Thus the three bills use $h,H,H$ with $H=h+g$. Charge $w$ per job moved, including repeat moves. Arms are bought once on the union of started assignments along the actual branch. Only the serving assignment pays the waiting and mismatch fees.

Model the timing of the correction explicitly.

* **Joint** permits both signals to be used before changing any job. The original assignment is already bought.
* **Drain** receives the return while the outsider assignment is in progress, with all those moves booked. They must finish and can then be reversed.
* **Busy** starts the outsider moves together. Until service a started job cannot change again. Other jobs can change on return.
* **First** starts exactly one chosen outsider move before the second flag. It remains busy. The other moves can be canceled before they start and their arms are then free of charge. If the return does not arrive finish the outsider assignment.

Use either one job per permission or up to three. Allowing an intermediate installation to be in progress requires only the eventual service layout to be legal. For comparison the archive also treats a prearranged return to one specified member of $S$. This branch uses the same binary flag. A choice between two distinct return messages would need an extra disclosure.

## Exact strict region

Write $T=\{r-2,2\}$ in zero-based positions. Use the row for $S=T$ or $S\ne T$. Strict improvement holds iff **$p>1+L$ or $D<2$**, with two extra intervals below. Equality at one boundary still permits a different winning policy. Take $g=0$ in Joint for the single flag charged on either reply.

| Permission | Pair | $L$ | $D$ for $r=2$ | $D$ for $r=3$ |
| --- | --- | --- | --- | --- |
| Joint | same | $H+w$ | $H+w+f$ | $H+w+f$ |
| Joint | different | $H+\max(0,w-f)$ | $H+\max(f,w)$ | $H+w+f$ |
| Drain | same | $H+\max(w,2w-f)$ | $H+\max(f+w,2w)$ | $H+f+2w$ |
| Drain | different | $H+2w$ | $H+f+2w$ | $H+f+2w$ |
| Busy or First | same | $\max(h+2f,H+2w,H+3w-f)$ | $\max(h+2f,H+f+w,H+3w)$ | $\max(h+2f,H+f+3w)$ |
| Busy or First | different | $\max(h+f,H+3w)$ | $H+f+3w$ | $\max(h+2f,H+f+3w)$ |

With a one-job cap the last two rows become empty and **neither extra interval applies**. Indeed returning to a pair with a different duplicate requires either undoing the first move or changing both other jobs. With up to three jobs and $r=3$, the following also suffice for all $p$.

* Joint, different pair, has $1+H+2w<f<2-H$.
* Drain, same pair, has $1+H+3w<f<2-H-w$.

These intervals come from buying the third arm on different branches. For $r=3,S=\{0,1\}$ Joint can use $(2,2,4)$ then $(2,3,3)$ if the outsider remains, keeping the initial assignment on return. Once all three arms have been bought there is no strict return to the pair, which would need at least one mismatch and a wait. For $S=\{1,2\}$ Drain can use $(2,4,4)$, then $(2,2,4)$, and finally $(2,3,3)$ on return. Only that last branch buys arm 3. At $p=1/2,f=17/10,w=1/6,h=g=0$ this second option wins while the common arm pair and the Busy policy fail. The extra regions are included in the union, even if another policy already wins.

## Proof and generalization

An injective serving assignment already costs at least $R$. Every other legal triple uses two arms and one wait. Enumerate these triples on each branch and all permissible first moves. Each policy gives branch rows $(a,b,c,d,e)$ charging

$$a+bp+cf+dw+h+eg.$$

Here $b$ indicates whether arm 4 has ever been bought on that branch. Each $b=1$ row gives a price-independent test. Each $b=0$ row gives just a lower bound on $p$. Therefore for **any finite number of corrections** with this purchase rule and fixed other fees, the strict region is empty, the entire half-line or a single open lower threshold. Reinstallation fees proportional to $p$ on every move would invalidate the argument.

The archive stores the irredundant policies including intermediate layouts. For each deletion either a retained policy is coefficientwise no dearer on each of its branches than some branch of the deleted one, or rational linear arithmetic rules out a price where the deleted policy alone wins. A final exclusive-or test checks the displayed formulas against the retained union over all five nonnegative fees. The earlier conditional-charge intervals remain a separate control. The equality between First and Busy concerns the **strict region** for return to the unresolved pair. The full sets of schedules and actual costs may differ.
