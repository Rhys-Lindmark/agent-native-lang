use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    
    let mut lines = input.lines();
    
    // Read N
    let n: usize = match lines.next() {
        Some(line) => {
            line.trim().parse::<usize>().unwrap_or(0)
        }
        None => return,
    };
    
    if n == 0 {
        return;
    }
    
    // Union-Find with path compression and union by size
    struct UnionFind {
        parent: Vec<usize>,
        size: Vec<usize>,
        groups: usize,
    }
    
    impl UnionFind {
        fn new(n: usize) -> Self {
            UnionFind {
                parent: (0..=n).collect(),
                size: vec![1; n + 1],
                groups: n,
            }
        }
        
        fn find(&mut self, x: usize) -> usize {
            if self.parent[x] != x {
                self.parent[x] = self.find(self.parent[x]);
            }
            self.parent[x]
        }
        
        fn union(&mut self, a: usize, b: usize) {
            let root_a = self.find(a);
            let root_b = self.find(b);
            
            if root_a != root_b {
                // Union by size
                if self.size[root_a] < self.size[root_b] {
                    self.parent[root_a] = root_b;
                    self.size[root_b] += self.size[root_a];
                } else {
                    self.parent[root_b] = root_a;
                    self.size[root_a] += self.size[root_b];
                }
                self.groups -= 1;
            }
        }
        
        fn query(&mut self, a: usize, b: usize) -> bool {
            self.find(a) == self.find(b)
        }
        
        fn get_size(&mut self, a: usize) -> usize {
            let root = self.find(a);
            self.size[root]
        }
    }
    
    let mut uf = UnionFind::new(n);
    let mut output = String::new();
    
    for line in lines {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        
        let parts: Vec<&str> = trimmed.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }
        
        let cmd = parts[0];
        
        match cmd {
            "U" => {
                if parts.len() != 3 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                let a: i64 = match parts[1].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        output.push_str("ERR\n");
                        continue;
                    }
                };
                
                let b: i64 = match parts[2].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        output.push_str("ERR\n");
                        continue;
                    }
                };
                
                if a < 1 || a > n as i64 || b < 1 || b > n as i64 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                uf.union(a as usize, b as usize);
            }
            "Q" => {
                if parts.len() != 3 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                let a: i64 = match parts[1].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        output.push_str("ERR\n");
                        continue;
                    }
                };
                
                let b: i64 = match parts[2].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        output.push_str("ERR\n");
                        continue;
                    }
                };
                
                if a < 1 || a > n as i64 || b < 1 || b > n as i64 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                if uf.query(a as usize, b as usize) {
                    output.push_str("YES\n");
                } else {
                    output.push_str("NO\n");
                }
            }
            "S" => {
                if parts.len() != 2 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                let a: i64 = match parts[1].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        output.push_str("ERR\n");
                        continue;
                    }
                };
                
                if a < 1 || a > n as i64 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                let sz = uf.get_size(a as usize);
                output.push_str(&format!("{}\n", sz));
            }
            "C" => {
                if parts.len() != 1 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                output.push_str(&format!("{}\n", uf.groups));
            }
            _ => {
                output.push_str("ERR\n");
            }
        }
    }
    
    io::stdout().write_all(output.as_bytes()).unwrap();
}
