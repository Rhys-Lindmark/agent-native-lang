import { readAll } from "jsr:@std/io/read-all";

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const input = decoder.decode(await readAll(Deno.stdin));

  // Find the first line
  const nlIndex = input.indexOf("\n");
  const firstLine = nlIndex === -1 ? input : input.slice(0, nlIndex);
  const rest = nlIndex === -1 ? "" : input.slice(nlIndex + 1);

  // Validate width
  if (!/^[1-9][0-9]*$/.test(firstLine) && !/^0$/.test(firstLine)) {
    // Note: 0 is not allowed (1..200), and leading zeros not allowed
    // Actually regex: no sign, no leading zero, decimal integer 1..200
    if (!/^[1-9][0-9]*$/.test(firstLine)) {
      Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
      return;
    }
  }
  // Re-validate strictly
  if (!/^[1-9][0-9]*$/.test(firstLine)) {
    Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
    return;
  }
  const W = parseInt(firstLine, 10);
  if (W < 1 || W > 200) {
    Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
    return;
  }

  // Split rest into lines
  const lines = rest.split("\n");
  // If rest ends with newline, split produces trailing empty string; that's fine (empty line)

  // Group into paragraphs: paragraph = consecutive lines with at least one word
  type Paragraph = string[]; // list of words
  const paragraphs: Paragraph[] = [];
  let current: Paragraph | null = null;

  for (const line of lines) {
    // Get words in this line
    const words = line.split(/[ \t]+/).filter((w) => w.length > 0);
    // Note: spec says space and newline separate words. Tabs? The spec says "characters other than space and newline" — so tab is part of a word? Let's re-read.
    // "A word is a maximal run of characters other than space and newline."
    // So only ' ' and '\n' are separators. Tab is part of a word!
    // Let's redo: split on space only.
    const words2 = line.split(" ").filter((w) => w.length > 0);
    if (words2.length === 0) {
      // blank line: end current paragraph
      if (current !== null) {
        paragraphs.push(current);
        current = null;
      }
    } else {
      if (current === null) {
        current = [];
      }
      for (const w of words2) current.push(w);
    }
  }
  if (current !== null) {
    paragraphs.push(current);
  }

  if (paragraphs.length === 0) {
    return;
  }

  // Wrap each paragraph
  const outputLines: string[] = [];
  const wrappedParas: string[][] = [];

  for (const para of paragraphs) {
    const out: string[] = [];
    let curLine = "";

    for (const word of para) {
      if (word.length > W) {
        // Long word: cut into pieces of exactly W
        // "A word longer than W starts a new line (unless the current line is empty)"
        if (curLine.length > 0) {
          out.push(curLine);
          curLine = "";
        }
        let remaining = word;
        while (remaining.length > W) {
          out.push(remaining.slice(0, W));
          remaining = remaining.slice(W);
        }
        // remainder shorter than W begins the next line
        curLine = remaining;
      } else {
        // Normal word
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
    if (curLine.length > 0) {
      out.push(curLine);
    }
    wrappedParas.push(out);
  }

  const encoder = new TextEncoder();
  const resultParts: string[] = [];
  for (let i = 0; i < wrappedParas.length; i++) {
    if (i > 0) {
      resultParts.push("");
    }
    for (const line of wrappedParas[i]) {
      resultParts.push(line);
    }
  }
  if (resultParts.length === 0) return;
  const output = resultParts.map((l) => l + "\n").join("");
  Deno.stdout.writeSync(encoder.encode(output));
}

await main();
