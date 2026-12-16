import { readAll } from "jsr:@std/io/read-all";

function encode(s: string): string {
  if (s.length === 0) return "";
  let result = "";
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    let count = 1;
    while (i + count < s.length && s[i + count] === ch) {
      count++;
    }
    result += count.toString() + ch;
    i += count;
  }
  return result;
}

function decode(s: string): string {
  if (s.length === 0) return "";
  let result = "";
  let i = 0;
  while (i < s.length) {
    // parse count
    let j = i;
    while (j < s.length && s[j] >= "0" && s[j] <= "9") {
      j++;
    }
    if (j === i) return "ERR"; // no digits
    const countStr = s.slice(i, j);
    if (countStr.length > 1 && countStr[0] === "0") return "ERR";
    if (countStr[0] === "0") return "ERR"; // count must be >= 1
    if (j >= s.length) return "ERR"; // no letter after digits
    const letter = s[j];
    if (!((letter >= "A" && letter <= "Z") || (letter >= "a" && letter <= "z"))) {
      return "ERR";
    }
    const count = parseInt(countStr, 10);
    if (!Number.isFinite(count) || count < 1) return "ERR";
    result += letter.repeat(count);
    i = j + 1;
  }
  return result;
}

const decoder = new TextDecoder();
const inputBytes = await readAll(Deno.stdin);
const input = decoder.decode(inputBytes);

const lines = input.split("\n");
const output: string[] = [];

for (let line of lines) {
  if (line.endsWith("\r")) line = line.slice(0, -1);
  if (line.length === 0) continue;
  const cmd = line[0];
  const rest = line.length >= 2 ? line.slice(2) : "";
  if (line.length < 1) continue;
  if (cmd === "E") {
    // validate: only letters
    let valid = true;
    for (const c of rest) {
      if (!((c >= "A" && c <= "Z") || (c >= "a" && c <= "z"))) {
        valid = false;
        break;
      }
    }
    if (!valid) {
      output.push("ERR");
    } else {
      output.push(encode(rest));
    }
  } else if (cmd === "D") {
    output.push(decode(rest));
  } else {
    // unknown command; ignore or ERR? Task says each line is E or D. Skip? 
    // We'll treat as ERR to be safe, but spec only defines E/D. Let's skip.
  }
}

if (output.length > 0) {
  console.log(output.join("\n"));
}
