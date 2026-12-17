'use strict';

const fs = require('fs');

function runLengthEncode(s) {
  if (s.length === 0) {
    return '';
  }
  let result = '';
  let currentChar = s[0];
  let count = 1;

  for (let i = 1; i < s.length; i++) {
    if (s[i] === currentChar) {
      count++;
    } else {
      result += count + currentChar;
      currentChar = s[i];
      count = 1;
    }
  }
  result += count + currentChar;
  return result;
}

function isValidDecode(s) {
  if (s.length === 0) {
    return true;
  }
  let i = 0;
  while (i < s.length) {
    if (s[i] < '1' || s[i] > '9') {
      return false;
    }
    let j = i + 1;
    while (j < s.length && s[j] >= '0' && s[j] <= '9') {
      j++;
    }
    if (j === i + 1) {
      // Single-digit count is valid
      const numStr = s.substring(i, j);
      const count = Number(numStr);
      if (count < 1) {
        return false;
      }
    }
    if (j >= s.length) {
      return false;
    }
    const char = s[j];
    if (char < 'A' || (char > 'Z' && char < 'a') || char > 'z') {
      return false;
    }
    i = j + 1;
  }
  return true;
}

function runLengthDecode(s) {
  if (!isValidDecode(s)) {
    return 'ERR';
  }
  if (s.length === 0) {
    return '';
  }
  let result = '';
  let i = 0;
  while (i < s.length) {
    let j = i;
    while (j < s.length && s[j] >= '0' && s[j] <= '9') {
      j++;
    }
    const numStr = s.substring(i, j);
    const count = Number(numStr);
    const char = s[j];
    result += char.repeat(count);
    i = j + 1;
  }
  return result;
}

function processLine(line) {
  if (line.trim() === '') {
    return;
  }
  const parts = line.split(' ');
  if (parts.length < 2) {
    return;
  }
  const cmd = parts[0];
  const s = line.substring(parts[0].length + 1);
  if (cmd === 'E') {
    console.log(runLengthEncode(s));
  } else if (cmd === 'D') {
    console.log(runLengthDecode(s));
  }
}

function main() {
  const input = fs.readFileSync(0, 'utf-8');
  const lines = input.split('\n');
  for (const line of lines) {
    processLine(line);
  }
  process.exit(0);
}

main();
