Simulate a bank ledger. Read commands from stdin, one per line (ignore blank
lines), and print one result line per command, then a final total line.

Commands (names are non-empty tokens without spaces; AMT is an integer token):
  OPEN name             create account with balance 0
  DEPOSIT name AMT
  WITHDRAW name AMT
  TRANSFER from to AMT
  BALANCE name          print the balance as an integer

For each command print exactly one line, checking errors in this order:
- `ERR exists`        OPEN of an account that already exists
- `ERR unknown`       any named account does not exist (for TRANSFER, either one)
- `ERR self`          TRANSFER where from == to
- `ERR amount`        AMT is not a positive integer (zero or negative)
- `ERR insufficient`  WITHDRAW/TRANSFER of more than the source balance
- otherwise apply the change and print `OK` (BALANCE prints the number instead).
A failed command changes nothing. Balances never go negative.
After all commands print `TOTAL t` where t is the sum of all balances.
