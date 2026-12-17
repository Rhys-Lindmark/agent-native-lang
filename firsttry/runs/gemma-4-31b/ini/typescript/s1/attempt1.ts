import * as readline from 'node:readline';

/**
 * Validates if a name consists only of A-Z, a-z, 0-9, _, ., and -
 */
function isValidName(name: string): boolean {
    if (name.length === 0) return false;
    return /^[A-Za-z0-9_.-]+$/.test(name);
}

async function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false
    });

    const config: Map<string, Map<string, string>> = new Map();
    let currentSection: string | null = null;
    let lineCount = 0;
    let parsingConfig = true;

    for await (const line of rl) {
        lineCount++;

        if (!parsingConfig) {
            // Handle Query Mode
            const parts = line.trim().split(' ');
            if (parts[0] === 'GET') {
                const section = parts[1];
                const key = parts[2];
                const secMap = config.get(section);
                if (secMap && secMap.has(key)) {
                    process.stdout.write(secMap.get(key) + '\n');
                } else {
                    process.stdout.write('MISSING\n');
                }
            } else if (parts[0] === 'KEYS') {
                const section = parts[1];
                const secMap = config.get(section);
                if (!secMap) {
                    process.stdout.write('MISSING\n');
                } else if (secMap.size === 0) {
                    process.stdout.write('(none)\n');
                } else {
                    const sortedKeys = Array.from(secMap.keys()).sort();
                    process.stdout.write(sortedKeys.join(' ') + '\n');
                }
            }
            continue;
        }

        // Handle Config Mode
        const trimmed = line.trim();

        // Skip empty or comments
        if (trimmed === '' || trimmed.startsWith(';') || trimmed.startsWith('#')) {
            continue;
        }

        // Section Header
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
        // Entry
        else if (trimmed.includes('=')) {
            if (currentSection === null) {
                process.stdout.write(`ERR ${lineCount}\n`);
                process.exit(0);
            }
            const firstEq = trimmed.indexOf('=');
            const key = trimmed.substring(0, firstEq).trim();
            const value = trimmed.substring(firstEq + 1).trim();

            if (!isValidName(key)) {
                process.stdout.write(`ERR ${lineCount}\n`);
                process.exit(0);
            }
            config.get(currentSection)!.set(key, value);
        } 
        // Query Separator
        else if (trimmed === '---') {
            parsingConfig = false;
        } 
        // Invalid Line
        else {
            process.stdout.write(`ERR ${lineCount}\n`);
            process.exit(0);
        }
    }
}

main().catch(() => process.exit(0));
