# Campaign XX · A Walsh gate with two mixed parents

[Campaign](campaign20.md) · [XIX model and scans](campaign19_walsh.md) · [Additional scans](nineteen/walsh.cpp) · [Driver and circuit](twenty/walsh.py) · [Ledger](../artifacts/campaign20/walsh.json)

**The minimum is still 56 core gates.** Keep the XII raw producers, the two independent suffixes, free signs, and up to three early mixed gates with both components nonzero. Allow the last to add or subtract the two previous mixed gates. The second may start afresh or update the first by a signed raw name. Keep the XIX crossing rules. A crossing takes the ordinary pair, one mixed parent and one raw correction, or a direct match. Restore the sixteen final scales separately.

There is a live optimum using the new operation. Form $X_1+Y_1$, $X_2+Y_2$, then their difference, second minus first. This executes the first difference of producer 241 on the plus side. Finish that side from its remaining gates and use the ordinary minus side. The [replay](twenty/walsh.py) checks the ordered outputs. Its 54 additions and two internal halvings cost 56. This optimum also admits a description with the difference in the suffix.

## Single-arm bounds

Use XIX's notation. The shorter suffix has tail cost $s$ including its crossings, the longer $s+\delta$. Each producer pays for every live raw dependency on that arm, even those used by only one suffix. Adding $s$ gives scores $x,y$. The corresponding long scores are $x+\delta,y+\delta$. A cost at most 55 with three early gates and $M$ direct credits requires
$$
 x+y+\delta\le52+M.
$$
Only the third gate can use the new operation. All other cases are covered by XIX.

A required name absent up to sign on one raw arm must be present on the opposite component of a mixed gate. On the first arm, a component with $k$ signed raw summands can supply that name in at most $k+1$ terms. For two roots and their sum the candidate list on each arm has the form $v,w,v+w$ with signs absorbed into the roots. Supplies take at most 2, 2, 3 respectively. This description also applies on the arm with repeated raw components when the second gate updates the first.

The XX scan uses all 350,457 boundaries and 242 producers. As in XIX, unions of dependency masks pay once per raw gate. A missing set can include a name already supplied by some selected dependencies. This relaxation preserves lower bounds. The table gives bounds after truncating at 28. A sentinel 99 means the scan found no eligible representation below its cutoff.

| Index in XX | Entire omission set and condition | Bound |
|---|---|---:|
| 0 | One name, both signs corrected from the same sum of two raws | 28 |
| 1 | Three related names after individual feasibility checks on the first two, before charging supply | 27 |
| 2 | Such a triple with supplies 2, 2, 3 in any order | 28 |
| 3 | One name supplied by two required live raw names of that suffix | 28 |
| 4 | Two distinct omissions $T,W$ with $A=T-W$, $T+A$ and either $2A$ or $2T$ live | 27 |
| 5 | One omission supplied from two raws, one a double of a library name | 28 |
| 6 | Two omissions with two-term supplies, and a related third library name also having a two-term supply | 26 |
| 7 | As in row 6, with the opposite short requirements and signs below | 27 |

The pair and triple loops first discard candidates with no three-term supply for either of the first two names. For row 0 enumerate the same sum $P$ for both $P+v$ and $P-v$. A zero correction is handled by the separate XIX live-double bound. Row 2 checks every choice of the three-term supply. Rows 3 and 4 check only fixed costs at most 27 and 26 respectively. Row 5 precomputes all allowed two-term supplies before combining with the remaining required names. Balanced radix 17 on doubled coefficient vectors is injective for the sums tested, including $2T$. The program also checks that no suffix requires both a name and its double.

Thus every score is at least 26. A 26 needs two omissions, and a 27 at least one, since the no-omission bound is 28. For two omissions a score of 26 cannot supply both signs of a name from a unique parent. For a raw component use XIX scan 3, for a two-term component scan 8, and for a direct match with live double scan 4. For a single omission at 27 the corresponding exclusions use the older single-parent and live-double bounds and XX row 0.

## Exhaustion

**Two roots.** Write $(A,v),(B,w),(A+B,v+w)$. On a given arm a score 26 followed by 26 is impossible. Each suffix must miss two names from a list of three. If the list has three distinct names there is a shared omission with a unique parent. A repeated name in this signed sum list leaves at most a name and its double, which cannot occur together in one suffix. This excludes $M=0$.

For $M=1$ some arm must have scores 26 and at most 27. If a root matches, its name is raw on both arms. At most two candidates remain, so the short suffix misses both and shares at least one unique parent with the long suffix. If the sum matches, the two other candidates have raw components and the matched sum has supply two. When the short suffix misses two and the long one misses only the third, their union is all three. The budget forces $\delta=1$ and both short scores to be 26. Each arm must miss the three distinct names across its two suffixes. The sum has a common name $T$ on both arms. Normalize its sign to plus, so $T=A+B=V+W$ where the roots are $(A,V),(B,W)$. Each arm must miss $T$ on the matching suffix. Missing it on the other one would require a live double, excluded at these scores. The remaining two candidates on each arm are raw on the opposite arm. All four root names are distinct from $T$ and the two pairs are disjoint, since each is missing on one arm.

Row 6 shows why a test of separate two-term representations is insufficient. Row 7 imposes the following further conditions on the arm missing $V,W,T$ across the two suffixes.

* If the sum matches the long suffix, the short one requires $V,W$ and, by the other arm's omissions, also $A,B$. Corrections must supply $A+V$ and $B+W$ up to sign.
* If the sum matches the short suffix, call that arm's other short omission $V$. The short suffix also requires at least one of $A,B$ by the opposite arm's second omission. The two corrections are $A-V,B+W$ up to sign, allowing the other pairing of roots.

Enumerate the two omitted short names with both relative signs. The third is determined by the relation. Try each required opposite root with both signs, compute its partner by subtraction from $T$, and include both correction dependencies. No case meets 26. This excludes the last possibility for $M=1$.

**Two credits.** If both roots match, at most the sum can be missing on each side. Both scores must be 27 with $\delta=0$, requiring both signs of that omission, already excluded. If a root and the sum match, absorb the sign of the first match so that its two components equal $A$. Write $T=A+W$ for the opposite sum component and $B$ for the remaining raw component on the arm being tested. The match implies $A+B=\pm T$. Either $B=W$, already live, or $B=-(T+A)$. In the latter case supplying a missing $W$ from the second root needs $2A$ or $2T$ up to sign. If $W$ coincides with $T$ up to sign, $A=0$ or $A=2T$. The former is forbidden and the latter forces $B=\pm T$ or $B=-3T$. The triple lies outside the library and the first case makes $T$ live.

Thus two distinct omissions at 26 would violate row 4. Both scores must again be 27 with equal tails. A single missing $W$ is excluded by row 5. If either suffix misses both candidates, it shares one with the other suffix. The shared name would require both signs at score 27. For $W$ this contradicts XIX scan 3 and for $T$ the live double contradicts XIX scan 4. If each misses only $T$, use the single-omission double bound.

**Three credits.** Both roots match and only the sum can be missing. Each score is at least 27. With equal tails at least one arm would have to supply both signs at 27. With different tails both short scores are 27 and $\delta=1$. The sum cannot be corrected on the short side by a live double. Thus it matches there. A sum of two nonzero matched roots can match only when their crossing signs agree with the sum's sign. Consequently both roots are also required on that short suffix. Row 3 excludes this case.

**One root with an update.** Up to signs and exchange of arms the gates are $(A,v),(B=A+h,v),(A+B,2v)$. Subtracting instead would give a zero component. One side can miss only $v,2v$, which never occur together on a suffix. Its scores are at least 27. The other side has the same 2, 2, 3 supply bounds with a signed sum relation as above. It cannot score 26 on both suffixes. There is at most one credit. Matching both of the first two would force $B=A$ or $B=-A$, forbidden by $h\ne0$ or the nonzero sum. Matching one of them and the last forces the other component to have magnitude $v$ or $3v$ up to sign. The former gives the same contradiction and the latter is outside the library. Thus the budget is at most 53 for the two short scores plus $\delta$, and equality would require two scores of 26 on the other side. This exhausts the extended model.
