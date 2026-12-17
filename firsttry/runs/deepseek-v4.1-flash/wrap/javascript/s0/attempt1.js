'use strict';

const fs = require('fs');

function main() {
  let data;
  try {
    data = fs.readFileSync(0, 'utf8');
  } catch (e) {
    data = '';
  }

  // Split into first line and rest
  let firstNewline = data.indexOf('\n');
  let firstLine, rest;
  if (firstNewline === -1) {
    firstLine = data;
    rest = '';
  } else {
    firstLine = data.slice(0, firstNewline);
    rest = data.slice(firstNewline + 1);
  }

  // Validate width
  const widthStr = firstLine.replace(/\r$/, '');
  let valid = true;
  if (!/^[1-9][0-9]*$/.test(widthStr)) valid = false;
  let W = 0;
  if (valid) {
    W = parseInt(widthStr, 10);
    if (!(W >= 1 && W <= 200)) valid = false;
  }
  if (!valid) {
    process.stdout.write('ERR\n');
    process.exit(0);
  }

  // Split rest into paragraphs
  const lines = rest.split('\n');
  const paragraphs = [];
  let current = [];

  for (const rawLine of lines) {
    const line = rawLine.replace(/\r$/, '');
    const words = line.split(/[ \t]+/).filter(w => w.length > 0);
    // Note: "space and newline" - word is maximal run of chars other than space and newline.
    // We used space/tab; but spec says space and newline. Let's treat only ' ' as separator.
    // Redo properly:
    paragraphs.push(null); // placeholder, will redo below
  }

  // Proper parsing: word = maximal run of chars != ' ' and != '\n'
  // Rest already has newlines. Let's split rest by newline to detect blank lines.
  paragraphs.length = 0;
  current = [];
  const rawLines = rest.split('\n');
  for (let li = 0; li < rawLines.length; li++) {
    let line = rawLines[li];
    if (line.endsWith('\r')) line = line.slice(0, -1);
    // Extract words: split by space only (spec: space and newline; newline already handled by line split)
    const parts = line.split(' ');
    const words = parts.filter(p => p.length > 0);
    if (words.length === 0) {
      if (current.length > 0) {
        paragraphs.push(current);
        current = [];
      }
    } else {
      for (const w of words) current.push(w);
    }
  }
  if (current.length > 0) paragraphs.push(current);

  if (paragraphs.length === 0) {
    process.exit(0);
  }

  const outLines = [];

  function wrapParagraph(words) {
    const result = [];
    let line = ''; // current line content

    for (let i = 0; i < words.length; i++) {
      const word = words[i];

      if (word.length > W) {
        // Long word handling
        if (line.length > 0) {
          result.push(line);
          line = '';
        }
        // Cut into pieces of exactly W
        let idx = 0;
        while (idx + W < word.length) {
          result.push(word.slice(idx, idx + W));
          idx += W;
        }
        // remainder (could be exactly W? No, loop stops when idx+W >= length, so remainder length in [1,W])
        const rem = word.slice(idx);
        // rem length is between 1 and W
        line = rem;
        // If rem length == W, it's a full line but we can still try to append next words? 
        // Spec: "the remainder (if any, shorter than W) begins the next line". If remainder length == W, it's not shorter than W.
        // Actually if word length is multiple of W, remainder is W chars. Hmm "remainder (if any, shorter than W)".
        // If word length is exactly multiple of W, after cutting pieces of W, remainder is empty? Let's check.
        // Loop: while idx + W < word.length: push slice. So for length = 2W, idx=0: 0+W<2W yes push, idx=W. W+W<2W? no. rem = word.slice(W) length W.
        // So remainder is exactly W. But spec says remainder shorter than W. Contradiction? The spec says "cut into pieces of exactly W characters, each on its own line; the remainder (if any, shorter than W) begins the next line".
        // If word length is multiple of W, there is no remainder (all pieces are exactly W). So we should push the last piece too if it's exactly W.
        // Let's fix: cut into full W pieces, and remainder only if length % W != 0.
        // Redo long word handling:
        result.length = result.length; // no-op
        // We'll handle below.
        // Actually let's restructure: 
        // We already pushed some pieces. Let's redo cleanly:
      }
    }
  }

  // Cleaner long-word handling: rewrite wrapParagraph
  function wrap(words) {
    const result = [];
    let line = '';

    for (const word of words) {
      if (word.length > W) {
        if (line.length > 0) {
          result.push(line);
          line = '';
        }
        let remaining = word;
        while (remaining.length >= W) {
          result.push(remaining.slice(0, W));
          remaining = remaining.slice(W);
        }
        // remaining.length < W (could be 0)
        line = remaining;
      } else {
        if (line.length === 0) {
          line = word;
        } else if (line.length + 1 + word.length <= W) {
          line += ' ' + word;
        } else {
          result.push(line);
          line = word;
        }
      }
    }
    if (line.length > 0) result.push(line);
    return result;
  }

  const allOut = [];
  for (let p = 0; p < paragraphs.length; p++) {
    const wrapped = wrap(paragraphs[p]);
    for (const l of wrapped) allOut.push(l);
    if (p < paragraphs.length - 1) allOut.push('');
  }

  if (allOut.length > 0) {
    process.stdout.write(allOut.join('\n') + '\n');
  }
  process.exit(0);
}

main();
