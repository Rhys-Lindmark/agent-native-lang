use std::io::{self, BufRead, Write};

fn to_roman(mut n: u32) -> String {
    let table: [(u32, &str); 13] = [
        (1000, "M"),
        (900, "CM"),
        (500, "D"),
        (400, "CD"),
        (100, "C"),
        (90, "XC"),
        (50, "L"),
        (40, "XL"),
        (10, "X"),
        (9, "IX"),
        (5, "V"),
        (4, "IV"),
        (1, "I"),
    ];
    let mut out = String::new();
    for (v, s) in table.iter() {
        while n >= *v {
            out.push_str(s);
            n -= *v;
        }
    }
    out
}

fn from_roman(s: &str) -> Option<u32> {
    // Parse greedily using the same table, then verify canonical by re-encoding.
    let table: [(u32, &str); 13] = [
        (1000, "M"),
        (900, "CM"),
        (500, "D"),
        (400, "CD"),
        (100, "C"),
        (90, "XC"),
        (50, "L"),
        (40, "XL"),
        (10, "X"),
        (9, "IX"),
        (5, "V"),
        (4, "IV"),
        (1, "I"),
    ];
    let bytes = s.as_bytes();
    let mut i = 0usize;
    let mut total: u32 = 0;
    while i < bytes.len() {
        let mut matched = false;
        for (v, sym) in table.iter() {
            let sb = sym.as_bytes();
            if bytes[i..].starts_with(sb) {
                total = total.checked_add(*v)?;
                i += sb.len();
                matched = true;
                break;
            }
        }
        if !matched {
            return None;
        }
    }
    if total < 1 || total > 3999 {
        return None;
    }
    if to_roman(total) == s {
        Some(total)
    } else {
        None
    }
}

fn parse_dec(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    let b = s.as_bytes();
    if b[0] == b'0' {
        return None;
    }
    let mut n: u32 = 0;
    for &c in b {
        if !c.is_ascii_digit() {
            return None;
        }
        n = n.checked_mul(10)?;
        n = n.checked_add((c - b'0') as u32)?;
    }
    Some(n)
}

fn process(line: &str, out: &mut String) {
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.is_empty() || tokens.iter().any(|t| t.is_empty()) {
        out.push_str("ERR\n");
        return;
    }
    match tokens[0] {
        "toroman" => {
            if tokens.len() != 2 {
                out.push_str("ERR\n");
                return;
            }
            match parse_dec(tokens[1]) {
                Some(n) if (1..=3999).contains(&n) => {
                    out.push_str(&to_roman(n));
                    out.push('\n');
                }
                _ => out.push_str("ERR\n"),
            }
        }
        "fromroman" => {
            if tokens.len() != 2 {
                out.push_str("ERR\n");
                return;
            }
            match from_roman(tokens[1]) {
                Some(n) => {
                    out.push_str(&n.to_string());
                    out.push('\n');
                }
                None => out.push_str("ERR\n"),
            }
        }
        "add" => {
            if tokens.len() != 3 {
                out.push_str("ERR\n");
                return;
            }
            let a = from_roman(tokens[1]);
            let b = from_roman(tokens[2]);
            match (a, b) {
                (Some(x), Some(y)) => {
                    let s = x + y;
                    if (1..=3999).contains(&s) {
                        out.push_str(&to_roman(s));
                        out.push('\n');
                    } else {
                        out.push_str("ERR\n");
                    }
                }
                _ => out.push_str("ERR\n"),
            }
        }
        _ => out.push_str("ERR\n"),
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = String::new();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim_end_matches('\r');
        if trimmed.trim().is_empty() {
            continue;
        }
        process(trimmed, &mut out);
    }
    let mut lock = stdout.lock();
    let _ = lock.write_all(out.as_bytes());
}
