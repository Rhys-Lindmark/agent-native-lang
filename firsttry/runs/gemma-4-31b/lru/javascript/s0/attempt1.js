"use strict";

const fs = require('fs');

/**
 * LRU Cache implementation using a Map.
 * In JavaScript, the Map object remembers the original insertion order of the keys.
 * By deleting a key and re-inserting it, we can move it to the "most recently used" 
 * position (the end of the map).
 */
class LRUCache {
    constructor(capacity) {
        this.capacity = capacity;
        this.cache = new Map();
    }

    get(key) {
        if (this.capacity === 0) return -1;
        if (!this.cache.has(key)) return -1;

        // Move to most recently used: delete and re-insert
        const value = this.cache.get(key);
        this.cache.delete(key);
        this.cache.set(key, value);
        return value;
    }

    put(key, value) {
        if (this.capacity === 0) return;

        if (this.cache.has(key)) {
            this.cache.delete(key);
        } else if (this.cache.size >= this.capacity) {
            // Evict the least recently used: the first key in the map
            const firstKey = this.cache.keys().next().value;
            this.cache.delete(firstKey);
        }
        this.cache.set(key, value);
    }
}

function main() {
    // Read all input from stdin
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    if (lines.length === 0) return;

    // First line is capacity
    const capacity = parseInt(lines[0].trim(), 10);
    if (isNaN(capacity)) return;

    const lru = new LRUCache(capacity);
    let output = "";

    for (let i = 1; i < lines.length; i++) {
        const line = lines[i].trim();
        if (!line) continue;

        const parts = line.split(/\s+/);
        const command = parts[0];

        if (command === 'PUT') {
            const key = parts[1];
            const value = parts[2];
            lru.put(key, value);
        } else if (command === 'GET') {
            const key = parts[1];
            output += lru.get(key) + "\n";
        }
    }
    
    process.stdout.write(output);
}

main();
