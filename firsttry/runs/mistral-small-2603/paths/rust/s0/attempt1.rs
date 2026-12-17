#![allow(unused_imports)]
use std::collections::{BinaryHeap, HashMap};
use std::io::{self, Read, Write};

const MOD: i64 = 1_000_000_007;

#[derive(Copy, Clone, Eq, PartialEq)]
struct State {
    cost: i64,
    node: usize,
}

impl Ord for State {
    fn cmp(&self, other: &Self) -> std::cmp::Ordering {
        other.cost.cmp(&self.cost)
    }
}

impl PartialOrd for State {
    fn partial_cmp(&self, other: &Self) -> Option<std::cmp::Ordering> {
        Some(self.cmp(other))
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut tokens = input.split_whitespace().map(|s| s.parse::<i64>().unwrap_or(0));

    macro_rules! read {
        () => { tokens.next().unwrap() };
    }

    let n = read!() as usize;
    let m = read!() as usize;

    let mut graph: Vec<Vec<(usize, i64)>> = vec![Vec::new(); n + 1];

    for _ in 0..m {
        let u = read!() as usize;
        let v = read!() as usize;
        let w = read!();
        graph[u].push((v, w));
    }

    let q = read!() as usize;
    let mut queries = Vec::new();
    for _ in 0..q {
        let s = read!() as usize;
        let t = read!() as usize;
        queries.push((s, t));
    }

    for (s, t) in queries {
        let (dist, count) = shortest_paths(&graph, n, s, t);
        if dist == i64::MAX {
            println!("-1 0");
        } else {
            println!("{} {}", dist, count);
        }
    }
}

fn shortest_paths(graph: &[Vec<(usize, i64)>], n: usize, s: usize, t: usize) -> (i64, i64) {
    let mut dist = vec![i64::MAX; n + 1];
    let mut count = vec![0; n + 1];
    dist[s] = 0;
    count[s] = 1;

    let mut heap = BinaryHeap::new();
    heap.push(State { cost: 0, node: s });

    while let Some(State { cost, node }) = heap.pop() {
        if cost > dist[node] {
            continue;
        }

        for &(neighbor, weight) in &graph[node] {
            let new_cost = cost + weight;
            if new_cost < dist[neighbor] {
                dist[neighbor] = new_cost;
                count[neighbor] = count[node];
                heap.push(State { cost: new_cost, node: neighbor });
            } else if new_cost == dist[neighbor] {
                count[neighbor] = (count[neighbor] + count[node]) % MOD;
            }
        }
    }

    (dist[t], count[t])
}
