const fs = require('fs');

function main() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split('\n').filter(line => line.trim() !== '');
    
    if (lines.length === 0) {
        process.exit(0);
    }
    
    const capacity = parseInt(lines[0], 10);
    
    // LRU Cache implementation using Map (which preserves insertion order in JS)
    // We'll use a doubly-linked list approach via Map for O(1) operations,
    // but since Node's Map preserves insertion order, we can simulate MRU/LRU
    // by deleting and re-inserting on access/update.
    
    const cache = new Map(); // key -> value
    
    const outputLines = [];
    
    for (let i = 1; i < lines.length; i++) {
        const line = lines[i].trim();
        if (!line) continue;
        
        const parts = line.split(/\s+/);
        const op = parts[0];
        
        if (op === 'GET') {
            if (parts.length < 2) {
                outputLines.push('-1');
                continue;
            }
            const k = parts[1];
            
            if (capacity === 0) {
                outputLines.push('-1');
                continue;
            }
            
            if (cache.has(k)) {
                const v = cache.get(k);
                // Make it most recently used: delete and re-insert
                cache.delete(k);
                cache.set(k, v);
                outputLines.push(String(v));
            } else {
                outputLines.push('-1');
            }
        } else if (op === 'PUT') {
            if (parts.length < 3) {
                continue;
            }
            const k = parts[1];
            const v = parts[2];
            
            if (capacity === 0) {
                continue;
            }
            
            // If key exists, delete it first so re-insertion puts it at the end (MRU)
            if (cache.has(k)) {
                cache.delete(k);
            }
            
            cache.set(k, v);
            
            // Evict least recently used if over capacity
            while (cache.size > capacity) {
                // The first key in the Map is the least recently used
                const lruKey = cache.keys().next().value;
                cache.delete(lruKey);
            }
        }
    }
    
    if (outputLines.length > 0) {
        console.log(outputLines.join('\n'));
    }
    
    process.exit(0);
}

try {
    main();
} catch (e) {
    console.error(e.message || 'ERR');
    process.exit(0);
}
