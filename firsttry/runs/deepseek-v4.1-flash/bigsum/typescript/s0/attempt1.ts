import * as fs from 'node:fs';

function main(): void {
  const data = fs.readFileSync(0, 'utf8');
  const lines = data.split('\n');
  let sum = 0n;
  let cur = 0n;
  let maxPrefix = 0n;
  for (const line of lines) {
    const t = line.trim();
    if (t === '') continue;
    let v: bigint;
    try {
      v = BigInt(t);
    } catch {
      fs.writeFileSync(1, 'ERR\n');
      return;
    }
    sum += v;
    cur += v;
    if (cur > maxPrefix) maxPrefix = cur;
  }
  fs.writeFileSync(1, sum.toString() + '\n' + maxPrefix.toString() + '\n');
}

main();
