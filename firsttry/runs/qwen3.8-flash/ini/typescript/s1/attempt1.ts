import * as fs from 'fs';

function main(): void {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split('\n');
    
    // Remove trailing empty line if it exists due to final newline, but be careful.
    // The problem says "1-based line number of that line, counting every input line".
    // If the file ends with a newline, split might produce an extra empty string at the end.
    // We should process exactly the lines present in the input.
    // However, typically text files end with a newline. Let's assume standard behavior:
    // If the last element is an empty string and the original input ended with \n, it's an artifact.
    // But "counting every input line" implies we care about the logical lines.
    // Let's filter out only the very last empty string if it resulted from a trailing newline?
    // Actually, safer to just process all lines. An empty line is valid config (skip).
    
    // Determine where queries start
    let queryStartIndex = -1;
    for (let i = 0; i < lines.length; i++) {
        if (lines[i] === '---') {
            queryStartIndex = i;
            break;
        }
    }
    
    const configLines = queryStartIndex === -1 ? lines : lines.slice(0, queryStartIndex);
    const queryLines = queryStartIndex === -1 ? [] : lines.slice(queryStartIndex + 1);
    
    // Parse config
    interface SectionData {
        keys: Map<string, string>;
        keyOrder: string[]; // To maintain insertion order for replacement logic? No, map handles value replacement. Order doesn't matter for storage, only for KEYS output which sorts.
    }
    
    const sections: Map<string, SectionData> = new Map();
    let currentSectionName: string | null = null;
    let errorLineNum = -1;
    
    const nameRegex = /^[A-Za-z0-9_.\-]+$/;
    
    function isValidName(name: string): boolean {
        return name.length > 0 && nameRegex.test(name);
    }
    
    for (let i = 0; i < configLines.length; i++) {
        const lineNum = i + 1;
        const rawLine = configLines[i];
        
        // Check for empty or whitespace-only
        if (rawLine.trim() === '') {
            continue;
        }
        
        // Check for comment
        const trimmedForCommentCheck = rawLine.replace(/^[ \t]+/, '');
        if (trimmedForCommentCheck.startsWith(';') || trimmedForCommentCheck.startsWith('#')) {
            continue;
        }
        
        const trimmedLine = rawLine.trim();
        
        // Check for section header
        if (trimmedLine.startsWith('[') && trimmedLine.endsWith(']')) {
            const inner = trimmedLine.substring(1, trimmedLine.length - 1).trim();
            
            if (!isValidName(inner)) {
                errorLineNum = lineNum;
                break;
            }
            
            currentSectionName = inner;
            
            if (!sections.has(currentSectionName)) {
                sections.set(currentSectionName, { keys: new Map(), keyOrder: [] });
            }
            continue;
        }
        
        // Check for entry
        const eqIndex = trimmedLine.indexOf('=');
        if (eqIndex !== -1) {
            if (currentSectionName === null) {
                errorLineNum = lineNum;
                break;
            }
            
            const keyPart = trimmedLine.substring(0, eqIndex).trim();
            const valuePart = trimmedLine.substring(eqIndex + 1).trim();
            
            if (!isValidName(keyPart)) {
                errorLineNum = lineNum;
                break;
            }
            
            const sectionData = sections.get(currentSectionName)!;
            sectionData.keys.set(keyPart, valuePart);
            continue;
        }
        
        // If none of the above, it's invalid
        errorLineNum = lineNum;
        break;
    }
    
    if (errorLineNum !== -1) {
        console.log(`ERR ${errorLineNum}`);
        return;
    }
    
    // Process queries
    for (const qLine of queryLines) {
        if (qLine.trim() === '') continue; // Skip empty query lines? Task says "query lines", usually non-empty. But safe to skip.
        
        const parts = qLine.split(' ');
        // Note: Values in GET can contain spaces? 
        // "GET <section> <key>" -> tokens separated by one space.
        // Keys are restricted to [A-Za-z0-9_.\-], so no spaces in keys.
        // Sections are restricted similarly.
        // So parts[0] is command, parts[1] is section, parts[2] is key.
        
        if (parts.length < 2) continue; // Malformed query? Task says "always well-formed".
        
        const cmd = parts[0];
        
        if (cmd === 'GET') {
            if (parts.length < 3) continue;
            const section = parts[1];
            const key = parts[2];
            
            const secData = sections.get(section);
            if (!secData) {
                console.log('MISSING');
            } else {
                const val = secData.keys.get(key);
                if (val === undefined) {
                    console.log('MISSING');
                } else {
                    console.log(val);
                }
            }
        } else if (cmd === 'KEYS') {
            if (parts.length < 2) continue;
            const section = parts[1];
            
            const secData = sections.get(section);
            if (!secData) {
                console.log('MISSING');
            } else {
                const keys = Array.from(secData.keys.keys());
                if (keys.length === 0) {
                    console.log('(none)');
                } else {
                    keys.sort((a, b) => {
                        // Sort by byte value
                        // Since JS strings are UTF-16, and our allowed chars are ASCII, 
                        // standard lexicographical sort works for byte values in this range.
                        if (a < b) return -1;
                        if (a > b) return 1;
                        return 0;
                    });
                    console.log(keys.join(' '));
                }
            }
        }
    }
}

main();
