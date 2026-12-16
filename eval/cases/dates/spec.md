Calendar arithmetic on the proleptic Gregorian calendar (the Gregorian leap-year
rules applied to all years, with no 1582 gap), for dates 0001-01-01 to 9999-12-31.

Each non-blank input line is one query; print one line per query:
- `D + N`   D is a date, N an integer (may be negative). Print the date N days
            after D as YYYY-MM-DD.
- `D1 - D2` print the number of days from D2 to D1 (D1 minus D2; may be negative).
- `weekday D` print the English weekday name of D (`Monday` ... `Sunday`).
Dates are written exactly as YYYY-MM-DD (4-digit year, 2-digit month and day) and
must exist (e.g. 2023-02-29 does not). Tokens are separated by single spaces.
Print `ERR` for any malformed line, invalid date, or result outside the range.
