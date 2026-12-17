'use strict';

const fs = require('fs');

function main() {
  let input;
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    input = '';
  }

  const lines = input.split(/\r?\n/);
  let total = 0n;
  let prefix = 0n;
  let maxPrefix = 0n;

  for (const line of lines) {
    const trimmed = line.trim();
    if (trimmed === '') continue;
    let value;
    try {
      value = BigInt(trimmed);
    } catch (e) {
      process.stdout.write('ERR\n');
      process.exit(0);
    }
    total += value;
    prefix += value;
    if (prefix > maxPrefix) maxPrefix = prefix;
  }

  process.stdout.write(total.toString() + '\n');
  process.stdout.write(maxPrefix.toString() + '\n');
  process.exit(0);
}

main();
