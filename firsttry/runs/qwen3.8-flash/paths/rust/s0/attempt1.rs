use std::io::{self, Read};

const MOD: u64 = 1000000007;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    
    let mut tokens = input.split_whitespace();
    
    let n: usize = match tokens.next() {
        Some(t) => t.parse().unwrap(),
        None => return,
    };
    let m: usize = match tokens.next() {
        Some(t) => t.parse().unwrap(),
        None => return,
    };
    
    // Adjacency list: for each node, list of (neighbor, weight)
    let mut adj: Vec<Vec<(usize, u64)>> = vec![Vec::new(); n + 1];
    
    for _ in 0..m {
        let u: usize = tokens.next().unwrap().parse().unwrap();
        let v: usize = tokens.next().unwrap().parse().unwrap();
        let w: u64 = tokens.next().unwrap().parse().unwrap();
        adj[u].push((v, w));
    }
    
    let q: usize = match tokens.next() {
        Some(t) => t.parse().unwrap(),
        None => return,
    };
    
    let mut out_lines = Vec::new();
    
    for _ in 0..q {
        let s: usize = tokens.next().unwrap().parse().unwrap();
        let t: usize = tokens.next().unwrap().parse().unwrap();
        
        if s == t {
            out_lines.push("0 1".to_string());
            continue;
        }
        
        // Dijkstra from s
        let dist = &mut [u64::MAX; 3001][..n+1];
        let count = &mut [0u64; 3001][..n+1];
        
        for i in 0..=n {
            dist[i] = u64::MAX;
            count[i] = 0;
        }
        
        dist[s] = 0;
        count[s] = 1;
        
        // Priority queue: (distance, node)
        // Using a simple binary heap via Vec and manual push/pop with ordering
        let mut heap: Vec<(u64, usize)> = Vec::new();
        heap.push((0, s));
        
        while let Some((d, u)) = pop_min(&mut heap) {
            if d > dist[u] {
                continue;
            }
            
            for &(v, w) in &adj[u] {
                let nd = d + w;
                if nd < dist[v] {
                    dist[v] = nd;
                    count[v] = count[u];
                    heap.push((nd, v));
                } else if nd == dist[v] {
                    count[v] = (count[v] + count[u]) % MOD;
                }
            }
        }
        
        if dist[t] == u64::MAX {
            out_lines.push("-1 0".to_string());
        } else {
            out_lines.push(format!("{} {}", dist[t], count[t]));
        }
    }
    
    print!("{}", out_lines.join("\n"));
}

fn pop_min(heap: &mut Vec<(u64, usize)>) -> Option<(u64, usize)> {
    if heap.is_empty() {
        return None;
    }
    
    // Find min element
    let mut min_idx = 0;
    for i in 1..heap.len() {
        if heap[i].0 < heap[min_idx].0 || (heap[i].0 == heap[min_idx].0 && heap[i].1 < heap[min_idx].1) {
            min_idx = i;
        }
    }
    
    let result = heap.swap_remove(min_idx);
    Some(result)
}
