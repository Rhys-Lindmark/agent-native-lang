Run-length encode and decode strings of ASCII letters.

Each input line is `E <s>` or `D <s>`: a command letter, one space, then the rest
of the line (which may be empty). Skip completely empty lines.

- `E s`: s contains only letters A-Z/a-z (case-sensitive). Print the encoding:
  each maximal run of one character becomes `<count><char>`, e.g. `aaab` -> `3a1b`,
  `zzzzzzzzzzzz` -> `12z`. The empty string encodes to an empty line.
- `D s`: decode an encoding back to the string. A valid encoding is a sequence of
  zero or more `<count><letter>` pairs where count is a decimal integer >= 1 with no
  leading zeros (it may have several digits). Adjacent pairs may repeat a letter
  (`2a2a` decodes to `aaaa`). If s is not valid, print `ERR`.
