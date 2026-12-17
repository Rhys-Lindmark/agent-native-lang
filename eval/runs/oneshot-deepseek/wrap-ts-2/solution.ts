async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  const total = chunks.reduce((s, c) => s + c.length, 0);
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }
  const input = decoder.decode(all);

  const nl = input.indexOf("\n");
  const firstLine = nl === -1 ? input : input.slice(0, nl);
  const rest = nl === -1 ? "" : input.slice(nl + 1);

  if (!/^[1-9][0-9]{0,2}$/.test(firstLine)) {
    await Deno.stdout.write(new TextEncoder().encode("ERR\n"));
    return;
  }
  const W = parseInt(firstLine, 10);
  if (W < 1 || W > 200) {
    await Deno.stdout.write(new TextEncoder().encode("ERR\n"));
    return;
  }

  // Split rest into lines, then group into paragraphs.
  const lines = rest.split("\n");
  const paragraphs: string[][] = [];
  let current: string[] = [];
  for (const line of lines) {
    const words = line.split(/[ \t]+/).filter((w) => w.length > 0);
    // Note: task says word is maximal run of chars other than space and newline.
    // Only space and newline separate words; tabs are not separators per spec.
    // Recompute with only space as separator:
    const words2 = line.split(" ").filter((w) => w.length > 0);
    void words;
    if (words2.length === 0) {
      if (current.length > 0) {
        paragraphs.push(current);
        current = [];
      }
    } else {
      current.push(...words2);
    }
  }
  if (current.length > 0) paragraphs.push(current);

  if (paragraphs.length === 0) return;

  const out: string[] = [];
  const enc = new TextEncoder();

  for (let p = 0; p < paragraphs.length; p++) {
    if (p > 0) out.push("");
    const words = paragraphs[p];
    let curLine = "";
    for (const word of words) {
      if (word.length > W) {
        // Long word: if current line non-empty, flush it first.
        if (curLine.length > 0) {
          out.push(curLine);
          curLine = "";
        }
        let i = 0;
        while (word.length - i > W) {
          out.push(word.slice(i, i + W));
          i += W;
        }
        // Remainder
        curLine = word.slice(i);
        // curLine is shorter than W (could be 0 if exact multiple? No:
        // loop continues while remaining > W, so remainder <= W. If exact
        // multiple, remainder == W which is fine as a line by itself, but
        // then it should start the next line and later words may follow.
        // Actually if remainder length == W, it can't have a space added,
        // so treat as full line. We'll let the normal logic handle it:
        // if curLine.length == W, next word forces new line. That's correct.
      } else {
        if (curLine.length === 0) {
          curLine = word;
        } else if (curLine.length + 1 + word.length <= W) {
          curLine += " " + word;
        } else {
          out.push(curLine);
          curLine = word;
        }
      }
    }
    if (curLine.length > 0) out.push(curLine);
  }

  let result = "";
  for (const line of out) {
    result += line + "\n";
  }
  await Deno.stdout.write(enc.encode(result));
}

await main();
