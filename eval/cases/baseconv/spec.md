Convert non-negative integers between bases. Each non-empty input line is
`F T D` (tokens separated by single spaces): convert D from base F to base T.

- F and T must each be a decimal integer from 2 to 36 written without sign or
  leading zeros; otherwise print `ERR`.
- D must be one or more digits valid in base F, using `0`-`9` then letters for
  10-35 (letters in either case; `a` and `A` both mean 10). Leading zeros are
  allowed. Otherwise print `ERR`.
- If the value of D is 2^64 or more, print `OVERFLOW`.
- Otherwise print the value in base T using `0`-`9` and lowercase letters, with
  no leading zeros (zero prints `0`).

Check F and T before D. If any digit of D is invalid, print `ERR` even if the
value would be 2^64 or more. A line that does not have exactly three tokens
prints `ERR`.
