import * as fs from 'fs';

function main(): void {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    
    // Parse first line for R and C
    const lines = input.split('\n');
    if (lines.length === 0) {
        console.log('ERR');
        return;
    }
    
    const firstLine = lines[0];
    const parts = firstLine.trim().split(/\s+/);
    if (parts.length !== 2) {
        console.log('ERR');
        return;
    }
    
    let R: number, C: number;
    try {
        R = parseInt(parts[0], 10);
        C = parseInt(parts[1], 10);
    } catch {
        console.log('ERR');
        return;
    }
    
    if (!Number.isInteger(R) || !Number.isInteger(C) || R < 1 || R > 300 || C < 1 || C > 300) {
        console.log('ERR');
        return;
    }
    
    // Check that we have at least R rows after the first line
    if (lines.length - 1 < R) {
        console.log('ERR');
        return;
    }
    
    const grid: string[] = [];
    let startRow = -1, startCol = -1;
    let endRow = -1, endCol = -1;
    let sCount = 0, eCount = 0;
    
    for (let i = 0; i < R; i++) {
        const row = lines[i + 1];
        
        // The row might have a trailing \r if on Windows-style line endings, but split by \n handles it.
        // However, if the last line lacks newline, it's still captured correctly.
        // We need to check exact length C. Note: if there are extra characters beyond C in the line, 
        // the problem says "each meant to be exactly C characters". If a line has more than C chars, is it invalid?
        // "If any of the R rows is missing, has a length other than C" -> so yes, must be exactly C.
        
        // But wait: what if the line contains \r\n and we split by \n, leaving \r at end?
        // Let's strip \r just in case, though standard Unix won't have it.
        // Actually, safer to handle potential \r.
        const cleanedRow = row.endsWith('\r') ? row.slice(0, -1) : row;
        
        if (cleanedRow.length !== C) {
            console.log('ERR');
            return;
        }
        
        for (let j = 0; j < C; j++) {
            const ch = cleanedRow[j];
            if (ch !== '.' && ch !== '#' && ch !== 'S' && ch !== 'E') {
                console.log('ERR');
                return;
            }
            
            if (ch === 'S') {
                sCount++;
                startRow = i;
                startCol = j;
            } else if (ch === 'E') {
                eCount++;
                endRow = i;
                endCol = j;
            }
        }
        
        grid.push(cleanedRow);
    }
    
    if (sCount !== 1 || eCount !== 1) {
        console.log('ERR');
        return;
    }
    
    // BFS to find shortest path
    const dist: number[][] = Array.from({ length: R }, () => new Array<number>(C).fill(-1));
    const queue: [number, number][] = [];
    
    dist[startRow][startCol] = 0;
    queue.push([startRow, startCol]);
    
    const directions = [[-1, 0], [1, 0], [0, -1], [0, 1]];
    
    while (queue.length > 0) {
        const [r, c] = queue.shift()!;
        
        if (r === endRow && c === endCol) {
            console.log(dist[r][c]);
            return;
        }
        
        for (const [dr, dc] of directions) {
            const nr = r + dr;
            const nc = c + dc;
            
            if (nr >= 0 && nr < R && nc >= 0 && nc < C) {
                if (grid[nr][nc] !== '#' && dist[nr][nc] === -1) {
                    dist[nr][nc] = dist[r][c] + 1;
                    queue.push([nr, nc]);
                }
            }
        }
    }
    
    console.log(-1);
}

main();
