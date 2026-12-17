const fs = require('fs');

function main() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split(/\r?\n/);
    
    // Remove trailing empty line if it exists due to final newline
    // But we need to be careful: the problem says "counting every input line"
    // So we should process all lines as they are.
    // However, split on \n might create an extra empty string at the end if file ends with \n.
    // Let's keep all lines and handle them.
    
    const configLines = [];
    let separatorIndex = -1;
    
    for (let i = 0; i < lines.length; i++) {
        if (lines[i] === '---') {
            separatorIndex = i;
            break;
        }
        configLines.push(lines[i]);
    }
    
    // If no separator, all lines are config
    if (separatorIndex === -1) {
        // All lines are config
        const result = parseConfig(configLines);
        if (result.error !== null) {
            console.log(`ERR ${result.error}`);
        }
        return;
    }
    
    // Config is before separator
    const queryLines = lines.slice(separatorIndex + 1);
    const result = parseConfig(configLines);
    
    if (result.error !== null) {
        console.log(`ERR ${result.error}`);
        return;
    }
    
    const sections = result.sections;
    
    // Process queries
    for (const line of queryLines) {
        if (line.trim() === '') continue; // skip empty query lines? The problem doesn't say, but let's assume well-formed
        
        const parts = line.split(' ');
        if (parts[0] === 'GET') {
            const sectionName = parts[1];
            const key = parts[2];
            
            if (!sections.has(sectionName)) {
                console.log('MISSING');
            } else {
                const section = sections.get(sectionName);
                if (!section.keys.has(key)) {
                    console.log('MISSING');
                } else {
                    console.log(section.keys.get(key));
                }
            }
        } else if (parts[0] === 'KEYS') {
            const sectionName = parts[1];
            
            if (!sections.has(sectionName)) {
                console.log('MISSING');
            } else {
                const section = sections.get(sectionName);
                if (section.keys.size === 0) {
                    console.log('(none)');
                } else {
                    const keysArray = Array.from(section.keys.keys());
                    keysArray.sort();
                    console.log(keysArray.join(' '));
                }
            }
        }
    }
}

function isValidName(name) {
    if (name.length === 0) return false;
    for (let i = 0; i < name.length; i++) {
        const c = name[i];
        if (!((c >= 'A' && c <= 'Z') || 
              (c >= 'a' && c <= 'z') || 
              (c >= '0' && c <= '9') || 
              c === '_' || 
              c === '.' || 
              c === '-')) {
            return false;
        }
    }
    return true;
}

function parseConfig(configLines) {
    // Map from section name -> { keys: Map from key -> value }
    const sections = new Map();
    let currentSection = null;
    
    for (let i = 0; i < configLines.length; i++) {
        const lineNum = i + 1; // 1-based
        const line = configLines[i];
        
        // Check if empty or only whitespace
        if (line.trim() === '') {
            continue;
        }
        
        // Check if comment: after leading whitespace, first char is ; or #
        const trimmedLeft = line.replace(/^[\s]+/, '');
        if (trimmedLeft.length > 0 && (trimmedLeft[0] === ';' || trimmedLeft[0] === '#')) {
            continue;
        }
        
        const trimmed = line.trim();
        
        // Check if section header: [name]
        if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
            const inner = trimmed.substring(1, trimmed.length - 1).trim();
            if (!isValidName(inner)) {
                return { error: lineNum, sections: null };
            }
            if (!sections.has(inner)) {
                sections.set(inner, { keys: new Map() });
            }
            currentSection = inner;
            continue;
        }
        
        // Check if entry: contains =
        const eqIndex = trimmed.indexOf('=');
        if (eqIndex !== -1) {
            if (currentSection === null) {
                return { error: lineNum, sections: null };
            }
            
            const keyPart = trimmed.substring(0, eqIndex).trim();
            const valuePart = trimmed.substring(eqIndex + 1).trim();
            
            if (!isValidName(keyPart)) {
                return { error: lineNum, sections: null };
            }
            
            const section = sections.get(currentSection);
            section.keys.set(keyPart, valuePart);
            continue;
        }
        
        // None of the above: invalid
        return { error: lineNum, sections: null };
    }
    
    return { error: null, sections };
}

main();
process.exit(0);
