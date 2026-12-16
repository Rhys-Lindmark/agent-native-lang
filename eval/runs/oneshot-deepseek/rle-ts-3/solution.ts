async function readAllStdin(): Promise<string> {
  const decoder = new TextDecoder();
  let result = "";
  const buf = new Uint8Array(4096);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    result += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  result += decoder.decode();
  return result;
}

function encode(s: string): string {
  let out = "";
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    let j = i + 1;
    while (j < s.length && s[j] === ch) j++;
    out += `${j - i}${ch}`;
    i = j;
  }
  return out;
}

function isLetter(c: string): boolean {
  return (c >= "A" && c <= "Z") || (c >= "a" && c <= "z");
}

function decode(s: string): string | null {
  let out = "";
  let i = 0;
  while (i < s.length) {
    // parse count
    const start = i;
    if (s[i] < "0" || s[i] > "9") return null;
    if (s[i] === "0") return null; // leading zero or zero count
    while (i < s.length && s[i] >= "0" && s[i] <= "9") i++;
    const countStr = s.slice(start, i);
    const count = Number(countStr);
    if (!Number.isFinite(count) || count < 1) return null;
    if (i >= s.length) return null; // missing letter
    const letter = s[i];
    if (!isLetter(letter)) return null;
    i++;
    out += letter.repeat(count);
  }
  return out;
}

const input = await readAllStdin();
const lines = input.split("\n");
const outputs: string[] = [];

for (let raw of lines) {
  if (raw.endsWith("\r")) raw = raw.slice(0, -1);
  if (raw === "") continue;
  if (raw.length < 2 || raw[1] !== " ") {
    // Not matching "E <s>" or "D <s>" format; skip? Task says each input line is that format.
    // Treat as invalid command: skip.
    continue;
  }
  const cmd = raw[0];
  const rest = raw.slice(2);
  if (cmd === "E") {
    outputs.push(encode(rest));
  } else if (cmd === "D") {
    const decoded = decode(rest);
    outputs.push(decoded === null ? "ERR" : decoded);
  } else {
    // Unknown command; skip.
    continue;
  }
}

const encoder = new TextEncoder();
const outStr = outputs.join("\n") + (outputs.length > 0 ? "\n" : "");
await Deno.stdout.write(encoder.encode(outStr));
