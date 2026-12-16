Evaluate integer arithmetic expressions, one per line (ignore blank lines).

Grammar (spaces may appear between tokens):
  expr   := term (('+' | '-') term)*
  term   := unary (('*' | '/' | '%') unary)*
  unary  := '-' unary | atom
  atom   := non-negative decimal integer | '(' expr ')'
Operators of equal precedence are left-associative.

`/` is integer division that truncates toward zero (so -7/2 = -3 and 7/-2 = -3).
`%` is the remainder with the sign of the left operand (so -7%3 = -1, 7%-3 = 1),
so that (a/b)*b + a%b == a. Results are exact integers of any size (no overflow).

Print the value of each line. If the line does not match the grammar, print
`ERR parse`. Otherwise, if evaluating it divides or takes a remainder by zero,
print `ERR div0`. Check the whole line's syntax before evaluating anything: `1/0+`
prints `ERR parse`, not `ERR div0`.
