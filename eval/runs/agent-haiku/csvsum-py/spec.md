Sum a numeric CSV column grouped by another column.

Input: the first line is `G V`: the names of the group column and the value
column, separated by one space. The rest of stdin is CSV text:
- Records end with a newline (`\n`); the last record may lack it. A record that
  is a single empty field (an empty line) is skipped.
- Fields are separated by commas. A field may be quoted with `"`: inside quotes,
  commas and newlines are literal and `""` stands for one `"`. A quoted field
  must start at the beginning of the field and the closing quote must be
  followed by a comma, a newline or the end of input. A `"` inside an unquoted
  field, or a quote that is never closed, is invalid.
- The first record is the header. Header names must be distinct and must
  include G and V.
- Every other record must have as many fields as the header, and its V field must
  be an integer (optional `-`, then digits).

Print one line per distinct group value: the group value, a tab, and the sum of
V for that group. Order lines by group value in ascending byte order. Print
nothing if there are no data records. If anything is invalid, print only `ERR`.
