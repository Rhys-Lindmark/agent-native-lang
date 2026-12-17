// lru.ts
/// <reference types="node" />

class LRUCache<K, V> {
    private cache: Map<K, V>;
    private order: Array<K>;
    private _capacity: number;

    constructor(capacity: number) {
        this._capacity = capacity;
        this.cache = new Map<K, V>();
        this.order = [];
    }

    get capacity(): number {
        return this._capacity;
    }

    set capacity(value: number) {
        this._capacity = value;
    }

    get(key: K): V | -1 {
        if (!this.cache.has(key)) {
            return -1;
        }

        // Move key to end of order array (most recently used)
        const index = this.order.indexOf(key);
        if (index !== -1) {
            this.order.splice(index, 1);
        }
        this.order.push(key);

        return this.cache.get(key)!;
    }

    put(key: K, value: V): void {
        if (this._capacity === 0) {
            return;
        }

        // If key exists, update it and move to end
        if (this.cache.has(key)) {
            this.cache.set(key, value);
            const index = this.order.indexOf(key);
            if (index !== -1) {
                this.order.splice(index, 1);
            }
            this.order.push(key);
            return;
        }

        // If at capacity, evict least recently used
        if (this.order.length >= this._capacity) {
            const lruKey = this.order.shift()!;
            this.cache.delete(lruKey);
        }

        // Add new key-value pair and mark as most recently used
        this.cache.set(key, value);
        this.order.push(key);
    }
}

function main(): void {
    const input: string[] = [];
    let capacity: number | null = null;
    let initialized = false;
    const cache = new LRUCache<string, string>(0);

    process.stdin.on('data', (chunk: Buffer) => {
        const lines = chunk.toString().split('\n');
        for (const line of lines) {
            if (line.trim() === '') continue;

            if (!initialized) {
                capacity = parseInt(line.trim(), 10);
                if (isNaN(capacity) || capacity < 0 || capacity > 100000) {
                    process.stdout.write('ERR\n');
                    process.exit(0);
                }
                cache.capacity = capacity;
                initialized = true;
            } else {
                const parts = line.trim().split(' ');
                if (parts[0] === 'GET') {
                    const key = parts[1];
                    const value = cache.get(key);
                    process.stdout.write(`${value}\n`);
                } else if (parts[0] === 'PUT') {
                    const key = parts[1];
                    const value = parts[2];
                    cache.put(key, value);
                } else {
                    process.stdout.write('ERR\n');
                    process.exit(0);
                }
            }
        }
    });

    process.stdin.on('end', () => {
        process.exit(0);
    });

    process.stdin.on('error', () => {
        process.exit(0);
    });
}

main();
