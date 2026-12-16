Read integers, one per line (ignore blank lines). Each integer x satisfies
|x| <= 10^18; there are at most 100000 of them.

Print two lines:
1. the exact sum of all the integers;
2. the maximum prefix sum, where the empty prefix counts (so this is never less
   than 0): max over k >= 0 of x1 + ... + xk.
Empty input prints `0` and `0`. The sums must be exact (they can exceed 64 bits).
