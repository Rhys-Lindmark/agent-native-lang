// Read all of stdin
let input = "";
try {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  input += decoder.decode();
} catch {
  // If reading fails, treat as empty
}

// Split off the first line (width)
const nlIndex = input.indexOf("\n");
let firstLine: string;
let rest: string;
if (nlIndex === -1) {
  firstLine = input;
  rest = "";
} else {
  firstLine = input.slice(0, nlIndex);
  rest = input.slice(nlIndex + 1);
}

// Validate width: decimal integer 1..200, no sign, no leading zero
function validWidth(s: string): boolean {
  if (s.length === 0) return false;
  if (s.length > 1 && s[0] === "0") return false;
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c < 48 || c > 57) return false;
  }
  // parse safely
  let val = 0;
  for (let i = 0; i < s.length; i++) {
    val = val * 10 + (s.charCodeAt(i) - 48);
    if (val > 200) return false;
  }
  return val >= 1 && val <= 200;
}

if (!validWidth(firstLine)) {
  Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
} else {
  const W = parseInt(firstLine, 10);

  // Split rest into lines
  const lines = rest.length === 0 ? [] : rest.split("\n");

  // Group into paragraphs: runs of lines containing at least one word
  const paragraphs: string[][] = [];
  let current: string[] = [];
  for (const line of lines) {
    // A line has a word if it contains a non-space, non-newline character
    let hasWord = false;
    for (let i = 0; i < line.length; i++) {
      const c = line[i];
      if (c !== " " && c !== "\n" && c !== "\r" && c !== "\t") {
        hasWord = true;
        break;
      }
    }
    if (hasWord) {
      current.push(line);
    } else {
      if (current.length > 0) {
        paragraphs.push(current);
        current = [];
      }
    }
  }
  if (current.length > 0) paragraphs.push(current);

  // Wrap each paragraph
  const outputParagraphs: string[][] = [];

  for (const paraLines of paragraphs) {
    // Extract words from paragraph
    const words: string[] = [];
    for (const line of paraLines) {
      // Split by spaces (maximal runs of non-space, non-newline chars)
      let i = 0;
      while (i < line.length) {
        // skip spaces
        while (i < line.length && (line[i] === " " || line[i] === "\t" || line[i] === "\r")) i++;
        if (i >= line.length) break;
        let start = i;
        while (i < line.length && line[i] !== " " && line[i] !== "\t" && line[i] !== "\r" && line[i] !== "\n") i++;
        words.push(line.slice(start, i));
      }
    }

    const outLines: string[] = [];
    let curLine = "";

    for (const word of words) {
      if (word.length > W) {
        // If current line is non-empty, push it
        if (curLine.length > 0) {
          outLines.push(curLine);
          curLine = "";
        }
        // Cut word into pieces of exactly W
        let pos = 0;
        while (word.length - pos > W) {
          outLines.push(word.slice(pos, pos + W));
          pos += W;
        }
        // Remainder begins the next line
        curLine = word.slice(pos);
      } else {
        if (curLine.length === 0) {
          curLine = word;
        } else if (curLine.length + 1 + word.length <= W) {
          curLine += " " + word;
        } else {
          outLines.push(curLine);
          curLine = word;
        }
      }
    }
    if (curLine.length > 0) outLines.push(curLine);
    outputParagraphs.push(outLines);
  }

  // Build output
  const encoder = new TextEncoder();
  if (outputParagraphs.length > 0) {
    const parts: string[] = [];
    for (let p = 0; p < outputParagraphs.length; p++) {
      for (const l of outputParagraphs[p]) {
        parts.push(l + "\n");
      }
      if (p < outputParagraphs.length - 1) {
        parts.push("\n");
      }
    }
    Deno.stdout.writeSync(encoder.encode(parts.join("")));
  }
}
