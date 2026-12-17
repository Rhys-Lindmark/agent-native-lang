const fs = require('fs');

function main() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split('\n').filter(line => line.trim() !== '');
    
    if (lines.length === 0) {
        return;
    }
    
    const capacity = parseInt(lines[0], 10);
    const outputLines = [];
    
    // LRU Cache implementation using Map (which preserves insertion order)
    // We'll use a doubly-linked list approach or just rely on Map's ordering with re-insertion
    // Actually, the simplest correct approach for LRU in JS:
    // Use a Map where we delete and re-set to move to end (most recent)
    // For eviction, we need to find the least recently used, which is the first key in the Map
    
    if (capacity === 0) {
        // Nothing is ever stored. GET always returns -1. PUT does nothing.
        for (let i = 1; i < lines.length; i++) {
            const parts = lines[i].split(' ');
            if (parts[0] === 'GET') {
                outputLines.push('-1');
            }
            // PUT prints nothing
        }
        console.log(outputLines.join('\n'));
        return;
    }
    
    const cache = new Map(); // key -> value, insertion order reflects recency (first = LRU, last = MRU)
    
    for (let i = 1; i < lines.length; i++) {
        const line = lines[i];
        const parts = line.split(' ');
        
        if (parts.length < 2) continue;
        
        const op = parts[0];
        const k = parts[1];
        
        if (op === 'GET') {
            if (cache.has(k)) {
                const v = cache.get(k);
                // Move to most recently used by deleting and re-adding
                cache.delete(k);
                cache.set(k, v);
                outputLines.push(String(v));
            } else {
                outputLines.push('-1');
            }
        } else if (op === 'PUT' && parts.length >= 3) {
            const v = parts[2];
            
            // If key exists, remove it so we can re-add at the end (MRU position)
            if (cache.has(k)) {
                cache.delete(k);
            }
            
            // Add the new entry as most recently used
            cache.set(k, v);
            
            // Evict if over capacity
            while (cache.size > capacity) {
                // Get the first key (least recently used)
                const lruKey = cache.keys().next().value;
                cache.delete(lruKey);
            }
        }
    }
    
    if (outputLines.length > 0) {
        console.log(outputLines.join('\n'));
    }
}

try {
    main();
} catch (e) {
    // Always exit with status 0
    process.exit(0);
}
process.exit(0);
