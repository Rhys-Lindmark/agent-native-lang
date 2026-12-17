import * as fs from "fs";

const stdin = fs.readFileSync(0, "utf8");
const lines = stdin.split("\n");

const isDigit = (c: string): boolean => c >= "0" && c <= "9";
const isLetter = (c: string): boolean =>
  (c >= "A" && c <= "Z") || (c >= "a" && c <= "z");
const isIdStart = (c: string): boolean => isLetter(c) || c === "_";
const isIdChar = (c: string): boolean => isLetter(c) || isDigit(c) || c === "_";

const ops2 = ["==", "!=", "<=", ">=", "&&", "||"];
const ops1 = "+-*/<>=!(){};";

function tokenize(line: string): string[] | { err: number } {
  const tokens: string[] = [];
  let i = 0;
  const n = line.length;
  while (i < n) {
    const c = line[i];
    if (c === " " || c === "\t") {
      i++;
      continue;
    }
    if (isIdStart(c)) {
      let j = i + 1;
      while (j < n && isIdChar(line[j])) j++;
      tokens.push("ID:" + line.slice(i, j));
      i = j;
      continue;
    }
    if (isDigit(c)) {
      let j = i + 1;
      while (j < n && isDigit(line[j])) j++;
      if (j < n && isIdStart(line[j])) {
        return { err: i + 1 };
      }
      tokens.push("INT:" + line.slice(i, j));
      i = j;
      continue;
    }
    if (c === '"') {
      let j = i + 1;
      let ok = false;
      while (j < n) {
        const d = line[j];
        if (d === '"') {
          j++;
          ok = true;
          break;
        }
        if (d === "\\") {
          const e = j + 1 < n ? line[j + 1] : "";
          if (e === '"' || e === "\\" || e === "n" || e === "t") {
            j += 2;
            continue;
          } else {
            return { err: j + 1 };
          }
        }
        j++;
      }
      if (!ok) {
        return { err: i + 1 };
      }
      tokens.push("STR:" + line.slice(i, j));
      i = j;
      continue;
    }
    let matched = false;
    for (const op of ops2) {
      if (line.startsWith(op, i)) {
        tokens.push("OP:" + op);
        i += op.length;
        matched = true;
        break;
      }
    }
    if (matched) continue;
    if (ops1.includes(c)) {
      tokens.push("OP:" + c);
      i++;
      continue;
    }
    return { err: i + 1 };
  }
  return tokens;
}

const out: string[] = [];
for (const line of lines) {
  if (line.trim() === "") continue;
  const result = tokenize(line);
  if (Array.isArray(result)) {
    out.push(result.join(" "));
  } else {
    out.push("ERR " + result.err);
  }
}
process.stdout.write(out.join("\n") + (out.length > 0 ? "\n" : ""));
