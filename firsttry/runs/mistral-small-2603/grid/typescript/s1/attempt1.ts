import { readFileSync } from 'node:fs';
import { stdin, stdout } from 'node:process';

type Cell = '.' | '#' | 'S' | 'E';
type Grid = Cell[][];

function parseInput(input: string): { grid: Grid; start: [number, number]; end: [number, number] } | null {
    const lines = input.trimEnd().split('\n');
    if (lines.length < 2) return null;

    const [rowsStr, colsStr] = lines[0].split(' ');
    const R = parseInt(rowsStr, 10);
    const C = parseInt(colsStr, 10);

    if (isNaN(R) || isNaN(C) || R < 1 || R > 300 || C < 1 || C > 300) return null;
    if (lines.length < R + 1) return null;

    const grid: Grid = [];
    let start: [number, number] | null = null;
    let end: [number, number] | null = null;
    let startCount = 0;
    let endCount = 0;

    for (let i = 1; i <= R; i++) {
        const line = lines[i];
        if (line.length !== C) return null;

        const row: Cell[] = [];
        for (let j = 0; j < C; j++) {
            const c = line[j] as Cell;
            if (!isValidCell(c)) return null;

            row.push(c);
            if (c === 'S') {
                startCount++;
                start = [i - 1, j];
            } else if (c === 'E') {
                endCount++;
                end = [i - 1, j];
            }
        }
        grid.push(row);
    }

    if (startCount !== 1 || endCount !== 1) return null;
    if (!start || !end) return null;

    return { grid, start, end };
}

function isValidCell(c: string): c is Cell {
    return c === '.' || c === '#' || c === 'S' || c === 'E';
}

function bfs(grid: Grid, start: [number, number], end: [number, number]): number {
    const R = grid.length;
    const C = grid[0].length;
    const visited = Array.from({ length: R }, () => new Array(C).fill(false));
    const queue: [number, number, number][] = [[start[0], start[1], 0]];
    visited[start[0]][start[1]] = true;

    const directions: [number, number][] = [[-1, 0], [1, 0], [0, -1], [0, 1]];

    while (queue.length > 0) {
        const [x, y, dist] = queue.shift()!;

        if (x === end[0] && y === end[1]) {
            return dist;
        }

        for (const [dx, dy] of directions) {
            const nx = x + dx;
            const ny = y + dy;

            if (nx >= 0 && nx < R && ny >= 0 && ny < C && !visited[nx][ny] && grid[nx][ny] !== '#') {
                visited[nx][ny] = true;
                queue.push([nx, ny, dist + 1]);
            }
        }
    }

    return -1;
}

function main() {
    let input = '';
    for (const chunk of readFileSync(0, 'utf-8')) {
        input += chunk;
    }

    const parsed = parseInput(input);
    if (!parsed) {
        stdout.write('ERR\n');
        return;
    }

    const { grid, start, end } = parsed;
    const result = bfs(grid, start, end);
    stdout.write(`${result}\n`);
}

main();
