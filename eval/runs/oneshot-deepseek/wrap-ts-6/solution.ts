async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let input = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  input += decoder.decode();

  // Split first line (width) from the rest
  const nlIdx = input.indexOf("\n");
  let firstLine: string;
  let rest: string;
  if (nlIdx === -1) {
    firstLine = input;
    rest = "";
  } else {
    firstLine = input.slice(0, nlIdx);
    rest = input.slice(nlIdx + 1);
  }
  // Strip possible trailing \r on first line
  if (firstLine.endsWith("\r")) firstLine = firstLine.slice(0, -1);

  // Validate width: decimal integer 1..200, no sign, no leading zero
  if (!/^(?:[1-9][0-9]?|1[0-9][0-9]|200)$/.test(firstLine)) {
    await Deno.stdout.write(new TextEncoder().encode("ERR\n"));
    return;
  }
  const W = parseInt(firstLine, 10);
  if (W < 1 || W > 200) {
    await Deno.stdout.write(new TextEncoder().encode("ERR\n"));
    return;
  }

  // Split rest into lines
  const lines = rest.split("\n");
  // Remove trailing \r from each line
  for (let i = 0; i < lines.length; i++) {
    if (lines[i].endsWith("\r")) lines[i] = lines[i].slice(0, -1);
  }

  // Build paragraphs: runs of lines containing at least one word
  const paragraphs: string[][] = [];
  let current: string[] = [];
  for (const line of lines) {
    const words = line.split(/[ \t]+/).filter((w) => w.length > 0);
    if (words.length === 0) {
      if (current.length > 0) {
        paragraphs.push(current);
        current = [];
      }
    } else {
      for (const w of words) current.push(w);
    }
  }
  if (current.length > 0) paragraphs.push(current);

  if (paragraphs.length === 0) {
    return;
  }

  const out: string[] = [];

  for (let p = 0; p < paragraphs.length; p++) {
    if (p > 0) out.push("");
    const words = paragraphs[p];
    let line = "";
    for (const word of words) {
      if (word.length > W) {
        // Flush current line if non-empty
        if (line.length > 0) {
          out.push(line);
          line = "";
        }
        // Cut word into pieces of exactly W
        let idx = 0;
        while (word.length - idx > W) {
          out.push(word.slice(idx, idx + W));
          idx += W;
        }
        // Remainder becomes current line (may be empty if exact multiple)
        line = word.slice(idx);
      } else {
        if (line.length === 0) {
          line = word;
        } else if (line.length + 1 + word.length <= W) {
          line += " " + word;
        } else {
          out.push(line);
          line = word;
        }
      }
    }
    if (line.length > 0) out.push(line);
  }

  if (out.length === 0) return;
  const result = out.map((l) => l + "\n").join("");
  await Deno.stdout.write(new TextEncoder().encode(result));
}

await main();
