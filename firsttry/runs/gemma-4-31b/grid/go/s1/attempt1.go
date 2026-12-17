package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type point struct {
	r, c int
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	if !scanner.Scan() {
		return
	}

	firstLine := scanner.Text()
	parts := strings.Fields(firstLine)
	if len(parts) != 2 {
		fmt.Print("ERR")
		return
	}

	R, errR := strconv.Atoi(parts[0])
	C, errC := strconv.Atoi(parts[1])
	if errR != nil || errC != nil || R < 1 || C < 1 || R > 300 || C > 300 {
		fmt.Print("ERR")
		return
	}

	grid := make([][]byte, R)
	var start, end point
	sCount, eCount := 0, 0

	for i := 0; i < R; i++ {
		if !scanner.Scan() {
			fmt.Print("ERR")
			return
		}
		line := scanner.Text()
		if len(line) != C {
			fmt.Print("ERR")
			return
		}
		row := []byte(line)
		for j := 0; j < C; j++ {
			char := row[j]
			switch char {
			case '.':
			case '#':
			case 'S':
				start = point{i, j}
				sCount++
			case 'E':
				end = point{i, j}
				eCount++
			default:
				fmt.Print("ERR")
				return
			}
		}
		grid[i] = row
	}

	if sCount != 1 || eCount != 1 {
		fmt.Print("ERR")
		return
	}

	// BFS for shortest path
	dist := make([][]int, R)
	for i := range dist {
		dist[i] = make([]int, C)
		for j := range dist[i] {
			dist[i][j] = -1
		}
	}

	queue := make([]point, 0, R*C)
	queue = append(queue, start)
	dist[start.r][start.c] = 0

	dr := []int{-1, 1, 0, 0}
	dc := []int{0, 0, -1, 1}

	head := 0
	for head < len(queue) {
		curr := queue[head]
		head++

		if curr == end {
			fmt.Print(dist[curr.r][curr.c])
			return
		}

		for i := 0; i < 4; i++ {
			nr, nc := curr.r+dr[i], curr.c+dc[i]
			if nr >= 0 && nr < R && nc >= 0 && nc < C {
				if grid[nr][nc] != '#' && dist[nr][nc] == -1 {
					dist[nr][nc] = dist[curr.r][curr.c] + 1
					queue = append(queue, point{nr, nc})
				}
			}
		}
	}

	fmt.Print("-1")
}
