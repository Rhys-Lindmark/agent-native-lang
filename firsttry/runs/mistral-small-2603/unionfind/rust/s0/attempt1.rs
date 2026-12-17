use std::io::{self, BufRead};

struct DSU {
    parent: Vec<usize>,
    size: Vec<usize>,
    count: usize,
}

impl DSU {
    fn new(n: usize) -> Self {
        DSU {
            parent: (0..=n).map(|i| i).collect(),
            size: vec![1; n + 1],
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
        Some(Ok(line)) => {
            let n = line.trim().parse::<usize>().ok();
            if n == Some(0) || n > Some(200000) {
                return;
            }
            n.unwrap()
        }
        _ => return,
    };

    let mut dsu = DSU::new(n);

    for line in lines {
        let line = match line {
            Ok(line) => line,
            Err(_) => continue,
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
                let a = parts[1].parse::<usize>();
                let b = parts[2].parse::<usize>();
                match (a, b) {
                    (Ok(a), Ok(b)) if a >= 1 && a <= n && b >= 1 && b <= n => {
                        dsu.union(a, b);
                    }
                    _ => println!("ERR"),
                }
            }
            "Q" => {
                if parts.len() != 3 {
                    println!("ERR");
                    continue;
                }
                let a = parts[1].parse::<usize>();
                let b = parts[2].parse::<usize>();
                match (a, b) {
                    (Ok(a), Ok(b)) if a >= 1 && a <= n && b >= 1 && b <= n => {
                        if dsu.find(a) == dsu.find(b) {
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
                let a = parts[1].parse::<usize>();
                match a {
                    Ok(a) if a >= 1 && a <= n => {
                        let root = dsu.find(a);
                        println!("{}", dsu.size[root]);
                    }
                    _ => println!("ERR"),
                }
            }
            "C" => {
                if parts.len() != 1 {
                    println!("ERR");
                    continue;
                }
                println!("{}", dsu.count);
            }
            _ => println!("ERR"),
        }
    }
}
