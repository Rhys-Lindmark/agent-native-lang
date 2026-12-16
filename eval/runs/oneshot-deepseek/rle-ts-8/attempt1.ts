function encode(s: string): string {
  if (s.length === 0) return "";
  let result = "";
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    let count = 0;
    while (i < s.length && s[i] === ch) {
      count++;
      i++;
    }
    result += count.toString() + ch;
  }
  return result;
}

function decode(s: string): string | null {
  let result = "";
  let i = 0;
  while (i < s.length) {
    if (!/[0-9]/.test(s[i])) return null;
    let start = i;
    while (i < s.length && /[0-9]/.test(s[i])) i++;
    const numStr = s.slice(start, i);
    if (numStr.length === 0) return null;
    if (numStr.length > 1 && numStr[0] === "0") return null;
    if (numStr === "0") return null;
    if (i >= s.length) return null;
    const ch = s[i];
    if (!/[A-Za-z]/.test(ch)) return null;
    i++;
    const count = parseInt(numStr, 10);
    result += ch.repeat(count);
  }
  return result;
}

const decoder = new TextDecoder();
const encoder = new TextEncoder();

async function main() {
  const buf = new Uint8Array(1 << 16);
  let leftover = "";
  const outParts: string[] = [];
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    leftover += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = leftover.indexOf("\n")) >= 0) {
      const line = leftover.slice(0, idx);
      leftover = leftover.slice(idx + 1);
      processLine(line);
    }
  }
  leftover += decoder.decode();
  if (leftover.length > 0) {
    processLine(leftover);
  }

  function processLine(line: string) {
    if (line.length === 0) return;
    if (line.length < 2 || line[1] !== " ") return;
    const cmd = line[0];
    const rest = line.slice(2);
    if (cmd === "E") {
      outParts.push(encode(rest) + "\n");
    } else if (cmd === "D") {
      const d = decode(rest);
      outParts.push((d === null ? "ERR" : d) + "\n");
    }
  }

  await Deno.stdout.write(encoder.encode(outParts.join("")));
}

await main();
