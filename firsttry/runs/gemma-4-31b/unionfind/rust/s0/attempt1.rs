use std::io::{self, BufRead, Write};

struct DSU {
    parent: Vec<usize>,
    size: Vec<usize>,
    num_groups: usize,
}

impl DSU {
    fn new(n: usize) -> Self {
        let mut parent = vec![0; n + 1];
        let mut size = vec![0; n + 1];
        for i in 1..=n {
            parent[i] = i;
            size[i] = 1;
        }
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
            // Union by size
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
    let mut writer = io::BufWriter::new(stdout.lock());

    // Read N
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
            _ => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let mut parts = trimmed.split_whitespace();
        let cmd = match parts.next() {
            Some(c) => c,
            None => continue,
        };

        match cmd {
            "U" => {
                let a_res = parts.next().and_then(|s| s.parse::<i64>().ok());
                let b_res = parts.next().and_then(|s| s.parse::<i64>().ok());
                
                if let (Some(a), Some(b)) = (a_res, b_res) {
                    if a >= 1 && a <= n as i64 && b >= 1 && b <= n as i64 {
                        dsu.union(a as usize, b as usize);
                    } else {
                        writeln!(writer, "ERR").unwrap();
                    }
                } else {
                    writeln!(writer, "ERR").unwrap();
                }
            }
            "Q" => {
                let a_res = parts.next().and_then(|s| s.parse::<i64>().ok());
                let b_res = parts.next().and_then(|s| s.parse::<i64>().ok());
                
                if let (Some(a), Some(b)) = (a_res, b_res) {
                    if a >= 1 && a <= n as i64 && b >= 1 && b <= n as i64 {
                        if dsu.find(a as usize) == dsu.find(b as usize) {
                            writeln!(writer, "YES").unwrap();
                        } else {
                            writeln!(writer, "NO").unwrap();
                        }
                    } else {
                        writeln!(writer, "ERR").unwrap();
                    }
                } else {
                    writeln!(writer, "ERR").unwrap();
                }
            }
            "S" => {
                let a_res = parts.next().and_then(|s| s.parse::<i64>().ok());
                if let Some(a) = a_res {
                    if a >= 1 && a <= n as i64 {
                        writeln!(writer, "{}", dsu.get_size(a as usize)).unwrap();
                    } else {
                        writeln!(writer, "ERR").unwrap();
                    }
                } else {
                    writeln!(writer, "ERR").unwrap();
                }
            }
            "C" => {
                writeln!(writer, "{}", dsu.num_groups).unwrap();
            }
            _ => {}
        }
    }
    writer.flush().unwrap();
}
