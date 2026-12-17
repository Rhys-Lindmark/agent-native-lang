use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();

    let mut lines = stdin.lock().lines();

    let n_line = match lines.next() {
        Some(Ok(s)) => s,
        _ => {
            return;
        }
    };
    let n: usize = match n_line.trim().parse::<i64>() {
        Ok(v) if v >= 1 && v <= 200000 => v as usize,
        _ => 0,
    };
    if n == 0 {
        return;
    }

    let mut parent: Vec<usize> = (0..=n).collect();
    let mut size: Vec<usize> = vec![1; n + 1];
    let mut groups: usize = n;

    fn find(parent: &mut Vec<usize>, x: usize) -> usize {
        let mut root = x;
        while parent[root] != root {
            root = parent[root];
        }
        // path compression
        let mut cur = x;
        while parent[cur] != root {
            let next = parent[cur];
            parent[cur] = root;
            cur = next;
        }
        root
    }

    let mut buf = String::new();
    loop {
        buf.clear();
        match lines.next() {
            Some(Ok(s)) => buf.push_str(&s),
            _ => break,
        }
        let line = buf.trim();
        if line.is_empty() {
            continue;
        }

        let mut it = line.split(' ');
        let cmd = it.next().unwrap_or("");
        match cmd {
            "U" => {
                let a_s = it.next();
                let b_s = it.next();
                let a = parse_operand(a_s, n);
                let b = parse_operand(b_s, n);
                if a.is_none() || b.is_none() {
                    out.write_all(b"ERR\n").unwrap();
                    continue;
                }
                let a = a.unwrap();
                let b = b.unwrap();
                let ra = find(&mut parent, a);
                let rb = find(&mut parent, b);
                if ra != rb {
                    if size[ra] < size[rb] {
                        parent[ra] = rb;
                        size[rb] += size[ra];
                    } else {
                        parent[rb] = ra;
                        size[ra] += size[rb];
                    }
                    groups -= 1;
                }
            }
            "Q" => {
                let a_s = it.next();
                let b_s = it.next();
                let a = parse_operand(a_s, n);
                let b = parse_operand(b_s, n);
                if a.is_none() || b.is_none() {
                    out.write_all(b"ERR\n").unwrap();
                    continue;
                }
                let a = a.unwrap();
                let b = b.unwrap();
                let ra = find(&mut parent, a);
                let rb = find(&mut parent, b);
                if ra == rb {
                    out.write_all(b"YES\n").unwrap();
                } else {
                    out.write_all(b"NO\n").unwrap();
                }
            }
            "S" => {
                let a_s = it.next();
                let a = parse_operand(a_s, n);
                if a.is_none() {
                    out.write_all(b"ERR\n").unwrap();
                    continue;
                }
                let a = a.unwrap();
                let ra = find(&mut parent, a);
                let sz = size[ra];
                let mut s = sz.to_string();
                s.push('\n');
                out.write_all(s.as_bytes()).unwrap();
            }
            "C" => {
                let mut s = groups.to_string();
                s.push('\n');
                out.write_all(s.as_bytes()).unwrap();
            }
            _ => {
                out.write_all(b"ERR\n").unwrap();
            }
        }
    }
}

fn parse_operand(s: Option<&str>, n: usize) -> Option<usize> {
    match s {
        Some(t) => match t.parse::<i64>() {
            Ok(v) if v >= 1 && (v as u64) <= (n as u64) => Some(v as usize),
            _ => None,
        },
        None => None,
    }
}
