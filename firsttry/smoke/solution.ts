import * as fs from "fs";

const text: string = fs.readFileSync(0, "utf8");
let s: bigint = 0n;
for (const t of text.split(/\s+/)) {
  if (t !== "") s += BigInt(t);
}
process.stdout.write(s.toString() + "\n");
