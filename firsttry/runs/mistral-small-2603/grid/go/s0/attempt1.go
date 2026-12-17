package main

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 0, 64*1024), 1024*1024)

	if !scanner.Scan() {
		fmt.Println("ERR")
		return
	}

	var R, C int
	_, err := fmt.Sscanf(scanner.Text(), "%d %d", &R, &C)
	if err != nil || R < 1 || C < 1 {
		fmt.Println("ERR")
		return
	}

	grid := make([][]byte, R)
	start := [2]int{}
	end := [2]int{}
	startCount := 0
	endCount := 0

	for i := 0; i < R; i++ {
		if !scanner.Scan() {
			fmt.Println("ERR")
			return
		}
		line := scanner.Bytes()
		if len(line) != C {
			fmt.Println("ERR")
			return
		}
		grid[i] = make([]byte, C)
		for j, ch := range line {
			switch ch {
			case 'S':
				startCount++
				start = [2]int{i, j}
				grid[i][j] = '.'
			case 'E':
				endCount++
				end = [2]int{i, j}
				grid[i][j] = '.'
			case '.', '#':
				grid[i][j] = byte(ch)
			default:
				fmt.Println("ERR")
				return
			}
		}
	}

	if startCount != 1 || endCount != 1 {
		fmt.Println("ERR")
		return
	}

	dirs := [][2]int{{-1, 0}, {1, 0}, {0, -1}, {0, 1}}
	visited := make([][]bool, R)
	for i := range visited {
		visited[i] = make([]bool, C)
	}

	queue := [][3]int{{start[0], start[1], 0}}
	visited[start[0]][start[1]] = true

	for len(queue) > 0 {
		pos := queue[0]
		queue = queue[1:]
		if pos[0] == end[0] && pos[1] == end[1] {
			fmt.Println(pos[2])
			return
		}
		for _, d := range dirs {
			ni, nj := pos[0]+d[0], pos[1]+d[1]
			if ni >= 0 && ni < R && nj >= 0 && nj < C && !visited[ni][nj] && grid[ni][nj] != '#' {
				visited[ni][nj] = true
				queue = append(queue, [3]int{ni, nj, pos[2] + 1})
			}
		}
	}

	fmt.Println(-1)
}
