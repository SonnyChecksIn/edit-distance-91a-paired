# 91a | repeated sweeps and separate prices by history

**Verified on full width-eight table (`hot.log`).** Full replay on reconstructed `eq7m.cols` (`448,333,724` oriented width-seven states, `224,178,553` swap orbits) certified the strict lower bound $C_{91} > 0.282376637973863390^*$. See `README.md` for summary and replay commands.

From this folder on little-endian Linux with Python 3.11+, g++ C++20 and OpenMP, use a writable disk-backed working directory. For the hot run allow 50 GiB of available RAM and 23 GiB of extra disk. Release the memory from earlier jobs first. The input table is read only. There is no seed decoding, group graph or download.

```sh
python3 -BISOWerror pricing_test.py /path/to/supplement
OMP_NUM_THREADS=4 python3 -BISOWerror replay.py /path/to/supplement small
OMP_NUM_THREADS=24 python3 -BISOWerror replay.py /path/to/supplement hot /path/to/eq7m.cols > hot.log
```

Require a zero exit status and the final PASS hot line. Preserve the entire log. It records the updated witness digest, exact multipliers, base price x, threshold and both checks. The scratch witness is deleted on exit. The default is eight sweeps. Setting SWEEPS to a different integer from 1 to 64 generates a different experiment. To reuse a sorted rect.cpp key file, append its path to the hot command before the output redirection. Its SHA-256 must be d79332636cee7b027bd5180f3b6ae7e7fa64f767b199b4740ec618b8736b6ac6. The independent checker rebuilds its own footprint. The input SHA-256 for eq7m.cols is 6e5d6ba2b99378d0a861e69c7719a45eb698515a06c02f557e7e0acad10ad15f.

## Signed updates

Use the five-column test cited in SOURCES.md. Set D=2^60, B=10^7, G=10^16. Use x=1057204333903123/10^15 for the large case and the original x for the fixture. Keep the input t and Walsh factors. At every extension weight x p t^g / 2, round outward at denominator D according to the sign of the child. Thus even a term involving a negative entry is bounded above.

Initially scale the old signed columns by B. For each exchanged pair of rows i,j and column e let r_i(e) denote D times the entry minus its outgoing upper charge computed using the reverse arm. Digits 2 and 5 use the same entry and the smaller residual prevails. Each sweep subtracts from f_i(e) the integer

    floor(2 max(0, min(r_i(e)+min_d r_j(d), D(f_i(e)+min_d f_j(d)−B))) / (5D)).

All reads use the preceding table. The implementation fuses the initial multiplication into the first sweep. The two decrements in a pair spend at most four fifths of a positive residual and of its excess mass above B. Decreasing signed children cannot increase the exact charge. Every final check treats the columns as arbitrary signed integers.

First seek a common increase in x. With updated maximum magnitude M, combined mass H and residual R, use the smallest nonnegative allowance

    max(0, floor((R−12M−1)/ceil(HD/G)))

over all pairs, capped at 10^10. A cheap test with the smallest residual and largest mass skips combinations that cannot lower this cap. Multiply x by one plus this allowance over G. The common change only proposes a price. A new exact scan at that price must pass.

## Allocating remaining slack

Fold each w-bit history with its complement, preserving the order of its bits. Let h,k be the two folded histories. In the next scan let Q be the integer upper charge in direction h for a fixed column, and Z the smallest combined residual over the opposite columns minus 4M+1. The multiplier for this direction will be 1+u_h/G, shared by both next-letter choices. Compute an ordered allowance A_hk by minimizing the following contributions over the relevant rows, capped at 2·10^12.

- If Z is negative, use zero.
- Otherwise if Q is positive, use floor(Z/ceil(Q/G)).
- Otherwise there is no increase to pay for in this direction.

Impose 0≤u_h≤A_hk and u_h/A_hk+u_k/A_kh≤1 for all pairs. A zero denominator forces its numerator to zero and contributes zero. In particular a diagonal allowance is shared twice. For any fixed pair of columns these constraints spend at most the combined residual minus 4M+1 when this reserve is available. Four outward products can lose at most 4M upon repricing. If the reserve is unavailable, both associated multipliers remain unchanged for that pair. Taking maxima over the choices of a carry is compatible with positive scaling of an entire direction. Regardless of the estimates the verifier computes all final gaps afresh.

Begin at half the smallest outgoing allowance for each history, rounded down. Raise each coordinate as far as the constraints permit, using all cyclic orders and both traversal directions. Retain the feasible vector of greatest product of G+u_h. The search is deterministic and does not assume optimality. The fixture log records how this improves on equal splitting.

## Passing to the edit-distance constant

Apply the signed layer argument from the cited work with the fresh price multiplied by the folded history factor. The local inequality and mass conditions on the two flows are unchanged in form. At a prefix pair the common positive weight is t raised to the padded distance times the accumulated one-word prices. The sum of its two signed flows dominates its expectation. Summing the local comparison over one layer leaves only the two axis terms. The boundary check uses x t times the largest history multiplier and the product of the largest choices of the Walsh factors, strictly below one. Axis weights thus decay geometrically and the expected weight at equal lengths is uniformly bounded. Common padding affects the limiting quotient by at most a bounded startup cost.

After startup the folded history is uniform over m=2^(w−1) choices on each arm. Each Walsh factor has mean log zero since its mask contains the new fair bit. The additional log price has mean m^(-1) sum_h log(1+u_h/G), even with overlapping histories. Jensen and log t<0 give the lower quotient

    2 (log x + (1/m) sum_h log(1+u_h/G)) / log(1/t).

The driver brackets this quotient with rational atanh intervals. It independently proves the strict comparison to p/q via

    (x^m product_h(1+u_h/G))^(2q) t^(m p) > 1

by splitting exponent pairs and rounding each intermediate product downward at scale 10^55. It requires the threshold to exceed the specified target before reporting a result.

## Checks and sizes

The first checker reduces the previous digit to k=e mod 3. For the matching letter the shifted carry is k. For the other letter it is k or min(2,k+1), as follows directly from the one-cell minimum. The second checker tries all seven adjacent slope pairs and keeps all six digits. The driver patches the pinned direct5.cpp only to widen the entries and byte count, allow precision 60 and check the entry range. Two different coefficient generators must agree. Both graph checks must give identical coverage, minimum mass and strictly positive minimum gap. The fixture also rejects zero and corrupted columns.

Input entries are int32. Subsequent entries must have magnitude below 2^56. The initial scaled inputs meet that bound. Every coefficient is at most 2D. The largest sum of four charges and two mass products is less than 2^120. The capped correction is at most the mass times D before the factor of two. Signed 128 bits suffice throughout. The two long tables, sorted keys, bitmap and ranks use about 47 GB combined at width seven, in decimal units.

## Fixture and rejection

At the default eight sweeps the equal allocation in small.log is [51,14922515,31461486,36389309]. The pair constraints allow raising the last entry to 60872800 with the other three unchanged. Both final checkers pass at 0.276400239382203844. At 24 sweeps the candidate quotient floor was only 0.276400193981313832. The driver rejected it at the threshold test before the final graph checks. The partial log is under experiments. More sweeps can worsen the bottleneck. Neither small number is presented as a new catalogue result.
