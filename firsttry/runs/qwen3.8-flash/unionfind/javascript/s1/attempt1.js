'use strict';

const fs = require('fs');

function main() {
    // Read all input from stdin synchronously
    const data = fs.readFileSync(0, 'utf8');
    const lines = data.split('\n');
    
    if (lines.length === 0) return;
    
    // First line is N
    let idx = 0;
    while (idx < lines.length && lines[idx].trim() === '') {
        idx++;
    }
    if (idx >= lines.length) return;
    
    const N = parseInt(lines[idx], 10);
    idx++;
    
    // Union-Find data structures
    // parent[i] = parent of i (0-indexed internally, but elements are 1..N)
    // size[i] = size of the set containing i
    // We use 1-indexed arrays for simplicity, ignoring index 0.
    const parent = new Array(N + 1);
    const size = new Array(N + 1).fill(1);
    
    for (let i = 1; i <= N; i++) {
        parent[i] = i;
    }
    
    // Number of groups initially is N
    let numGroups = N;
    
    function find(x) {
        if (parent[x] !== x) {
            parent[x] = find(parent[x]); // Path compression
        }
        return parent[x];
    }
    
    function union(a, b) {
        const rootA = find(a);
        const rootB = find(b);
        
        if (rootA === rootB) return false;
        
        // Union by size
        if (size[rootA] < size[rootB]) {
            parent[rootA] = rootB;
            size[rootB] += size[rootA];
        } else {
            parent[rootB] = rootA;
            size[rootA] += size[rootB];
        }
        numGroups--;
        return true;
    }
    
    function isValidElement(x) {
        return x >= 1 && x <= N;
    }
    
    const output = [];
    
    for (; idx < lines.length; idx++) {
        const line = lines[idx].trim();
        if (line === '') continue;
        
        const tokens = line.split(/\s+/);
        const cmd = tokens[0];
        
        if (cmd === 'U') {
            if (tokens.length < 3) {
                output.push('ERR');
                continue;
            }
            const aStr = tokens[1];
            const bStr = tokens[2];
            
            // Check if they are valid integers that fit in 64-bit signed
            // The problem says operands are decimal integers that fit in 64-bit signed integers.
            // We need to parse them and check range [1, N].
            // However, we must also handle cases where parsing fails or out of 64-bit range?
            // "fit in 64-bit signed integers" implies input is guaranteed to be within int64 range.
            // So we just parse as integer. But JS numbers are doubles, so large ints might lose precision.
            // Let's use BigInt for safety if needed, but since we only compare against N (<=200000),
            // any number outside [-9e15, 9e15] won't be in [1,N] anyway unless it's huge.
            // Actually, if a number is too big for double to represent exactly, it's definitely > 200000.
            // So parseFloat/parseInt is fine for checking if it's in [1, N].
            
            let a, b;
            try {
                a = parseInt(aStr, 10);
                b = parseInt(bStr, 10);
            } catch (e) {
                output.push('ERR');
                continue;
            }
            
            // Check if parsing resulted in NaN
            if (isNaN(a) || isNaN(b)) {
                output.push('ERR');
                continue;
            }
            
            if (!isValidElement(a) || !isValidElement(b)) {
                output.push('ERR');
                continue;
            }
            
            union(a, b);
            // Print nothing for U
            
        } else if (cmd === 'Q') {
            if (tokens.length < 3) {
                output.push('ERR');
                continue;
            }
            const aStr = tokens[1];
            const bStr = tokens[2];
            
            let a, b;
            try {
                a = parseInt(aStr, 10);
                b = parseInt(bStr, 10);
            } catch (e) {
                output.push('ERR');
                continue;
            }
            
            if (isNaN(a) || isNaN(b)) {
                output.push('ERR');
                continue;
            }
            
            if (!isValidElement(a) || !isValidElement(b)) {
                output.push('ERR');
                continue;
            }
            
            if (find(a) === find(b)) {
                output.push('YES');
            } else {
                output.push('NO');
            }
            
        } else if (cmd === 'S') {
            if (tokens.length < 2) {
                output.push('ERR');
                continue;
            }
            const aStr = tokens[1];
            
            let a;
            try {
                a = parseInt(aStr, 10);
            } catch (e) {
                output.push('ERR');
                continue;
            }
            
            if (isNaN(a)) {
                output.push('ERR');
                continue;
            }
            
            if (!isValidElement(a)) {
                output.push('ERR');
                continue;
            }
            
            const root = find(a);
            output.push(String(size[root]));
            
        } else if (cmd === 'C') {
            output.push(String(numGroups));
            
        } else {
            // Unknown command? The problem doesn't specify behavior for unknown commands.
            // Assuming no such case exists based on problem statement.
            // If it does, maybe ignore or print ERR? Let's assume well-formed input per spec.
            // To be safe, if unexpected token, perhaps skip or error. 
            // Problem says "Each following non-empty line is a command", listing specific ones.
            // I'll assume only valid commands appear.
        }
    }
    
    console.log(output.join('\n'));
}

main();
