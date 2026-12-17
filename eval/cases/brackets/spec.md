Check bracket balance, one line at a time.

Each input line is one string of printable ASCII characters (spaces included).
Skip completely empty lines. The brackets are the pairs `()`, `[]`, `{}` and
`<>`; every other character is ignored. For each line print one result:

- `OK <d>` if every bracket is matched by the correct partner in proper nesting
  order; d is the maximum nesting depth (0 if the line has no brackets).
- `ERR <c>` otherwise, where c is a 1-based column:
  - scanning left to right, at the first closing bracket that does not match
    the most recent unclosed opener (or arrives with nothing open), c is that
    closing bracket's column;
  - if the scan ends with openers still unclosed, c is the column of the most
    recently opened one that is still unclosed.
