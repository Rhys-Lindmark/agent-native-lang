async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const input = decoder.decode(await Deno.readAll(Deno.stdin));

  // Split off the first line (k), rest is text.
  const nl = input.indexOf("\n");
  let kLine: string;
  let text: string;
  if (nl === -1) {
    kLine = input;
    text = "";
  } else {
    kLine = input.slice(0, nl);
    text = input.slice(nl + 1);
  }

  // Parse k. Trim trailing \r in case of CRLF.
  const k = parseInt(kLine.replace(/\r$/, "").trim(), 10);
  const kk = Number.isNaN(k) ? 0 : k;

  // Tokenize: maximal runs of [a-z0-9] after lowercasing A-Z.
  const counts = new Map<string, number>();
  const isWordChar = (c: number): boolean =>
    (c >= 97 && c <= 122) || (c >= 48 && c <= 57); // a-z, 0-9

  let cur: string[] = [];
  const flush = (): void => {
    if (cur.length > 0) {
      const w = cur.join("");
      counts.set(w, (counts.get(w) ?? 0) + 1);
      cur = [];
    }
  };

  for (let i = 0; i < text.length; i++) {
    let c = text.charCodeAt(i);
    // Convert A-Z to a-z
    if (c >= 65 && c <= 90) c += 32;
    if (isWordChar(c)) {
      cur.push(String.fromCharCode(c));
    } else {
      flush();
    }
  }
  flush();

  if (kk <= 0 || counts.size === 0) {
    return;
  }

  const entries: Array<[string, number]> = Array.from(counts.entries());
  entries.sort((a, b) => {
    if (b[1] !== a[1]) return b[1] - a[1];
    // ascending byte order
    if (a[0] < b[0]) return -1;
    if (a[0] > b[0]) return 1;
    return 0;
  });

  const limit = Math.min(kk, entries.length);
  const out: string[] = [];
  for (let i = 0; i < limit; i++) {
    const [w, c] = entries[i];
    out.push(`${w} ${c}`);
  }
  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + (out.length > 0 ? "\n" : "")));
}

await main();
