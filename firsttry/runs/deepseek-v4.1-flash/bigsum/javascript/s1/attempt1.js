const fs = require('fs');

function main() {
  let data;
  try {
    data = fs.readFileSync(0, 'utf8');
  } catch (e) {
    data = '';
  }

  const lines = data.split('\n');
  let sum = 0n;
  let prefix = 0n;
  let maxPrefix = 0n;

  for (let i = 0; i < lines.length; i++) {
    let line = lines[i].trim();
    if (line === '') continue;
    let x;
    try {
      x = BigInt(line);
    } catch (e) {
      process.stdout.write('ERR\n');
      return;
    }
    sum += x;
    prefix += x;
    if (prefix > maxPrefix) maxPrefix = prefix;
  }

  process.stdout.write(sum.toString() + '\n' + maxPrefix.toString() + '\n');
}

main();
