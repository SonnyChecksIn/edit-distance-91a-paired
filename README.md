# Binary Edit Distance Lower Bound ($C_{91} > 0.282376637973863390$)

Sonny (`GoCheckYourself.org`) · 28 December 2026 · Unrefereed

A strict lower bound on the limiting expected normalized edit distance $C_{91}$ between two independent uniformly random binary strings:

$$
C_{91} > \frac{282376637973863390}{10^{18}} = 0.282376637973863390^*
$$

This improves on Jiarui Xu's width-eight five-column bound `[Xu2026-91a-five]` ($> 1317/4664 \approx 0.2823756432^*$) by $> 9.9473 \times 10^{-7}$, and improves on `[Son2026-91a-rescaled]` (`0.282375788950381617*`) by $> 8.4902 \times 10^{-7}$.

Starting from Xu's deterministically reconstructed `eq7m.cols` (`448,333,724` oriented width-seven states, `224,178,553` swap orbits, `8,966,674,480` bytes, SHA-256 `6e5d6ba2b99378d0a861e69c7719a45eb698515a06c02f557e7e0acad10ad15f`), `edges.cpp` runs 8 signed deterministic integer residual sweeps at denominator $D = 2^{60}$ and scale $B = 10^7$, producing `update.i64` (SHA-256 `c372f9228c06d51f31c1d948ed2808378551d0c1d88897b09813b865336f707a`), applies a common `x` increase (`+1609734985/10^{16}`) to

$$
x = \frac{2114409008170006515495738771631}{2000000000000000000000000000000},
$$

and allocates remaining slack across 64 folded-history multipliers $u_0, \ldots, u_{63} \in [257, 645398563]/10^{16}$ satisfying all $64 \times 64$ ordered-pair cap inequalities $u_i/A_{ij} + u_j/A_{ji} \le 1$ (full vector recorded in [hot.log](hot.log), boundary convergence $\approx 0.753692 < 1$, fixed $t = 67435405624044/10^{14}$ and 32 Walsh factors from `rad7m.json`).

Two independent C++20 128-bit integer checkers (`edges.cpp` and a widened copy of Xu's pinned `direct5.cpp` verifying all seven admissible slope pairs) agree identically on all `448,333,724` rows, `224,178,553` orbits, `min_H = 10001614`, and strictly positive gap `76888976311495290 / 2^60` (tightest orbit `(167508, 279932)`, digits `(3, 4)`). Independent 256-bit `atanh` brackets the quotient in `[28237663797386339098/1e20, 28237663797386339099/1e20]`. See [PROOF.md](PROOF.md), [hot.log](hot.log), [pricing.log](pricing.log), and [small.log](small.log). Marked `*` pending independent third-party replay.

## Verification and replay

Requirements: little-endian 64-bit Linux, Python 3.11+, `g++` (C++20 with `__int128_t` and OpenMP), `~50 GiB` available RAM, and `~23 GiB` free disk beyond `eq7m.cols`. Extract Xu's pinned [`Xu-supplement-rad7m.zip`](https://github.com/kryptonite309/binary-edit-distance-squares/releases/download/v2.0/Xu-supplement-rad7m.zip) (SHA-256 `b732e2dce5c3c2723e5b940979aa52cb2498caa7cbe8d93443059a2322b8064f`) and reconstruct `eq7m.cols` via its `verify-eight.sh`.

```sh
# 1. Verify digests, synthetic pricing test, and width-4 fixture (+ zero/corruption controls)
sha256sum --strict -c SHA256SUMS.txt
python3 -B -I -S -O -W error pricing_test.py /path/to/supplement
OMP_NUM_THREADS=4 python3 -B -I -S -O -W error replay.py /path/to/supplement small

# 2. Full width-8 replay on eq7m.cols (~14:16 wall, ~38.0 GiB peak RSS at 24 threads)
OMP_NUM_THREADS=24 python3 -B -I -S -O -W error replay.py /path/to/supplement hot /path/to/eq7m.cols /path/to/keys
```

(The optional trailing `/path/to/keys` reuses `rect.cpp`'s sorted key file, SHA-256 `d79332636cee7b027bd5180f3b6ae7e7fa64f767b199b4740ec618b8736b6ac6`.)

## Provenance and disclosures

Credits and pinned SHAs are listed in [SOURCES.md](SOURCES.md). Prepared using the GCY Standard AI-enabled workflow under Sonny's direction (GoCheckYourself.org); Sonny reviewed the claims, references, checksums, and verification outputs and takes responsibility for the submission.
