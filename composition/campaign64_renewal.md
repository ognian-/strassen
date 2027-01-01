# LXIV · When a shared reply can replace the timing of an override

[Predictions](campaign64_renewal_predictions.md) · [Earlier clients](campaign63_renewal.md) · [Calendar and response code](sixtyfour/renewal.py) · [Physical checks](../artifacts/campaign64/renewal.json)

## The decisions and their order

Keep two distinct experiments. In a **calendar** a finite ordered list of promised services is known to the buyer. It starts with one installation. It may change once for the remaining list, or in the veto comparison it may waive the promise at one date. A waiver still requires correct service, at its actual fallback price. In a **message** the installation can be private. The recipient sees the public input and one answer. A different name for the same answer at a second date counts towards the alphabet. It receives no timing bit or earlier message identifying the mode. Allow any current installation consistent with the announced options. In particular a private change from an old setting, or the veto of that change, may leave either setting in force. A single isolated service must still work when the history of the change is hidden. These assumptions matter when a waiver or the list itself is secret.

Here is an exact finite message test. For a public prefix $y$ and chosen response colour $q$, take the union of possibilities over all still legal installations producing that colour. Include the remaining error allowances, and exclude from future purchases every physical name that might have been consumed. The cell must admit a **single common continuation** at the promised price. Necessity follows by indistinguishability, and sufficiency by implementing one such continuation for each observed cell. Thus one may colour the installation-answer pairs by a common alphabet, prohibiting monochromatic sets with no feasible continuation. This is a hypergraph test even if every fixed continuation can be checked by pairwise distances. If the suffix must be installed before the reply, it must work across all these colours simultaneously. No assumption of equal prices on different prefixes is made.

## The eight proof selections

[Actual support data](../artifacts/campaign59_verification/gln/supports.json) · [Authoritative and noisy occurrences](campaign62_renewal_clients.md) · [Earlier priced words](campaign63_renewal.md#what-changes-if-the-old-proof-transcript-is-read-first)

Use the original eight noisy memberships on S or T and one wrong bit across the whole noisy transcript, including the suffix. Given the old word $y$, client $i$ has allowance $r_i=1-d(y,w_i)$, and is omitted if this is negative. Buy a fresh reliable membership with mask $k$. The answer is the true membership bit. Require the optimal number of **additional noisy names separately on each $y$**, a stronger promise than retaining the former worst bill. These count observations about installed Lean declarations and edits. The [checker limitations](campaign62_renewal_clients.md#proof-status) remain. No proof or export status is changed by a successful code.

The earlier exact individual prices give the following three sets of eligible masks on S.

| Set | Masks | Old words | Further names |
|---|---|---|---|
|$A$|64, 128, 170, 186, 191|1, 2, 3, 7, 35, 67|Two at 3 and zero elsewhere|
|$B$|8, 12, 42, 60, 63, 192, 240, 243|11|One|
|$C$|34, 42, 48, 51, 60, 63, 64, 128, 170, 186, 191, 192, 223|19, 131|One|

At T, words 144 and 160 require $A$, words 184 and 240 allow $(C\setminus A)\cup\{128\}$, with no suffix. The fixed mask 128 works throughout T. The typed checks 48, 16, 32 alone still fail to repair the hard S triangle at byte 3. Mask 34, including the distinct membership of the reduced step, is also different from the changed body edge 32.

### A veto passes calendars that one renewal misses

At S take any sequence of the nine public clients, counting orders up to the displayed classes. There are 252 orders. Since $A\cap B=\varnothing$, $A\subset C$ and $B\cap C\ne\varnothing$, exactly **72** orders accept one change of installation. The lone $B$ has to come first or last among the seven non-$C$ items. Choose 128 on $A$ and 42 on $B$ as needed, either on $C$. All **252** accept a veto of the single $B$ promise, by using 128 throughout. This needs one extra suffix purchase at byte 11 to ensure correct service. In numerical word order one change fails. Fixing an arbitrary mask instead of optimizing the order cannot improve the count. Here the waiver differs from deleting an edge of a directed observation graph.

### A private buyer can use three names on the wire

Now the reliable masks achieving the live prices may vary privately. Price one response encoding shared across both panels and all public prefixes, with the suffix chosen after the coded reliable answer. The exact alphabet size is **three**. This includes every mask in the table, with a specific fresh physical name per mask and panel as archived. Taking a private schedule from a fixed action to any of these masks at the current service, or vetoing a proposed change, gives the same single-service obligation whenever all these actions are possible. A fully public installed mask would need only two replies. Allowing a fixed worst bill alone would also suffice with two using mask 128 throughout.

For $k\in A$ transmit zero on the answer of client 6 and one on the answer of client 7. Otherwise transmit two on the answer of client 7 and zero on the other answer. This is one map of the installation and reply into three names, with no $y$ in the map. In each resulting cell the archive supplies the actual fresh suffix names. For all remaining pairs their distances exceed $r_i+r_j$, exactly the disjoint-ball condition. The chosen suffix names avoid the initial purchases and even the union of all purchased reliable names at that $y$. This includes the mixed triangle $3,6,7$ with allowances $0,1,1$ at byte 3. T alone still requires just two names by orienting all answers according to client 7.

For the converse use byte 19. Clients $5,6,7$ all have zero remaining allowance. Among the legal masks are all three singletons up to complement on these clients, for instance 34, 64, 128. Each mask must give distinguishable reply names to its two sides, since the one binary suffix alone cannot name all three clients. With only two reply names each colour would need to omit at least one client, since again the suffix is binary. Those two omitted clients must be different and separated by every allowed mask. No such pair exists. **Even an arbitrarily large reply alphabet fails if the one suffix name must be selected before the reply**. Each pair of the three clients remains together on one possible mask. The suffix would itself have to separate all three. This reverses the earlier result that observing the old transcript before choosing a reliable purchase did not change the worst bill. Here the time of the **next** purchase is decisive.

## Green calibration gives a physical three-way collision

Use all sixteen [Green bins](campaign63_renewal.md#green-calibration-reverses-the-order-of-the-prices), with $1/2\le g\le1$, $1/8\le\rho\le1/3$. In units of the known positive bin $v$ the pilots are
\[
                        A=g,\quad B=g\rho,\quad C=c(A-B).
\]
Permit one irreversible switch of the calibration from 1 to $3/4$ or the earlier $5/9$, or a veto keeping the former setting. Require local recovery of $(A,B)$ and the surviving pilot names after loss of one pilot and its name. For $AB$ no reading of the missing coefficient $c$ is promised. The sender knows the installed attenuation and whether its named $A$ survived. The receiver has the anonymous two values and a single response, with the calibration date hidden. The new intermediate attenuation was chosen to keep all surviving-$A$ intervals disjoint while admitting a three-way collision. This exact comparison does not certify robustness under continuous noise.

**Three response names suffice and are necessary.** On $A$ surviving or $A$ absent at $5/9$ send zero. On $A$ absent at 1 send one, and on $A$ absent at $3/4$ send two. At positive labels the smaller value is $B$ and the larger $C$, so $A=B+C/c$. With label zero and larger value below $1/2$ use that same rule at $5/9$. Indeed $C\le35/72$ at that setting. Otherwise $A$ survived. For $AB$ the smaller-to-larger ratio is at most $1/3$. For $AC$ the ratios are in the three disjoint intervals $[2c/3,7c/8]$, all above $1/3$. This specifies $c$ and $B=A-C/c$ there. Use the resulting $g,\rho$ to recover the original $M=T+(Y-gT)/(g\rho)$. The replay uses the real $T,M,v$ values and all three omissions.

The bag $(1/8,1/2)$ arises from $AB$ at $(g,\rho)=(1/2,1/4)$, and from $BC$ at $(5/8,1/5)$ with calibration 1 and at $(19/24,3/19)$ with calibration $3/4$. The three required gains differ. Even an unrestricted reply needs three values. A single binary veto choice between 1 and $3/4$ already generates the obstruction. With public mode only the survival bit is needed. With just the former two settings $1,5/9$ the same hidden-mode test still needs only two replies. The shared alphabet saves a name even against reserving disjoint binary alphabets for just the conflicting pair of settings.

## Limits of the transfer

On Green a single triple of physically equal bags proves the bound. On S the proof also uses a triple, but no one prescribed binary reliable test retains all three in one answer. Requiring all three possible tests with one common coding and one later bit creates the obstruction. Conversely the proof-panel criterion suggests the sharper Green experiment of changing the calibration before revealing the pilot names. A visible survival bit by itself then fails on the two $BC$ rivals. The [two gain plates](campaign63_renewal.md#same-pilot-one-alphabet-no-date-stamp) keep their old ratio lists, gains, origins and sign-blind controls. The new replay checks every archived joint assignment against the simultaneous surviving-surviving and surviving-absent conflicts. In particular at 17 and amplitude 11 the shared names still cost four against five disjoint, and sign blindness still fails there.

These finite coloring arguments depend on knowing which contexts and suffix options can arise. They do not decide existence of a bounded reader on an unrestricted path language. Even one lifetime veto now gives the [fixed global scalar obstruction](campaign64_horizons.md#two-fixed-global-scores-on-a-single-scalar).
