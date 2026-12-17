Read one JSON document (RFC 8259) from all of stdin and print it in canonical form.

Parsing rules: the whole input must be exactly one JSON value, optionally surrounded
by whitespace (space, tab, CR, LF). Anything else (trailing commas, leading zeros
like `01`, `1.` or `.5`, unknown escapes, raw control characters inside strings,
trailing garbage, empty input) is invalid: print `ERR`.
If an object repeats a key, the last value wins.

Output rules:
- Objects: `{`, newline, one member per line as `"key": value`, members separated by
  `,` at the end of the line, then `}` on its own line. Keys are sorted by comparing
  their UTF-16 code units (like JavaScript's default sort). Indent nested levels by
  two spaces per level. An empty object prints `{}`.
- Arrays: same layout with one element per line, in input order. Empty prints `[]`.
- Numbers: print the number's text exactly as it appeared in the input (so `1.50`,
  `1e5` and `-0` print unchanged).
- `true`, `false`, `null` print as is.
- Strings: decode escapes (including \uXXXX and surrogate pairs), then re-encode:
  `"` -> `\"`, `\` -> `\\`, newline -> `\n`, tab -> `\t`, CR -> `\r`; any other
  character below U+0020, and any unpaired surrogate, becomes `\u` plus 4 lowercase
  hex digits. Every other character (including `/` and non-ASCII) is printed as
  itself in UTF-8.
End the output with a newline.
