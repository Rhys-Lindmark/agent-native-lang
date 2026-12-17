import * as fs from "fs";

function main(): void {
  let data: string;
  try {
    data = fs.readFileSync(0, "utf8");
  } catch {
    process.stdout.write("ERR\n");
    return;
  }

  // Split into lines, handling \r\n and \n
  const rawLines = data.split(/\r?\n/);

  // First line must exist and be well-formed "R C"
  const firstLine = rawLines.length > 0 ? rawLines[0] : "";
  const headerMatch = /^(\d+) (\d+)$/.exec(firstLine);
  if (!headerMatch) {
    process.stdout.write("ERR\n");
    return;
  }

  const R = parseInt(headerMatch[1], 10);
  const C = parseInt(headerMatch[2], 10);

  if (R < 1 || R > 300 || C < 1 || C > 300) {
    process.stdout.write("ERR\n");
    return;
  }

  // The grid rows are rawLines[1] .. rawLines[R]. But we must be careful:
  // the input may end without a trailing newline, and the split may produce
  // a trailing empty string if the input ends with a newline. We only need
  // the first R rows after the header.
  const grid: string[] = [];
  for (let i = 0; i < R; i++) {
    const lineIdx = i + 1;
    if (lineIdx >= rawLines.length) {
      process.stdout.write("ERR\n");
      return;
    }
    grid.push(rawLines[lineIdx]);
  }

  // Validate each row
  let startR = -1, startC = -1, endR = -1, endC = -1;
  let startCount = 0, endCount = 0;

  for (let r = 0; r < R; r++) {
    const row = grid[r];
    if (row.length !== C) {
      process.stdout.write("ERR\n");
      return;
    }
    for (let c = 0; c < C; c++) {
      const ch = row[c];
      if (ch !== "." && ch !== "#" && ch !== "S" && ch !== "E") {
        process.stdout.write("ERR\n");
        return;
      }
      if (ch === "S") {
        startCount++;
        startR = r;
        startC = c;
      } else if (ch === "E") {
        endCount++;
        endR = r;
        endC = c;
      }
    }
  }

  if (startCount !== 1 || endCount !== 1) {
    process.stdout.write("ERR\n");
    return;
  }

  // BFS
  const dist: Int32Array = new Int32Array(R * C).fill(-1);
  const queue: number[] = [];
  const startIdx = startR * C + startC;
  dist[startIdx] = 0;
  queue.push(startIdx);

  const dr = [-1, 1, 0, 0];
  const dc = [0, 0, -1, 1];

  let head = 0;
  while (head < queue.length) {
    const idx = queue[head++];
    const r = Math.floor(idx / C);
    const c = idx % C;
    if (r === endR && c === endC) break;

    for (let d = 0; d < 4; d++) {
      const nr = r + dr[d];
      const nc = c + dc[d];
      if (nr < 0 || nr >= R || nc < 0 || nc >= C) continue;
      const nidx = nr * C + nc;
      if (dist[nidx] !== -1) continue;
      const ch = grid[nr][nc];
      if (ch === "#") continue;
      dist[nidx] = dist[idx] + 1;
      queue.push(nidx);
    }
  }

  const endIdx = endR * C + endC;
  const result = dist[endIdx];
  process.stdout.write(result.toString() + "\n");
}

main();
process.exit(0);
