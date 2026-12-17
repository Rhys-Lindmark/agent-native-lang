const input = await new Response(Deno.stdin.readable).text();

function fail(): never {
  await Deno.stdout.write(new TextEncoder().encode("ERR\n"));
  Deno.exit(0);
}

const firstNewline = input.indexOf("\n");
const firstLine = firstNewline === -1 ? input : input.slice(0, firstNewline);

if (!/^[1-9][0-9]*$/.test(firstLine)) fail();
const W = Number(firstLine);
if (!(W >= 1 && W <= 200)) fail();

const rest = firstNewline === -1 ? "" : input.slice(firstNewline + 1);

// Split into lines, then group into paragraphs (runs of lines containing a word).
const lines = rest.split("\n");
const paragraphs: string[][] = [];
let current: string[] | null = null;
for (const line of lines) {
  const hasWord = /[^ \n]/.test(line) && line.split(/[ \n]+/).some((w) => w.length > 0);
  if (hasWord) {
    if (current === null) {
      current = [];
      paragraphs.push(current);
    }
    current.push(line);
  } else {
    current = null;
  }
}

const out: string[] = [];

for (const paraLines of paragraphs) {
  // Collect all words in this paragraph.
  const words: string[] = [];
  for (const line of paraLines) {
    for (const w of line.split(/[ \n]+/)) {
      if (w.length > 0) words.push(w);
    }
  }

  const wrapped: string[] = [];
  let cur = "";

  for (const word of words) {
    if (word.length > W) {
      // Flush current line if non-empty.
      if (cur.length > 0) {
        wrapped.push(cur);
        cur = "";
      }
      // Cut word into pieces of exactly W; remainder begins next line.
      let i = 0;
      while (word.length - i > W) {
        wrapped.push(word.slice(i, i + W));
        i += W;
      }
      cur = word.slice(i); // remainder, length < W (could be 0 if exact multiple)
    } else {
      if (cur.length === 0) {
        cur = word;
      } else if (cur.length + 1 + word.length <= W) {
        cur += " " + word;
      } else {
        wrapped.push(cur);
        cur = word;
      }
    }
  }
  if (cur.length > 0) wrapped.push(cur);

  out.push(...wrapped);
  out.push(""); // paragraph separator (extra empty line)
}

// Remove trailing separator if any, then join.
if (out.length > 0) {
  // out ends with "" from last paragraph; remove it.
  out.pop();
}

if (out.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}
