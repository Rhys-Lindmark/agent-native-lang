use std::io::{self, BufRead, Write};

fn to_roman(mut n: u32) -> String {
    const TABLE: &[(u32, &str)] = &[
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
    let mut s = String::new();
    for &(v, r) in TABLE {
        while n >= v {
            s.push_str(r);
            n -= v;
        }
    }
    s
}

fn from_roman(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    let mut total: u32 = 0;
    let mut prev: u32 = 0;
    for &b in bytes.iter().rev() {
        let v = match b {
            b'I' => 1,
            b'V' => 5,
            b'X' => 10,
            b'L' => 50,
            b'C' => 100,
            b'D' => 500,
            b'M' => 1000,
            _ => return None,
        };
        if v < prev {
            total -= v;
        } else {
            total += v;
            prev = v;
        }
    }
    if total < 1 || total > 3999 {
        return None;
    }
    // Canonical check
    if to_roman(total) != s {
        return None;
    }
    Some(total)
}

fn parse_num(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        return None;
    }
    let mut n: u32 = 0;
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
        n = n.checked_mul(10)?.checked_add((b - b'0') as u32)?;
        if n > 3999 {
            return None;
        }
    }
    if n < 1 {
        return None;
    }
    Some(n)
}

fn handle(line: &str) -> String {
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.is_empty() || tokens.iter().any(|t| t.is_empty()) {
        return "ERR".to_string();
    }
    match tokens.as_slice() {
        ["toroman", n] => match parse_num(n) {
            Some(v) => to_roman(v),
            None => "ERR".to_string(),
        },
        ["fromroman", s] => match from_roman(s) {
            Some(v) => v.to_string(),
            None => "ERR".to_string(),
        },
        ["add", a, b] => {
            let x = from_roman(a);
            let y = from_roman(b);
            match (x, y) {
                (Some(x), Some(y)) => {
                    let sum = x + y;
                    if sum < 1 || sum > 3999 {
                        "ERR".to_string()
                    } else {
                        to_roman(sum)
                    }
                }
                _ => "ERR".to_string(),
            }
        }
        _ => "ERR".to_string(),
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        // Tokens separated by single spaces: reject if any double space or leading/trailing space
        if trimmed != line.trim_matches(|c: char| c == ' ') || line.contains("  ") || line != trimmed {
            // Handle strictly: leading/trailing spaces not allowed? Task says tokens separated by single spaces.
            // Be strict about internal double spaces and leading/trailing whitespace.
            let _ = writeln!(out, "ERR");
            continue;
        }
        let result = handle(trimmed);
        let _ = writeln!(out, "{}", result);
    }
}
