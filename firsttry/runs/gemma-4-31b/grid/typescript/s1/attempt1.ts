import * as fs from 'node:fs';

/**
 * The problem requires reading from stdin, validating a grid, 
 * and finding the shortest path using BFS.
 * 
 * Compilation: tsc --strict --target es2022 --module nodenext
 * Execution: node <output.js>
 */

function solve() {
    let input: string;
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        return;
    }

    const lines = input.split(/\r?\n/);
    if (lines.length === 0 || lines[0].trim() === "") return;

    const firstLine = lines[0].trim().split(/\s+/);
    if (firstLine.length !== 2) {
        console.log("ERR");
        return;
    }

    const R = parseInt(firstLine[0], 10);
    const C = parseInt(firstLine[1], 10);

    if (isNaN(R) || isNaN(C) || R < 1 || C < 1) {
        console.log("ERR");
        return;
    }

    const grid: string[] = [];
    let startPos: [number, number] | null = null;
    let endPos: [number, number] | null = null;

    // Validate rows
    for (let i = 0; i < R; i++) {
        const row = lines[i + 1];
        if (row === undefined || row.length !== C) {
            console.log("ERR");
            return;
        }

        for (let j = 0; j < C; j++) {
            const char = row[j];
            if (char !== '.' && char !== '#' && char !== 'S' && char !== 'E') {
                console.log("ERR");
                return;
            }
            if (char === 'S') {
                if (startPos) { console.log("ERR"); return; }
                startPos = [i, j];
            } else if (char === 'E') {
                if (endPos) { console.log("ERR"); return; }
                endPos = [i, j];
            }
        }
        grid.push(row);
    }

    if (!startPos || !endPos) {
        console.log("ERR");
        return;
    }

    // BFS for shortest path
    const queue: [number, number, number][] = [ [startPos[0], startPos[1], 0] ];
    const visited = new Uint8Array(R * C);
    visited[startPos[0] * C + startPos[1]] = 1;

    let head = 0;
    const dr = [-1, 1, 0, 0];
    const dc = [0, 0, -1, 1];

    while (head < queue.length) {
        const [r, c, dist] = queue[head++];

        if (r === endPos![0] && c === endPos![1]) {
            process.stdout.write(dist.toString() + "\n");
            return;
        }

        for (let i = 0; i < 4; i++) {
            const nr = r + dr[i];
            const nc = c + dc[i];

            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                if (grid[nr][nc] !== '#' && !visited[nr * C + nc]) {
                    visited[nr * C + nc] = 1;
                    queue.push([nr, nc, dist + 1]);
                }
            }
        }
    }

    process.stdout.write("-1\n");
}

solve();
