# A fixed domain can reverse the preferred first count

[Study](campaign61_rightsets.md) · [Prediction](sixtyone/rightsets.md) · [Encoder and branch scan](sixtyone/rightsets_clients.py) · [Client obligations](../artifacts/campaign61/rightsets_clients.json) · [Tests](../test_composition61_rightsets_clients.py)

The [earlier witness installation](campaign60_rightsets_witness.md) requires a bit on the low branch at loss 63 when the two ordinary groups share hardware and the site remains fixed. I predicted that postponing site choice to after the saved answer would leave this ambiguity. **It removes the bit**. Moreover committing only to one domain in advance changes the universal common mask from 887 to **1011**, even when the client is concealed throughout service.

## Holding the first test constant

Keep the 153 distinct unordered pairs of eighteen games. Of these, 66 have no active requirement. A client with a single active game has twelve physical representatives and each pair of active games has one. The 21 nonempty projections are therefore a lossless device for this calculation. The chooser knows the actual game only after the two observations. The first count and its binning form the common encoder. A command at the second date must work for all requested games in its branch, differ from the first mask and use only live or protected sites. Keep the two answer bits charged by date, the ten single sites in five adjacent pairs, and every loss of up to three complete domains. A protected singleton remains a four-bit physical address.

First let each client have its own site chosen **before** the count, and its own contingent prescription. Test which first encoders permit serving the designated clients under these rules. This imposes no three-prescription limit. Allowing an unlimited library makes the forcing lower bound stronger. For the later-site variant let the site depend also on the saved bin but fix it before the loss.

| Maximum domains lost | Masks with a common encoder, early site | Minimal forcing populations by size | Masks, later site | Minimal populations by size |
|---:|:---|:---|:---|:---|
|1|887,1011|16 of four, 4 of five|887,1011|16 of four, 4 of five|
|2|887|24 of four, 2 of five|887,1011|16 of four, 4 of five|
|3|887|24 of four, 2 of five|887,1011|16 of four, 4 of five|

In every cell there are four available binnings per displayed mask. Label the first bin by the mask of levels included, numbered from zero. These labels are 13,15,49,51, including level zero to fix complementation. A forcing population excludes **all** other encoders. In these data the minimal lists coincide with those that exclude every other physical mask. The four binnings already work on every client, so no client subset can prefer one of those four. For example, at three losses assigning positive demand to

$$
(22,137),\ (22,172),\ (48,135),\ (135,172)
$$

forces 887 under early choice. All four clients are actual pairs.

For each of 1,024 first masks enumerate the partitions into up to four bins. A two-bit first reply leaves only the null second mask. For a one-bit first reply, list separately the clients feasible for each null or singleton command on each bin. With $h$ lost domains the client either has a null command, a protected command, or commands in at least $h+1$ domains. Compute this last threshold by adding the two site sets inside each domain by union, then updating the sets seen at least $j$ times in descending $j$. For an early site intersect across the bins before taking the union over sites. For a later site reverse the operations. On binary partitions the latter permits exactly those clients admitting at least one command per bin in the absence of losses. Protect that command. A constant first reply permits second masks of weight at most three. For every loss take the union of client sets of all surviving commands, removing the first command itself where necessary. A deletion matters only to clients having exactly one feasible command there.

The results reproduce the missing clients for **every** first mask at each horizon from LX. To exclude each competing encoder the prescribed clients must hit its complement of coverage. Branch on every minimal complement, adjoining one of its members then removing redundant supersets. The record includes a real representative encoder for each competing coverage. The same calculation on unions of **two** encoder sets at 576 with site 7 gives 36 minimal triples at each horizon. One is $(22,135),(22,172),(135,172)$. It already requires the three encoders of the [two-contact control](campaign60_rightsets_witness.md). With no reserve, and independently with site 9, even unrestricted first encoders miss $(22,135),(48,135)$ at two losses. At three they miss exactly the six pairs joining $22,48,89$ to $135,137$.

## Which clients need the late bit?

For 887 with first bin 15, retain the two ordinary groups at site 6 and the exceptional pair $(137,172)$ at site 0. Under loss 63 the low-bin commands simultaneously valid on all eighteen games, namely $1,4,8,16$, are gone. The commands 128 and 512 separately cover all except 172 and all except 137. The site-6 low branch therefore has exactly these minimal obstructions.

* The exceptional pair on its own cannot be served there even by disclosing the client.
* Among the ordinary active projections, each one requiring 137 conflicts with each one requiring 172. There are five of each, making **25 minimal pairs**. The requested bit distinguishes two individually feasible clients. A concrete example is $(22,137)$ against $(22,172)$.

One bit resolves all ordinary conflicts. No other low-bin loss removes all three unprotected domains of the common commands. On the high branch 64 works for every client and is protected. The archive checks both bins and all ten site choices at every loss. The early exceptional address remains necessary in this timing rule.

## Postpone the site and then withhold the client

The following command sets work simultaneously on **every game**, verified directly on the original terminal-cover predicates.

| Mask | Bin label | First-bin common masks | Other-bin common masks |
|---:|:---|:---|:---|
|887|13 or 15|1,4,8,16|64|
|887|49 or 51|64|1,4,8,16|
|1011|13 or 15|128|64|
|1011|49 or 51|64|128|

Choose a common mask after the bin and protect its site. No client-dependent bit is needed anywhere and no outage has to be known in advance. Even a total domain outage would leave that particular singleton usable under the same reserve rule. This last assertion concerns those controllers, without extending the enumeration of optimal masks.

At three losses the first family needs an early promise to span more than one possible domain. The four alternatives $1,4,8,16$ occupy only the first three domains, all lost at 63. The other branch needs site 6, which is in the fourth. In the second family the two commands use **sites 6 and 7 in the same domain**. Hence if one domain has to be declared before the bin, while either of its two sites can still be selected afterward, 1011 alone survives with no client disclosure. The domain can be fixed in the policy. Within it a binary switch is controlled by the saved answer itself. At two losses 887 can promise the domain of 64 since one of the first three domains then always survives. At three, allowing client-dependent early site choice instead of a common domain returns the unique common mask 887. The availability of two reserve sites in the same physical pair is decisive here.

## A paid exceptional client

Permit one named physical client to bypass the common encoder. This is separate externally supplied service and its address is outside the two answer bits. How large must a population be to force the same universal set of encoders on all others? At three losses every minimal prescription has **eight** clients. There are eight such sets with early site selection, seven with postponed site selection. For example take all six pairs from $22,48$ to $135,137,172$, and add $(135,172),(137,172)$.

Indeed a robust set must contain an old minimal witness $K$. For every member of $K$, either a second physical representative is present or another old witness must remain after deleting that member. Adjoin all possibilities for each member in turn, dropping supersets. Deletion outside $K$ costs nothing. Repeating with and without repeated representatives gives the same answer. The [return to the coupled 000 population](campaign61_rightsets_allowance.md) checks exactly where this deletion rule needs a feasibility argument. Its marginals are fixed, so deleting a tuple can change the set of feasible completions.

## If one physical reserve bank protects several services

The [moving-host test](campaign61_rightsets_service.md#returning-the-spare-color-test-to-the-bank) suggests a further distinction between a selector and a physical address. Run several independent binary services, each with a hidden client. A protected site survives the common domain failure on every copy. Its **protection** can be shared, while each job still pays for its own answer. After observing the bins install the reserve sites, then observe the outage and choose the second commands. The first masks and binnings are fixed selections from the table above.

For any collection of universal singleton command sets $S$ let $d(S)$ count the domains they occupy. A bank works through $h$ losses exactly when its sites hit each requested $S$ with $d(S)\le h$. Missing such a set permits the one common outage that destroys that job. In the converse direction a protected site survives, or the set occupies too many domains to lose them all. This uses the fact that the final command can depend on the outage. With commands precommitted one would have to protect a specific site.

Here the only sets of **site indices** are $A=\{0,2,3,4\}$, $B=\{6\}$ and $C=\{7\}$. They are disjoint, and the respective domain counts are 3, 1, 1. Thus the exact number of protected sites equals the number of different requested sets among $B,C$ at one or two losses, and among $A,B,C$ at three. At three losses two copies of 1011 in opposite bins force **two sites in one domain**. Adding an 887 copy needing $A$ raises this to **three sites in two domains**. A fixed bank covering every bin in advance has to include all these sites even if every job eventually requests $B$.

This gives a return test for the host comparison. Naming just a domain in advance can pay the selector cost for a single job, yet two simultaneous jobs in the very same domain can require both physical entries. The host analogue is the two returning roots which require distinct standby rows although their identities can be selected by one bit.
