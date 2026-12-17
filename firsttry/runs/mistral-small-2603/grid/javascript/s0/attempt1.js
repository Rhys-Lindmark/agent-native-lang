const fs = require('fs');

function main() {
    const input = fs.readFileSync(0, 'utf-8').split('\n');
    let idx = 0;

    // Read R C
    if (idx >= input.length) return printErr();
    const [R, C] = input[idx++].trim().split(' ').map(Number);
    if (isNaN(R) || isNaN(C) || R < 1 || R > 300 || C < 1 || C > 300) return printErr();

    const grid = [];
    for (let i = 0; i < R; i++) {
        if (idx >= input.length) return printErr();
        const row = input[idx++].trim();
        if (row.length !== C) return printErr();
        grid.push(row);
    }

    // Validate characters and count S/E
    let start = null, end = null;
    for (let r = 0; r < R; r++) {
        for (let c = 0; c < C; c++) {
            const ch = grid[r][c];
            if (!['.', '#', 'S', 'E'].includes(ch)) return printErr();
            if (ch === 'S') {
                if (start) return printErr();
                start = [r, c];
            } else if (ch === 'E') {
                if (end) return printErr();
                end = [r, c];
            }
        }
    }
    if (!start || !end) return printErr();

    // BFS
    const q = [[start[0], start[1], 0]];
    const visited = Array.from({ length: R }, () => Array(C).fill(false));
    visited[start[0]][start[1]] = true;

    const dirs = [[-1, 0], [1, 0], [0, -1], [0, 1]];

    while (q.length) {
        const [r, c, d] = q.shift();
        if (r === end[0] && c === end[1]) {
            console.log(d);
            return;
        }
        for (const [dr, dc] of dirs) {
            const nr = r + dr, nc = c + dc;
            if (nr >= 0 && nr < R && nc >= 0 && nc < C && !visited[nr][nc] && grid[nr][nc] !== '#') {
                visited[nr][nc] = true;
                q.push([nr, nc, d + 1]);
            }
        }
    }

    console.log(-1);
}

function printErr() {
    console.log('ERR');
}

main();
