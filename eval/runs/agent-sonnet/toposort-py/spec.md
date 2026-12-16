Order tasks so every task comes after the tasks it depends on.

Input: lines of the form `name: dep1 dep2 ...` (the dependency list may be empty;
ignore blank lines; a name may appear on several lines, and its dependencies are
the union). Names are tokens of letters, digits and underscores. A name that only
appears as a dependency is still a task.

Print every task once, one per line, in dependency order. When several tasks are
ready, print the lexicographically smallest one first (compare names by byte
value). If the dependencies contain a cycle (including a task depending on
itself), print only `CYCLE`. Empty input prints nothing.
