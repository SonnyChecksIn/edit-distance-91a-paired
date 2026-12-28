# 91a sources and replay

- [91a catalogue](https://github.com/teorth/optimizationproblems/blob/main/constants/91a.md), Git blob 1969f0ab8f2042f7f7f85ddff3c5a784f332c6da.
- Xu, [Signed potentials and five-column certificates for random binary edit distance](https://github.com/kryptonite309/binary-edit-distance-squares/tree/d368ddff0670bd3ec87234eb0b68da980884bcd4/width-eight). In paper/ see mass.tex for the signed layer criterion, numbers.tex for the direct minimum and coefficient range, and pricing.tex for the relative minimum. The numerical inputs are quoted computational results. [Upstream Lean source](https://github.com/kryptonite309/binary-edit-distance-squares/tree/d368ddff0670bd3ec87234eb0b68da980884bcd4/width-eight/lean) includes proof/Finish91.lean and large/R8Data.lean and R8Final.lean.
- rad7m.json is the price file in the [v2.0 numerical supplement](https://github.com/kryptonite309/binary-edit-distance-squares/releases/download/v2.0/Xu-supplement-rad7m.zip). The ZIP has SHA-256 b732e2dce5c3c2723e5b940979aa52cb2498caa7cbe8d93443059a2322b8064f.

The driver pins the original rect.cpp, direct5.cpp, price JSON and input columns separately. It compiles temporary copies and never writes into the supplement. The starting price in the hot run is a search reference. No large table result from another computation is needed as a premise beyond supplying the identified bytes.
