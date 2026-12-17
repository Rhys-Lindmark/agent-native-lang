Parse an INI-style config, then answer queries about it.

Input: config lines, then optionally a line that is exactly `---`, then query
lines. Without a `---` line every line is config and nothing is printed unless
the config is invalid.

Config lines (whitespace means spaces and tabs; "trim" removes it from both ends):
- a line that is empty or only whitespace: skip;
- a comment: after leading whitespace, the first character is `;` or `#`: skip;
- a section header: the trimmed line is `[name]`; the name inside the brackets is
  also trimmed;
- an entry: the trimmed line contains `=`; the key is the text before the first
  `=`, trimmed; the value is the text after it, trimmed (it may be empty and may
  contain more `=` characters).

Names (section names and keys) must be one or more characters from A-Z, a-z,
0-9, `_`, `.` and `-`. The config is invalid at the first line that is none of
the above, has an invalid name, or is an entry before any section header.
Then print only `ERR <n>` (n = 1-based line number of that line, counting every
input line) and nothing else.

A section header that repeats an earlier one continues the same section. A key
that repeats in a section replaces the earlier value.

Each query line is one of (always well-formed, tokens separated by one space):
- `GET <section> <key>`: print the value, or `MISSING` if there is no such
  section or key (print an empty line for an empty value);
- `KEYS <section>`: print the section's keys sorted by byte value, separated by
  single spaces, or `MISSING` if there is no such section; a section with no
  keys prints `(none)`.
