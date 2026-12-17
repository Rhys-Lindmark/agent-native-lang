type Node = number;
type Group = number;

class UnionFind {
    private parent: Map<Node, Node>;
    private size: Map<Node, number>;

    constructor(private readonly n: number) {
        this.parent = new Map();
        this.size = new Map();
        for (let i = 1; i <= n; i++) {
            this.parent.set(i, i);
            this.size.set(i, 1);
        }
    }

    private find(x: Node): Node {
        let root = x;
        while (this.parent.get(root) !== root) {
            root = this.parent.get(root)!;
        }
        // Path compression
        while (this.parent.get(x) !== root) {
            const next = this.parent.get(x)!;
            this.parent.set(x, root);
            x = next;
        }
        return root;
    }

    union(a: Node, b: Node): boolean {
        const rootA = this.find(a);
        const rootB = this.find(b);
        if (rootA === rootB) return false;

        // Union by size (smaller tree attaches to larger)
        const sizeA = this.size.get(rootA)!;
        const sizeB = this.size.get(rootB)!;
        if (sizeA < sizeB) {
            this.parent.set(rootA, rootB);
            this.size.set(rootB, sizeA + sizeB);
        } else {
            this.parent.set(rootB, rootA);
            this.size.set(rootA, sizeA + sizeB);
        }
        return true;
    }

    sameGroup(a: Node, b: Node): boolean {
        return this.find(a) === this.find(b);
    }

    getSize(a: Node): number {
        return this.size.get(this.find(a))!;
    }

    countGroups(): number {
        let count = 0;
        const seen = new Set<Node>();
        for (let i = 1; i <= this.n; i++) {
            const root = this.find(i);
            if (!seen.has(root)) {
                seen.add(root);
                count++;
            }
        }
        return count;
    }
}

function main() {
    const input = require('fs').readFileSync(0, 'utf-8');
    const lines: string[] = input.split('\n').filter((line: string) => line.trim() !== '');

    if (lines.length === 0) return;

    const n = parseInt(lines[0], 10);
    if (isNaN(n) || n < 1 || n > 200000) {
        console.error('ERR');
        return;
    }

    const uf = new UnionFind(n);
    let output: string[] = [];

    for (let i = 1; i < lines.length; i++) {
        const parts: string[] = lines[i].split(' ');
        if (parts.length === 0) continue;

        const cmd = parts[0];

        try {
            if (cmd === 'U') {
                if (parts.length !== 3) throw new Error('Invalid command');
                const a = parseInt(parts[1], 10);
                const b = parseInt(parts[2], 10);
                if (isNaN(a) || isNaN(b) || a < 1 || a > n || b < 1 || b > n) {
                    output.push('ERR');
                } else {
                    uf.union(a, b);
                }
            } else if (cmd === 'Q') {
                if (parts.length !== 3) throw new Error('Invalid command');
                const a = parseInt(parts[1], 10);
                const b = parseInt(parts[2], 10);
                if (isNaN(a) || isNaN(b) || a < 1 || a > n || b < 1 || b > n) {
                    output.push('ERR');
                } else {
                    output.push(uf.sameGroup(a, b) ? 'YES' : 'NO');
                }
            } else if (cmd === 'S') {
                if (parts.length !== 2) throw new Error('Invalid command');
                const a = parseInt(parts[1], 10);
                if (isNaN(a) || a < 1 || a > n) {
                    output.push('ERR');
                } else {
                    output.push(uf.getSize(a).toString());
                }
            } else if (cmd === 'C') {
                if (parts.length !== 1) throw new Error('Invalid command');
                output.push(uf.countGroups().toString());
            } else {
                throw new Error('Invalid command');
            }
        } catch {
            output.push('ERR');
        }
    }

    console.log(output.join('\n'));
}

main();
