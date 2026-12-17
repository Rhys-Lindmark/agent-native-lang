import { stdin, stdout } from 'node:process';
import { createInterface } from 'node:readline';

const readline = createInterface({
  input: stdin,
  output: stdout,
  terminal: false
});

readline.on('line', (line) => {
  let err = false;
  const tokens = line.trim().split(/\s+/);
  if (tokens.length !== 3) {
    err = true;
  } else {
    const [fStr, tStr, dStr] = tokens;
    const F = parseInt(fStr, 10);
    const T = parseInt(tStr, 10);

    // Validate F and T
    if (
      fStr === '' || fStr[0] === '-' || /^0[0-9]/.test(fStr) ||
      tStr === '' || tStr[0] === '-' || /^0[0-9]/.test(tStr)
    ) {
      err = true;
    } else if (isNaN(F) || F < 2 || F > 36 || isNaN(T) || T < 2 || T > 36) {
      err = true;
    }

    if (!err) {
      let value = 0n;
      const baseF = BigInt(F);
      const baseT = BigInt(T);

      // Validate and convert D
      let valid = true;
      for (const ch of dStr) {
        const code = ch.charCodeAt(0);
        let digit: number;

        if (code >= 48 && code <= 57) {
          digit = code - 48;
        } else if (code >= 65 && code <= 90) {
          digit = code - 55;
        } else if (code >= 97 && code <= 122) {
          digit = code - 87;
        } else {
          valid = false;
          break;
        }

        if (digit >= F) {
          valid = false;
          break;
        }
        value = value * baseF + BigInt(digit);
      }

      if (!valid) {
        err = true;
      } else if (value >= 1n << 64n) {
        console.log('OVERFLOW');
      } else {
        if (value === 0n) {
          console.log('0');
        } else {
          let result = '';
          while (value > 0n) {
            const r = value % baseT;
            const c = r < 10n ? String.fromCharCode(48 + Number(r)) : String.fromCharCode(87 + Number(r));
            result = c + result;
            value /= baseT;
          }
          console.log(result);
        }
      }
    }
  }

  if (err) {
    console.log('ERR');
  }
});

readline.on('close', () => {
  process.exit(0);
});
