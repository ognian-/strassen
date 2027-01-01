# When the charged address and the marked output differ

[Ten observations](campaign62_observations.md) · [Code](sixtytwo/observations_tables.py) · [Policies and all Walsh readings](../artifacts/campaign62/observations_tables.json)

## Only the exceptional double packet needs to split

Use the [LXI installation](campaign61_observations_maps.md#the-singleton-blocks-may-occupy-any-five-positions). For the two test rows $(1,21),(3,39)$ the starting supports are both 46. **44 and 37 simultaneously** are attained with just packet 9 split into two halves. The other ten double packets occupy whole blocks. Vertical pairs of the two-sheet layout stay intact. All 42 residue XORs, the high degree and all 336 sign checks pass. This construction attacks only these two phase obstacles. The five other listed adversarial phases finish at 70, 65, 52, 67, 70. There are just 54 strict drops overall. Directed and cyclic work are 2,476 and 304.

Here is a way to design the exception. For addresses $y<64$ prescribe the sign on the first row at that address. The sign on the vertical mate is opposite below 24 and equal above. At 24 through 63 use $(-1)^y$. At 0 through 23 use the three groups
```
 + + - - - - - -
 + - - + - + + -
 + - - + - + + -
```
For the second row keep the first two positions in each eight-place group below 24, and everything at or above 36. Reverse the remaining signs. The first 24 positions contribute the vertical difference channel. The last forty contribute the sum. In the first row the latter is a character on one whole half plus eight additional positions, while the second changes the character on three four-place blocks. Repeated signed eight-tuples in the other channel allow its parity to change on just one pair of positions.

Take the original vertical pairs from LXI. Assign the exceptional four to 0,1,8,9 and orient them as prescribed. Match other opposite-sign pairs to the remaining low positions and all equal-sign pairs to the high positions in the order of the old lower endpoints, keeping the sign pair requested at both addresses. Each ordinary packet needs two signs of each kind and occupies exactly one four-block. The exceptional packet contributes an odd negative count at the lower sheet, and its four addresses XOR to zero. This supplies a direct way to check the residue rule. The permutation and Fourier responses in the archive give the remaining checks. Under these *specified sign fields* an intact exceptional packet cannot work. It needs four opposite-vertical positions where both rows agree, but those six positions contain no whole block. This last necessity is conditional. The previous impossibility for a pair in the affine frame and the previous seven-phase obstruction across all frame types have different hypotheses.

## Fifteen charged addresses can use a 75-bit rule

Keep the [old thirteen programs](campaign61_observations_maps.md), alphabet thresholds, all eight banks, one arbitrary substitution, no repeated ordinal and exact lifts modulo 858. The obvious address list costs 150 bits. A universal fixed-width encoding for any support of size fifteen with five entries charged two uses **118 bits**. This is optimal over that whole class since there are $\binom{858}{15}\binom{15}{5}$ tables. Rank each subset in colex order by $\sum_{i=1}^k\binom{z_i}{i}$ for increasing zero-based positions. Decode by subtracting the greatest possible binomial in descending order of $i$. The two ranks are one mixed-radix integer.

For fixed clients and tariffs reuse the [eight compulsory residue groups](campaign61_observations_maps.md#count-charged-residues-before-deciding-which-sheet) as decoder data. Select the required number of smallest occupied residues in each group in their stated order. Charge 3,200 possible selections. For each of these ten first addresses supply the occupied sheet, taking the smaller lift if both occur. Store the five remaining physical exceptions as one subset of the 848 unused positions. Finally give the five two-valued positions among the sorted fifteen. Thus
$$
 \left\lceil\log_2\left(3200\cdot2^{10}\binom{848}{5}\binom{15}{5}\right)\right\rceil=75.
$$
The stored numeral for the previous optimum is 18978642918224753411063. This conditional bill charges the sheet choices, exceptions and labels, assuming the fixed tariff groups already available. If transmitting an independent installation use the 118-bit rule. Neither tariff prices decoding operations or the controller, and 75 is an upper bound.

Both decodings give the same physical table. The verifier applies it to every used path's eight raw endpoints and recursively replays every legal answer, including every replacement at every eligible date. A control on the 3,003 assignments of the five labels 2 to the fixed support finds **112** preserving every used ternary partition up to a row permutation of replies. For example $10,108,135,233,293$ works with reply relabelling. The other 2,891 change some partition. That test makes no statement about a redesigned policy. The distinction matters because a price for preserving report partitions can be below the price of an address-by-address reproduction.
