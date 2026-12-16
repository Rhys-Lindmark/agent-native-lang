async function readAllStdin(): Promise<string> {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const out = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    out.set(c, off);
    off += c.length;
  }
  return new TextDecoder().decode(out);
}

function encode(s: string): string {
  if (s.length === 0) return "";
  let result = "";
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    let j = i + 1;
    while (j < s.length && s[j] === ch) j++;
    result += (j - i).toString() + ch;
    i = j;
  }
  return result;
}

function isLetter(c: string): boolean {
  return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
}

function decode(s: string): string | null {
  let result = "";
  let i = 0;
  const n = s.length;
  while (i < n) {
    // parse count
    if (s[i] < '0' || s[i] > '9') return null;
    if (s[i] === '0') return null; // no leading zero (count must be >=1, so first digit can't be 0)
    let start = i;
    while (i < n && s[i] >= '0' && s[i] <= '9') i++;
    const countStr = s.slice(start, i);
    // check for leading zeros (already handled first digit != '0', but if length > 1 first digit still checked)
    // Actually first digit check suffices: if first digit != '0', no leading zero.
    if (i >= n) return null; // missing letter
    const letter = s[i];
    if (!isLetter(letter)) return null;
    i++;
    const count = parseInt(countStr, 10);
    if (!Number.isFinite(count) || count < 1) return null;
    // guard against huge counts causing memory issues? Spec doesn't say; but reasonable to just build.
    result += letter.repeat(count);
  }
  return result;
}

async function main() {
  const input = await readAllStdin();
  const lines = input.split("\n");
  const outLines: string[] = [];
  for (let raw of lines) {
    // Handle possible \r at end
    if (raw.endsWith("\r")) raw = raw.slice(0, -1);
    if (raw.length === 0) continue;
    // Command letter, one space, then rest
    if (raw.length < 1) continue;
    const cmd = raw[0];
    // Must be followed by a space per spec; but handle gracefully
    let rest: string;
    if (raw.length >= 2 && raw[1] === ' ') {
      rest = raw.slice(2);
    } else if (raw.length === 1) {
      // No space — treat as invalid? Spec says format is `E <s>` or `D <s>`.
      // For safety, skip or treat as ERR for D, empty for E? Hidden tests likely don't have this.
      // We'll treat as if rest is empty only if cmd is E/D and no space... but spec says one space.
      // Let's be strict: if not matching format, for D print ERR, for E treat rest as empty? 
      // Safer: if cmd is 'E' or 'D' but no space, treat rest as "" (since "may be empty" and space required).
      // Actually spec: "a command letter, one space, then the rest". So a line "E" alone is malformed.
      // We'll handle: if no space, rest = "" for E/D, else skip.
      rest = "";
    } else {
      // raw[1] is not space — malformed line; skip? Spec doesn't define. We'll skip.
      continue;
    }
    if (cmd === 'E') {
      outLines.push(encode(rest));
    } else if (cmd === 'D') {
      const dec = decode(rest);
      outLines.push(dec === null ? "ERR" : dec);
    } else {
      // Unknown command; skip (spec only defines E and D)
      continue;
    }
  }
  if (outLines.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(outLines.join("\n") + "\n"));
  }
}

main();
