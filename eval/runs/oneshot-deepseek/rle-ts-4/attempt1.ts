// Run-length encode/decode program for Deno 2
// Reads lines from stdin, writes results to stdout.

function encode(s: string): string {
  let out = "";
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    let j = i;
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
    // Parse digits
    let start = i;
    while (i < s.length && s[i] >= "0" && s[i] <= "9") i++;
    if (i === start) return null; // no digits
    const digits = s.substring(start, i);
    if (digits.length > 1 && digits[0] === "0") return null; // leading zero
    if (digits === "0") return null; // count must be >= 1
    if (i >= s.length) return null; // missing letter
    const letter = s[i];
    if (!((letter >= "A" && letter <= "Z") || (letter >= "a" && letter <= "z"))) {
      return null;
    }
    i++;
    const count = parseInt(digits, 10);
    out += letter.repeat(count);
  }
  return out;
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const encoder = new TextEncoder();
  const buf = new Uint8Array(65536);
  let pending = "";

  const write = (line: string): void => {
    Deno.stdout.writeSync(encoder.encode(line + "\n"));
  };

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    pending += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = pending.indexOf("\n")) !== -1) {
      let line = pending.substring(0, idx);
      pending = pending.substring(idx + 1);
      if (line.endsWith("\r")) line = line.substring(0, line.length - 1);
      processLine(line, write);
    }
  }
  if (pending.length > 0) {
    let line = pending;
    if (line.endsWith("\r")) line = line.substring(0, line.length - 1);
    processLine(line, write);
  }
}

function processLine(line: string, write: (s: string) => void): void {
  if (line.length === 0) return; // skip completely empty lines
  const cmd = line[0];
  if (line.length >= 2 && line[1] !== " ") return; // malformed command
  const rest = line.length >= 2 ? line.substring(2) : "";
  if (cmd === "E") {
    write(encode(rest));
  } else if (cmd === "D") {
    const r = decode(rest);
    write(r === null ? "ERR" : r);
  }
  // Unknown commands: ignore (not specified, but safe)
}

main();
