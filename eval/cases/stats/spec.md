Read integers, one per line, and print summary statistics.

A line is either empty (skip it) or exactly an optional `-` followed by one or
more decimal digits (leading zeros are allowed), with no spaces or other
characters, whose value v satisfies -1000000000 <= v <= 1000000000. The last
line may lack its newline. At most 100000 lines.

If any line is invalid (anything else, including a line of only spaces, `+5`,
`1.0`, or a value out of range however many digits it has), print only
`ERR <n>`, where n is the 1-based number of the first invalid line, counting
every line including empty ones.

Otherwise, if there are no integers, print `EMPTY`. Otherwise print four lines:
  sum <s>
  min <a> max <b>
  median <m>          the lower median: sort ascending, take the element at
                      0-based index (count - 1) / 2 (integer division)
  mean <p>/<q>        the exact mean as a reduced fraction, q >= 1; the sign
                      goes on p (e.g. `-3/2`, `5/1`, `0/1`)
