Read a list of closed integer intervals and print them merged.

Input: the first line is n (0 <= n <= 100000). Each of the next n lines is two
integers `a b` with a <= b (values fit in 32-bit signed integers, may be negative).

Merge any two intervals that overlap OR are adjacent on the integers (e.g. [1,2]
and [3,4] merge into [1,4], because no integer lies between them; [1,2] and [4,5]
do not merge). Print the merged intervals sorted by start, one per line as `a b`.
If n is 0, print nothing.
