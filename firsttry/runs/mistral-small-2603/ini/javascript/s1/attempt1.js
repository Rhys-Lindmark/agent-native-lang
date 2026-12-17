'use strict';

const fs = require('fs');

const input = fs.readFileSync(0, 'utf-8').split('\n');
let lineNum = 0;
let inConfig = true;
let currentSection = null;
const config = {};
let errorLine = null;

function isValidName(name) {
    return /^[A-Za-z0-9_\.\-]+$/.test(name);
}

function trim(s) {
    return s.replace(/^[ \t]+|[ \t]+$/g, '');
}

function processConfigLine(line) {
    lineNum++;
    const trimmed = trim(line);

    // Skip empty lines and comments
    if (trimmed === '' || trimmed.startsWith(';') || trimmed.startsWith('#')) {
        return;
    }

    // Check for section header
    const sectionMatch = trimmed.match(/^\[(.*)\]$/);
    if (sectionMatch) {
        const sectionName = trim(sectionMatch[1]);
        if (!isValidName(sectionName)) {
            errorLine = lineNum;
            return;
        }
        currentSection = sectionName;
        if (!config[currentSection]) {
            config[currentSection] = {};
        }
        return;
    }

    // Check for entry
    if (inConfig && currentSection === null) {
        errorLine = lineNum;
        return;
    }

    const equalsIndex = trimmed.indexOf('=');
    if (equalsIndex === -1) {
        errorLine = lineNum;
        return;
    }

    const key = trim(trimmed.substring(0, equalsIndex));
    const value = trim(trimmed.substring(equalsIndex + 1));

    if (!isValidName(key)) {
        errorLine = lineNum;
        return;
    }

    if (currentSection) {
        config[currentSection][key] = value;
    }
}

function processQueryLine(line) {
    lineNum++;
    const parts = line.split(' ');
    const command = parts[0];

    if (command === 'GET') {
        const section = parts[1];
        const key = parts[2];
        if (config[section] && config[section].hasOwnProperty(key)) {
            console.log(config[section][key]);
        } else {
            console.log('MISSING');
        }
    } else if (command === 'KEYS') {
        const section = parts[1];
        if (config[section]) {
            const keys = Object.keys(config[section]).sort();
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

// Process all lines
for (const line of input) {
    if (inConfig && line.trim() === '---') {
        inConfig = false;
        continue;
    }

    if (inConfig && errorLine === null) {
        processConfigLine(line);
    } else if (!inConfig) {
        processQueryLine(line);
    }

    if (errorLine !== null) {
        break;
    }
}

// Output result
if (errorLine !== null) {
    console.log(`ERR ${errorLine}`);
}

// Exit with status 0
process.exit(0);
