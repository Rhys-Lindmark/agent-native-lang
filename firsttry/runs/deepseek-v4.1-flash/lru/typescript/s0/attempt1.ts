import { readFileSync } from "node:fs";

function main(): void {
  const data = readFileSync(0, "utf8");
  const lines = data.split("\n");
  let idx = 0;
  const first = lines[idx++] ?? "";
  const cap = parseInt(first.trim(), 10);
  const C = Number.isNaN(cap) ? 0 : cap;

  // Doubly linked list nodes with map for O(1) access.
  interface Node {
    key: string;
    value: string;
    prev: Node | null;
    next: Node | null;
  }

  const map = new Map<string, Node>();
  let head: Node | null = null; // most recently used
  let tail: Node | null = null; // least recently used
  let size = 0;

  function unlink(n: Node): void {
    if (n.prev) n.prev.next = n.next;
    else head = n.next;
    if (n.next) n.next.prev = n.prev;
    else tail = n.prev;
    n.prev = null;
    n.next = null;
  }

  function pushFront(n: Node): void {
    n.prev = null;
    n.next = head;
    if (head) head.prev = n;
    head = n;
    if (!tail) tail = n;
  }

  function moveToFront(n: Node): void {
    if (head === n) return;
    unlink(n);
    pushFront(n);
  }

  function evict(): void {
    if (!tail) return;
    const n = tail;
    unlink(n);
    map.delete(n.key);
    size--;
  }

  const out: string[] = [];

  for (; idx < lines.length; idx++) {
    const line = lines[idx];
    if (line === undefined) break;
    const trimmed = line.replace(/\r$/, "");
    if (trimmed.length === 0) continue;
    const parts = trimmed.split(" ");
    const cmd = parts[0];
    if (cmd === "GET") {
      const k = parts[1];
      const n = map.get(k);
      if (!n) {
        out.push("-1");
      } else {
        out.push(n.value);
        moveToFront(n);
      }
    } else if (cmd === "PUT") {
      const k = parts[1];
      const v = parts[2];
      if (C === 0) continue;
      const existing = map.get(k);
      if (existing) {
        existing.value = v;
        moveToFront(existing);
      } else {
        const n: Node = { key: k, value: v, prev: null, next: null };
        map.set(k, n);
        pushFront(n);
        size++;
        if (size > C) evict();
      }
    } else {
      out.push("ERR");
    }
  }

  if (out.length > 0) {
    process.stdout.write(out.join("\n") + "\n");
  }
}

main();
process.exit(0);
