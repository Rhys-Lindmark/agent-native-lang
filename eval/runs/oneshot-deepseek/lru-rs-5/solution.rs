use std::collections::HashMap;
use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut lines = stdin.lock().lines();

    let capacity: usize = match lines.next() {
        Some(Ok(line)) => line.trim().parse().unwrap_or(0),
        _ => 0,
    };

    // Doubly-linked list via indices into a vector.
    // Each node: (key, prev, next)
    struct Node {
        key: String,
        prev: Option<usize>,
        next: Option<usize>,
    }

    let mut nodes: Vec<Node> = Vec::new();
    let mut free_list: Vec<usize> = Vec::new();
    let mut head: Option<usize> = None; // most recently used
    let mut tail: Option<usize> = None; // least recently used
    let mut map: HashMap<String, (usize, String)> = HashMap::new(); // key -> (node index, value)

    let mut unlink = |idx: usize, head: &mut Option<usize>, tail: &mut Option<usize>, nodes: &mut Vec<Node>| {
        let prev = nodes[idx].prev;
        let next = nodes[idx].next;
        match prev {
            Some(p) => nodes[p].next = next,
            None => *head = next,
        }
        match next {
            Some(n) => nodes[n].prev = prev,
            None => *tail = prev,
        }
        nodes[idx].prev = None;
        nodes[idx].next = None;
    };

    let mut push_front = |idx: usize, head: &mut Option<usize>, tail: &mut Option<usize>, nodes: &mut Vec<Node>| {
        nodes[idx].prev = None;
        nodes[idx].next = *head;
        match *head {
            Some(h) => nodes[h].prev = Some(idx),
            None => *tail = Some(idx),
        }
        *head = Some(idx);
    };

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
        let cmd = parts.next().unwrap();
        match cmd {
            "GET" => {
                let k = match parts.next() {
                    Some(k) => k,
                    None => continue,
                };
                if let Some((idx, v)) = map.get(k) {
                    let idx = *idx;
                    let v = v.clone();
                    unlink(idx, &mut head, &mut tail, &mut nodes);
                    push_front(idx, &mut head, &mut tail, &mut nodes);
                    let _ = writeln!(out, "{}", v);
                } else {
                    let _ = writeln!(out, "-1");
                }
            }
            "PUT" => {
                let k = match parts.next() {
                    Some(k) => k,
                    None => continue,
                };
                let v = match parts.next() {
                    Some(v) => v,
                    None => continue,
                };
                if capacity == 0 {
                    continue;
                }
                if let Some((idx, old_v)) = map.get_mut(k) {
                    *old_v = v.to_string();
                    let idx = *idx;
                    unlink(idx, &mut head, &mut tail, &mut nodes);
                    push_front(idx, &mut head, &mut tail, &mut nodes);
                } else {
                    // Allocate node
                    let idx = if let Some(i) = free_list.pop() {
                        nodes[i].key = k.to_string();
                        i
                    } else {
                        nodes.push(Node {
                            key: k.to_string(),
                            prev: None,
                            next: None,
                        });
                        nodes.len() - 1
                    };
                    push_front(idx, &mut head, &mut tail, &mut nodes);
                    map.insert(k.to_string(), (idx, v.to_string()));

                    if map.len() > capacity {
                        // evict tail
                        if let Some(t) = tail {
                            let old_key = nodes[t].key.clone();
                            unlink(t, &mut head, &mut tail, &mut nodes);
                            map.remove(&old_key);
                            free_list.push(t);
                        }
                    }
                }
            }
            _ => {}
        }
    }
}
