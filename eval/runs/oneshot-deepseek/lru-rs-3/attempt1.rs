use std::collections::HashMap;
use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();
    let mut lines = stdin.lock().lines();

    let capacity: usize = match lines.next() {
        Some(Ok(line)) => line.trim().parse().unwrap_or(0),
        _ => 0,
    };

    // Doubly linked list via arrays of "prev"/"next" indices, plus a key->index map.
    // We store nodes in a Vec; each node has key, value, prev, next.
    struct Node {
        key: String,
        value: String,
        prev: Option<usize>,
        next: Option<usize>,
    }

    let mut nodes: Vec<Node> = Vec::new();
    let mut map: HashMap<String, usize> = HashMap::new();
    let mut head: Option<usize> = None; // most recently used
    let mut tail: Option<usize> = None; // least recently used

    // Move a node to the front (most recently used).
    fn move_to_front(
        idx: usize,
        head: &mut Option<usize>,
        tail: &mut Option<usize>,
        nodes: &mut Vec<Node>,
    ) {
        if *head == Some(idx) {
            return;
        }
        let prev = nodes[idx].prev;
        let next = nodes[idx].next;

        // Unlink from current position.
        if let Some(p) = prev {
            nodes[p].next = next;
        } else {
            *head = next;
        }
        if let Some(n) = next {
            nodes[n].prev = prev;
        } else {
            *tail = prev;
        }

        // Link at front.
        nodes[idx].prev = None;
        nodes[idx].next = *head;
        if let Some(h) = *head {
            nodes[h].prev = Some(idx);
        }
        *head = Some(idx);
        if *tail == None {
            *tail = Some(idx);
        }
    }

    // Remove a node entirely.
    fn remove_node(
        idx: usize,
        head: &mut Option<usize>,
        tail: &mut Option<usize>,
        nodes: &mut Vec<Node>,
    ) {
        let prev = nodes[idx].prev;
        let next = nodes[idx].next;
        if let Some(p) = prev {
            nodes[p].next = next;
        } else {
            *head = next;
        }
        if let Some(n) = next {
            nodes[n].prev = prev;
        } else {
            *tail = prev;
        }
        nodes[idx].prev = None;
        nodes[idx].next = None;
    }

    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let mut parts = line.split_whitespace();
        let cmd = parts.next().unwrap_or("");
        match cmd {
            "GET" => {
                let k = parts.next().unwrap_or("");
                match map.get(k) {
                    Some(&idx) => {
                        let v = nodes[idx].value.clone();
                        writeln!(out, "{}", v).unwrap();
                        move_to_front(idx, &mut head, &mut tail, &mut nodes);
                    }
                    None => {
                        writeln!(out, "-1").unwrap();
                    }
                }
            }
            "PUT" => {
                let k = parts.next().unwrap_or("").to_string();
                let v = parts.next().unwrap_or("").to_string();

                if capacity == 0 {
                    continue;
                }

                if let Some(&idx) = map.get(&k) {
                    nodes[idx].value = v;
                    move_to_front(idx, &mut head, &mut tail, &mut nodes);
                } else {
                    let idx = nodes.len();
                    nodes.push(Node {
                        key: k.clone(),
                        value: v,
                        prev: None,
                        next: head,
                    });
                    if let Some(h) = head {
                        nodes[h].prev = Some(idx);
                    }
                    head = Some(idx);
                    if tail.is_none() {
                        tail = Some(idx);
                    }
                    map.insert(k, idx);

                    // Evict if over capacity.
                    if map.len() > capacity {
                        if let Some(t) = tail {
                            let old_key = nodes[t].key.clone();
                            remove_node(t, &mut head, &mut tail, &mut nodes);
                            map.remove(&old_key);
                        }
                    }
                }
            }
            _ => {}
        }
    }
}
