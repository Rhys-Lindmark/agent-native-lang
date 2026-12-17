import * as readline from "readline";

function isValidBase(s: string): boolean {
  if (!/^[1-9][0-9]*$/.test(s)) return false;
  const n = parseInt(s, 10);
  return n >= 2 && n <= 36;
}

function digitValue(c: string): number {
  const code = c.charCodeAt(0);
  if (code >= 48 && code <= 57) return code - 48;
  if (code >= 65 && code <= 90) return code - 65 + 10;
  if (code >= 97 && code <= 122) return code - 97 + 10;
  return -1;
}

function convert(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length !== 3) return "ERR";
  const [fStr, tStr, dStr] = tokens as [string, string, string];
  if (!isValidBase(fStr) || !isValidBase(tStr)) return "ERR";
  const F = parseInt(fStr, 10);
  const T = parseInt(tStr, 10);
  if (dStr.length === 0) return "ERR";

  const LIMIT = 18446744073709551616n; // 2^64
  let value = 0n;
  const Fb = BigInt(F);
  for (let i = 0; i < dStr.length; i++) {
    const dv = digitValue(dStr[i]!);
    if (dv < 0 || dv >= F) return "ERR";
    value = value * Fb + BigInt(dv);
    if (value >= LIMIT) {
      // still need to validate remaining digits
      for (let j = i + 1; j < dStr.length; j++) {
        const dv2 = digitValue(dStr[j]!);
        if (dv2 < 0 || dv2 >= F) return "ERR";
      }
      return "OVERFLOW";
    }
  }

  if (value === 0n) return "0";
  const Tb = BigInt(T);
  let out = "";
  while (value > 0n) {
    const rem = Number(value % Tb);
    out = "0123456789abcdefghijklmnopqrstuvwxyz"[rem]! + out;
    value = value / Tb;
  }
  return out;
}

const rl = readline.createInterface({ input: process.stdin, terminal: false });
rl.on("line", (line: string) => {
  process.stdout.write(convert(line) + "\n");
});
rl.on("close", () => {
  process.exit(0);
});
