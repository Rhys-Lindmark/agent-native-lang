use std::cmp::Ordering;
use std::collections::BinaryHeap;
use std::io::{self, Read};

const MOD: i64 = 1_000_000_007;

#[derive(Copy, Clone, Eq, PartialEq)]
struct State {
    cost: i64,
    position: usize,
}

impl Ord for State {
    fn cmp(&self, other: &Self) -> Ordering {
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
    weight: i64,
}

fn main() {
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

    // Initialize adjacency list. 
    // Using (0..n+1).map(|_| Vec::new()).collect() instead of vec![Vec::new(); n+1]
    // because Vec does not implement Copy, so the macro cannot clone the initial element.
    let mut adj: Vec<Vec<Edge>> = (0..=n).map(|_| Vec::new()).collect();
    
    for _ in 0..m {
        let u: usize = tokens.next().unwrap().parse().unwrap();
        let v: usize = tokens.next().unwrap().parse().unwrap();
        let w: i64 = tokens.next().unwrap().parse().unwrap();
        if u <= n {
            adj[u].push(Edge { to: v, weight: w });
        }
    }

    let q: usize = match tokens.next() {
        Some(v) => v.parse().unwrap(),
        None => 0,
    };

    for _ in 0..q {
        let s: usize = match tokens.next() {
            Some(v) => v.parse().unwrap(),
            None => break,
        };
        let t: usize = match tokens.next() {
            Some(v) => v.parse().unwrap(),
            None => break,
        };

        if s > n || t > n {
            println!("-1 0");
            continue;
        }

        if s == t {
            println!("0 1");
            continue;
        }

        let mut dist = vec![i64::MAX; n + 1];
        let mut count = vec![0i64; n + 1];
        let mut pq = BinaryHeap::new();

        dist[s] = 0;
        count[s] = 1;
        pq.push(State { cost: 0, position: s });

        while let Some(State { cost, position }) = pq.pop() {
            if cost > dist[position] {
                continue;
            }

            for edge in &adj[position] {
                let next_dist = cost + edge.weight;
                if next_dist < dist[edge.to] {
                    dist[edge.to] = next_dist;
                    count[edge.to] = count[position];
                    pq.push(State {
                        cost: next_dist,
                        position: edge.to,
                    });
                } else if next_dist == dist[edge.to] {
                    count[edge.to] = (count[edge.to] + count[position]) % MOD;
                }
            }
        }

        if dist[t] == i64::MAX {
            println!("-1 0");
        } else {
            println!("{} {}", dist[t], count[t]);
        }
    }
}
