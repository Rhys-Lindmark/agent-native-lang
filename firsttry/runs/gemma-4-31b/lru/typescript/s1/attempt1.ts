import * as readline from 'node:readline';

/**
 * LRUCache implements a Least Recently Used cache using a Map.
 * In JavaScript/TypeScript, Map preserves insertion order. 
 * By deleting and re-inserting a key, we can move it to the "most recent" position.
 */
class LRUCache<K, V> {
    private capacity: number;
    private cache: Map<K, V>;

    constructor(capacity: number) {
        this.capacity = capacity;
        this.cache = new Map<K, V>();
    }

    get(key: K): V | number {
        if (!this.cache.has(key)) {
            return -1;
        }
        const value = this.cache.get(key)!;
        // Refresh position: delete and re-insert
        this.cache.delete(key);
        this.cache.set(key, value);
        return value;
    }

    put(key: K, value: V): void {
        if (this.capacity === 0) return;

        if (this.cache.has(key)) {
            this.cache.delete(key);
        } else if (this.cache.size >= this.capacity) {
            // Map.keys().next().value returns the first (oldest) inserted key
            const oldestKey = this.cache.keys().next().value;
            if (oldestKey !== undefined) {
                this.cache.delete(oldestKey);
            }
        }
        this.cache.set(key, value);
    }
}

async function main(): Promise<void> {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false,
    });

    let capacity: number | null = null;
    let lru: LRUCache<string, string> | null = null;

    for await (const line of rl) {
        const trimmed = line.trim();
        if (!trimmed) continue;

        if (capacity === null) {
            capacity = parseInt(trimmed, 10);
            if (isNaN(capacity)) {
                process.stdout.write('ERR\n');
                process.exit(0);
            }
            lru = new LRUCache<string, string>(capacity);
            continue;
        }

        const parts = trimmed.split(/\s+/);
        const command = parts[0];

        if (command === 'PUT') {
            if (parts.length < 3) {
                // Invalid input format, though task implies valid tokens
                continue;
            }
            const key = parts[1];
            const value = parts[2];
            lru?.put(key, value);
        } else if (command === 'GET') {
            if (parts.length < 2) {
                continue;
            }
            const key = parts[1];
            const result = lru?.get(key);
            process.stdout.write(`${result}\n`);
        }
    }
}

main().catch((err) => {
    process.stdout.write('ERR\n');
    process.exit(0);
});
