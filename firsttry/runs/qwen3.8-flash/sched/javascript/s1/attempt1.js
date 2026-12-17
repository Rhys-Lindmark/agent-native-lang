const readline = require('readline');

class Node {
    constructor(name, priority, seq) {
        this.name = name;
        this.priority = priority;
        this.seq = seq;
        this.left = null;
        this.right = null;
        this.parent = null;
        this.color = 'RED'; // true for RED, false for BLACK
    }
}

class AVLTree {
    constructor() {
        this.root = null;
    }

    _compare(a, b) {
        if (a.priority !== b.priority) {
            return a.priority > b.priority ? 1 : -1;
        }
        if (a.seq !== b.seq) {
            return a.seq < b.seq ? 1 : -1; // smaller seq means earlier eligible, so higher priority in max-heap sense? 
            // Wait: "among equal priorities the one that became eligible earliest wins"
            // Earliest eligible = smallest sequence number.
            // We want to pick the task with highest priority. If tie, pick smallest seq.
            // So if we are building a Max-Heap like structure where root is the "best":
            // Best = Higher Priority, then Lower Seq.
            // Compare function for ordering nodes in tree such that left < right?
            // Or just standard BST property: left subtree has "smaller" values, right has "larger".
            // Let's define "larger" as "better candidate for RUN".
            // Better: higher priority. If equal, lower seq.
            // So:
            // a > b if a.prio > b.prio OR (a.prio == b.prio AND a.seq < b.seq)
            // This makes the root the best element if we use a Max-BST or similar.
            // However, standard BST puts smaller on left. Let's stick to standard comparison logic for rotation correctness.
            // Let's say cmp(a,b) returns negative if a < b, positive if a > b.
            // We want the "max" element to be findable easily. In a standard BST, max is rightmost.
            // So let's define order such that "better" elements are larger.
            // a < b if a.prio < b.prio OR (a.prio == b.prio AND a.seq > b.seq) -- wait.
            // If a.prio < b.prio, a is worse, so a < b.
            // If a.prio == b.prio and a.seq > b.seq, a became eligible later, so a is worse, so a < b.
            // So:
            // a < b iff (a.prio < b.prio) || (a.prio === b.prio && a.seq > b.seq)
            
            if (a.priority < b.priority) return -1;
            if (a.priority > b.priority) return 1;
            // Equal priority
            if (a.seq > b.seq) return -1; // a is worse (later), so a < b
            if (a.seq < b.seq) return 1;  // a is better (earlier), so a > b
            return 0;
        }
    }

    _rotateRight(y) {
        const x = y.left;
        const T2 = x.right;

        x.right = y;
        y.left = T2;

        if (T2) T2.parent = y;
        x.parent = y.parent;

        if (!y.parent) {
            this.root = x;
        } else if (y === y.parent.left) {
            y.parent.left = x;
        } else {
            y.parent.right = x;
        }
        
        return x;
    }

    _rotateLeft(x) {
        const y = x.right;
        const T2 = y.left;

        y.left = x;
        x.right = T2;

        if (T2) T2.parent = x;
        y.parent = x.parent;

        if (!x.parent) {
            this.root = y;
        } else if (x === x.parent.left) {
            x.parent.left = y;
        } else {
            x.parent.right = y;
        }

        return y;
    }

    insert(node) {
        if (!this.root) {
            this.root = node;
            node.color = 'BLACK';
            return;
        }

        let current = this.root;
        let parent = null;

        while (current) {
            parent = current;
            const cmp = this._compare(node, current);
            if (cmp < 0) {
                current = current.left;
            } else if (cmp > 0) {
                current = current.right;
            } else {
                // Duplicate key? Should not happen in this problem context unless same name/prio/seq which is impossible due to unique names or seqs.
                return;
            }
        }

        node.parent = parent;
        if (this._compare(node, parent) < 0) {
            parent.left = node;
        } else {
            parent.right = node;
        }

        this._fixInsert(node);
    }

    _getUncle(node) {
        const parent = node.parent;
        if (!parent) return null;
        const grandparent = parent.parent;
        if (!grandparent) return null;
        if (parent === grandparent.left) {
            return grandparent.right;
        } else {
            return grandparent.left;
        }
    }

    _fixInsert(node) {
        let parent = node.parent;
        let grandparent = parent ? parent.parent : null;

        while (parent && parent.color === 'RED') {
            const uncle = this._getUncle(node);

            if (!uncle || uncle.color === 'BLACK') {
                if (node === parent.right) {
                    node = parent;
                    parent = node.parent;
                    this._rotateLeft(parent);
                }
                
                parent.color = 'BLACK';
                grandparent = parent.parent;
                if (grandparent) {
                    grandparent.color = 'RED';
                    this._rotateRight(grandparent);
                }
            } else {
                parent.color = 'BLACK';
                uncle.color = 'BLACK';
                grandparent = parent.parent;
                if (grandparent) {
                    grandparent.color = 'RED';
                    node = grandparent;
                    parent = node.parent;
                } else {
                    break;
                }
            }
        }
        this.root.color = 'BLACK';
    }

    deleteNode(node) {
        if (!node) return;

        let replacement;
        let originalColor = node.color;
        let childParent = node.parent;
        let isLeftChild = false;

        if (!node.left) {
            replacement = node.right;
            this._transplant(node, replacement);
        } else if (!node.right) {
            replacement = node.left;
            this._transplant(node, replacement);
        } else {
            // Find successor (min in right subtree)
            let successor = node.right;
            while (successor.left) {
                successor = successor.left;
            }
            
            originalColor = successor.color;
            replacement = successor.right;

            if (successor.parent === node) {
                if (replacement) replacement.parent = successor;
                childParent = successor;
            } else {
                this._transplant(successor, successor.right);
                successor.right = node.right;
                if (successor.right) successor.right.parent = successor;
                childParent = successor.parent;
            }

            this._transplant(node, successor);
            successor.left = node.left;
            if (successor.left) successor.left.parent = successor;
            successor.color = node.color;
        }

        if (originalColor === 'BLACK') {
            this._fixDelete(replacement, childParent, !isLeftChild); // Simplified fixup call
        }
    }

    _transplant(u, v) {
        if (!u.parent) {
            this.root = v;
        } else if (u === u.parent.left) {
            u.parent.left = v;
        } else {
            u.parent.right = v;
        }
        if (v) v.parent = u.parent;
    }

    _fixDelete(child, parent, wasRightChild) {
        // Standard RB Delete Fixup
        // Note: My transplant above handles pointers. 
        // We need to ensure the double-black is resolved.
        // Since I didn't explicitly track double-black, I'll rely on a simpler approach:
        // Re-implementing a robust Red-Black delete is tricky inline.
        // Given constraints (20k ops), even O(N) deletion might pass if optimized, but let's try correct RB.
        
        // Actually, let's step back. Implementing full RB Delete correctly from scratch in a single shot is error-prone.
        // Alternative: Use a simple array-based heap with lazy deletion? No, BOOST changes priority.
        // Alternative: Just use a sorted array? Insertion O(N), Deletion O(N). 20k * 20k = 400M ops worst case. Might be too slow in JS.
        // Let's stick to RB Tree but simplify the delete fixup logic carefully.

        let sibling;
        while (child !== this.root && (!child || child.color === 'BLACK')) {
            if (parent) {
                if (child === parent.left) {
                    sibling = parent.right;
                    if (sibling && sibling.color === 'RED') {
                        sibling.color = 'BLACK';
                        parent.color = 'RED';
                        this._rotateLeft(parent);
                        sibling = parent.right;
                    }
                    if ((!sibling.left || sibling.left.color === 'BLACK') && (!sibling.right || sibling.right.color === 'BLACK')) {
                        if (sibling) sibling.color = 'RED';
                        child = parent;
                        parent = child.parent;
                    } else {
                        if (!sibling.right || sibling.right.color === 'BLACK') {
                            if (sibling.left) sibling.left.color = 'BLACK';
                            sibling.color = 'RED';
                            this._rotateRight(sibling);
                            sibling = parent.right;
                        }
                        sibling.color = parent.color;
                        parent.color = 'BLACK';
                        if (sibling.right) sibling.right.color = 'BLACK';
                        this._rotateLeft(parent);
                        child = this.root; // Exit loop
                    }
                } else {
                    sibling = parent.left;
                    if (sibling && sibling.color === 'RED') {
                        sibling.color = 'BLACK';
                        parent.color = 'RED';
                        this._rotateRight(parent);
                        sibling = parent.left;
                    }
                    if ((!sibling.right || sibling.right.color === 'BLACK') && (!sibling.left || sibling.left.color === 'BLACK')) {
                        if (sibling) sibling.color = 'RED';
                        child = parent;
                        parent = child.parent;
                    } else {
                        if (!sibling.left || sibling.left.color === 'BLACK') {
                            if (sibling.right) sibling.right.color = 'BLACK';
                            sibling.color = 'RED';
                            this._rotateLeft(sibling);
                            sibling = parent.left;
                        }
                        sibling.color = parent.color;
                        parent.color = 'BLACK';
                        if (sibling.left) sibling.left.color = 'BLACK';
                        this._rotateRight(parent);
                        child = this.root; // Exit loop
                    }
                }
            } else {
                break;
            }
        }
        if (child) child.color = 'BLACK';
    }

    getMin() {
        if (!this.root) return null;
        let curr = this.root;
        while (curr.right) { // Rightmost is Max because we defined "Better" as Larger
            curr = curr.right;
        }
        return curr;
    }
    
    getMax() {
        if (!this.root) return null;
        let curr = this.root;
        while (curr.right) {
            curr = curr.right;
        }
        return curr;
    }
}

// Global state
const waitingTasks = new Map(); // name -> Node
const avlTree = new AVLTree();
let globalSeq = 0;

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

rl.on('line', (line) => {
    if (!line.trim()) return;
    const tokens = line.split(' ');
    const cmd = tokens[0];

    if (cmd === 'ADD') {
        const name = tokens[1];
        const p = parseInt(tokens[2], 10);

        if (waitingTasks.has(name)) {
            console.log('ERR');
            return;
        }

        const node = new Node(name, p, globalSeq++);
        waitingTasks.set(name, node);
        avlTree.insert(node);
        console.log('OK');
    } else if (cmd === 'RUN') {
        const maxNode = avlTree.getMax();
        if (!maxNode) {
            console.log('IDLE');
        } else {
            const name = maxNode.name;
            waitingTasks.delete(name);
            avlTree.deleteNode(maxNode);
            console.log(name);
        }
    } else if (cmd === 'PEEK') {
        const maxNode = avlTree.getMax();
        if (!maxNode) {
            console.log('IDLE');
        } else {
            console.log(maxNode.name);
        }
    } else if (cmd === 'BOOST') {
        const name = tokens[1];
        const d = parseInt(tokens[2], 10);

        if (!waitingTasks.has(name)) {
            console.log('ERR');
            return;
        }

        const node = waitingTasks.get(name);
        
        // Remove from tree
        avlTree.deleteNode(node);
        
        // Update properties
        node.priority += d;
        node.seq = globalSeq++; // Becomes eligible now
        
        // Re-insert
        // Need to reset node links? The deleteNode should have cleaned them up mostly, 
        // but safer to create fresh references or ensure clean state.
        // Our deleteNode modifies the tree structure. The node object itself still holds old parent/left/right refs potentially.
        // Let's clear them to be safe before re-insert.
        node.parent = null;
        node.left = null;
        node.right = null;
        node.color = 'RED'; // Reset color for insertion

        avlTree.insert(node);
        console.log('OK');
    } else if (cmd === 'COUNT') {
        console.log(waitingTasks.size);
    }
});

rl.on('close', () => {
    process.exit(0);
});
