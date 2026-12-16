async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const encoder = new TextEncoder();
  const buf = new Uint8Array(65536);
  let pending = "";

  const write = (s: string): void => {
    Deno.stdout.writeSync(encoder.encode(s));
  };

  const processLine = (line: string): void => {
    if (line.length === 0) return;
    const cmd = line[0];
    const rest = line.slice(1);
    if (rest.length === 0 || rest[0] !== " ") {
      // Malformed command line; per spec only "E <s>" or "D <s>" are expected.
      // We treat as invalid decode output only for D; for E we can't parse.
      // Given the task states each input line is 'E <s>' or 'D <s>', we assume well-formed.
      if (cmd === "D") {
        write("ERR\n");
      } else if (cmd === "E") {
        write("\n");
      } else {
        write("ERR\n");
      }
      return;
    }
    const s = rest.slice(1);

    if (cmd === "E") {
      let out = "";
      let i = 0;
      while (i < s.length) {
        const ch = s[i];
        let j = i + 1;
        while (j < s.length && s[j] === ch) j++;
        out += (j - i).toString() + ch;
        i = j;
      }
      write(out + "\n");
    } else if (cmd === "D") {
      let out = "";
      let i = 0;
      let valid = true;
      while (i < s.length) {
        const start = i;
        if (!(s[i] >= "0" && s[i] <= "9")) {
          valid = false;
          break;
        }
        if (s[i] === "0") {
          // leading zero or zero count
          valid = false;
          break;
        }
        while (i < s.length && s[i] >= "0" && s[i] <= "9") i++;
        const countStr = s.slice(start, i);
        if (i >= s.length) {
          valid = false;
          break;
        }
        const letter = s[i];
        if (!((letter >= "A" && letter <= "Z") || (letter >= "a" && letter <= "z"))) {
          valid = false;
          break;
        }
        i++;
        const count = Number(countStr);
        // Safety: if count is huge, this could blow memory. Cap reasonably.
        if (!Number.isSafeInteger(count) || count > 1_000_000) {
          valid = false;
          break;
        }
        out += letter.repeat(count);
      }
      if (valid) {
        write(out + "\n");
      } else {
        write("ERR\n");
      }
    } else {
      write("ERR\n");
    }
  };

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    pending += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = pending.indexOf("\n")) !== -1) {
      let line = pending.slice(0, idx);
      pending = pending.slice(idx + 1);
      if (line.endsWith("\r")) line = line.slice(0, -1);
      processLine(line);
    }
  }
  pending += decoder.decode();
  if (pending.length > 0) {
    let line = pending;
    if (line.endsWith("\r")) line = line.slice(0, -1);
    processLine(line);
  }
}

main();
