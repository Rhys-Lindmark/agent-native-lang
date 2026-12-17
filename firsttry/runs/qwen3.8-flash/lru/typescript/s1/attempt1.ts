import * as fs from 'fs';

function main(): void {
    const input = fs.readFileSync('/dev/stdin', 'utf-8');
    const lines = input.split(/\r?\n/).filter(line => line.length > 0);
    
    if (lines.length === 0) {
        return;
    }
    
    const capacity = parseInt(lines[0], 10);
    
    // LRU Cache implementation using Map (which preserves insertion order in JS)
    // and a doubly-linked list approach via custom structure for O(1) operations.
    // However, JavaScript's Map does not efficiently support "move to end" without re-insertion.
    // For strict correctness and performance with up to 100k operations, we implement 
    // a proper LRU with a HashMap + Doubly Linked List.
    
    interface Node {
        key: string;
        value: string;
        prev: Node | null;
        next: Node | null;
    }
    
    class LRUCache {
        private capacity: number;
        private map: Map<string, Node>;
        private head: Node | null; // Most recently used side
        private tail: Node | null; // Least recently used side
        
        constructor(capacity: number) {
            this.capacity = capacity;
            this.map = new Map();
            this.head = null;
            this.tail = null;
        }
        
        private removeNode(node: Node): void {
            if (node.prev !== null) {
                node.prev.next = node.next;
            } else {
                this.head = node.next;
            }
            
            if (node.next !== null) {
                node.next.prev = node.prev;
            } else {
                this.tail = node.prev;
            }
            
            node.prev = null;
            node.next = null;
        }
        
        private addToHead(node: Node): void {
            node.prev = null;
            node.next = this.head;
            
            if (this.head !== null) {
                this.head.prev = node;
            }
            
            this.head = node;
            
            if (this.tail === null) {
                this.tail = node;
            }
        }
        
        get(key: string): string {
            const node = this.map.get(key);
            if (node === undefined) {
                return "-1";
            }
            
            // Move to most recently used
            this.removeNode(node);
            this.addToHead(node);
            
            return node.value;
        }
        
        put(key: string, value: string): void {
            if (this.capacity <= 0) {
                return;
            }
            
            const existingNode = this.map.get(key);
            
            if (existingNode !== undefined) {
                existingNode.value = value;
                this.removeNode(existingNode);
                this.addToHead(existingNode);
            } else {
                const newNode: Node = {
                    key: key,
                    value: value,
                    prev: null,
                    next: null
                };
                
                this.map.set(key, newNode);
                this.addToHead(newNode);
                
                if (this.map.size > this.capacity) {
                    // Evict least recently used (tail)
                    const lruNode = this.tail;
                    if (lruNode !== null) {
                        this.removeNode(lruNode);
                        this.map.delete(lruNode.key);
                    }
                }
            }
        }
    }
    
    const cache = new LRUCache(capacity);
    const outputLines: string[] = [];
    
    for (let i = 1; i < lines.length; i++) {
        const line = lines[i];
        const parts = line.split(' ');
        
        if (parts.length < 2) {
            continue;
        }
        
        const command = parts[0];
        const key = parts[1];
        
        if (command === 'GET') {
            const result = cache.get(key);
            outputLines.push(result);
        } else if (command === 'PUT') {
            if (parts.length < 3) {
                continue;
            }
            const value = parts.slice(2).join(' '); // In case value has spaces, though spec says tokens without spaces
            cache.put(key, value);
        }
    }
    
    process.stdout.write(outputLines.join('\n') + (outputLines.length > 0 ? '\n' : ''));
}

main();
