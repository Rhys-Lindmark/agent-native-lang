import * as readline from 'node:readline';

/**
 * LRU Cache implementation using a Map.
 * In JavaScript/TypeScript, Map remembers the original insertion order of the keys.
 * By deleting and re-inserting a key, we can move it to the "most recently used" (end) position.
 */
class LRUCache {
    private capacity: number;
    private cache: Map<string, string>;

    constructor(capacity: number) {
        this.capacity = capacity;
        this.cache = new Map<string, string>();
    }

    get(key: string): string {
        if (this.capacity === 0) return "-1";
        if (!this.cache.has(key)) return "-1";

        const value = this.cache.get(key)!;
        // Move to most recently used: delete and re-insert
        this.cache.delete(key);
        this.cache.set(key, value);
        return value;
    }

    put(key: string, value: string): void {
        if (this.capacity === 0) return;

        if (this.cache.has(key)) {
            this.cache.delete(key);
        } else if (this.cache.size >= this.capacity) {
            // The first key in the Map iterator is the least recently used
            const firstKey = this.cache.keys().next().value;
            if (firstKey !== undefined) {
                this.cache.delete(firstKey);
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
    let lru: LRUCache | null = null;

    for await (const line of rl) {
        const trimmed = line.trim();
        if (!trimmed) continue;

        if (capacity === null) {
            // First line is capacity
            capacity = parseInt(trimmed, 10);
            if (isNaN(capacity)) {
                process.stdout.write("ERR\n");
                process.exit(0);
            }
            lru = new LRUCache(capacity);
            continue;
        }

        const parts = trimmed.split(/\s+/);
        const command = parts[0].toUpperCase();

        if (command === 'PUT' && parts.length >= 3) {
            lru!.put(parts[1], parts[2]);
        } else if (command === 'GET' && parts.length >= 2) {
            process.stdout.write(lru!.get(parts[1]) + '\n');
        } else {
            // Handle malformed input if necessary, though task implies standard format
            continue;
        }
    }
}

main().catch((err) => {
    // Silently exit or log error as per "exit with status 0" requirement
    process.exit(0);
});
