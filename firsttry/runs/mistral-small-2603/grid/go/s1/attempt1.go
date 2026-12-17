package main

import (
	"bufio"
	"fmt"
	"os"
)

type pos struct {
	r, c int
}

func main() {
	sc := bufio.NewScanner(os.Stdin)
	sc.Scan()
	var R, C int
	_, err := fmt.Sscanf(sc.Text(), "%d %d", &R, &C)
	if err != nil || R < 1 || C < 1 {
		fmt.Println("ERR")
		return
	}

	grid := make([][]byte, R)
	start := pos{}
	end := pos{}
	foundS := false
	foundE := false

	for i := 0; i < R; i++ {
		if !sc.Scan() {
			fmt.Println("ERR")
			return
		}
		line := sc.Bytes()
		if len(line) != C {
			fmt.Println("ERR")
			return
		}
		grid[i] = make([]byte, C)
		copy(grid[i], line)
		for j := 0; j < C; j++ {
			switch grid[i][j] {
			case 'S':
				if foundS {
					fmt.Println("ERR")
					return
				}
				foundS = true
				start = pos{i, j}
			case 'E':
				if foundE {
					fmt.Println("ERR")
					return
				}
				foundE = true
				end = pos{i, j}
			case '.', '#':
			default:
				fmt.Println("ERR")
				return
			}
		}
	}
	if !foundS || !foundE {
		fmt.Println("ERR")
		return
	}

	dirs := []pos{{-1, 0}, {1, 0}, {0, -1}, {0, 1}}
	visited := make([][]bool, R)
	for i := range visited {
		visited[i] = make([]bool, C)
	}
	q := []pos{start}
	visited[start.r][start.c] = true
	steps := 0

	for len(q) > 0 {
		size := len(q)
		for _, p := range q[:size] {
			if p == end {
				fmt.Println(steps)
				return
			}
		}
		nextQ := []pos{}
		for _, p := range q {
			for _, d := range dirs {
				nr, nc := p.r+d.r, p.c+d.c
				if nr >= 0 && nr < R && nc >= 0 && nc < C && !visited[nr][nc] && grid[nr][nc] != '#' {
					visited[nr][nc] = true
					nextQ = append(nextQ, pos{nr, nc})
				}
			}
		}
		steps++
		q = nextQ
	}

	fmt.Println(-1)
}
