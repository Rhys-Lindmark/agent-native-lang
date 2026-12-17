import * as readline from 'readline';

interface CacheEntry {
    key: string;
    value: string;
}

class LRUCache {
    private capacity: number;
    private map: Map<string, CacheEntry>;
    private order: string[]; // Maintains LRU order: index 0 is least recently used, last is most recently used

    constructor(capacity: number) {
        this.capacity = capacity;
        this.map = new Map();
        this.order = [];
    }

    get(key: string): string {
        if (!this.map.has(key)) {
            return "-1";
        }
        
        // Move to most recently used (end of array)
        const idx = this.order.indexOf(key);
        if (idx !== -1) {
            this.order.splice(idx, 1);
            this.order.push(key);
        }
        
        return this.map.get(key)!.value;
    }

    put(key: string, value: string): void {
        if (this.capacity === 0) {
            return;
        }

        // If key exists, remove it from current position in order and update value
        if (this.map.has(key)) {
            const idx = this.order.indexOf(key);
            if (idx !== -1) {
                this.order.splice(idx, 1);
            }
            this.map.set(key, { key, value });
            this.order.push(key);
            return;
        }

        // If cache is full, evict LRU (first element in order)
        if (this.order.length >= this.capacity) {
            const lruKey = this.order.shift();
            if (lruKey !== undefined) {
                this.map.delete(lruKey);
            }
        }

        // Add new entry
        this.map.set(key, { key, value });
        this.order.push(key);
    }
}

function main(): void {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    let capacity: number | null = null;
    let cache: LRUCache | null = null;
    const lines: string[] = [];

    rl.on('line', (line: string) => {
        lines.push(line);
    });

    rl.on('close', () => {
        if (lines.length === 0) {
            process.exit(0);
        }

        try {
            const firstLine = lines[0].trim();
            if (firstLine === '') {
                process.exit(0);
            }
            
            capacity = parseInt(firstLine, 10);
            if (isNaN(capacity) || capacity < 0) {
                console.log("ERR");
                process.exit(0);
            }

            cache = new LRUCache(capacity);

            for (let i = 1; i < lines.length; i++) {
                const line = lines[i].trim();
                if (line === '') continue;

                const parts = line.split(/\s+/);
                if (parts.length < 2) {
                    console.log("ERR");
                    process.exit(0);
                }

                const command = parts[0];
                const key = parts[1];

                if (command === 'GET') {
                    if (cache) {
                        const result = cache.get(key);
                        console.log(result);
                    } else {
                        console.log("-1");
                    }
                } else if (command === 'PUT') {
                    if (parts.length < 3) {
                        console.log("ERR");
                        process.exit(0);
                    }
                    const value = parts[2];
                    if (cache) {
                        cache.put(key, value);
                    }
                } else {
                    console.log("ERR");
                    process.exit(0);
                }
            }
        } catch (e) {
            console.log("ERR");
        } finally {
            process.exit(0);
        }
    });
}

main();
