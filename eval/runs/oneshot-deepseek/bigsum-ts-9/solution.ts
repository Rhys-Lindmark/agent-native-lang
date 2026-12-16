const decoder = new TextDecoder();
const buf = new Uint8Array(1 << 16);
let input = "";
try {
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n));
  }
} catch (e) {
  if (!(e instanceof Deno.errors.BadResource)) throw e;
}

let total = 0n;
let prefix = 0n;
let maxPrefix = 0n;

for (const line of input.split("\n")) {
  const trimmed = line.trim();
  if (trimmed === "") continue;
  const x = BigInt(trimmed);
  total += x;
  prefix += x;
  if (prefix > maxPrefix) maxPrefix = prefix;
}

console.log(total.toString());
console.log(maxPrefix.toString());
