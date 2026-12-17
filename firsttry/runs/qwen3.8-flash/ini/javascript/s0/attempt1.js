const fs = require('fs');

function main() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split('\n');
    
    // Remove trailing empty line if the file ends with a newline
    if (lines.length > 0 && lines[lines.length - 1] === '') {
        lines.pop();
    }

    // Find the separator line '---'
    let separatorIndex = -1;
    for (let i = 0; i < lines.length; i++) {
        if (lines[i].trim() === '---') {
            separatorIndex = i;
            break;
        }
    }

    let configLines;
    let queryLines;

    if (separatorIndex === -1) {
        configLines = lines;
        queryLines = [];
    } else {
        configLines = lines.slice(0, separatorIndex);
        queryLines = lines.slice(separatorIndex + 1);
    }

    // Parse config
    const sections = new Map(); // sectionName -> Map(key -> value)
    const validNameRegex = /^[A-Za-z0-9_.\-]+$/;
    
    let currentSection = null;
    let errorLine = -1;

    for (let i = 0; i < configLines.length; i++) {
        const lineNum = i + 1; // 1-based
        const rawLine = configLines[i];
        const trimmedLine = rawLine.trim();

        // Empty or whitespace-only line: skip
        if (trimmedLine === '') {
            continue;
        }

        // Comment: first char is ; or #
        if (trimmedLine[0] === ';' || trimmedLine[0] === '#') {
            continue;
        }

        // Section header: [name]
        if (trimmedLine.startsWith('[') && trimmedLine.endsWith(']')) {
            const inner = trimmedLine.slice(1, -1).trim();
            if (inner === '' || !validNameRegex.test(inner)) {
                errorLine = lineNum;
                break;
            }
            currentSection = inner;
            if (!sections.has(currentSection)) {
                sections.set(currentSection, new Map());
            }
            continue;
        }

        // Entry: contains '='
        const eqIndex = trimmedLine.indexOf('=');
        if (eqIndex !== -1) {
            // Must be in a section
            if (currentSection === null) {
                errorLine = lineNum;
                break;
            }
            
            const keyPart = trimmedLine.slice(0, eqIndex).trim();
            const valuePart = trimmedLine.slice(eqIndex + 1).trim();

            if (keyPart === '' || !validNameRegex.test(keyPart)) {
                errorLine = lineNum;
                break;
            }

            // Add/replace key in current section
            const secMap = sections.get(currentSection);
            secMap.set(keyPart, valuePart);
            continue;
        }

        // If none of the above, it's an invalid line
        errorLine = lineNum;
        break;
    }

    if (errorLine !== -1) {
        console.log(`ERR ${errorLine}`);
        return;
    }

    // Process queries
    for (const qLine of queryLines) {
        const trimmedQ = qLine.trim();
        if (trimmedQ === '') continue;

        const parts = trimmedQ.split(/\s+/);
        if (parts.length < 2) continue;

        const cmd = parts[0];
        const sectionName = parts[1];

        if (cmd === 'GET') {
            if (parts.length < 3) continue;
            const key = parts[2];
            if (!sections.has(sectionName)) {
                console.log('MISSING');
            } else {
                const secMap = sections.get(sectionName);
                if (!secMap.has(key)) {
                    console.log('MISSING');
                } else {
                    console.log(secMap.get(key));
                }
            }
        } else if (cmd === 'KEYS') {
            if (!sections.has(sectionName)) {
                console.log('MISSING');
            } else {
                const secMap = sections.get(sectionName);
                const keys = Array.from(secMap.keys()).sort();
                if (keys.length === 0) {
                    console.log('(none)');
                } else {
                    console.log(keys.join(' '));
                }
            }
        }
    }
}

main();
