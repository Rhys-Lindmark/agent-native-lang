"use strict";

const fs = require('fs');

/**
 * Validates if a name consists only of A-Z, a-z, 0-9, _, ., and -
 * and is at least one character long.
 */
function isValidName(name) {
    if (name.length === 0) return false;
    return /^[A-Za-z0-9._-]+$/.test(name);
}

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    const config = {}; // { sectionName: { key: value } }
    let currentSection = null;
    let lineNum = 0;
    let parsingConfig = true;

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        // Handle potential trailing newline from split
        if (i === lines.length - 1 && line === "" && input.endsWith('\n')) {
            // skip trailing empty line if it's just the result of the final newline
            // but we must still count it for line numbering if the logic requires
        }
        
        lineNum++;

        // If we hit the separator, stop parsing config
        if (parsingConfig && line.trim() === '---') {
            parsingConfig = false;
            continue;
        }

        if (parsingConfig) {
            const trimmed = line.trim();

            // 1. Skip empty/whitespace lines
            if (trimmed === "") continue;

            // 2. Skip comments
            if (trimmed.startsWith(';') || trimmed.startsWith('#')) continue;

            // 3. Section Header
            if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
                const sectionName = trimmed.substring(1, trimmed.length - 1).trim();
                if (!isValidName(sectionName)) {
                    process.stdout.write(`ERR ${lineNum}\n`);
                    return;
                }
                if (!config[sectionName]) {
                    config[sectionName] = {};
                }
                currentSection = sectionName;
            } 
            // 4. Entry
            else if (trimmed.includes('=')) {
                if (currentSection === null) {
                    process.stdout.write(`ERR ${lineNum}\n`);
                    return;
                }
                const parts = trimmed.split('=');
                const key = parts[0].trim();
                const value = parts.slice(1).join('=').trim();

                if (!isValidName(key)) {
                    process.stdout.write(`ERR ${lineNum}\n`);
                    return;
                }
                config[currentSection][key] = value;
            } 
            // 5. Invalid line
            else {
                process.stdout.write(`ERR ${lineNum}\n`);
                return;
            }
        } else {
            // Process Queries
            if (line.trim() === "") continue;
            const tokens = line.split(' ');
            const cmd = tokens[0];

            if (cmd === 'GET') {
                const section = tokens[1];
                const key = tokens[2];
                if (config[section] && config[section].hasOwnProperty(key)) {
                    process.stdout.write(config[section][key] + '\n');
                } else {
                    process.stdout.write('MISSING\n');
                }
            } else if (cmd === 'KEYS') {
                const section = tokens[1];
                if (!config[section]) {
                    process.stdout.write('MISSING\n');
                } else {
                    const keys = Object.keys(config[section]).sort();
                    if (keys.length === 0) {
                        process.stdout.write('(none)\n');
                    } else {
                        process.stdout.write(keys.join(' ') + '\n');
                    }
                }
            }
        }
    }
}

solve();

