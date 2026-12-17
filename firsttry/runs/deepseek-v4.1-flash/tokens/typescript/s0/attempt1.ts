import * as fs from "fs";

const isLetter = (c: string): boolean =>
  (c >= "A" && c <= "Z") || (c >= "a" && c <= "z");

const isDigit = (c: string): boolean => c >= "0" && c <= "9";

const isIdentStart = (c: string): boolean => isLetter(c) || c === "_";
const isIdentPart = (c: string): boolean => isLetter(c) || isDigit(c) || c === "_";

function tokenizeLine(line: string): string {
  const tokens: string[] = [];
  let i = 0;
  const n = line.length;

  while (i < n) {
    const ch = line[i];

    // Skip spaces and tabs
    if (ch === " " || ch === "\t") {
      i++;
      continue;
    }

    // ID
    if (isIdentStart(ch)) {
      const start = i;
      i++;
      while (i < n && isIdentPart(line[i])) i++;
      tokens.push("ID:" + line.slice(start, i));
      continue;
    }

    // INT
    if (isDigit(ch)) {
      const start = i;
      i++;
      while (i < n && isDigit(line[i])) i++;
      // If immediately followed by letter or _, error at first digit's column
      if (i < n && isIdentStart(line[i])) {
        return `ERR ${start + 1}`;
      }
      tokens.push("INT:" + line.slice(start, i));
      continue;
    }

    // STR
    if (ch === '"') {
      const start = i;
      i++;
      let ok = false;
      while (i < n) {
        const c = line[i];
        if (c === '"') {
          i++;
          ok = true;
          break;
        }
        if (c === "\\") {
          const backslashCol = i + 1;
          i++;
          if (i >= n) {
            // Missing closing quote (backslash at end, no char after)
            // Actually: backslash must be followed by one of " \ n t.
            // If end of line, it's a bad escape at backslash.
            return `ERR ${backslashCol}`;
          }
          const e = line[i];
          if (e !== '"' && e !== "\\" && e !== "n" && e !== "t") {
            return `ERR ${backslashCol}`;
          }
          i++;
          continue;
        }
        i++;
      }
      if (!ok) {
        return `ERR ${start + 1}`;
      }
      tokens.push("STR:" + line.slice(start, i));
      continue;
    }

    // OP
    if (i + 1 < n) {
      const two = line.slice(i, i + 2);
      if (
        two === "==" ||
        two === "!=" ||
        two === "<=" ||
        two === ">=" ||
        two === "&&" ||
        two === "||"
      ) {
        tokens.push("OP:" + two);
        i += 2;
        continue;
      }
    }
    if ("+-*/<>=!(){};".includes(ch)) {
      tokens.push("OP:" + ch);
      i++;
      continue;
    }

    // Any other character
    return `ERR ${i + 1}`;
  }

  return tokens.join(" ");
}

function main(): void {
  const input = fs.readFileSync(0, "utf8");
  const lines = input.split("\n");
  const out: string[] = [];

  for (let raw of lines) {
    // Remove trailing \r for CRLF inputs
    if (raw.endsWith("\r")) raw = raw.slice(0, -1);
    // Skip empty or only spaces/tabs
    let onlyBlank = true;
    for (const c of raw) {
      if (c !== " " && c !== "\t") {
        onlyBlank = false;
        break;
      }
    }
    if (onlyBlank) continue;
    out.push(tokenizeLine(raw));
  }

  if (out.length > 0) {
    process.stdout.write(out.join("\n") + "\n");
  }
}

main();
