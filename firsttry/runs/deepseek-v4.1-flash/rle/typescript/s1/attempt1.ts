import * as fs from "fs";

function encode(s: string): string {
  let out = "";
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    let j = i + 1;
    while (j < s.length && s[j] === ch) j++;
    out += (j - i).toString() + ch;
    i = j;
  }
  return out;
}

function decode(s: string): string | null {
  let out = "";
  let i = 0;
  while (i < s.length) {
    if (s[i] < "0" || s[i] > "9") return null;
    let start = i;
    if (s[i] === "0") return null;
    while (i < s.length && s[i] >= "0" && s[i] <= "9") i++;
    const countStr = s.slice(start, i);
    if (i >= s.length) return null;
    const ch = s[i];
    if (!((ch >= "A" && ch <= "Z") || (ch >= "a" && ch <= "z"))) return null;
    i++;
    const count = parseInt(countStr, 10);
    out += ch.repeat(count);
  }
  return out;
}

const data = fs.readFileSync(0, "utf8");
const lines = data.split("\n");
const results: string[] = [];
for (let line of lines) {
  if (line.endsWith("\r")) line = line.slice(0, -1);
  if (line.length === 0) continue;
  const cmd = line[0];
  if (line.length < 2 || line[1] !== " ") continue;
  const rest = line.slice(2);
  if (cmd === "E") {
    results.push(encode(rest));
  } else if (cmd === "D") {
    const r = decode(rest);
    results.push(r === null ? "ERR" : r);
  }
}
process.stdout.write(results.join("\n") + (results.length ? "\n" : ""));
