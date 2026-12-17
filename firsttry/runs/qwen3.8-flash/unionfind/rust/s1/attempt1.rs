use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut writer = io::BufWriter::new(stdout.lock());

    let mut lines = stdin.lock().lines();

    // Read N
    let n_line = match lines.next() {
        Some(Ok(line)) => line,
        _ => return,
    };
    let n: i64 = match n_line.trim().parse() {
        Ok(v) => v,
        Err(_) => return,
    };
    if n < 1 || n > 200000 {
        return;
    }
    let n = n as usize;

    // Initialize Union-Find (DSU) with path compression and union by size
    let mut parent: Vec<usize> = (0..=n).collect();
    let mut size: Vec<usize> = vec![1; n + 1];
    // size[0] is unused but initialized to 1 for safety

    // Helper function to find root with path compression
    fn find(parent: &mut Vec<usize>, x: usize) -> usize {
        if parent[x] != x {
            let root = find(parent, parent[x]);
            parent[x] = root;
        }
        parent[x]
    }

    // Helper function to check if a value is valid (between 1 and n inclusive)
    fn is_valid(x: i64, n: usize) -> bool {
        x >= 1 && x <= n as i64
    }

    // Process commands
    while let Some(Ok(line)) = lines.next() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let tokens: Vec<&str> = trimmed.split(' ').filter(|s| !s.is_empty()).collect();
        if tokens.is_empty() {
            continue;
        }

        match tokens[0] {
            "U" => {
                if tokens.len() != 3 {
                    writeln!(writer, "ERR").ok();
                    continue;
                }
                let a: i64 = match tokens[1].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(writer, "ERR").ok();
                        continue;
                    }
                };
                let b: i64 = match tokens[2].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(writer, "ERR").ok();
                        continue;
                    }
                };
                if !is_valid(a, n) || !is_valid(b, n) {
                    writeln!(writer, "ERR").ok();
                    continue;
                }
                let a_idx = a as usize;
                let b_idx = b as usize;
                let root_a = find(&mut parent, a_idx);
                let root_b = find(&mut parent, b_idx);
                if root_a != root_b {
                    // Union by size
                    if size[root_a] < size[root_b] {
                        parent[root_a] = root_b;
                        size[root_b] += size[root_a];
                    } else {
                        parent[root_b] = root_a;
                        size[root_a] += size[root_b];
                    }
                }
            }
            "Q" => {
                if tokens.len() != 3 {
                    writeln!(writer, "ERR").ok();
                    continue;
                }
                let a: i64 = match tokens[1].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(writer, "ERR").ok();
                        continue;
                    }
                };
                let b: i64 = match tokens[2].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(writer, "ERR").ok();
                        continue;
                    }
                };
                if !is_valid(a, n) || !is_valid(b, n) {
                    writeln!(writer, "ERR").ok();
                    continue;
                }
                let a_idx = a as usize;
                let b_idx = b as usize;
                let root_a = find(&mut parent, a_idx);
                let root_b = find(&mut parent, b_idx);
                if root_a == root_b {
                    writeln!(writer, "YES").ok();
                } else {
                    writeln!(writer, "NO").ok();
                }
            }
            "S" => {
                if tokens.len() != 2 {
                    writeln!(writer, "ERR").ok();
                    continue;
                }
                let a: i64 = match tokens[1].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(writer, "ERR").ok();
                        continue;
                    }
                };
                if !is_valid(a, n) {
                    writeln!(writer, "ERR").ok();
                    continue;
                }
                let a_idx = a as usize;
                let root_a = find(&mut parent, a_idx);
                writeln!(writer, "{}", size[root_a]).ok();
            }
            "C" => {
                if tokens.len() != 1 {
                    writeln!(writer, "ERR").ok();
                    continue;
                }
                // Count number of distinct groups
                let mut count = 0;
                for i in 1..=n {
                    if find(&mut parent, i) == i {
                        count += 1;
                    }
                }
                writeln!(writer, "{}", count).ok();
            }
            _ => {
                writeln!(writer, "ERR").ok();
            }
        }
    }

    writer.flush().ok();
}
