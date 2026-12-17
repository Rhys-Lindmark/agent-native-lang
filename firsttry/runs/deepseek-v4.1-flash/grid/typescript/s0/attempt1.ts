import * as fs from "node:fs";

function main(): void {
  const data = fs.readFileSync(0, "utf8");
  const lines = data.split("\n");

  const firstLine = lines[0] ?? "";
  const firstMatch = /^(\d+) (\d+)$/.exec(firstLine);
  if (!firstMatch) {
    process.stdout.write("ERR\n");
    return;
  }
  const R = parseInt(firstMatch[1], 10);
  const C = parseInt(firstMatch[2], 10);

  if (lines.length - 1 < R) {
    process.stdout.write("ERR\n");
    return;
  }

  const grid: string[] = [];
  for (let i = 0; i < R; i++) {
    const row = lines[i + 1] ?? "";
    if (row.length !== C) {
      process.stdout.write("ERR\n");
      return;
    }
    for (let j = 0; j < C; j++) {
      const ch = row[j];
      if (ch !== "." && ch !== "#" && ch !== "S" && ch !== "E") {
        process.stdout.write("ERR\n");
        return;
      }
    }
    grid.push(row);
  }

  let startIdx = -1;
  let endIdx = -1;
  let startCount = 0;
  let endCount = 0;
  for (let r = 0; r < R; r++) {
    for (let c = 0; c < C; c++) {
      const ch = grid[r][c];
      if (ch === "S") {
        startCount++;
        startIdx = r * C + c;
      } else if (ch === "E") {
        endCount++;
        endIdx = r * C + c;
      }
    }
  }

  if (startCount !== 1 || endCount !== 1) {
    process.stdout.write("ERR\n");
    return;
  }

  const total = R * C;
  const dist = new Int32Array(total).fill(-1);
  dist[startIdx] = 0;
  const queue = new Int32Array(total);
  let head = 0;
  let tail = 0;
  queue[tail++] = startIdx;

  const dr = [-1, 1, 0, 0];
  const dc = [0, 0, -1, 1];

  while (head < tail) {
    const cur = queue[head++];
    if (cur === endIdx) break;
    const r = Math.floor(cur / C);
    const c = cur - r * C;
    const d = dist[cur];
    for (let k = 0; k < 4; k++) {
      const nr = r + dr[k];
      const nc = c + dc[k];
      if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
      const nIdx = nr * C + nc;
      if (dist[nIdx] !== -1) continue;
      if (grid[nr][nc] === "#") continue;
      dist[nIdx] = d + 1;
      queue[tail++] = nIdx;
    }
  }

  process.stdout.write(dist[endIdx] + "\n");
}

main();
