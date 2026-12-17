import * as readline from 'node:readline';

/**
 * Encodes a string using Run-Length Encoding.
 * Example: "aaab" -> "3a1b"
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
 * Decodes a Run-Length Encoded string.
 * Validates that counts are >= 1 and have no leading zeros.
 * Example: "3a1b" -> "aaab"
 */
function decode(s: string): string | "ERR" {
    if (s === "") return "";
    
    let result = "";
    let i = 0;
    
    while (i < s.length) {
        // A valid count must start with a digit
        if (!/^[0-9]/.test(s[i])) return "ERR";
        
        // Leading zero check: if the first digit of a number is '0', it's invalid
        if (s[i] === '0') return "ERR";
        
        let countStr = "";
        while (i < s.length && /^[0-9]/.test(s[i])) {
            countStr += s[i];
            i++;
        }
        
        // After the count, there must be exactly one letter A-Z or a-z
        if (i >= s.length || !/^[a-zA-Z]/.test(s[i])) {
            return "ERR";
        }
        
        const char = s[i];
        const count = parseInt(countStr, 10);
        
        // Task specifies count >= 1. Since we blocked leading zeros and 
        // the string must contain at least one digit, count is always >= 1.
        result += char.repeat(count);
        i++;
    }
    
    return result;
}

async function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false,
    });

    for await (const line of rl) {
        // Skip completely empty lines
        if (line.length === 0) continue;

        // Split into command and string. 
        // Command is the first char, string starts after the first space.
        const cmd = line[0];
        const content = line.length > 2 ? line.substring(2) : (line.length === 2 ? "" : line.substring(1));
        
        // The prompt says "a command letter, one space, then the rest of the line".
        // If the line is just "E" or "D" without a space, we handle the content as empty.
        const actualContent = line.startsWith('E ') || line.startsWith('D ') 
            ? line.substring(2) 
            : (line === 'E' || line === 'D' ? "" : line.substring(1));

        // Correcting logic to strictly follow "Command Letter, Space, String"
        if (line[0] === 'E' && line[1] === ' ') {
            process.stdout.write(encode(line.substring(2)) + "\n");
        } else if (line[0] === 'D' && line[1] === ' ') {
            const decoded = decode(line.substring(2));
            process.stdout.write(decoded + "\n");
        } else if (line === 'E' || line === 'D') {
            // Handle cases where the space is omitted but command is present
            if (line === 'E') process.stdout.write("\n");
            else {
                const decoded = decode("");
                process.stdout.write(decoded + "\n");
            }
        } else {
            // This handles lines that don't match the "C S" format 
            // but are not empty, though the task implies valid inputs.
            // For the sake of the prompt's examples, we treat them as empty strings if they start with E/D.
            if (line[0] === 'E') process.stdout.write(encode("") + "\n");
            else if (line[0] === 'D') {
                const decoded = decode("");
                process.stdout.write(decoded + "\n");
            }
        }
    }
}

// Simplified input loop to handle the specific "Command Space String" format robustly
async function run() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false,
    });

    for await (const line of rl) {
        if (line === "") continue;
        
        const command = line[0];
        // The string is everything after the first two characters ('E ')
        // If the line is just 'E', content is empty.
        const s = line.length > 1 && line[1] === ' ' ? line.substring(2) : "";
        
        if (command === 'E') {
            process.stdout.write(encode(s) + "\n");
        } else if (command === 'D') {
            const result = decode(s);
            process.stdout.write(result + "\n");
        }
    }
}

run().catch(() => process.exit(0));
