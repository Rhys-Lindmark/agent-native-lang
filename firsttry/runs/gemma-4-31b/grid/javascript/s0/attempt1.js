"use strict";

const fs = require('fs');

/**
 * Solves the maze shortest path problem.
 * Reads from stdin, writes to stdout.
 */
function solve() {
    let input;
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        return;
    }

    const lines = input.split(/\r?\n/);
    if (lines.length === 0) return;

    const firstLine = lines[0].trim();
    if (!firstLine) return;
    
    const dims = firstLine.split(/\s+/);
    if (dims.length !== 2) {
        // The task says the first line is always well-formed, 
        // but we handle it for robustness.
        return;
    }

    const R = parseInt(dims[0], 10);
    const C = parseInt(dims[1], 10);

    if (isNaN(R) || isNaN(C)) return;

    const grid = [];
    let startPos = null;
    let endPos = null;
    let sCount = 0;
    let eCount = 0;

    // Read exactly R lines
    for (let i = 0; i < R; i++) {
        const line = lines[i + 1];
        if (line === undefined || line.length !== C) {
            console.log("ERR");
            return;
        }

        for (let j = 0; j < C; j++) {
            const char = line[j];
            if (char !== '.' && char !== '#' && char !== 'S' && char !== 'E') {
                console.log("ERR");
                return;
            }
            if (char === 'S') {
                sCount++;
                startPos = [i, j];
            } else if (char === 'E') {
                eCount++;
                endPos = [i, j];
            }
        }
        grid.push(line);
    }

    if (sCount !== 1 || eCount !== 1) {
        console.log("ERR");
        return;
    }

    // BFS for shortest path
    const queue = [startPos];
    const visited = Array.from({ length: R }, () => new Uint8Array(C));
    const distance = Array.from({ length: R }, () => new Int32Array(C).fill(-1));

    visited[startPos[0]][startPos[1]] = 1;
    distance[startPos[0]][startPos[1]] = 0;

    let head = 0;
    const dr = [-1, 1, 0, 0];
    const dc = [0, 0, -1, 1];

    while (head < queue.length) {
        const [r, c] = queue[head++];

        if (r === endPos[0] && c === endPos[1]) {
            console.log(distance[r][c]);
            return;
        }

        for (let i = 0; i < 4; i++) {
            const nr = r + dr[i];
            const nc = c + dc[i];

            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                if (!visited[nr][nc] && grid[nr][nc] !== '#') {
                    visited[nr][nc] = 1;
                    distance[nr][nc] = distance[r][c] + 1;
                    queue.push([nr, nc]);
                }
            }
        }
    }

    console.log("-1");
}

solve();

