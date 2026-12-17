const fs = require('fs');

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    // Handle trailing newline from split
    if (input.endsWith('\n') || input.endsWith('\r')) {
        // The last empty element from split is ignored by the logic
    }

    const config = {};
    let currentSection = null;
    let lineNum = 0;
    let queryStartIndex = -1;

    const nameRegex = /^[A-Za-z0-9_.-]+$/;

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        // The problem says "reads stdin", we should handle the case where the 
        // last line might be empty if the file ends with a newline.
        // However, we must track line numbers accurately.
        if (i === lines.length - 1 && line === '' && input.length > 0 && (input.endsWith('\n') || input.endsWith('\r'))) {
            // Skip the phantom line created by split at the very end of a file
            // but only if it's truly an empty line after a final newline.
            // Actually, the prompt says "counting every input line". 
            // Standard behavior is that split('\n') on "a\n" gives ["a", ""].
            // But usually, the last empty string after a final newline is not counted as a line.
            // Let's refine: process all lines provided by split.
        }
        
        lineNum++;
        const trimmed = line.trim();

        if (trimmed === '---') {
            queryStartIndex = i + 1;
            break;
        }

        if (trimmed === '') continue;
        if (trimmed.startsWith(';') || trimmed.startsWith('#')) continue;

        if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
            const sectionName = trimmed.substring(1, trimmed.length - 1).trim();
            if (!sectionName || !nameRegex.test(sectionName)) {
                console.log(`ERR ${lineNum}`);
                process.exit(0);
            }
            if (!config[sectionName]) {
                config[sectionName] = {};
            }
            currentSection = sectionName;
        } else if (trimmed.includes('=')) {
            if (currentSection === null) {
                console.log(`ERR ${lineNum}`);
                process.exit(0);
            }
            const firstEq = trimmed.indexOf('=');
            const key = trimmed.substring(0, firstEq).trim();
            const value = trimmed.substring(firstEq + 1).trim();
            if (!key || !nameRegex.test(key)) {
                console.log(`ERR ${lineNum}`);
                process.exit(0);
            }
            config[currentSection][key] = value;
        } else {
            console.log(`ERR ${lineNum}`);
            process.exit(0);
        }
    }

    if (queryStartIndex === -1) return;

    for (let i = queryStartIndex; i < lines.length; i++) {
        const line = lines[i].trim();
        if (!line) continue;

        const parts = line.split(' ');
        const cmd = parts[0];

        if (cmd === 'GET') {
            const section = parts[1];
            const key = parts[2];
            if (config[section] && key in config[section]) {
                process.stdout.write(config[section][key] + '\n');
            } else {
                process.stdout.write('MISSING\n');
            }
        } else if (cmd === 'KEYS') {
            const section = parts[1];
            if (config[section]) {
                const keys = Object.keys(config[section]).sort();
                if (keys.length === 0) {
                    process.stdout.write('(none)\n');
                } else {
                    process.stdout.write(keys.join(' ') + '\n');
                }
            } else {
                process.stdout.write('MISSING\n');
            }
        }
    }
}

solve();
