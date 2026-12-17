'use strict';

const fs = require('fs');

function main() {
  // Read all input from stdin
  const data = fs.readFileSync(0, 'utf8');
  
  // Split into lines. We need to handle the case where the last line may lack newline.
  // But we also need to be careful: if there are extra lines after R rows, ignore them.
  // First, split by newlines. Note: \r\n might be present? The problem says characters from .#SE and digits/space, so likely Unix-style or standard.
  // Let's normalize line endings just in case, but typically Node on Linux/Mac uses \n. Windows might have \r\n.
  // To be safe, replace \r\n with \n first.
  let normalized = data.replace(/\r\n/g, '\n').replace(/\r/g, '\n');
  
  const lines = normalized.split('\n');
  
  if (lines.length === 0) {
    console.log('ERR');
    return;
  }
  
  // Parse first line: R C
  const firstLine = lines[0];
  const parts = firstLine.trim().split(/\s+/);
  
  if (parts.length !== 2) {
    console.log('ERR');
    return;
  }
  
  const R_str = parts[0];
  const C_str = parts[1];
  
  // Check they are decimal integers
  if (!/^\d+$/.test(R_str) || !/^\d+$/.test(C_str)) {
    console.log('ERR');
    return;
  }
  
  const R = parseInt(R_str, 10);
  const C = parseInt(C_str, 10);
  
  if (R < 1 || R > 300 || C < 1 || C > 300) {
    console.log('ERR');
    return;
  }
  
  // Check that we have at least R more lines (rows of grid)
  // lines[0] is header, lines[1] to lines[R] should be the grid rows
  if (lines.length - 1 < R) {
    console.log('ERR');
    return;
  }
  
  const grid = [];
  let startRow = -1, startCol = -1;
  let endRow = -1, endCol = -1;
  let sCount = 0, eCount = 0;
  
  for (let i = 0; i < R; i++) {
    const rowStr = lines[i + 1];
    
    // Check length
    if (rowStr.length !== C) {
      console.log('ERR');
      return;
    }
    
    // Check characters
    for (let j = 0; j < C; j++) {
      const ch = rowStr[j];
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
    
    grid.push(rowStr);
  }
  
  if (sCount !== 1 || eCount !== 1) {
    console.log('ERR');
    return;
  }
  
  // BFS to find shortest path
  // Directions: up, down, left, right
  const dirs = [[-1, 0], [1, 0], [0, -1], [0, 1]];
  
  // visited array
  const visited = Array.from({ length: R }, () => new Array(C).fill(false));
  
  // Queue for BFS: [row, col, distance]
  const queue = [];
  queue.push([startRow, startCol, 0]);
  visited[startRow][startCol] = true;
  
  while (queue.length > 0) {
    const [r, c, dist] = queue.shift();
    
    if (r === endRow && c === endCol) {
      console.log(dist);
      return;
    }
    
    for (const [dr, dc] of dirs) {
      const nr = r + dr;
      const nc = c + dc;
      
      if (nr >= 0 && nr < R && nc >= 0 && nc < C && !visited[nr][nc]) {
        const cell = grid[nr][nc];
        if (cell !== '#') {
          visited[nr][nc] = true;
          queue.push([nr, nc, dist + 1]);
        }
      }
    }
  }
  
  // If we exit BFS without finding E
  console.log(-1);
}

main();
process.exit(0);
