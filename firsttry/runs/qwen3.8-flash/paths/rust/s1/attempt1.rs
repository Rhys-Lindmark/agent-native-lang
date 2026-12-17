use std::io::{self, Read, Write};

const MOD: u64 = 1_000_000_007;
const INF: u64 = u64::MAX / 2;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    
    let tokens: Vec<&str> = input.split_whitespace().collect();
    let mut idx = 0;
    
    if idx >= tokens.len() { return; }
    let n: usize = tokens[idx].parse().unwrap(); idx += 1;
    let m: usize = tokens[idx].parse().unwrap(); idx += 1;
    
    // Build adjacency list
    // edges[u] contains (v, weight)
    let mut adj: Vec<Vec<(usize, u64)>> = vec![Vec::new(); n + 1];
    
    for _ in 0..m {
        let u: usize = tokens[idx].parse().unwrap(); idx += 1;
        let v: usize = tokens[idx].parse().unwrap(); idx += 1;
        let w: u64 = tokens[idx].parse().unwrap(); idx += 1;
        adj[u].push((v, w));
    }
    
    let q: usize = tokens[idx].parse().unwrap(); idx += 1;
    
    let mut output = String::new();
    
    for _ in 0..q {
        let s: usize = tokens[idx].parse().unwrap(); idx += 1;
        let t: usize = tokens[idx].parse().unwrap(); idx += 1;
        
        // Dijkstra with path counting
        // dist[i] = shortest distance from s to i
        // count[i] = number of shortest paths from s to i modulo MOD
        
        let mut dist = vec![INF; n + 1];
        let mut count = vec![0u64; n + 1];
        
        dist[s] = 0;
        count[s] = 1;
        
        // Priority queue: (distance, node)
        // Using a binary heap manually since we can't use external crates
        // We'll use a simple approach with a vector and sort/extract min, 
        // but that's O(V^2 log V) or similar. For N=3000, M=10000, Q=10, 
        // we need something efficient enough.
        // A proper binary heap implementation is needed.
        
        struct MinHeap {
            data: Vec<(u64, usize)>,
        }
        
        impl MinHeap {
            fn new() -> Self {
                MinHeap { data: Vec::new() }
            }
            
            fn push(&mut self, item: (u64, usize)) {
                self.data.push(item);
                self.bubble_up(self.data.len() - 1);
            }
            
            fn pop(&mut self) -> Option<(u64, usize)> {
                if self.data.is_empty() {
                    return None;
                }
                let len = self.data.len();
                self.data.swap(0, len - 1);
                let result = self.data.pop().unwrap();
                if !self.data.is_empty() {
                    self.bubble_down(0);
                }
                Some(result)
            }
            
            fn bubble_up(&mut self, mut i: usize) {
                while i > 0 {
                    let parent = (i - 1) / 2;
                    if self.data[i].0 < self.data[parent].0 {
                        self.data.swap(i, parent);
                        i = parent;
                    } else {
                        break;
                    }
                }
            }
            
            fn bubble_down(&mut self, mut i: usize) {
                let len = self.data.len();
                loop {
                    let left = 2 * i + 1;
                    let right = 2 * i + 2;
                    let mut smallest = i;
                    
                    if left < len && self.data[left].0 < self.data[smallest].0 {
                        smallest = left;
                    }
                    if right < len && self.data[right].0 < self.data[smallest].0 {
                        smallest = right;
                    }
                    
                    if smallest != i {
                        self.data.swap(i, smallest);
                        i = smallest;
                    } else {
                        break;
                    }
                }
            }
            
            fn is_empty(&self) -> bool {
                self.data.is_empty()
            }
        }
        
        let mut heap = MinHeap::new();
        heap.push((0, s));
        
        while let Some((d, u)) = heap.pop() {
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
        
        if dist[t] == INF {
            output.push_str("-1 0\n");
        } else {
            output.push_str(&format!("{} {}\n", dist[t], count[t]));
        }
    }
    
    print!("{}", output);
}
