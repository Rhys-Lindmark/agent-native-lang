use std::io::{self, BufRead, Write};

struct DSU {
    parent: Vec<usize>,
    size: Vec<usize>,
    num_groups: usize,
}

impl DSU {
    fn new(n: usize) -> Self {
        let parent = (0..=n).collect();
        let size = {
            let mut v = vec![1; n + 1];
            v[0] = 0;
            v
        };
        DSU {
            parent,
            size,
            num_groups: n,
        }
    }

    fn find(&mut self, i: usize) -> usize {
        if self.parent[i] == i {
            i
        } else {
            let root = self.find(self.parent[i]);
            self.parent[i] = root;
            root
        }
    }

    fn union(&mut self, i: usize, j: usize) {
        let root_i = self.find(i);
        let root_j = self.find(j);
        if root_i != root_j {
            if self.size[root_i] < self.size[root_j] {
                self.parent[root_i] = root_j;
                self.size[root_j] += self.size[root_i];
            } else {
                self.parent[root_j] = root_i;
                self.size[root_i] += self.size[root_j];
            }
            self.num_groups -= 1;
        }
    }

    fn get_size(&mut self, i: usize) -> usize {
        let root = self.find(i);
        self.size[root]
    }
}

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let first_line = match lines.next() {
        Some(Ok(line)) => line,
        _ => return,
    };

    let n: usize = match first_line.trim().parse() {
        Ok(val) => val,
        Err(_) => return,
    };

    let mut dsu = DSU::new(n);

    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }

        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }

        match parts[0] {
            "U" => {
                if parts.len() < 3 {
                    writeln!(out, "ERR").unwrap();
                } else {
                    let a = parts[1].parse::<i64>();
                    let b = parts[2].parse::<i64>();
                    if let (Ok(av), Ok(bv)) = (a, b) {
                        if av >= 1 && av <= n as i64 && bv >= 1 && bv <= n as i64 {
                            dsu.union(av as usize, bv as usize);
                        } else {
                            writeln!(out, "ERR").unwrap();
                        }
                    } else {
                        writeln!(out, "ERR").unwrap();
                    }
                }
            }
            "Q" => {
                if parts.len() < 3 {
                    writeln!(out, "ERR").unwrap();
                } else {
                    let a = parts[1].parse::<i64>();
                    let b = parts[2].parse::<i64>();
                    if let (Ok(av), Ok(bv)) = (a, b) {
                        if av >= 1 && av <= n as i64 && bv >= 1 && bv <= n as i64 {
                            if dsu.find(av as usize) == dsu.find(bv as usize) {
                                writeln!(out, "YES").unwrap();
                            } else {
                                writeln!(out, "NO").unwrap();
                            }
                        } else {
                            writeln!(out, "ERR").unwrap();
                        }
                    } else {
                        writeln!(out, "ERR").unwrap();
                    }
                }
            }
            "S" => {
                if parts.len() < 2 {
                    writeln!(out, "ERR").unwrap();
                } else {
                    let a = parts[1].parse::<i64>();
                    if let Ok(av) = a {
                        if av >= 1 && av <= n as i64 {
                            writeln!(out, "{}", dsu.get_size(av as usize)).unwrap();
                        } else {
                            writeln!(out, "ERR").unwrap();
                        }
                    } else {
                        writeln!(out, "ERR").unwrap();
                    }
                }
            }
            "C" => {
                writeln!(out, "{}", dsu.num_groups).unwrap();
            }
            _ => {
                // Ignore unknown commands or treat as ERR based on requirements
                // The prompt implies only U, Q, S, C will be used.
            }
        }
    }
    let _ = out.flush();
}
