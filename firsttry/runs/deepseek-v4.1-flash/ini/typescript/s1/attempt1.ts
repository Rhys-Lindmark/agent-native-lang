import * as fs from "fs";

const NAME_RE = /^[A-Za-z0-9_.-]+$/;

function isValidName(s: string): boolean {
  return NAME_RE.test(s);
}

function main(): void {
  const input = fs.readFileSync(0, "utf8");
  // Split into lines. We need to handle the possibility of a trailing newline.
  // A trailing newline shouldn't produce an extra empty line for line numbering
  // purposes beyond what's actually given. We'll split on \n, and if the last
  // element is "" due to a trailing newline, we keep track but it's still a line
  // in the input (empty line). Actually for line numbering, an empty line at end
  // from trailing newline is typically not counted as a separate line. Let's handle:
  // If input ends with \n, remove the final empty string from split.
  let lines: string[];
  if (input === "") {
    lines = [];
  } else {
    lines = input.split("\n");
    if (lines.length > 0 && lines[lines.length - 1] === "") {
      lines.pop();
    }
  }

  // Find separator line index
  let sepIndex = -1;
  for (let i = 0; i < lines.length; i++) {
    if (lines[i] === "---") {
      sepIndex = i;
      break;
    }
  }

  const configLines = sepIndex === -1 ? lines : lines.slice(0, sepIndex);
  const queryLines = sepIndex === -1 ? [] : lines.slice(sepIndex + 1);

  // Parse config
  const sections = new Map<string, Map<string, string>>();
  let currentSection: string | null = null;

  for (let i = 0; i < configLines.length; i++) {
    const lineNo = i + 1;
    const raw = configLines[i];
    const trimmed = raw.trim();
    if (trimmed === "") continue;
    const firstChar = trimmed[0];
    if (firstChar === ";" || firstChar === "#") continue;

    if (trimmed.startsWith("[")) {
      // Must be exactly [name]
      if (!trimmed.endsWith("]")) {
        process.stdout.write(`ERR ${lineNo}\n`);
        return;
      }
      const inner = trimmed.slice(1, trimmed.length - 1);
      const name = inner.trim();
      if (name.length === 0 || !isValidName(name)) {
        process.stdout.write(`ERR ${lineNo}\n`);
        return;
      }
      currentSection = name;
      if (!sections.has(name)) {
        sections.set(name, new Map());
      }
      continue;
    }

    const eqIdx = trimmed.indexOf("=");
    if (eqIdx === -1) {
      process.stdout.write(`ERR ${lineNo}\n`);
      return;
    }
    const key = trimmed.slice(0, eqIdx).trim();
    const value = trimmed.slice(eqIdx + 1).trim();
    if (key.length === 0 || !isValidName(key)) {
      process.stdout.write(`ERR ${lineNo}\n`);
      return;
    }
    if (currentSection === null) {
      process.stdout.write(`ERR ${lineNo}\n`);
      return;
    }
    sections.get(currentSection)!.set(key, value);
  }

  // Process queries
  const out: string[] = [];
  for (const q of queryLines) {
    // Queries are always well-formed, tokens separated by one space.
    const parts = q.split(" ");
    const cmd = parts[0];
    if (cmd === "GET") {
      const sectionName = parts[1];
      const key = parts[2];
      const sec = sections.get(sectionName);
      if (!sec || !sec.has(key)) {
        out.push("MISSING");
      } else {
        out.push(sec.get(key)!);
      }
    } else if (cmd === "KEYS") {
      const sectionName = parts[1];
      const sec = sections.get(sectionName);
      if (!sec) {
        out.push("MISSING");
      } else if (sec.size === 0) {
        out.push("(none)");
      } else {
        const keys = Array.from(sec.keys()).sort((a, b) => {
          // byte value sort
          const ba = Buffer.from(a, "utf8");
          const bb = Buffer.from(b, "utf8");
          return Buffer.compare(ba, bb);
        });
        out.push(keys.join(" "));
      }
    }
  }

  if (out.length > 0) {
    process.stdout.write(out.join("\n") + "\n");
  }
}

main();
process.exit(0);
