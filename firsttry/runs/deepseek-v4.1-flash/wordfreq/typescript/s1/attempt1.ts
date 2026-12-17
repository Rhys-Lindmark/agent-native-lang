import * as fs from "fs";

function main(): void {
  let input: string;
  try {
    input = fs.readFileSync(0, "utf8");
  } catch {
    process.stdout.write("ERR\n");
    process.exit(0);
  }

  let k = 0;
  let text = "";

  const nl = input.indexOf("\n");
  if (nl === -1) {
    const first = input.trim();
    k = parseInt(first, 10);
    if (isNaN(k)) k = 0;
    text = "";
  } else {
    const first = input.slice(0, nl).trim();
    k = parseInt(first, 10);
    if (isNaN(k)) k = 0;
    text = input.slice(nl + 1);
  }

  if (k < 0) k = 0;
  if (k > 1000) k = 1000;

  const counts = new Map<string, number>();
  let current = "";

  const flush = (): void => {
    if (current.length > 0) {
      counts.set(current, (counts.get(current) ?? 0) + 1);
      current = "";
    }
  };

  for (let i = 0; i < text.length; i++) {
    const c = text.charCodeAt(i);
    if (c >= 65 && c <= 90) {
      current += String.fromCharCode(c + 32);
    } else if ((c >= 97 && c <= 122) || (c >= 48 && c <= 57)) {
      current += text[i];
    } else {
      flush();
    }
  }
  flush();

  const entries = Array.from(counts.entries());
  entries.sort((a, b) => {
    if (b[1] !== a[1]) return b[1] - a[1];
    if (a[0] < b[0]) return -1;
    if (a[0] > b[0]) return 1;
    return 0;
  });

  const limit = Math.min(k, entries.length);
  let out = "";
  for (let i = 0; i < limit; i++) {
    out += entries[i][0] + " " + entries[i][1] + "\n";
  }
  process.stdout.write(out);
  process.exit(0);
}

main();
