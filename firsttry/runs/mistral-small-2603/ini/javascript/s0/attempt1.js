const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

let lineNumber = 0;
let section = null;
let config = { current: null, data: {} };
let inConfig = true;
let errorPrinted = false;

rl.on('line', (line) => {
  lineNumber++;
  const trimmed = line.trim();

  // Check for section separator
  if (trimmed === '---') {
    inConfig = false;
    return;
  }

  // Skip empty lines and comments in config
  if (inConfig) {
    if (trimmed === '' || trimmed.startsWith(';') || trimmed.startsWith('#')) {
      return;
    }

    // Check for section header
    if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
      const name = trimmed.slice(1, -1).trim();
      if (!/^[A-Za-z0-9_\.\-]+$/.test(name)) {
        if (!errorPrinted) {
          console.log(`ERR ${lineNumber}`);
          errorPrinted = true;
        }
        return;
      }
      section = name;
      if (!config.data[section]) {
        config.data[section] = {};
      }
      config.current = config.data[section];
      return;
    }

    // Check for entry
    const equalsIndex = trimmed.indexOf('=');
    if (equalsIndex > 0) {
      const key = trimmed.slice(0, equalsIndex).trim();
      const value = trimmed.slice(equalsIndex + 1).trim();

      if (!/^[A-Za-z0-9_\.\-]+$/.test(key)) {
        if (!errorPrinted) {
          console.log(`ERR ${lineNumber}`);
          errorPrinted = true;
        }
        return;
      }

      if (config.current === null) {
        if (!errorPrinted) {
          console.log(`ERR ${lineNumber}`);
          errorPrinted = true;
        }
        return;
      }

      config.current[key] = value;
      return;
    }

    // Invalid line in config
    if (!errorPrinted) {
      console.log(`ERR ${lineNumber}`);
      errorPrinted = true;
    }
    return;
  }

  // Process query
  if (!errorPrinted) {
    const parts = trimmed.split(' ');
    if (parts[0] === 'GET' && parts.length === 3) {
      const sec = parts[1];
      const key = parts[2];
      if (config.data[sec] && config.data[sec][key] !== undefined) {
        console.log(config.data[sec][key]);
      } else {
        console.log('MISSING');
      }
    } else if (parts[0] === 'KEYS' && parts.length === 2) {
      const sec = parts[1];
      if (config.data[sec]) {
        const keys = Object.keys(config.data[sec]).sort();
        if (keys.length === 0) {
          console.log('(none)');
        } else {
          console.log(keys.join(' '));
        }
      } else {
        console.log('MISSING');
      }
    }
  }
});

rl.on('close', () => {
  process.exit(0);
});
