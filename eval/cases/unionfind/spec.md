Answer connectivity queries on N elements numbered 1 to N.

Input: the first line is N (1 <= N <= 200000). Each following non-empty line is
a command (tokens separated by single spaces; the operands are decimal integers
that fit in 64-bit signed integers):
- `U a b`: join the groups of a and b. Print nothing.
- `Q a b`: print `YES` if a and b are in the same group, else `NO`.
- `S a`: print the size of a's group.
- `C`: print the number of groups.

If an operand is not between 1 and N, print `ERR` for that command (a `U` with a
bad operand prints `ERR` and joins nothing) and continue. At most 300000
commands.
