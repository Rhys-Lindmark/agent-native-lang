const fs = require('fs');

function main() {
  const data = fs.readFileSync(0, 'utf8');
  const lines = data.split('\n');
  let idx = 0;
  
  // Skip empty leading lines
  while (idx < lines.length && lines[idx].trim() === '') idx++;
  
  const capacity = parseInt(lines[idx++].trim(), 10);
  
  const cache = new Map(); // key -> value, insertion order = recency (oldest first)
  const out = [];
  
  for (; idx < lines.length; idx++) {
    const line = lines[idx].trim();
    if (line === '') continue;
    
    const parts = line.split(' ');
    const cmd = parts[0];
    
    if (cmd === 'GET') {
      const k = parts[1];
      if (cache.has(k)) {
        const v = cache.get(k);
        cache.delete(k);
        cache.set(k, v);
        out.push(v);
      } else {
        out.push('-1');
      }
    } else if (cmd === 'PUT') {
      const k = parts[1];
      const v = parts[2];
      if (capacity === 0) continue;
      if (cache.has(k)) {
        cache.delete(k);
      }
      cache.set(k, v);
      if (cache.size > capacity) {
        const oldest = cache.keys().next().value;
        cache.delete(oldest);
      }
    }
  }
  
  process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
}

main();
process.exit(0);
