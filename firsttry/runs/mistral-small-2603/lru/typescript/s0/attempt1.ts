// lru.ts
type Node = {
    key: string;
    value: string;
    prev: Node | null;
    next: Node | null;
};

class LRUCache {
    private capacity: number;
    private map: Map<string, Node>;
    private head: Node | null;
    private tail: Node | null;

    constructor(capacity: number) {
        this.capacity = capacity;
        this.map = new Map();
        this.head = null;
        this.tail = null;
    }

    get(key: string): string {
        const node = this.map.get(key);
        if (!node) {
            return "-1";
        }

        // Move to front (most recently used)
        this.moveToFront(node);
        return node.value;
    }

    put(key: string, value: string): void {
        if (this.capacity === 0) return;

        let node = this.map.get(key);
        if (node) {
            // Update value and move to front
            node.value = value;
            this.moveToFront(node);
            return;
        }

        // Create new node
        node = { key, value, prev: null, next: null };
        this.map.set(key, node);
        this.addToFront(node);

        // Check capacity and evict if needed
        if (this.map.size > this.capacity) {
            this.evictLeastRecentlyUsed();
        }
    }

    private moveToFront(node: Node): void {
        if (node === this.head) return;

        // Remove from current position
        this.removeNode(node);

        // Add to front
        this.addToFront(node);
    }

    private addToFront(node: Node): void {
        node.prev = null;
        node.next = this.head;

        if (this.head) {
            this.head.prev = node;
        }
        this.head = node;

        if (!this.tail) {
            this.tail = node;
        }
    }

    private removeNode(node: Node): void {
        if (node.prev) {
            node.prev.next = node.next;
        } else {
            this.head = node.next;
        }

        if (node.next) {
            node.next.prev = node.prev;
        } else {
            this.tail = node.prev;
        }
    }

    private evictLeastRecentlyUsed(): void {
        if (!this.tail) return;

        const key = this.tail.key;
        this.map.delete(key);
        this.removeNode(this.tail);
    }
}

function main(): void {
    const readline = require('node:readline');
    const { stdin, stdout } = require('node:process');

    const rl = readline.createInterface({
        input: stdin,
        output: stdout,
        terminal: false
    });

    let capacity: number | null = null;
    const cache = new LRUCache(0);

    rl.on('line', (line: string) => {
        if (capacity === null) {
            capacity = parseInt(line.trim(), 10);
            if (isNaN(capacity)) {
                process.exit(1);
            }
            cache.capacity = capacity;
            return;
        }

        const parts = line.trim().split(' ');
        if (parts[0] === 'GET') {
            const value = cache.get(parts[1]);
            console.log(value);
        } else if (parts[0] === 'PUT') {
            cache.put(parts[1], parts[2]);
        }
    });

    rl.on('close', () => {
        process.exit(0);
    });
}

main();
