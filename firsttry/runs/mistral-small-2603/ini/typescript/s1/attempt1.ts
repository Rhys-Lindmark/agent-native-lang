/// <reference types="node" />

import { stdin, stdout } from 'node:process';

const inputLines: string[] = [];
let queryMode = false;
let lineNumber = 0;

stdin.setEncoding('utf8');
stdin.on('data', (chunk) => {
    const lines = chunk.toString().split(/\r?\n/);
    if (!queryMode) {
        for (const line of lines) {
            lineNumber++;
            if (line === '---') {
                queryMode = true;
                break;
            }
            inputLines.push(line);
        }
    } else {
        for (const line of lines) {
            lineNumber++;
            inputLines.push(line);
        }
    }
});

stdin.on('end', () => {
    const configLines = inputLines.slice(0, inputLines.indexOf('---') >= 0 ? inputLines.indexOf('---') : undefined);
    const queryLines = inputLines.slice(configLines.length + (inputLines.indexOf('---') >= 0 ? 1 : 0));

    const config = parseConfig(configLines);
    if (typeof config === 'string') {
        stdout.write(config);
        process.exit(0);
    }

    for (const query of queryLines) {
        if (query.trim() === '') continue;
        const parts = query.split(' ');
        if (parts.length === 0) continue;

        if (parts[0] === 'GET' && parts.length === 3) {
            const section = parts[1];
            const key = parts[2];
            const value = getValue(config, section, key);
            stdout.write(value + '\n');
        } else if (parts[0] === 'KEYS' && parts.length === 2) {
            const section = parts[1];
            const keys = getKeys(config, section);
            stdout.write(keys + '\n');
        }
    }

    process.exit(0);
});

function parseConfig(lines: string[]): Record<string, Record<string, string>> | string {
    const config: Record<string, Record<string, string>> = {};
    let currentSection: string | null = null;

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        const lineNum = i + 1;

        // Skip empty or whitespace-only lines
        if (line.trim() === '') continue;

        // Skip comments
        const trimmed = line.trim();
        if (trimmed[0] === ';' || trimmed[0] === '#') continue;

        // Section header
        if (trimmed[0] === '[' && trimmed[trimmed.length - 1] === ']') {
            const name = trimmed.slice(1, -1).trim();
            if (!name) return `ERR ${lineNum}`;
            if (!/^[A-Za-z0-9_\.\-]+$/.test(name)) return `ERR ${lineNum}`;

            currentSection = name;
            if (!config[currentSection]) {
                config[currentSection] = {};
            }
            continue;
        }

        // Entry
        if (currentSection === null) return `ERR ${lineNum}`;

        const equalsIndex = trimmed.indexOf('=');
        if (equalsIndex === -1) return `ERR ${lineNum}`;

        const key = trimmed.slice(0, equalsIndex).trim();
        const value = trimmed.slice(equalsIndex + 1).trim();

        if (!/^[A-Za-z0-9_\.\-]+$/.test(key)) return `ERR ${lineNum}`;

        config[currentSection][key] = value;
    }

    return config;
}

function getValue(config: Record<string, Record<string, string>>, section: string, key: string): string {
    const sectionData = config[section];
    if (!sectionData) return 'MISSING';
    return sectionData[key] ?? 'MISSING';
}

function getKeys(config: Record<string, Record<string, string>>, section: string): string {
    const sectionData = config[section];
    if (!sectionData) return 'MISSING';
    const keys = Object.keys(sectionData).sort();
    return keys.length === 0 ? '(none)' : keys.join(' ');
}
