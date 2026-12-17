/// <reference types="node" />

import { stdin, stdout } from 'node:process';

type Point = { x: number; y: number };

function main(): void {
    let input = '';
    stdin.setEncoding('utf8');
    stdin.on('data', (chunk) => (input += chunk));
    stdin.on('end', () => {
        const lines = input.split('\n');
        const firstLine = lines[0]?.trim();
        if (!firstLine) {
            stdout.write('ERR\n');
            process.exit(0);
        }

        const [RStr, CStr] = firstLine.split(' ');
        const R = parseInt(RStr, 10);
        const C = parseInt(CStr, 10);

        if (
            isNaN(R) || isNaN(C) ||
            R < 1 || C < 1 ||
            R > 300 || C > 300
        ) {
            stdout.write('ERR\n');
            process.exit(0);
        }

        if (lines.length < R + 1) {
            stdout.write('ERR\n');
            process.exit(0);
        }

        const grid = lines.slice(1, R + 1).map(line => line.trim());
        for (const row of grid) {
            if (row.length !== C) {
                stdout.write('ERR\n');
                process.exit(0);
            }
            for (const ch of row) {
                if (!('.#SE'.includes(ch))) {
                    stdout.write('ERR\n');
                    process.exit(0);
                }
            }
        }

        let start: Point | null = null;
        let end: Point | null = null;
        for (let y = 0; y < R; y++) {
            for (let x = 0; x < C; x++) {
                const ch = grid[y][x];
                if (ch === 'S') {
                    if (start) {
                        stdout.write('ERR\n');
                        process.exit(0);
                    }
                    start = { x, y };
                } else if (ch === 'E') {
                    if (end) {
                        stdout.write('ERR\n');
                        process.exit(0);
                    }
                    end = { x, y };
                }
            }
        }

        if (!start || !end) {
            stdout.write('ERR\n');
            process.exit(0);
        }

        const visited = Array.from({ length: R }, () => new Array(C).fill(false));
        const queue: { point: Point; moves: number }[] = [{ point: start, moves: 0 }];
        visited[start.y][start.x] = true;

        const directions: Point[] = [
            { x: 0, y: -1 },
            { x: 0, y: 1 },
            { x: -1, y: 0 },
            { x: 1, y: 0 }
        ];

        while (queue.length > 0) {
            const current = queue.shift()!;
            if (current.point.x === end.x && current.point.y === end.y) {
                stdout.write(`${current.moves}\n`);
                process.exit(0);
            }

            for (const dir of directions) {
                const nx = current.point.x + dir.x;
                const ny = current.point.y + dir.y;
                if (
                    nx >= 0 && nx < C &&
                    ny >= 0 && ny < R &&
                    !visited[ny][nx] &&
                    grid[ny][nx] !== '#'
                ) {
                    visited[ny][nx] = true;
                    queue.push({ point: { x: nx, y: ny }, moves: current.moves + 1 });
                }
            }
        }

        stdout.write('-1\n');
        process.exit(0);
    });
}

main();
