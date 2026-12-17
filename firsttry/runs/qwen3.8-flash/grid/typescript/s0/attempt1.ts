import * as fs from 'fs';

function main(): void {
    const input = fs.readFileSync(0, 'utf-8');
    const lines = input.split(/\r?\n/);

    if (lines.length < 1) {
        console.log('ERR');
        process.exit(0);
    }

    // Parse first line: R C
    const firstLine = lines[0];
    if (!firstLine) {
        console.log('ERR');
        process.exit(0);
    }

    const parts = firstLine.trim().split(/\s+/);
    if (parts.length !== 2) {
        console.log('ERR');
        process.exit(0);
    }

    let R: number;
    let C: number;
    try {
        R = parseInt(parts[0], 10);
        C = parseInt(parts[1], 10);
    } catch {
        console.log('ERR');
        process.exit(0);
    }

    if (isNaN(R) || isNaN(C)) {
        console.log('ERR');
        process.exit(0);
    }

    if (R < 1 || R > 300 || C < 1 || C > 300) {
        console.log('ERR');
        process.exit(0);
    }

    // Check that we have at least R rows after the first line
    if (lines.length < 1 + R) {
        console.log('ERR');
        process.exit(0);
    }

    const grid: string[] = [];
    for (let i = 0; i < R; i++) {
        const row = lines[1 + i];
        if (row === undefined) {
            console.log('ERR');
            process.exit(0);
        }
        // The row must be exactly C characters long
        if (row.length !== C) {
            console.log('ERR');
            process.exit(0);
        }
        // Check each character is valid
        for (const ch of row) {
            if (ch !== '.' && ch !== '#' && ch !== 'S' && ch !== 'E') {
                console.log('ERR');
                process.exit(0);
            }
        }
        grid.push(row);
    }

    // Find S and E positions
    let startRow = -1, startCol = -1;
    let endRow = -1, endCol = -1;
    let sCount = 0, eCount = 0;

    for (let r = 0; r < R; r++) {
        for (let c = 0; c < C; c++) {
            const ch = grid[r][c];
            if (ch === 'S') {
                sCount++;
                startRow = r;
                startCol = c;
            } else if (ch === 'E') {
                eCount++;
                endRow = r;
                endCol = c;
            }
        }
    }

    if (sCount !== 1 || eCount !== 1) {
        console.log('ERR');
        process.exit(0);
    }

    // BFS to find shortest path
    const dist: number[][] = Array.from({ length: R }, () => new Array(C).fill(-1));
    const queue: [number, number][] = [];

    dist[startRow][startCol] = 0;
    queue.push([startRow, startCol]);

    const directions: [number, number][] = [[0, 1], [0, -1], [1, 0], [-1, 0]];

    let head = 0;
    while (head < queue.length) {
        const [cr, cc] = queue[head++];
        const currentDist = dist[cr][cc];

        if (cr === endRow && cc === endCol) {
            console.log(currentDist);
            process.exit(0);
        }

        for (const [dr, dc] of directions) {
            const nr = cr + dr;
            const nc = cc + dc;
            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                if (dist[nr][nc] === -1 && grid[nr][nc] !== '#') {
                    dist[nr][nc] = currentDist + 1;
                    queue.push([nr, nc]);
                }
            }
        }
    }

    // If we reach here, E was not reached
    console.log('-1');
    process.exit(0);
}

main();
