'use strict';

const fs = require('fs');

function main() {
  let data;
  try {
    data = fs.readFileSync(0, 'utf8');
  } catch (e) {
    process.stdout.write('ERR\n');
    return;
  }

  // Split into lines preserving possibility of last line lacking newline
  // We need to handle \r\n too.
  const lines = data.split(/\r?\n/);

  // First line must exist and be well-formed per statement
  if (lines.length < 1 || lines[0] === undefined) {
    process.stdout.write('ERR\n');
    return;
  }

  const firstLine = lines[0];
  const m = firstLine.match(/^(\d+) (\d+)$/);
  if (!m) {
    process.stdout.write('ERR\n');
    return;
  }

  const R = parseInt(m[1], 10);
  const C = parseInt(m[2], 10);

  if (!(R >= 1 && R <= 300 && C >= 1 && C <= 300)) {
    process.stdout.write('ERR\n');
    return;
  }

  // The grid rows are lines[1] .. lines[R]
  // If data ended with a newline, split may produce an extra empty string at the end.
  // We only care about the first R rows after the first line.

  const grid = [];
  let startR = -1, startC = -1;
  let endR = -1, endC = -1;
  let startCount = 0, endCount = 0;

  for (let i = 0; i < R; i++) {
    const lineIdx = i + 1;
    if (lineIdx >= lines.length) {
      process.stdout.write('ERR\n');
      return;
    }
    const row = lines[lineIdx];
    if (row.length !== C) {
      process.stdout.write('ERR\n');
      return;
    }
    for (let j = 0; j < C; j++) {
      const ch = row[j];
      if (ch !== '.' && ch !== '#' && ch !== 'S' && ch !== 'E') {
        process.stdout.write('ERR\n');
        return;
      }
      if (ch === 'S') {
        startCount++;
        startR = i;
        startC = j;
      } else if (ch === 'E') {
        endCount++;
        endR = i;
        endC = j;
      }
    }
    grid.push(row);
  }

  if (startCount !== 1 || endCount !== 1) {
    process.stdout.write('ERR\n');
    return;
  }

  // BFS
  const dist = new Int32Array(R * C).fill(-1);
  const queue = new Int32Array(R * C);
  let head = 0, tail = 0;

  const startIdx = startR * C + startC;
  dist[startIdx] = 0;
  queue[tail++] = startIdx;

  const dr = [-1, 1, 0, 0];
  const dc = [0, 0, -1, 1];

  while (head < tail) {
    const cur = queue[head++];
    const r = Math.floor(cur / C);
    const c = cur % C;

    if (r === endR && c === endC) {
      process.stdout.write(dist[cur] + '\n');
      return;
    }

    for (let k = 0; k < 4; k++) {
      const nr = r + dr[k];
      const nc = c + dc[k];
      if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
      const nIdx = nr * C + nc;
      if (dist[nIdx] !== -1) continue;
      const ch = grid[nr][nc];
      if (ch === '#') continue;
      dist[nIdx] = dist[cur] + 1;
      queue[tail++] = nIdx;
    }
  }

  process.stdout.write('-1\n');
}

main();
process.exit(0);
