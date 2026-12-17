use std::io::{self, BufRead};

struct UnionFind {
    parent: Vec<usize>,
    size: Vec<usize>,
    count: usize,
}

impl UnionFind {
    fn new(n: usize) -> Self {
        let mut parent = vec![0; n + 1];
        let mut size = vec![1; n + 1];
        for i in 1..=n {
            parent[i] = i;
        }
        UnionFind {
            parent,
            size,
            count: n,
        }
    }

    fn find(&mut self, mut x: usize) -> usize {
        while self.parent[x] != x {
            self.parent[x] = self.parent[self.parent[x]];
            x = self.parent[x];
        }
        x
    }

    fn union(&mut self, a: usize, b: usize) -> bool {
        let a = self.find(a);
        let b = self.find(b);
        if a == b {
            return false;
        }
        if self.size[a] < self.size[b] {
            self.parent[a] = b;
            self.size[b] += self.size[a];
        } else {
            self.parent[b] = a;
            self.size[a] += self.size[b];
        }
        self.count -= 1;
        true
    }
}

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    let n = match lines.next() {
        Some(Ok(line)) => line.trim().parse::<usize>().unwrap_or(0),
        _ => return,
    };

    if n == 0 || n > 200000 {
        return;
    }

    let mut uf = UnionFind::new(n);

    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }

        match parts[0] {
            "U" => {
                if parts.len() != 3 {
                    println!("ERR");
                    continue;
                }
                let a = parts[1].parse::<i64>();
                let b = parts[2].parse::<i64>();
                match (a, b) {
                    (Ok(a), Ok(b)) if a >= 1 && b >= 1 && (a as usize) <= n && (b as usize) <= n => {
                        uf.union(a as usize, b as usize);
                    }
                    _ => println!("ERR"),
                }
            }
            "Q" => {
                if parts.len() != 3 {
                    println!("ERR");
                    continue;
                }
                let a = parts[1].parse::<i64>();
                let b = parts[2].parse::<i64>();
                match (a, b) {
                    (Ok(a), Ok(b)) if a >= 1 && b >= 1 && (a as usize) <= n && (b as usize) <= n => {
                        if uf.find(a as usize) == uf.find(b as usize) {
                            println!("YES");
                        } else {
                            println!("NO");
                        }
                    }
                    _ => println!("ERR"),
                }
            }
            "S" => {
                if parts.len() != 2 {
                    println!("ERR");
                    continue;
                }
                let a = parts[1].parse::<i64>();
                match a {
                    Ok(a) if a >= 1 && (a as usize) <= n => {
                        let root = uf.find(a as usize);
                        println!("{}", uf.size[root]);
                    }
                    _ => println!("ERR"),
                }
            }
            "C" => {
                if parts.len() != 1 {
                    println!("ERR");
                    continue;
                }
                println!("{}", uf.count);
            }
            _ => println!("ERR"),
        }
    }
}
