'use strict';

const fs = require('fs');

function main() {
  let data;
  try {
    data = fs.readFileSync(0, 'utf8');
  } catch (e) {
    data = '';
  }

  const lines = data.split('\n');
  let idx = 0;
  // Skip leading empty lines? First line is capacity.
  while (idx < lines.length && lines[idx].trim() === '') idx++;
  if (idx >= lines.length) return;

  const capLine = lines[idx++].trim();
  const cap = Number(capLine);
  if (!Number.isFinite(cap) || cap < 0 || !/^\d+$/.test(capLine)) {
    process.stdout.write('ERR\n');
    return;
  }

  const C = cap;

  // Map key -> {value, node} ; doubly linked list for LRU order.
  const map = new Map();
  // Node: {key, value, prev, next}
  let head = null; // most recently used
  let tail = null; // least recently used

  function unlink(node) {
    if (node.prev) node.prev.next = node.next;
    else head = node.next;
    if (node.next) node.next.prev = node.prev;
    else tail = node.prev;
    node.prev = null;
    node.next = null;
  }

  function pushFront(node) {
    node.prev = null;
    node.next = head;
    if (head) head.prev = node;
    head = node;
    if (!tail) tail = node;
  }

  const out = [];

  for (; idx < lines.length; idx++) {
    const line = lines[idx];
    if (line === undefined) continue;
    const trimmed = line.trim();
    if (trimmed === '') continue;
    const parts = trimmed.split(/\s+/);
    const op = parts[0];

    if (op === 'GET') {
      if (parts.length !== 2) { out.push('ERR'); continue; }
      const k = parts[1];
      const entry = map.get(k);
      if (!entry) {
        out.push('-1');
      } else {
        out.push(entry.value);
        // move to front
        if (head !== entry.node) {
          unlink(entry.node);
          pushFront(entry.node);
        }
      }
    } else if (op === 'PUT') {
      if (parts.length !== 3) { out.push('ERR'); continue; }
      const k = parts[1];
      const v = parts[2];
      if (C === 0) {
        // nothing stored; but if key existed? It can't since C=0 always empty.
        continue;
      }
      const existing = map.get(k);
      if (existing) {
        existing.value = v;
        if (head !== existing.node) {
          unlink(existing.node);
          pushFront(existing.node);
        }
      } else {
        const node = { key: k, value: v, prev: null, next: null };
        map.set(k, { value: v, node });
        pushFront(node);
        if (map.size > C) {
          // evict tail
          const victim = tail;
          if (victim) {
            unlink(victim);
            map.delete(victim.key);
          }
        }
      }
    } else {
      out.push('ERR');
    }
  }

  if (out.length) process.stdout.write(out.join('\n') + '\n');
}

main();
process.exit(0);
