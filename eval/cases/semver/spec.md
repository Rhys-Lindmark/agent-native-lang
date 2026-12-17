Sort Semantic Versions. Each input line is one candidate version; empty lines
are skipped. A line is valid if it is exactly (no other characters, no spaces):

    MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]

- MAJOR, MINOR and PATCH are decimal integers with no leading zero (`0` itself
  is fine). They can have up to 30 digits.
- PRERELEASE is one or more identifiers separated by `.`. Each identifier is a
  non-empty run of `[0-9A-Za-z-]`; an identifier made only of digits must not
  have a leading zero (`0` is fine, `01` is invalid).
- BUILD is one or more identifiers separated by `.`, each a non-empty run of
  `[0-9A-Za-z-]` (leading zeros allowed).

Precedence: compare MAJOR, MINOR, PATCH numerically. If they are equal, a version
with a PRERELEASE is lower than one without. Two PRERELEASEs compare identifier by
identifier from the left: numeric identifiers compare numerically, other
identifiers compare by ASCII order, a numeric identifier is lower than a
non-numeric one, and if all shared identifiers are equal the one with fewer
identifiers is lower. BUILD is ignored for precedence.

Print the valid lines, exactly as written, from lowest to highest precedence.
Lines with equal precedence keep their input order. Then print `invalid K`,
where K is the number of invalid lines.
