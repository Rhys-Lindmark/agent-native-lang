import { createInterface } from 'node:readline';

type Config = Record<string, Record<string, string>>;

const input = createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

const config: Config = {};
let currentSection: string | null = null;
let hasError = false;
let lineNumber = 0;
let isQueryMode = false;

function isValidName(name: string): boolean {
    return /^[A-Za-z0-9_.-]+$/.test(name);
}

function handleConfigLine(line: string): void {
    const trimmed = line.trim();
    if (trimmed === '') return; // Skip empty lines
    if (trimmed.startsWith(';') || trimmed.startsWith('#')) return; // Skip comments

    if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
        // Section header
        const name = trimmed.slice(1, -1).trim();
        if (!isValidName(name)) {
            hasError = true;
            return;
        }
        currentSection = name;
        if (!config[name]) {
            config[name] = {};
        }
        return;
    }

    // Entry line
    if (!currentSection) {
        hasError = true;
        return;
    }

    const equalIndex = trimmed.indexOf('=');
    if (equalIndex === -1) {
        hasError = true;
        return;
    }

    const key = trimmed.slice(0, equalIndex).trim();
    const value = trimmed.slice(equalIndex + 1).trim();

    if (!isValidName(key)) {
        hasError = true;
        return;
    }

    config[currentSection][key] = value;
}

function handleQueryLine(line: string): void {
    const [cmd, section, key] = line.split(' ');
    if (cmd === 'GET') {
        if (!config[section] || config[section][key] === undefined) {
            console.log('MISSING');
        } else {
            console.log(config[section][key]);
        }
    } else if (cmd === 'KEYS') {
        if (!config[section]) {
            console.log('MISSING');
        } else {
            const keys = Object.keys(config[section]).sort();
            console.log(keys.length > 0 ? keys.join(' ') : '(none)');
        }
    }
}

input.on('line', (line) => {
    lineNumber++;

    if (isQueryMode) {
        handleQueryLine(line);
        return;
    }

    if (line.trim() === '---') {
        isQueryMode = true;
        return;
    }

    if (!hasError) {
        handleConfigLine(line);
        if (hasError) {
            console.log(`ERR ${lineNumber}`);
        }
    }
});

input.on('close', () => {
    process.exit(0);
});
