use std::cmp::Ordering;
use std::collections::BinaryHeap;
use std::io::{self, Read};

const MOD: u64 = 1_000_000_007;

#[derive(Copy, Clone, Eq, PartialEq)]
struct State {
    cost: u64,
    position: usize,
}

impl Ord for State {
    fn cmp(&self, other: &Self) -> Ordering {
        // Min-heap for Dijkstra
        other.cost.cmp(&self.cost)
    }
}

impl PartialOrd for State {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

struct Edge {
    to: usize,
    weight: u64,
}

fn solve() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        return;
    }
    let mut tokens = input.split_whitespace();

    let n: usize = match tokens.next() {
        Some(v) => v.parse().unwrap(),
        None => return,
    };
    let m: usize = match tokens.next() {
        Some(v) => v.parse().unwrap(),
        None => return,
    };

    // Fixed initialization: use a loop or a mapping since Vec doesn't implement Copy
    let mut adj: Vec<Vec<Edge>> = (0..=n).map(|_| Vec::new()).collect();
    for _ in 0..m {
        let u: usize = tokens.next().unwrap().parse().unwrap();
        let v: usize = tokens.next().unwrap().parse().unwrap();
        let w: u64 = tokens.next().unwrap().parse().unwrap();
        if u <= n {
            adj[u].push(Edge { to: v, weight: w });
        }
    }

    let q_count: usize = match tokens.next() {
        Some(v) => v.parse().unwrap(),
        None => 0,
    };

    for _ in 0..q_count {
        let s: usize = tokens.next().unwrap().parse().unwrap();
        let t: usize = tokens.next().unwrap().parse().unwrap();

        if s > n || t > n {
            println!("-1 0");
            continue;
        }

        if s == t {
            println!("0 1");
            continue;
        }

        let mut dist = vec![u64::MAX; n + 1];
        let mut paths = vec![0u64; n + 1];
        let mut pq = BinaryHeap::new();

        dist[s] = 0;
        paths[s] = 1;
        pq.push(State { cost: 0, position: s });

        while let Some(State { cost, position }) = pq.pop() {
            if cost > dist[position] {
                continue;
            }

            for edge in &adj[position] {
                let next_dist = cost + edge.weight;
                if next_dist < dist[edge.to] {
                    dist[edge.to] = next_dist;
                    paths[edge.to] = paths[position];
                    pq.push(State { cost: next_dist, position: edge.to });
                } else if next_dist == dist[edge.to] {
                    paths[edge.to] = (paths[edge.to] + paths[position]) % MOD;
                }
            }
        }

        if dist[t] == u64::MAX {
            println!("-1 0");
        } else {
            println!("{} {}", dist[t], paths[t]);
        }
    }
}

fn main() {
    solve();
}
