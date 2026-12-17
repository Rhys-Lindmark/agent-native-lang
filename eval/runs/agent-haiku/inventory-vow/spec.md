Track warehouse stock with order reservations. Read commands from stdin, one
per line (skip blank lines; tokens are separated by spaces), and print exactly
one line per command.

  ADD sku Q            add Q units of sku to stock (creates the sku if new)
  RESERVE order sku Q  reserve Q units of sku for a new order
  SHIP order           ship a reserved order: its units leave stock
  CANCEL order         cancel a reserved order: its units become available again
  STOCK sku            print `A R`: A = available units (stock minus units held by
                       reserved orders), R = units held by reserved orders

Q must be a positive integer written without a leading zero or sign (`5`, not
`05`, `+5`, `0` or `-1`). An order id can be used only once: a cancelled or
shipped order keeps its id.

Results, checked in this order:
- wrong number of tokens or unknown command: `ERR bad command`
- ADD with a bad Q: `ERR qty`
- RESERVE: `ERR order exists` (id already used), then `ERR qty`, then
  `ERR unknown sku` (never added), then `ERR insufficient` (Q > available)
- SHIP/CANCEL: `ERR unknown order`, then `ERR not reserved` (already shipped or
  cancelled)
- STOCK of a sku never added: `ERR unknown sku`
- otherwise `OK` (STOCK prints `A R`).
