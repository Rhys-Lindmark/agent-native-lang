const rawInput = await new Response(Deno.stdin.readable).text();

const lines = rawInput.split(/\r?\n/);

const widthLine = lines.length > 0 ? lines[0] : "";
const widthValid = /^[1-9][0-9]*$/.test(widthLine) && Number(widthLine) >= 1 && Number(widthLine) <= 200;

if (!widthValid) {
  console.log("ERR");
} else {
  const W = Number(widthLine);
  const textLines = lines.slice(1);

  // Split into paragraphs: groups of lines that contain at least one word,
  // separated by lines with no words.
  const paragraphs: string[] = [];
  let current: string[] = [];

  for (const line of textLines) {
    const words = line.split(/[ \t]+/).filter((w) => w.length > 0);
    if (words.length === 0) {
      if (current.length > 0) {
        paragraphs.push(current.join(" "));
        current = [];
      }
    } else {
      current.push(line);
    }
  }
  if (current.length > 0) {
    paragraphs.push(current.join(" "));
  }

  const outputLines: string[] = [];

  for (const para of paragraphs) {
    const words = para.split(/[ \t]+/).filter((w) => w.length > 0);
    let currentLine = "";

    for (const word of words) {
      if (word.length > W) {
        // Word longer than W: flush current line first if non-empty.
        if (currentLine.length > 0) {
          outputLines.push(currentLine);
          currentLine = "";
        }
        // Cut into pieces of exactly W characters.
        let rest = word;
        while (rest.length > W) {
          outputLines.push(rest.slice(0, W));
          rest = rest.slice(W);
        }
        // Remainder (could be empty if exact multiple of W).
        currentLine = rest;
      } else {
        if (currentLine.length === 0) {
          currentLine = word;
        } else if (currentLine.length + 1 + word.length <= W) {
          currentLine += " " + word;
        } else {
          outputLines.push(currentLine);
          currentLine = word;
        }
      }
    }

    if (currentLine.length > 0) {
      outputLines.push(currentLine);
    }
  }

  // Print with exactly one empty line between consecutive paragraphs.
  // We need to track paragraph boundaries. Rebuild output with separators.
  // Easier: re-run the wrapping but collect per-paragraph lines.
  const paraOutputs: string[][] = [];

  for (const para of paragraphs) {
    const words = para.split(/[ \t]+/).filter((w) => w.length > 0);
    const paraLines: string[] = [];
    let currentLine = "";

    for (const word of words) {
      if (word.length > W) {
        if (currentLine.length > 0) {
          paraLines.push(currentLine);
          currentLine = "";
        }
        let rest = word;
        while (rest.length > W) {
          paraLines.push(rest.slice(0, W));
          rest = rest.slice(W);
        }
        currentLine = rest;
      } else {
        if (currentLine.length === 0) {
          currentLine = word;
        } else if (currentLine.length + 1 + word.length <= W) {
          currentLine += " " + word;
        } else {
          paraLines.push(currentLine);
          currentLine = word;
        }
      }
    }

    if (currentLine.length > 0) {
      paraLines.push(currentLine);
    }

    paraOutputs.push(paraLines);
  }

  const parts: string[] = [];
  for (const paraLines of paraOutputs) {
    parts.push(paraLines.join("\n"));
  }

  if (parts.length > 0) {
    const result = parts.join("\n\n") + "\n";
    await Deno.stdout.write(new TextEncoder().encode(result));
  }
}
