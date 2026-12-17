Interpret a small stack-machine program read from stdin. Values are integers of
unbounded size.

Lexing: on each line, `#` starts a comment to end of line; strip surrounding
whitespace; skip empty lines. A line `name:` (name = letter or underscore, then
letters, digits, underscores) defines a label pointing at the next instruction.
Every other line is an instruction: an opcode and its operands separated by spaces.

Instructions (a = second from top, b = top; "pop" removes):
  push N   push integer N (decimal, optional leading `-`)
  add sub mul       pop b, a; push a+b / a-b / a*b
  div mod           pop b, a; quotient truncated toward zero / remainder with the
                    sign of a (so (a div b)*b + (a mod b) = a)
  lt eq             pop b, a; push 1 if a<b / a==b else 0
  dup               push a copy of the top      swap   exchange the top two
  over              push a copy of the second   drop   pop and discard
  print             pop and print the value on its own line
  jmp L             jump to label L
  jz L              pop; jump to L if the value is 0
  call L            push the return position on a separate call stack, jump to L
  ret               pop the call stack and jump there
  halt              stop
Execution starts at the first instruction and stops after the last one or at halt.

Errors. Before running, validate the whole program; on the first problem print
only that error (checked in this order for the whole program):
  `ERR duplicate label` (a label defined twice), then, scanning instructions in
  order, `ERR bad instruction` (unknown opcode, wrong operand count, or push operand
  not an integer) or `ERR unknown label` (jmp/jz/call to an undefined label).
At run time, print the output so far, then one error line, and stop:
  `ERR stack underflow` (an instruction needs more values than the stack holds),
  `ERR division by zero`, `ERR return without call`, `ERR call depth` (a call when
  the call stack already holds 1000 entries), `ERR step limit` (about to execute
  the 100001st instruction).
