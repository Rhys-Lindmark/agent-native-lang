package main

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read first line: R C
	var R, C int
	_, err := fmt.Fscanf(reader, "%d %d\n", &R, &C)
	if err != nil {
		fmt.Println("ERR")
		os.Exit(0)
	}

	if R < 1 || R > 300 || C < 1 || C > 300 {
		fmt.Println("ERR")
		os.Exit(0)
	}

	grid := make([][]byte, R)
	startRow, startCol := -1, -1
	endRow, endCol := -1, -1
	countS, countE := 0, 0

	for i := 0; i < R; i++ {
		line, err := reader.ReadString('\n')
		if err != nil && line == "" {
			// Missing row
			fmt.Println("ERR")
			os.Exit(0)
		}
		// Remove trailing newline/carriage return if present
		if len(line) > 0 && line[len(line)-1] == '\n' {
			line = line[:len(line)-1]
		}
		if len(line) > 0 && line[len(line)-1] == '\r' {
			line = line[:len(line)-1]
		}

		if len(line) != C {
			fmt.Println("ERR")
			os.Exit(0)
		}

		row := make([]byte, C)
		for j := 0; j < C; j++ {
			ch := line[j]
			if ch != '.' && ch != '#' && ch != 'S' && ch != 'E' {
				fmt.Println("ERR")
				os.Exit(0)
			}
			row[j] = ch
			if ch == 'S' {
				countS++
				startRow, startCol = i, j
			} else if ch == 'E' {
				countE++
				endRow, endCol = i, j
			}
		}
		grid[i] = row
	}

	if countS != 1 || countE != 1 {
		fmt.Println("ERR")
		os.Exit(0)
	}

	// BFS from S to E
	dist := make([][]int, R)
	for i := 0; i < R; i++ {
		dist[i] = make([]int, C)
		for j := 0; j < C; j++ {
			dist[i][j] = -1
		}
	}

	type point struct {
		r, c int
	}

	queue := make([]point, 0)
	queue = append(queue, point{startRow, startCol})
	dist[startRow][startCol] = 0

	dirs := [4][2]int{{-1, 0}, {1, 0}, {0, -1}, {0, 1}}

	found := false
	for len(queue) > 0 {
		cur := queue[0]
		queue = queue[1:]

		if cur.r == endRow && cur.c == endCol {
			found = true
			break
		}

		for _, d := range dirs {
			nr, nc := cur.r+d[0], cur.c+d[1]
			if nr >= 0 && nr < R && nc >= 0 && nc < C {
				if grid[nr][nc] != '#' && dist[nr][nc] == -1 {
					dist[nr][nc] = dist[cur.r][cur.c] + 1
					queue = append(queue, point{nr, nc})
				}
			}
		}
	}

	if found {
		fmt.Println(dist[endRow][endCol])
	} else {
		fmt.Println(-1)
	}

	os.Exit(0)
}
