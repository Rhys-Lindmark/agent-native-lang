const fs = require('fs');

const input = fs.readFileSync(0, 'utf8');

// Split into lines. Handle \r\n and \n.
let lines = input.split('\n');
// Remove trailing empty line artifact from final newline (but keep actual empty lines)
// We'll process carefully: if input ends with newline, split gives trailing ''.
// That trailing '' corresponds to nothing after last newline; we can drop it
// because a trailing newline doesn't create an extra empty line for paragraph purposes.
if (lines.length > 0 && lines[lines.length - 1] === '') {
  lines.pop();
}
// Also strip \r
lines = lines.map(l => l.replace(/\r$/, ''));

if (lines.length === 0) {
  process.exit(0);
}

// First line is width
const firstLine = lines[0];
const restLines = lines.slice(1);

// Validate width
function parseWidth(s) {
  if (!/^[1-9][0-9]*$/.test(s)) return null;
  const w = parseInt(s, 10);
  if (w < 1 || w > 200) return null;
  return w;
}

const W = parseWidth(firstLine);
if (W === null) {
  process.stdout.write('ERR\n');
  process.exit(0);
}

// Split rest into paragraphs: runs of lines containing at least one word
// A word is maximal run of non-space, non-newline chars.
// Line with no words = empty or only spaces.
function lineHasWord(line) {
  return /[^ ]/.test(line);
}

const paragraphs = [];
let currentPara = [];
for (const line of restLines) {
  if (lineHasWord(line)) {
    currentPara.push(line);
  } else {
    if (currentPara.length > 0) {
      paragraphs.push(currentPara);
      currentPara = [];
    }
  }
}
if (currentPara.length > 0) {
  paragraphs.push(currentPara);
}

// Extract words from a paragraph (array of lines)
function extractWords(paraLines) {
  const words = [];
  for (const line of paraLines) {
    // split on spaces; note: line has no newlines (already split), words are runs of non-space
    const parts = line.split(' ');
    for (const p of parts) {
      if (p.length > 0) words.push(p);
    }
  }
  return words;
}

// Wrap a paragraph's words to width W, return array of output lines
function wrapWords(words, W) {
  const out = [];
  let cur = ''; // current line content

  for (let i = 0; i < words.length; i++) {
    let word = words[i];

    if (word.length > W) {
      // Long word handling
      // If current line not empty, flush it first
      if (cur.length > 0) {
        out.push(cur);
        cur = '';
      }
      // Cut into pieces of exactly W
      let pos = 0;
      while (pos + W < word.length) {
        out.push(word.slice(pos, pos + W));
        pos += W;
      }
      // Remainder (length < W, could be 0 if exact multiple)
      const rem = word.slice(pos);
      if (rem.length > 0) {
        cur = rem;
      } else {
        cur = '';
      }
      // Note: remainder begins next line; later words may follow it
      continue;
    }

    // Normal word (length <= W)
    if (cur.length === 0) {
      cur = word;
    } else {
      // Try to add with space
      if (cur.length + 1 + word.length <= W) {
        cur += ' ' + word;
      } else {
        out.push(cur);
        cur = word;
      }
    }
  }

  if (cur.length > 0) {
    out.push(cur);
  }

  return out;
}

// Build output
const outputLines = [];
let first = true;
for (const para of paragraphs) {
  const words = extractWords(para);
  if (words.length === 0) continue; // shouldn't happen given paragraph definition
  const wrapped = wrapWords(words, W);
  if (!first) {
    outputLines.push('');
  }
  first = false;
  for (const l of wrapped) {
    outputLines.push(l);
  }
}

if (outputLines.length > 0) {
  process.stdout.write(outputLines.join('\n') + '\n');
}

process.exit(0);
