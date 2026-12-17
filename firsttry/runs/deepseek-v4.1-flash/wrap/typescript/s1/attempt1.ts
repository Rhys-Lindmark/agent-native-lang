import * as fs from "node:fs";

function main(): void {
  const data: string = fs.readFileSync(0, "utf8");

  // Parse first line as width
  const firstNewline = data.indexOf("\n");
  const firstLine = firstNewline === -1 ? data : data.slice(0, firstNewline);
  const rest = firstNewline === -1 ? "" : data.slice(firstNewline + 1);

  if (!/^[1-9][0-9]{0,2}$/.test(firstLine)) {
    process.stdout.write("ERR\n");
    return;
  }
  const W = parseInt(firstLine, 10);
  if (W < 1 || W > 200) {
    process.stdout.write("ERR\n");
    return;
  }

  // Split rest into paragraphs separated by blank lines
  const lines = rest.split("\n");
  const paragraphs: string[][] = [];
  let currentWords: string[] = [];

  const flushParagraph = () => {
    if (currentWords.length > 0) {
      paragraphs.push(currentWords);
      currentWords = [];
    }
  };

  for (const line of lines) {
    const words = line.split(/[ \t]+/).filter((w) => w.length > 0);
    if (words.length === 0) {
      flushParagraph();
    } else {
      for (const w of words) currentWords.push(w);
    }
  }
  flushParagraph();

  if (paragraphs.length === 0) {
    return;
  }

  const outputLines: string[] = [];

  for (let p = 0; p < paragraphs.length; p++) {
    if (p > 0) outputLines.push("");
    const words = paragraphs[p];
    let currentLine = "";

    const emitLine = (s: string) => {
      outputLines.push(s);
    };

    for (let i = 0; i < words.length; i++) {
      let word = words[i];

      // Handle words longer than W
      while (word.length > W) {
        if (currentLine.length > 0) {
          emitLine(currentLine);
          currentLine = "";
        }
        emitLine(word.slice(0, W));
        word = word.slice(W);
      }

      if (currentLine.length === 0) {
        currentLine = word;
      } else {
        if (currentLine.length + 1 + word.length <= W) {
          currentLine += " " + word;
        } else {
          emitLine(currentLine);
          currentLine = word;
        }
      }
    }
    if (currentLine.length > 0) emitLine(currentLine);
  }

  process.stdout.write(outputLines.map((l) => l + "\n").join(""));
}

main();
