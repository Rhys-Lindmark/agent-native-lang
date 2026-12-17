import * as fs from "fs";

function gcd(a: bigint, b: bigint): bigint {
  a = a < 0n ? -a : a;
  b = b < 0n ? -b : b;
  while (b !== 0n) {
    const t = a % b;
    a = b;
    b = t;
  }
  return a;
}

function main(): void {
  const data = fs.readFileSync(0, "utf8");
  const lines = data.split("\n");
  // If the input ends with a newline, the last element is an empty string
  // that does not correspond to an actual line. Remove it.
  if (lines.length > 0 && lines[lines.length - 1] === "") {
    lines.pop();
  }

  const values: bigint[] = [];
  let errorLine = -1;

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (line === "") {
      continue;
    }
    // Validate: optional '-' followed by one or more digits
    let valid = true;
    let start = 0;
    if (line[0] === "-") {
      start = 1;
    }
    if (start >= line.length) {
      valid = false;
    } else {
      for (let j = start; j < line.length; j++) {
        const c = line.charCodeAt(j);
        if (c < 48 || c > 57) {
          valid = false;
          break;
        }
      }
    }
    if (!valid) {
      errorLine = i + 1;
      break;
    }
    const v = BigInt(line);
    if (v < -1000000000n || v > 1000000000n) {
      errorLine = i + 1;
      break;
    }
    values.push(v);
  }

  if (errorLine !== -1) {
    process.stdout.write("ERR " + errorLine + "\n");
    return;
  }

  if (values.length === 0) {
    process.stdout.write("EMPTY\n");
    return;
  }

  let sum = 0n;
  let min = values[0];
  let max = values[0];
  for (const v of values) {
    sum += v;
    if (v < min) min = v;
    if (v > max) max = v;
  }

  const sorted = values.slice().sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
  const median = sorted[Math.floor((sorted.length - 1) / 2)];

  const count = BigInt(values.length);
  let p = sum;
  let q = count;
  const g = gcd(p, q);
  p /= g;
  q /= g;
  if (q < 0n) {
    p = -p;
    q = -q;
  }

  const out =
    "sum " + sum.toString() + "\n" +
    "min " + min.toString() + " max " + max.toString() + "\n" +
    "median " + median.toString() + "\n" +
    "mean " + p.toString() + "/" + q.toString() + "\n";
  process.stdout.write(out);
}

main();
