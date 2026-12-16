// Read all of stdin
const input = await new Response(Deno.stdin.readable).text();
const lines = input.split("\n");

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
  // Valid encoding: sequence of <count><letter> pairs.
  // count: decimal integer >= 1, no leading zeros.
  // letter: A-Z or a-z.
  let i = 0;
  let result = "";
  while (i < s.length) {
    // Parse count
    const start = i;
    if (i >= s.length || s[i] < "0" || s[i] > "9") return null;
    // No leading zeros: if first digit is '0', invalid (since count >= 1)
    if (s[i] === "0") return null;
    while (i < s.length && s[i] >= "0" && s[i] <= "9") {
      i++;
    }
    if (i === start) return null;
    const countStr = s.slice(start, i);
    // Parse letter
    if (i >= s.length) return null;
    const ch = s[i];
    if (!((ch >= "A" && ch <= "Z") || (ch >= "a" && ch <= "z"))) return null;
    i++;
    const count = parseInt(countStr, 10);
    if (!Number.isFinite(count) || count < 1) return null;
    result += ch.repeat(count);
  }
  return result;
}

const out: string[] = [];
for (const line of lines) {
  if (line.length === 0) continue;
  const cmd = line[0];
  const rest = line.length >= 2 ? line.slice(2) : "";
  if (cmd === "E") {
    if (line.length < 2 || line[1] !== " ") {
      // Shouldn't happen per spec, but be safe
      out.push("ERR");
      continue;
    }
    out.push(encode(rest));
  } else if (cmd === "D") {
    if (line.length < 2 || line[1] !== " ") {
      out.push("ERR");
      continue;
    }
    const decoded = decode(rest);
    out.push(decoded === null ? "ERR" : decoded);
  } else {
    out.push("ERR");
  }
}

// Write output, preserving trailing newline semantics: join with \n
// The expected output has newline after each result line.
if (out.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}
