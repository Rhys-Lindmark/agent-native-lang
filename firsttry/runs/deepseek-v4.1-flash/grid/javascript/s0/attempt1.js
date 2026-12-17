const fs = require('fs');

function main() {
  let data;
  try {
    data = fs.readFileSync(0, 'utf8');
  } catch (e) {
    process.stdout.write('ERR\n');
    return;
  }

  // Split into lines, but we need to handle the first line and then R rows.
  // We'll process carefully: find first newline.
  let pos = 0;
  const len = data.length;

  // Read first line
  let firstLineEnd = data.indexOf('\n');
  let firstLine;
  if (firstLineEnd === -1) {
    firstLine = data;
    pos = len;
  } else {
    firstLine = data.slice(0, firstLineEnd);
    pos = firstLineEnd + 1;
  }

  // Parse first line: "R C" with exactly one space
  const m = firstLine.match(/^(\d+) (\d+)$/);
  if (!m) {
    process.stdout.write('ERR\n');
    return;
  }
  const R = parseInt(m[1], 10);
  const C = parseInt(m[2], 10);
  if (R < 1 || R > 300 || C < 1 || C > 300) {
    process.stdout.write('ERR\n');
    return;
  }

  // Read R rows. Each row is exactly C characters, followed by newline (except possibly last).
  const grid = [];
  let ok = true;
  for (let i = 0; i < R; i++) {
    if (pos >= len) {
      // Missing row
      ok = false;
      break;
    }
    // Find end of this row: next newline or end of data
    let nl = data.indexOf('\n', pos);
    let rowStr;
    if (nl === -1) {
      rowStr = data.slice(pos);
      pos = len;
    } else {
      rowStr = data.slice(pos, nl);
      pos = nl + 1;
    }
    if (rowStr.length !== C) {
      ok = false;
      break;
    }
    // Validate characters
    for (let j = 0; j < C; j++) {
      const ch = rowStr[j];
      if (ch !== '.' && ch !== '#' && ch !== 'S' && ch !== 'E') {
        ok = false;
        break;
      }
    }
    if (!ok) break;
    grid.push(rowStr);
  }

  if (!ok) {
    process.stdout.write('ERR\n');
    return;
  }

  // Count S and E
  let sCount = 0, eCount = 0;
  let sr = -1, sc = -1, er = -1, ec = -1;
  for (let i = 0; i < R; i++) {
    for (let j = 0; j < C; j++) {
      const ch = grid[i][j];
      if (ch === 'S') { sCount++; sr = i; sc = j; }
      else if (ch === 'E') { eCount++; er = i; ec = j; }
    }
  }

  if (sCount !== 1 || eCount !== 1) {
    process.stdout.write('ERR\n');
    return;
  }

  // BFS
  const dist = new Int32Array(R * C).fill(-1);
  const startIdx = sr * C + sc;
  const endIdx = er * C + ec;
  dist[startIdx] = 0;
  const queue = new Int32Array(R * C);
  let head = 0, tail = 0;
  queue[tail++] = startIdx;

  const dr = [-1, 1, 0, 0];
  const dc = [0, 0, -1, 1];

  while (head < tail) {
    const cur = queue[head++];
    if (cur === endIdx) break;
    const cr = Math.floor(cur / C);
    const cc = cur % C;
    const d = dist[cur];
    for (let k = 0; k < 4; k++) {
      const nr = cr + dr[k];
      const nc = cc + dc[k];
      if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
      if (grid[nr][nc] === '#') continue;
      const nidx = nr * C + nc;
      if (dist[nidx] !== -1) continue;
      dist[nidx] = d + 1;
      queue[tail++] = nidx;
    }
  }

  process.stdout.write(dist[endIdx] + '\n');
}

main();
