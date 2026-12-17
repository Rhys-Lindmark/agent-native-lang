const decoder = new TextDecoder();
let raw = "";
const buf = new Uint8Array(4096);
while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  raw += decoder.decode(buf.subarray(0, n), { stream: true });
}
raw += decoder.decode();

const lines = raw.split("\n");

// First line: width
const widthLine = lines.length > 0 ? lines[0] : "";
let widthValid = /^[1-9][0-9]*$/.test(widthLine);
let W = 0;
if (widthValid) {
  W = parseInt(widthLine, 10);
  if (W < 1 || W > 200) widthValid = false;
}
if (!widthValid) {
  console.log("ERR");
  Deno.exit(0);
}

// Rest is text
const textLines = lines.slice(1);

// Split into paragraphs: runs of lines with at least one word
type Paragraph = string[];
const paragraphs: Paragraph[] = [];
let currentWords: string[] = [];
let inParagraph = false;

for (const line of textLines) {
  const words = line.split(/[ \n]+/).filter((w) => w.length > 0);
  if (words.length > 0) {
    currentWords.push(...words);
    inParagraph = true;
  } else {
    if (inParagraph) {
      paragraphs.push(currentWords);
      currentWords = [];
      inParagraph = false;
    }
  }
}
if (inParagraph) {
  paragraphs.push(currentWords);
}

if (paragraphs.length === 0) {
  Deno.exit(0);
}

function wrapParagraph(words: string[]): string[] {
  const out: string[] = [];
  let current = "";

  for (const word of words) {
    if (word.length > W) {
      if (current.length > 0) {
        out.push(current);
        current = "";
      }
      let rest = word;
      while (rest.length > W) {
        out.push(rest.slice(0, W));
        rest = rest.slice(W);
      }
      current = rest;
    } else {
      if (current.length === 0) {
        current = word;
      } else if (current.length + 1 + word.length <= W) {
        current += " " + word;
      } else {
        out.push(current);
        current = word;
      }
    }
  }
  if (current.length > 0) out.push(current);
  return out;
}

const resultLines: string[] = [];
for (let i = 0; i < paragraphs.length; i++) {
  if (i > 0) resultLines.push("");
  resultLines.push(...wrapParagraph(paragraphs[i]));
}

const output = resultLines.map((l) => l + "\n").join("");
await Deno.stdout.write(new TextEncoder().encode(output));
