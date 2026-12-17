import * as fs from "fs";

const data = fs.readFileSync(0, "utf8");
const lines = data.split(/\r?\n/);

let idx = 0;
while (idx < lines.length && lines[idx].trim() === "") idx++;
const n = parseInt(lines[idx++], 10);

const parent = new Int32Array(n + 1);
const size = new Int32Array(n + 1);
for (let i = 1; i <= n; i++) {
  parent[i] = i;
  size[i] = 1;
}
let groupCount = n;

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

function isValid(s: string): boolean {
  if (s.length === 0) return false;
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c < 48 || c > 57) return false;
  }
  return true;
}

const out: string[] = [];

for (; idx < lines.length; idx++) {
  const line = lines[idx];
  if (line === undefined) break;
  const trimmed = line.trim();
  if (trimmed === "") continue;
  const tokens = trimmed.split(" ");
  const cmd = tokens[0];

  if (cmd === "C") {
    out.push(String(groupCount));
  } else if (cmd === "S") {
    const aStr = tokens[1];
    if (aStr === undefined || !isValid(aStr)) {
      out.push("ERR");
      continue;
    }
    const a = Number(aStr);
    if (!(a >= 1 && a <= n)) {
      out.push("ERR");
      continue;
    }
    out.push(String(size[find(a)]));
  } else if (cmd === "U" || cmd === "Q") {
    const aStr = tokens[1];
    const bStr = tokens[2];
    if (
      aStr === undefined ||
      bStr === undefined ||
      !isValid(aStr) ||
      !isValid(bStr)
    ) {
      out.push("ERR");
      continue;
    }
    const a = Number(aStr);
    const b = Number(bStr);
    if (!(a >= 1 && a <= n) || !(b >= 1 && b <= n)) {
      out.push("ERR");
      continue;
    }
    const ra = find(a);
    const rb = find(b);
    if (cmd === "Q") {
      out.push(ra === rb ? "YES" : "NO");
    } else {
      if (ra !== rb) {
        if (size[ra] < size[rb]) {
          parent[ra] = rb;
          size[rb] += size[ra];
        } else {
          parent[rb] = ra;
          size[ra] += size[rb];
        }
        groupCount--;
      }
    }
  } else {
    out.push("ERR");
  }
}

if (out.length > 0) {
  process.stdout.write(out.join("\n") + "\n");
}
process.exit(0);
