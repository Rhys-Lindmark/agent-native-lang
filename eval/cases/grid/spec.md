Find the shortest path through a grid maze.

Input: the first line is `R C`: two decimal integers, 1 <= R, C <= 300,
separated by one space (this line is always well-formed). Then come R lines, the
rows of the grid, each meant to be exactly C characters from `.` (open), `#`
(wall), `S` (start) and `E` (end). The last line may lack its newline; ignore
anything after the R-th row.

If any of the R rows is missing, has a length other than C, or contains a
character outside `.#SE`, or the grid does not have exactly one `S` and exactly
one `E`, print `ERR`.

Otherwise print the minimum number of moves from S to E, where a move goes one
cell up, down, left or right onto any non-wall cell (S and E are open), or `-1`
if E cannot be reached.
