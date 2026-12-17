import * as fs from "fs";

function main(): void {
  let data: string;
  try {
    data = fs.readFileSync(0, "utf8");
  } catch {
    data = "";
  }

  // Split into first line (width) and the rest
  const nlIndex = data.indexOf("\n");
  let firstLine: string;
  let rest: string;
  if (nlIndex === -1) {
    firstLine = data;
    rest = "";
  } else {
    firstLine = data.slice(0, nlIndex);
    rest = data.slice(nlIndex + 1);
  }

  // Strip a trailing \r from the first line if present (handle CRLF)
  if (firstLine.endsWith("\r")) {
    firstLine = firstLine.slice(0, -1);
  }

  // Validate width
  if (!/^[1-9][0-9]*$/.test(firstLine)) {
    process.stdout.write("ERR\n");
    process.exit(0);
  }
  const W = parseInt(firstLine, 10);
  if (!Number.isFinite(W) || W < 1 || W > 200) {
    process.stdout.write("ERR\n");
    process.exit(0);
  }

  // Normalize line endings in rest
  rest = rest.replace(/\r\n/g, "\n").replace(/\r/g, "\n");

  // Split into lines
  const lines = rest.split("\n");

  // Group into paragraphs: a paragraph is a run of lines containing at least one word
  const paragraphs: string[][] = [];
  let current: string[] = [];
  for (const line of lines) {
    const hasWord = /[^ \n]/.test(line);
    if (hasWord) {
      current.push(line);
    } else {
      if (current.length > 0) {
        paragraphs.push(current);
        current = [];
      }
    }
  }
  if (current.length > 0) {
    paragraphs.push(current);
  }

  // Process each paragraph
  const outputParagraphs: string[] = [];
  for (const paraLines of paragraphs) {
    // Collect words
    const words: string[] = [];
    for (const line of paraLines) {
      const parts = line.split(" ");
      for (const p of parts) {
        if (p.length > 0) {
          words.push(p);
        }
      }
    }

    const outLines: string[] = [];
    let curLine = "";

    for (const word of words) {
      if (word.length > W) {
        // Long word handling
        // First, if current line is non-empty, flush it
        if (curLine.length > 0) {
          outLines.push(curLine);
          curLine = "";
        }
        // Break the word into pieces of W
        let i = 0;
        while (i + W < word.length) {
          outLines.push(word.slice(i, i + W));
          i += W;
        }
        // Remainder (shorter than W) begins the next line
        curLine = word.slice(i);
      } else {
        if (curLine.length === 0) {
          curLine = word;
        } else if (curLine.length + 1 + word.length <= W) {
          curLine = curLine + " " + word;
        } else {
          outLines.push(curLine);
          curLine = word;
        }
      }
    }
    if (curLine.length > 0) {
      outLines.push(curLine);
    }

    outputParagraphs.push(outLines.join("\n"));
  }

  if (outputParagraphs.length === 0) {
    // No words: print nothing
    process.exit(0);
  }

  const result = outputParagraphs.join("\n\n") + "\n";
  process.stdout.write(result);
  process.exit(0);
}

main();
