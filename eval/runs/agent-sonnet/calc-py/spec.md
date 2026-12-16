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

Print the value of each line. If a division or remainder by zero happens, print
`ERR div0`. If the line does not match the grammar, print `ERR parse`. (Evaluate
left to right; a line that fails to parse prints `ERR parse` even if it would
also divide by zero.)
