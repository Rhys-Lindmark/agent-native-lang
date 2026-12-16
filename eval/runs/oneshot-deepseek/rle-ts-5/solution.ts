async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const raw = await new Response(Deno.stdin.readable).arrayBuffer();
  const text = decoder.decode(raw);

  const lines = text.split("\n");

  const out: string[] = [];

  for (let line of lines) {
    if (line.endsWith("\r")) line = line.slice(0, -1);
    if (line.length === 0) continue;

    const cmd = line[0];
    const rest = line.length >= 2 ? line.slice(2) : "";

    if (cmd === "E") {
      if (rest.length === 0) {
        out.push("");
        continue;
      }
      let result = "";
      let i = 0;
      while (i < rest.length) {
        const ch = rest[i];
        let j = i + 1;
        while (j < rest.length && rest[j] === ch) j++;
        const count = j - i;
        result += String(count) + ch;
        i = j;
      }
      out.push(result);
    } else if (cmd === "D") {
      let result = "";
      let i = 0;
      let valid = true;
      while (i < rest.length) {
        if (!(rest[i] >= "0" && rest[i] <= "9")) {
          valid = false;
          break;
        }
        if (rest[i] === "0") {
          valid = false;
          break;
        }
        let j = i;
        while (j < rest.length && rest[j] >= "0" && rest[j] <= "9") j++;
        const numStr = rest.slice(i, j);
        if (j >= rest.length) {
          valid = false;
          break;
        }
        const letter = rest[j];
        if (!((letter >= "A" && letter <= "Z") || (letter >= "a" && letter <= "z"))) {
          valid = false;
          break;
        }
        const count = parseInt(numStr, 10);
        if (!Number.isFinite(count) || count < 1) {
          valid = false;
          break;
        }
        result += letter.repeat(count);
        i = j + 1;
      }
      out.push(valid ? result : "ERR");
    } else {
      out.push("ERR");
    }
  }

  if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

main();
