const input = await Deno.readAll(Deno.stdin);
const text = new TextDecoder().decode(input);

const lines = text.split("\n");
const widthStr = lines[0] ?? "";
const widthValid = /^[1-9][0-9]*$/.test(widthStr) && Number(widthStr) >= 1 && Number(widthStr) <= 200;

if (!widthValid) {
  console.log("ERR");
} else {
  const W = Number(widthStr);
  const rest = lines.slice(1).join("\n");

  // Split into paragraphs: runs of lines that contain at least one word.
  // A line has a word if it contains a non-space, non-newline character.
  const rawLines = rest.split("\n");
  const paragraphs: string[] = [];
  let currentParaLines: string[] = [];

  const lineHasWord = (l: string): boolean => /[^ \n]/.test(l);

  for (const line of rawLines) {
    if (lineHasWord(line)) {
      currentParaLines.push(line);
    } else {
      if (currentParaLines.length > 0) {
        paragraphs.push(currentParaLines.join("\n"));
        currentParaLines = [];
      }
    }
  }
  if (currentParaLines.length > 0) {
    paragraphs.push(currentParaLines.join("\n"));
  }

  const outLines: string[] = [];

  for (let p = 0; p < paragraphs.length; p++) {
    if (p > 0) outLines.push("");

    const paraText = paragraphs[p];
    const words = paraText.split(/[ \n]+/).filter((w) => w.length > 0);

    let curLine = "";

    const flush = (): void => {
      if (curLine.length > 0) {
        outLines.push(curLine);
        curLine = "";
      }
    };

    for (const word of words) {
      if (word.length > W) {
        // Long word: starts a new line unless current is empty.
        flush();
        let remaining = word;
        while (remaining.length >= W) {
          outLines.push(remaining.slice(0, W));
          remaining = remaining.slice(W);
        }
        // Remainder begins the next line
        curLine = remaining;
      } else {
        if (curLine.length === 0) {
          curLine = word;
        } else if (curLine.length + 1 + word.length <= W) {
          curLine += " " + word;
        } else {
          flush();
          curLine = word;
        }
      }
    }
    flush();
  }

  if (outLines.length > 0) {
    const output = outLines.map((l) => l + "\n").join("");
    await Deno.stdout.write(new TextEncoder().encode(output));
  }
}
