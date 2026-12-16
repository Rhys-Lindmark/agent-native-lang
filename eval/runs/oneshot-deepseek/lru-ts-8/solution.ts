// LRU cache simulation
// Reads capacity from first line, then GET/PUT commands from stdin.
// Uses a doubly-linked list + Map for O(1) operations.

class Node {
  key: string;
  value: string;
  prev: Node | null = null;
  next: Node | null = null;
  constructor(key: string, value: string) {
    this.key = key;
    this.value = value;
  }
}

class LRUCache {
  private capacity: number;
  private map: Map<string, Node> = new Map();
  private head: Node | null = null; // most recently used
  private tail: Node | null = null; // least recently used

  constructor(capacity: number) {
    this.capacity = capacity;
  }

  private removeNode(node: Node): void {
    if (node.prev) node.prev.next = node.next;
    else this.head = node.next;
    if (node.next) node.next.prev = node.prev;
    else this.tail = node.prev;
    node.prev = null;
    node.next = null;
  }

  private addToFront(node: Node): void {
    node.prev = null;
    node.next = this.head;
    if (this.head) this.head.prev = node;
    this.head = node;
    if (!this.tail) this.tail = node;
  }

  private moveToFront(node: Node): void {
    if (this.head === node) return;
    this.removeNode(node);
    this.addToFront(node);
  }

  get(key: string): string | null {
    const node = this.map.get(key);
    if (!node) return null;
    this.moveToFront(node);
    return node.value;
  }

  put(key: string, value: string): void {
    if (this.capacity === 0) return;
    const existing = this.map.get(key);
    if (existing) {
      existing.value = value;
      this.moveToFront(existing);
      return;
    }
    const node = new Node(key, value);
    this.map.set(key, node);
    this.addToFront(node);
    if (this.map.size > this.capacity) {
      // Evict least recently used (tail)
      if (this.tail) {
        this.map.delete(this.tail.key);
        this.removeNode(this.tail);
      }
    }
  }
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const encoder = new TextEncoder();
  const buf = new Uint8Array(65536);
  let leftover = "";
  let capacity: number | null = null;
  let cache: LRUCache | null = null;
  const out: string[] = [];

  const processLine = (line: string): void => {
    const trimmed = line.trim();
    if (trimmed === "") return;
    if (capacity === null) {
      capacity = parseInt(trimmed, 10);
      cache = new LRUCache(capacity);
      return;
    }
    const parts = trimmed.split(/\s+/);
    const cmd = parts[0];
    if (cmd === "GET") {
      const key = parts[1];
      const val = cache!.get(key);
      out.push(val === null ? "-1" : val);
    } else if (cmd === "PUT") {
      const key = parts[1];
      const value = parts[2];
      cache!.put(key, value);
    }
  };

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    leftover += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = leftover.indexOf("\n")) !== -1) {
      processLine(leftover.slice(0, idx));
      leftover = leftover.slice(idx + 1);
    }
  }
  leftover += decoder.decode();
  if (leftover.length > 0) {
    processLine(leftover);
  }

  if (out.length > 0) {
    await Deno.stdout.write(encoder.encode(out.join("\n") + "\n"));
  }
}

await main();
