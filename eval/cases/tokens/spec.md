Tokenize lines of a tiny language. Each input line is tokenized on its own;
skip lines that are empty or contain only spaces and tabs.

Tokens, scanned left to right (spaces and tabs between tokens are skipped):
- ID: an ASCII letter (A-Z, a-z) or `_`, then any ASCII letters, digits (0-9)
  and `_`.
- INT: one or more digits 0-9. If the digits are immediately followed by an
  ASCII letter or `_`, that is an error at the first digit's column.
- STR: `"`, then characters up to the closing `"`. Inside, a backslash must be
  followed by one of `"`, `\`, `n` or `t` (an escape); any other character after
  a backslash is an error at the backslash's column. A missing closing quote is
  an error at the opening quote's column.
- OP: the longest match among `==` `!=` `<=` `>=` `&&` `||` and the single
  characters `+ - * / < > = ! ( ) { } ;`.
- Any other character is an error at its column.

Columns are 1-based. For each line print either the tokens as `KIND:text`
separated by single spaces, where text is the token's exact source text (for
STR including its quotes and escapes as written), or `ERR <column>` for the
first error on the line.
