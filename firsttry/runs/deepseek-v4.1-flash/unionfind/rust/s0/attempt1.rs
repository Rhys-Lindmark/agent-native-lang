use std::io::{self, BufRead, Write};

struct DSU {
    parent: Vec<usize>,
    size: Vec<usize>,
    groups: usize,
}

impl DSU {
    fn new(n: usize) -> Self {
        let mut parent = vec![0usize; n + 1];
        let mut size = vec![1usize; n + 1];
        for i in 0..=n {
            parent[i] = i;
        }
        DSU { parent, size, groups: n }
    }

    fn find(&mut self, mut x: usize) -> usize {
        while self.parent[x] != x {
            self.parent[x] = self.parent[self.parent[x]];
            x = self.parent[x];
        }
        x
    }

    fn union(&mut self, a: usize, b: usize) {
        let ra = self.find(a);
        let rb = self.find(b);
        if ra == rb {
            return;
        }
        let (big, small) = if self.size[ra] >= self.size[rb] { (ra, rb) } else { (rb, ra) };
        self.parent[small] = big;
        self.size[big] += self.size[small];
        self.groups -= 1;
    }

    fn same(&mut self, a: usize, b: usize) -> bool {
        self.find(a) == self.find(b)
    }

    fn group_size(&mut self, a: usize) -> usize {
        let ra = self.find(a);
        self.size[ra]
    }
}

fn parse_operand(tok: &str, n: usize) -> Option<usize> {
    match tok.parse::<i64>() {
        Ok(v) => {
            if v >= 1 && (v as u64) <= n as u64 {
                Some(v as usize)
            } else {
                None
            }
        }
        Err(_) => None,
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut lines = stdin.lock().lines();

    let n: usize = loop {
        match lines.next() {
            Some(Ok(line)) => {
                let t = line.trim();
                if t.is_empty() {
                    continue;
                }
                match t.parse::<i64>() {
                    Ok(v) if v >= 1 && v <= 200000 => break v as usize,
                    _ => {
                        // N invalid; still need to proceed but spec says 1<=N<=200000
                        break 0;
                    }
                }
            }
            _ => return,
        }
    };

    if n == 0 {
        return;
    }

    let mut dsu = DSU::new(n);

    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let t = line.trim();
        if t.is_empty() {
            continue;
        }
        let tokens: Vec<&str> = t.split(' ').collect();
        if tokens.is_empty() {
            continue;
        }
        match tokens[0] {
            "U" => {
                if tokens.len() < 3 {
                    let _ = writeln!(out, "ERR");
                    continue;
                }
                let a = parse_operand(tokens[1], n);
                let b = parse_operand(tokens[2], n);
                match (a, b) {
                    (Some(a), Some(b)) => dsu.union(a, b),
                    _ => {
                        let _ = writeln!(out, "ERR");
                    }
                }
            }
            "Q" => {
                if tokens.len() < 3 {
                    let _ = writeln!(out, "ERR");
                    continue;
                }
                let a = parse_operand(tokens[1], n);
                let b = parse_operand(tokens[2], n);
                match (a, b) {
                    (Some(a), Some(b)) => {
                        if dsu.same(a, b) {
                            let _ = writeln!(out, "YES");
                        } else {
                            let _ = writeln!(out, "NO");
                        }
                    }
                    _ => {
                        let _ = writeln!(out, "ERR");
                    }
                }
            }
            "S" => {
                if tokens.len() < 2 {
                    let _ = writeln!(out, "ERR");
                    continue;
                }
                let a = parse_operand(tokens[1], n);
                match a {
                    Some(a) => {
                        let s = dsu.group_size(a);
                        let _ = writeln!(out, "{}", s);
                    }
                    None => {
                        let _ = writeln!(out, "ERR");
                    }
                }
            }
            "C" => {
                let _ = writeln!(out, "{}", dsu.groups);
            }
            _ => {
                let _ = writeln!(out, "ERR");
            }
        }
    }

    let _ = out.flush();
}
