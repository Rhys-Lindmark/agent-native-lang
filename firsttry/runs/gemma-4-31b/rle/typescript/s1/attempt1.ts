import * as readline from 'node:readline';

/**
 * Run-length encoding:
 * Groups maximal runs of the same character and represents them as <count><char>.
 */
function encode(s: string): string {
    if (s.length === 0) return "";
    let result = "";
    let count = 1;
    for (let i = 1; i <= s.length; i++) {
        if (i < s.length && s[i] === s[i - 1]) {
            count++;
        } else {
            result += count + s[i - 1];
            count = 1;
        }
    }
    return result;
}

/**
 * Run-length decoding:
 * Parses <count><char> pairs. 
 * Validates that counts are >= 1, have no leading zeros, and are followed by a letter.
 */
function decode(s: string): string | "ERR" {
    if (s.length === 0) return "";
    
    let result = "";
    let i = 0;
    while (i < s.length) {
        // Count must start with a digit
        if (!/^[0-9]/.test(s[i])) return "ERR";
        
        // No leading zeros allowed for counts
        if (s[i] === '0') return "ERR";
        
        let countStr = "";
        while (i < s.length && /^[0-9]/.test(s[i])) {
            countStr += s[i];
            i++;
        }
        
        // After the count, there must be exactly one ASCII letter
        if (i >= s.length || !/^[A-Za-z]/.test(s[i])) {
            return "ERR";
        }
        
        const char = s[i];
        const count = parseInt(countStr, 10);
        
        // The task specifies count >= 1. Since we checked for '0' leading and digits,
        // count will always be >= 1 here.
        result += char.repeat(count);
        i++;
    }
    
    return result;
}

function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false
    });

    rl.on('line', (line: string) => {
        // Skip completely empty lines
        if (line.length === 0) return;

        // Format: <Command> <Space> <String>
        const command = line[0];
        const content = line.slice(2);

        if (command === 'E') {
            process.stdout.write(encode(content) + '\n');
        } else if (command === 'D') {
            const decoded = decode(content);
            process.stdout.write(decoded + '\n');
        }
    });
}

main();
