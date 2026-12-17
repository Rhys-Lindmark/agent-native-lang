Shortest paths with path counts in a weighted directed graph.

Input (whitespace-separated integers, always well-formed): `N M`, then M edges
`u v w` (a directed edge from u to v of weight w; 1 <= u, v <= N; 1 <= w <=
1000000000; there may be parallel edges and self-loops), then `Q`, then Q
queries `s t`. N is at most 3000, M at most 10000, Q at most 10.

For each query print one line: the length of the shortest path from s to t and
the number of distinct shortest paths from s to t modulo 1000000007, separated by
a space. Paths are sequences of edges, so parallel edges give different paths.
The path from s to itself with no edges has length 0 (count 1). If t is not
reachable from s, print `-1 0`.
