package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
)

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	var R, C int
	if _, err := fmt.Fscan(reader, &R, &C); err != nil {
		fmt.Fprintln(writer, "ERR")
		return
	}
	// consume rest of first line
	reader.ReadString('\n')

	if R < 1 || C < 1 || R > 300 || C > 300 {
		fmt.Fprintln(writer, "ERR")
		return
	}

	grid := make([][]byte, R)
	sCount, eCount := 0, 0
	sr, sc := -1, -1
	er, ec := -1, -1

	for i := 0; i < R; i++ {
		line, err := reader.ReadString('\n')
		if err != nil && err != io.EOF {
			fmt.Fprintln(writer, "ERR")
			return
		}
		// strip trailing newline / carriage return
		for len(line) > 0 && (line[len(line)-1] == '\n' || line[len(line)-1] == '\r') {
			line = line[:len(line)-1]
		}
		if len(line) != C {
			fmt.Fprintln(writer, "ERR")
			return
		}
		row := make([]byte, C)
		for j := 0; j < C; j++ {
			ch := line[j]
			if ch != '.' && ch != '#' && ch != 'S' && ch != 'E' {
				fmt.Fprintln(writer, "ERR")
				return
			}
			if ch == 'S' {
				sCount++
				sr, sc = i, j
			} else if ch == 'E' {
				eCount++
				er, ec = i, j
			}
			row[j] = ch
		}
		grid[i] = row
	}

	if sCount != 1 || eCount != 1 {
		fmt.Fprintln(writer, "ERR")
		return
	}

	// BFS
	dist := make([][]int, R)
	for i := range dist {
		dist[i] = make([]int, C)
		for j := range dist[i] {
			dist[i][j] = -1
		}
	}
	dist[sr][sc] = 0
	queue := make([][2]int, 0, R*C)
	queue = append(queue, [2]int{sr, sc})
	dr := []int{-1, 1, 0, 0}
	dc := []int{0, 0, -1, 1}
	for len(queue) > 0 {
		cur := queue[0]
		queue = queue[1:]
		r, c := cur[0], cur[1]
		if r == er && c == ec {
			break
		}
		for k := 0; k < 4; k++ {
			nr, nc := r+dr[k], c+dc[k]
			if nr < 0 || nr >= R || nc < 0 || nc >= C {
				continue
			}
			if grid[nr][nc] == '#' {
				continue
			}
			if dist[nr][nc] != -1 {
				continue
			}
			dist[nr][nc] = dist[r][c] + 1
			queue = append(queue, [2]int{nr, nc})
		}
	}

	fmt.Fprintln(writer, dist[er][ec])
}
