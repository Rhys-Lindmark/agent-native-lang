const decoder = new TextDecoder();
const chunks: Uint8Array[] = [];
const buf = new Uint8Array(65536);
while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  chunks.push(buf.slice(0, n));
}
let total = 0;
for (const c of chunks) total += c.length;
const all = new Uint8Array(total);
let off = 0;
for (const c of chunks) {
  all.set(c, off);
  off += c.length;
}
const input = decoder.decode(all);

const lines = input.split("\n");

// Determine width from first line
const firstLine = lines.length > 0 ? lines[0] : "";
let width = -1;
if (/^(0|[1-9][0-9]*)$/.test(firstLine)) {
  const n = parseInt(firstLine, 10);
  if (n >= 1 && n <= 200) width = n;
}

if (width === -1) {
  Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
  Deno.exit(0);
}

// Rest of input is text
const restLines = lines.slice(1);

// Split into paragraphs: runs of lines containing at least one word
type Paragraph = string[];
const paragraphs: Paragraph[] = [];
let current: Paragraph = [];

function hasWord(line: string): boolean {
  return /[^ \n]/.test(line);
}

for (const line of restLines) {
  if (hasWord(line)) {
    current.push(line);
  } else {
    if (current.length > 0) {
      paragraphs.push(current);
      current = [];
    }
  }
}
if (current.length > 0) paragraphs.push(current);

// Extract words per paragraph
function getWords(paraLines: string[]): string[] {
  const words: string[] = [];
  for (const line of paraLines) {
    let i = 0;
    while (i < line.length) {
      while (i < line.length && (line[i] === " " || line[i] === "\n")) i++;
      if (i >= line.length) break;
      let j = i;
      while (j < line.length && line[j] !== " " && line[j] !== "\n") j++;
      words.push(line.substring(i, j));
      i = j;
    }
  }
  return words;
}

const out: string[] = [];

for (let p = 0; p < paragraphs.length; p++) {
  if (p > 0) out.push("");
  const words = getWords(paragraphs[p]);
  let curLine = "";

  for (const word of words) {
    if (word.length > width) {
      // Long word: flush current line first if non-empty
      if (curLine.length > 0) {
        out.push(curLine);
        curLine = "";
      }
      // Cut into pieces of exactly W
      let pos = 0;
      while (word.length - pos > width) {
        out.push(word.substring(pos, pos + width));
        pos += width;
      }
      // Remainder begins next line
      curLine = word.substring(pos);
    } else {
      if (curLine.length === 0) {
        curLine = word;
      } else if (curLine.length + 1 + word.length <= width) {
        curLine += " " + word;
      } else {
        out.push(curLine);
        curLine = word;
      }
    }
  }
  if (curLine.length > 0) out.push(curLine);
}

if (out.length === 0) {
  // print nothing
} else {
  Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
}
