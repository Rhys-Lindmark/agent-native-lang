const fs = require('fs');

function main() {
    const data = fs.readFileSync(0, 'utf8');
    const lines = data.split(/\r?\n/);
    
    if (lines.length === 0) return;
    
    const nStr = lines[0].trim();
    if (!nStr) return;
    
    const N = parseInt(nStr, 10);
    if (isNaN(N)) return;
    
    // Union-Find with path compression and union by size
    const parent = new Array(N + 1);
    const size = new Array(N + 1);
    let numGroups = N;
    
    for (let i = 1; i <= N; i++) {
        parent[i] = i;
        size[i] = 1;
    }
    
    function find(x) {
        while (parent[x] !== x) {
            parent[x] = parent[parent[x]]; // path halving
            x = parent[x];
        }
        return x;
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
    
    function isValidOperand(val) {
        return val >= 1 && val <= N;
    }
    
    const output = [];
    
    for (let i = 1; i < lines.length; i++) {
        const line = lines[i];
        if (line.trim() === '') continue;
        
        const tokens = line.trim().split(/\s+/);
        if (tokens.length === 0) continue;
        
        const cmd = tokens[0];
        
        if (cmd === 'U') {
            if (tokens.length !== 3) {
                output.push('ERR');
                continue;
            }
            const a = parseInt(tokens[1], 10);
            const b = parseInt(tokens[2], 10);
            
            if (isNaN(a) || isNaN(b) || !isValidOperand(a) || !isValidOperand(b)) {
                output.push('ERR');
                continue;
            }
            
            union(a, b);
        } else if (cmd === 'Q') {
            if (tokens.length !== 3) {
                output.push('ERR');
                continue;
            }
            const a = parseInt(tokens[1], 10);
            const b = parseInt(tokens[2], 10);
            
            if (isNaN(a) || isNaN(b) || !isValidOperand(a) || !isValidOperand(b)) {
                output.push('ERR');
                continue;
            }
            
            if (find(a) === find(b)) {
                output.push('YES');
            } else {
                output.push('NO');
            }
        } else if (cmd === 'S') {
            if (tokens.length !== 2) {
                output.push('ERR');
                continue;
            }
            const a = parseInt(tokens[1], 10);
            
            if (isNaN(a) || !isValidOperand(a)) {
                output.push('ERR');
                continue;
            }
            
            const root = find(a);
            output.push(String(size[root]));
        } else if (cmd === 'C') {
            if (tokens.length !== 1) {
                output.push('ERR');
                continue;
            }
            output.push(String(numGroups));
        } else {
            // Unknown command
            output.push('ERR');
        }
    }
    
    process.stdout.write(output.join('\n'));
    if (output.length > 0) {
        process.stdout.write('\n');
    }
}

main();
