package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)

	// Read first line: R C
	line, err := reader.ReadString('\n')
	if err != nil && line == "" {
		fmt.Println("ERR")
		return
	}
	line = strings.TrimSpace(line)
	parts := strings.Fields(line)
	if len(parts) != 2 {
		fmt.Println("ERR")
		return
	}
	R, err1 := strconv.Atoi(parts[0])
	C, err2 := strconv.Atoi(parts[1])
	if err1 != nil || err2 != nil || R < 1 || C > 300 || C < 1 || R > 300 {
		fmt.Println("ERR")
		return
	}

	grid := make([][]byte, R)
	startR, startC := -1, -1
	endR, endC := -1, -1
	countS, countE := 0, 0

	for i := 0; i < R; i++ {
		rowLine, err := reader.ReadString('\n')
		if err != nil && rowLine == "" {
			// Missing row
			fmt.Println("ERR")
			return
		}
		// Remove trailing newline/carriage return if present
		rowLine = strings.TrimRight(rowLine, "\r\n")
		
		// Check length
		if len(rowLine) != C {
			fmt.Println("ERR")
			return
		}

		grid[i] = make([]byte, C)
		for j := 0; j < C; j++ {
			ch := rowLine[j]
			if ch != '.' && ch != '#' && ch != 'S' && ch != 'E' {
				fmt.Println("ERR")
				return
			}
			grid[i][j] = ch
			if ch == 'S' {
				countS++
				startR, startC = i, j
			} else if ch == 'E' {
				countE++
				endR, endC = i, j
			}
		}
	}

	if countS != 1 || countE != 1 {
		fmt.Println("ERR")
		return
	}

	// BFS to find shortest path
	dist := make([][]int, R)
	for i := 0; i < R; i++ {
		dist[i] = make([]int, C)
		for j := 0; j < C; j++ {
			dist[i][j] = -1
		}
	}

	type pos struct {
		r, c int
	}

	queue := []pos{{startR, startC}}
	dist[startR][startC] = 0

	dirs := [4][2]int{{-1, 0}, {1, 0}, {0, -1}, {0, 1}}

	found := false
	for len(queue) > 0 {
		cur := queue[0]
		queue = queue[1:]

		if cur.r == endR && cur.c == endC {
			found = true
			break
		}

		for _, d := range dirs {
			nr := cur.r + d[0]
			nc := cur.c + d[1]
			if nr >= 0 && nr < R && nc >= 0 && nc < C {
				if grid[nr][nc] != '#' && dist[nr][nc] == -1 {
					dist[nr][nc] = dist[cur.r][cur.c] + 1
					queue = append(queue, pos{nr, nc})
				}
			}
		}
	}

	if found {
		fmt.Println(dist[endR][endC])
	} else {
		fmt.Println(-1)
	}
}
