"use strict";

const fs = require('fs');

function solve() {
    let input = '';
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (err) {
        process.exit(0);
    }

    const lines = input.split(/\r?\n/);
    if (lines.length === 0) return;

    const firstLine = lines[0].trim();
    if (!firstLine) return;

    const [R, C] = firstLine.split(/\s+/).map(Number);
    if (isNaN(R) || isNaN(C)) return;

    const grid = [];
    let startPos = null;
    let endPos = null;
    let sCount = 0;
    let eCount = 0;

    for (let i = 0; i < R; i++) {
        const row = lines[i + 1];
        if (row === undefined || row.length !== C) {
            console.log("ERR");
            return;
        }

        for (let j = 0; j < C; j++) {
            const char = row[j];
            if (char === 'S') {
                sCount++;
                startPos = [i, j];
            } else if (char === 'E') {
                eCount++;
                endPos = [i, j];
            } else if (char !== '.' && char !== '#') {
                console.log("ERR");
                return;
            }
        }
        grid.push(row);
    }

    if (sCount !== 1 || eCount !== 1) {
        console.log("ERR");
        return;
    }

    // BFS for shortest path
    const queue = [[startPos[0], startPos[1], 0]];
    const visited = new Uint8Array(R * C);
    visited[startPos[0] * C + startPos[1]] = 1;

    let head = 0;
    const dr = [-1, 1, 0, 0];
    const dc = [0, 0, -1, 1];

    while (head < queue.length) {
        const [r, c, dist] = queue[head++];

        if (r === endPos[0] && c === endPos[1]) {
            console.log(dist);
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

    console.log("-1");
}

solve();
