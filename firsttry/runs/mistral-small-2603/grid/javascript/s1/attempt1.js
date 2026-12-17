const fs = require('fs');

function main() {
    const input = fs.readFileSync(process.stdin.fd, 'utf8').split(/\r?\n/);
    const firstLine = input[0];
    if (!firstLine) {
        console.log('ERR');
        return;
    }

    const [RStr, CStr] = firstLine.trim().split(/\s+/);
    const R = parseInt(RStr, 10);
    const C = parseInt(CStr, 10);

    if (isNaN(R) || isNaN(C) || R < 1 || R > 300 || C < 1 || C > 300) {
        console.log('ERR');
        return;
    }

    const rows = [];
    for (let i = 1; i <= R; i++) {
        if (i >= input.length) {
            console.log('ERR');
            return;
        }
        const row = input[i].slice(0, C);
        if (row.length !== C) {
            console.log('ERR');
            return;
        }
        rows.push(row);
    }

    let start = null;
    let end = null;
    for (let r = 0; r < R; r++) {
        for (let c = 0; c < C; c++) {
            const ch = rows[r][c];
            if (ch === 'S') {
                if (start !== null) {
                    console.log('ERR');
                    return;
                }
                start = [r, c];
            } else if (ch === 'E') {
                if (end !== null) {
                    console.log('ERR');
                    return;
                }
                end = [r, c];
            } else if (ch !== '.' && ch !== '#') {
                console.log('ERR');
                return;
            }
        }
    }

    if (start === null || end === null) {
        console.log('ERR');
        return;
    }

    const directions = [[-1, 0], [1, 0], [0, -1], [0, 1]];
    const visited = Array.from({ length: R }, () => new Array(C).fill(false));
    const queue = [[start[0], start[1], 0]];
    visited[start[0]][start[1]] = true;

    while (queue.length > 0) {
        const [r, c, dist] = queue.shift();

        if (r === end[0] && c === end[1]) {
            console.log(dist);
            return;
        }

        for (const [dr, dc] of directions) {
            const nr = r + dr;
            const nc = c + dc;
            if (nr >= 0 && nr < R && nc >= 0 && nc < C && !visited[nr][nc]) {
                const cell = rows[nr][nc];
                if (cell === '.' || cell === 'E') {
                    visited[nr][nc] = true;
                    queue.push([nr, nc, dist + 1]);
                }
            }
        }
    }

    console.log(-1);
}

main();
