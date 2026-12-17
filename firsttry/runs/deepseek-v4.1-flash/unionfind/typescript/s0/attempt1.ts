import * as fs from "fs";

const input: string = fs.readFileSync(0, "utf8");
const lines: string[] = input.split("\n");

let idx = 0;
while (idx < lines.length && lines[idx].trim() === "") idx++;
const n: number = parseInt(lines[idx], 10);
idx++;

const parent: Int32Array = new Int32Array(n + 1);
const size: Int32Array = new Int32Array(n + 1);
for (let i = 1; i <= n; i++) {
  parent[i] = i;
  size[i] = 1;
}
let groups: number = n;

function find(x: number): number {
  let root = x;
  while (parent[root] !== root) root = parent[root];
  while (parent[x] !== root) {
    const next = parent[x];
    parent[x] = root;
    x = next;
  }
  return root;
}

const out: string[] = [];

function parseNum(s: string): number | null {
  if (!/^-?\d+$/.test(s)) return null;
  const v = Number(s);
  if (!Number.isSafeInteger(v)) return null;
  return v;
}

for (; idx < lines.length; idx++) {
  const line = lines[idx].trim();
  if (line === "") continue;
  const parts = line.split(" ");
  const cmd = parts[0];

  if (cmd === "U") {
    const a = parseNum(parts[1] ?? "");
    const b = parseNum(parts[2] ?? "");
    if (a === null || b === null || a < 1 || a > n || b < 1 || b > n) {
      out.push("ERR");
      continue;
    }
    const ra = find(a);
    const rb = find(b);
    if (ra !== rb) {
      if (size[ra] < size[rb]) {
        parent[ra] = rb;
        size[rb] += size[ra];
      } else {
        parent[rb] = ra;
        size[ra] += size[rb];
      }
      groups--;
    }
  } else if (cmd === "Q") {
    const a = parseNum(parts[1] ?? "");
    const b = parseNum(parts[2] ?? "");
    if (a === null || b === null || a < 1 || a > n || b < 1 || b > n) {
      out.push("ERR");
      continue;
    }
    out.push(find(a) === find(b) ? "YES" : "NO");
  } else if (cmd === "S") {
    const a = parseNum(parts[1] ?? "");
    if (a === null || a < 1 || a > n) {
      out.push("ERR");
      continue;
    }
    out.push(String(size[find(a)]));
  } else if (cmd === "C") {
    out.push(String(groups));
  } else {
    out.push("ERR");
  }
}

process.stdout.write(out.length > 0 ? out.join("\n") + "\n" : "");
process.exit(0);
