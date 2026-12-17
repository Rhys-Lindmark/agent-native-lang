import * as readline from 'node:readline';
import { createInterface } from 'node:readline';

/**
 * Validates that a string contains only A-Z, a-z, 0-9, _, ., and -
 */
function isValidName(name: string): boolean {
    if (name.length === 0) return false;
    return /^[A-Za-z0-9._-]+$/.test(name);
}

async function run() {
    const rl = createInterface({
        input: process.stdin,
        terminal: false
    });

    const config: Map<string, Map<string, string>> = new Map();
    let currentSection: string | null = null;
    let lineCount = 0;
    let parsingConfig = true;

    for await (const line of rl) {
        lineCount++;
        const rawLine = line;
        const trimmed = rawLine.trim();

        if (!parsingConfig) {
            // Query processing
            const tokens = trimmed.split(' ');
            const command = tokens[0];

            if (command === 'GET') {
                const sectionName = tokens[1];
                const keyName = tokens[2];
                const section = config.get(sectionName);
                if (!section || !section.has(keyName)) {
                    process.stdout.write('MISSING\n');
                } else {
                    process.stdout.write(`${section.get(keyName)}\n`);
                }
            } else if (command === 'KEYS') {
                const sectionName = tokens[1];
                const section = config.get(sectionName);
                if (!section) {
                    process.stdout.write('MISSING\n');
                } else {
                    const keys = Array.from(section.keys()).sort();
                    if (keys.length === 0) {
                        process.stdout.write('(none)\n');
                    } else {
                        process.stdout.write(keys.join(' ') + '\n');
                    }
                }
            }
            continue;
        }

        // Config parsing logic
        if (trimmed === '') {
            continue;
        }

        // Comment check: leading whitespace, then ; or #
        const firstNonWhitespaceChar = rawLine.trimStart().charAt(0);
        if (firstNonWhitespaceChar === ';' || firstNonWhitespaceChar === '#') {
            continue;
        }

        // Section header check: [name]
        if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
            const sectionName = trimmed.substring(1, trimmed.length - 1).trim();
            if (!isValidName(sectionName)) {
                process.stdout.write(`ERR ${lineCount}\n`);
                process.exit(0);
            }
            currentSection = sectionName;
            if (!config.has(currentSection)) {
                config.set(currentSection, new Map());
            }
        } 
        // Entry check: key=value
        else if (trimmed.includes('=')) {
            if (currentSection === null) {
                process.stdout.write(`ERR ${lineCount}\n`);
                process.exit(0);
            }

            const firstEqIndex = trimmed.indexOf('=');
            const key = trimmed.substring(0, firstEqIndex).trim();
            const value = trimmed.substring(firstEqIndex + 1).trim();

            if (!isValidName(key)) {
                process.stdout.write(`ERR ${lineCount}\n`);
                process.exit(0);
            }

            config.get(currentSection)!.set(key, value);
        } 
        // Separator check
        else if (trimmed === '---') {
            parsingConfig = false;
        } 
        // Invalid line
        else {
            process.stdout.write(`ERR ${lineCount}\n`);
            process.exit(0);
        }
    }
}

run().catch(() => {
    process.exit(0);
});
