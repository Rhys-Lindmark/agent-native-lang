Convert between integers and Roman numerals (1 to 3999). Each non-blank input
line is one query; tokens are separated by single spaces. Print one line each:

- `toroman N`: N is a decimal integer with no sign and no leading zero. Print its
  Roman numeral, using the standard subtractive forms (4 = IV, 9 = IX, 40 = XL,
  90 = XC, 400 = CD, 900 = CM; 1994 = MCMXCIV).
- `fromroman S`: print the value of S, which must be the canonical numeral for
  some value in 1..3999, exactly as `toroman` would print it (uppercase only;
  `IIII`, `IC`, `VX`, `MMMM` and `xiv` are invalid).
- `add S T`: both canonical numerals; print the sum as a numeral.
Print `ERR` for anything invalid, including a result outside 1..3999 and any
other command.
