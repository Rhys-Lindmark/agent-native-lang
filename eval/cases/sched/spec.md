Simulate a priority scheduler. Read commands, one per line (skip empty lines;
tokens separated by single spaces; always well-formed; at most 20000 commands),
and print one line per command.

- `ADD name p`: add a waiting task named name with priority p (an integer,
  |p| <= 10^9). Print `OK`, or `ERR` if a task with that name is already waiting.
- `RUN`: remove the waiting task with the highest priority and print its name;
  among equal priorities the one that became eligible earliest wins (see BOOST).
  Print `IDLE` if nothing is waiting.
- `PEEK`: print the name RUN would remove, without removing it, or `IDLE`.
- `BOOST name d`: add d (an integer, |d| <= 2*10^9) to a waiting task's
  priority. The task then counts as eligible now, i.e. after every task already
  waiting, for ties. Print `OK`, or `ERR` if no task with that name is waiting.
- `COUNT`: print the number of waiting tasks.

Priorities can grow well beyond 32-bit range through repeated BOOSTs. A name
that has been RUN may be ADDed again.
