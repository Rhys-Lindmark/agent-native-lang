import * as fs from 'fs';

function main(): void {
    const data: string = fs.readFileSync(0, 'utf8');
    const lines: string[] = data.split('\n').filter(line => line.length > 0);
    
    if (lines.length === 0) {
        return;
    }
    
    const N: number = parseInt(lines[0], 10);
    
    // Union-Find with path compression and union by size
    const parent: number[] = new Array(N + 1);
    const size: number[] = new Array(N + 1);
    let numGroups: number = N;
    
    for (let i = 1; i <= N; i++) {
        parent[i] = i;
        size[i] = 1;
    }
    
    function find(x: number): number {
        while (parent[x] !== x) {
            parent[x] = parent[parent[x]]; // Path halving
            x = parent[x];
        }
        return x;
    }
    
    function unite(a: number, b: number): void {
        const rootA: number = find(a);
        const rootB: number = find(b);
        
        if (rootA === rootB) {
            return;
        }
        
        // Union by size
        if (size[rootA] < size[rootB]) {
            parent[rootA] = rootB;
            size[rootB] += size[rootA];
        } else {
            parent[rootB] = rootA;
            size[rootA] += size[rootB];
        }
        
        numGroups--;
    }
    
    const outputLines: string[] = [];
    
    for (let i = 1; i < lines.length; i++) {
        const line: string = lines[i];
        const tokens: string[] = line.split(' ');
        const cmd: string = tokens[0];
        
        if (cmd === 'U') {
            if (tokens.length !== 3) {
                outputLines.push('ERR');
                continue;
            }
            const aStr: string = tokens[1];
            const bStr: string = tokens[2];
            
            const a: number = parseInt(aStr, 10);
            const b: number = parseInt(bStr, 10);
            
            if (isNaN(a) || isNaN(b)) {
                outputLines.push('ERR');
                continue;
            }
            
            if (a < 1 || a > N || b < 1 || b > N) {
                outputLines.push('ERR');
                continue;
            }
            
            unite(a, b);
        } else if (cmd === 'Q') {
            if (tokens.length !== 3) {
                outputLines.push('ERR');
                continue;
            }
            const aStr: string = tokens[1];
            const bStr: string = tokens[2];
            
            const a: number = parseInt(aStr, 10);
            const b: number = parseInt(bStr, 10);
            
            if (isNaN(a) || isNaN(b)) {
                outputLines.push('ERR');
                continue;
            }
            
            if (a < 1 || a > N || b < 1 || b > N) {
                outputLines.push('ERR');
                continue;
            }
            
            if (find(a) === find(b)) {
                outputLines.push('YES');
            } else {
                outputLines.push('NO');
            }
        } else if (cmd === 'S') {
            if (tokens.length !== 2) {
                outputLines.push('ERR');
                continue;
            }
            const aStr: string = tokens[1];
            
            const a: number = parseInt(aStr, 10);
            
            if (isNaN(a)) {
                outputLines.push('ERR');
                continue;
            }
            
            if (a < 1 || a > N) {
                outputLines.push('ERR');
                continue;
            }
            
            const root: number = find(a);
            outputLines.push(size[root].toString());
        } else if (cmd === 'C') {
            if (tokens.length !== 1) {
                outputLines.push('ERR');
                continue;
            }
            outputLines.push(numGroups.toString());
        } else {
            // Unknown command
            outputLines.push('ERR');
        }
    }
    
    process.stdout.write(outputLines.join('\n') + '\n');
}

main();
