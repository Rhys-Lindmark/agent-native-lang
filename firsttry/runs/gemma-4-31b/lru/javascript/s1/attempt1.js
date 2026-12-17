"use strict";

const fs = require('fs');

/**
 * LRU Cache implementation using a Map.
 * In JavaScript, the Map object remembers the original insertion order of the keys.
 * By deleting a key and re-inserting it, we can move it to the "most recently used" 
 * position (the end of the map).
 */
function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    if (lines.length === 0) return;

    // First line is capacity
    const capacity = parseInt(lines[0].trim(), 10);
    if (isNaN(capacity)) return;

    const cache = new Map();

    for (let i = 1; i < lines.length; i++) {
        const line = lines[i].trim();
        if (!line) continue;

        const parts = line.split(/\s+/);
        const command = parts[0];

        if (command === 'PUT') {
            const key = parts[1];
            const value = parts[2];

            if (capacity <= 0) continue;

            // If key exists, delete it first to update position
            if (cache.has(key)) {
                cache.delete(key);
            } else if (cache.size >= capacity) {
                // Evict the least recently used (the first key in the Map)
                const firstKey = cache.keys().next().value;
                cache.delete(firstKey);
            }
            cache.set(key, value);

        } else if (command === 'GET') {
            const key = parts[1];

            if (cache.has(key)) {
                const value = cache.get(key);
                // Mark as most recently used: delete and re-insert
                cache.delete(key);
                cache.set(key, value);
                process.stdout.write(value + '\n');
            } else {
                process.stdout.write('-1\n');
            }
        }
    }
}

solve();
