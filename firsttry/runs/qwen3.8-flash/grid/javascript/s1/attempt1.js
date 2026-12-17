const fs = require('fs');

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    if (lines.length < 1) {
        console.log("ERR");
        return;
    }

    // Parse first line R C
    const firstLine = lines[0].trim();
    if (!firstLine) {
        console.log("ERR");
        return;
    }
    
    const parts = firstLine.split(/\s+/);
    if (parts.length !== 2) {
        console.log("ERR");
        return;
    }

    let R, C;
    try {
        R = parseInt(parts[0], 10);
        C = parseInt(parts[1], 10);
    } catch (e) {
        console.log("ERR");
        return;
    }

    if (isNaN(R) || isNaN(C) || R < 1 || R > 300 || C < 1 || C > 300) {
        console.log("ERR");
        return;
    }

    // We need at least R more lines for the grid
    if (lines.length < 1 + R) {
        console.log("ERR");
        return;
    }

    const grid = [];
    let startR = -1, startC = -1;
    let endR = -1, endC = -1;
    let sCount = 0, eCount = 0;

    for (let i = 0; i < R; i++) {
        const rowStr = lines[1 + i];
        
        // Check length
        if (rowStr.length !== C) {
            console.log("ERR");
            return;
        }

        const row = [];
        for (let j = 0; j < C; j++) {
            const ch = rowStr[j];
            if (ch !== '.' && ch !== '#' && ch !== 'S' && ch !== 'E') {
                console.log("ERR");
                return;
            }
            
            if (ch === 'S') {
                sCount++;
                startR = i;
                startC = j;
            } else if (ch === 'E') {
                eCount++;
                endR = i;
                endC = j;
            }
            
            row.push(ch);
        }
        grid.push(row);
    }

    if (sCount !== 1 || eCount !== 1) {
        console.log("ERR");
        return;
    }

    // BFS to find shortest path
    // Directions: up, down, left, right
    const dr = [-1, 1, 0, 0];
    const dc = [0, 0, -1, 1];

    const dist = Array.from({ length: R }, () => new Array(C).fill(-1));
    
    const queue = [[startR, startC]];
    dist[startR][startC] = 0;

    while (queue.length > 0) {
        const [r, c] = queue.shift();
        
        if (r === endR && c === endC) {
            console.log(dist[r][c]);
            return;
        }

        for (let k = 0; k < 4; k++) {
            const nr = r + dr[k];
            const nc = c + dc[k];

            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                if (grid[nr][nc] !== '#' && dist[nr][nc] === -1) {
                    dist[nr][nc] = dist[r][c] + 1;
                    queue.push([nr, nc]);
                }
            }
        }
    }

    // If we exited BFS without finding End
    console.log("-1");
}

solve();
