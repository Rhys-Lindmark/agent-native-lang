import { readAll } from "https://deno.land/std@0.224.0/io/read_all.ts";

const decoder = new TextDecoder();

async function main(): Promise<void> {
  const inputBytes = await readAll(Deno.stdin);
  const input = decoder.decode(inputBytes);

  // Split into lines preserving structure
  const rawLines = input.split("\n");

  // First line is width
  if (rawLines.length === 0) {
    Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
    return;
  }

  const firstLine = rawLines[0].replace(/\r$/, "");

  // Validate width: decimal integer 1..200, no sign, no leading zero
  if (!/^[1-9][0-9]{0,2}$/.test(firstLine)) {
    Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
    return;
  }
  const W = parseInt(firstLine, 10);
  if (W < 1 || W > 200) {
    Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
    return;
  }

  // Rest of input is text
  const textLines = rawLines.slice(1).map((l) => l.replace(/\r$/, ""));

  // Build paragraphs: a paragraph is a run of lines containing at least one word
  const paragraphs: string[][] = [];
  let currentWords: string[] = [];
  let inParagraph = false;

  const isWordLine = (line: string): boolean => /\S/.test(line);

  for (const line of textLines) {
    if (isWordLine(line)) {
      inParagraph = true;
      // Split into words (maximal runs of non-space, non-newline chars)
      const words = line.split(/[ \t]+/).filter((w) => w.length > 0);
      for (const w of words) currentWords.push(w);
    } else {
      if (inParagraph) {
        paragraphs.push(currentWords);
        currentWords = [];
        inParagraph = false;
      }
    }
  }
  if (inParagraph && currentWords.length > 0) {
    paragraphs.push(currentWords);
  }

  // If no words, print nothing
  if (paragraphs.length === 0) {
    return;
  }

  const outLines: string[] = [];

  for (let p = 0; p < paragraphs.length; p++) {
    if (p > 0) outLines.push("");
    const words = paragraphs[p];
    const wrapped = wrapParagraph(words, W);
    for (const l of wrapped) outLines.push(l);
  }

  const output = outLines.map((l) => l + "\n").join("");
  Deno.stdout.writeSync(new TextEncoder().encode(output));
}

function wrapParagraph(words: string[], W: number): string[] {
  const result: string[] = [];
  let current = ""; // current output line content (without trailing newline)

  for (let i = 0; i < words.length; i++) {
    let word = words[i];

    if (word.length > W) {
      // Long word handling
      // If current line is not empty, flush it
      if (current.length > 0) {
        result.push(current);
        current = "";
      }
      // Cut into pieces of exactly W chars
      let pos = 0;
      while (word.length - pos >= W) {
        result.push(word.substring(pos, pos + W));
        pos += W;
      }
      const remainder = word.substring(pos);
      // remainder shorter than W begins next line
      current = remainder;
      // Note: if remainder is empty, current stays empty
      continue;
    }

    // Normal word
    if (current.length === 0) {
      current = word;
    } else if (current.length + 1 + word.length <= W) {
      current = current + " " + word;
    } else {
      result.push(current);
      current = word;
    }
  }

  if (current.length > 0) {
    result.push(current);
  }

  return result;
}

await main();
