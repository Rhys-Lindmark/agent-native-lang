package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)

	firstLine, err := reader.ReadString('\n')
	if err != nil && len(firstLine) == 0 {
		fmt.Println("ERR")
		return
	}
	firstLine = strings.TrimRight(firstLine, "\r\n")

	var R, C int
	if _, err := fmt.Sscanf(firstLine, "%d %d", &R, &C); err != nil {
		fmt.Println("ERR")
		return
	}
	if R < 1 || C < 1 || R > 300 || C > 300 {
		fmt.Println("ERR")
		return
	}

	grid := make([]string, 0, R)
	for i := 0; i < R; i++ {
		line, err := reader.ReadString('\n')
		if err != nil && len(line) == 0 {
			fmt.Println("ERR")
			return
		}
		line = strings.TrimRight(line, "\r\n")
		grid = append(grid, line)
	}

	startR, startC := -1, -1
	endR, endC := -1, -1
	sCount, eCount := 0, 0

	for r := 0; r < R; r++ {
		if len(grid[r]) != C {
			fmt.Println("ERR")
			return
		}
		for c := 0; c < C; c++ {
			ch := grid[r][c]
			switch ch {
			case '.':
			case '#':
			case 'S':
				sCount++
				startR, startC = r, c
			case 'E':
				eCount++
				endR, endC = r, c
			default:
				fmt.Println("ERR")
				return
			}
		}
	}

	if sCount != 1 || eCount != 1 {
		fmt.Println("ERR")
		return
	}

	dist := make([][]int, R)
	for i := range dist {
		dist[i] = make([]int, C)
		for j := range dist[i] {
			dist[i][j] = -1
		}
	}

	type point struct{ r, c int }
	queue := make([]point, 0, R*C)
	queue = append(queue, point{startR, startC})
	dist[startR][startC] = 0

	dr := []int{-1, 1, 0, 0}
	dc := []int{0, 0, -1, 1}

	for head := 0; head < len(queue); head++ {
		p := queue[head]
		if p.r == endR && p.c == endC {
			break
		}
		for d := 0; d < 4; d++ {
			nr, nc := p.r+dr[d], p.c+dc[d]
			if nr < 0 || nr >= R || nc < 0 || nc >= C {
				continue
			}
			if grid[nr][nc] == '#' {
				continue
			}
			if dist[nr][nc] != -1 {
				continue
			}
			dist[nr][nc] = dist[p.r][p.c] + 1
			queue = append(queue, point{nr, nc})
		}
	}

	fmt.Println(dist[endR][endC])
}
