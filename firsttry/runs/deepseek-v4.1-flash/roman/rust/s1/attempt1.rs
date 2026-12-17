use std::io::{self, Read, Write};

fn int_to_roman(mut n: u32) -> String {
    let vals = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1];
    let syms = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"];
    let mut s = String::new();
    for i in 0..vals.len() {
        while n >= vals[i] {
            n -= vals[i];
            s.push_str(syms[i]);
        }
    }
    s
}

fn roman_to_int(s: &str) -> Option<u32> {
    let bytes = s.as_bytes();
    let mut total: u32 = 0;
    let mut i = 0;
    let val = |c: u8| -> Option<u32> {
        match c {
            b'I' => Some(1),
            b'V' => Some(5),
            b'X' => Some(10),
            b'L' => Some(50),
            b'C' => Some(100),
            b'D' => Some(500),
            b'M' => Some(1000),
            _ => None,
        }
    };
    while i < bytes.len() {
        let cur = val(bytes[i])?;
        if i + 1 < bytes.len() {
            let nxt = val(bytes[i + 1])?;
            if cur < nxt {
                total += nxt - cur;
                i += 2;
                continue;
            }
        }
        total += cur;
        i += 1;
    }
    if total < 1 || total > 3999 {
        return None;
    }
    // verify canonical
    if int_to_roman(total) == s {
        Some(total)
    } else {
        None
    }
}

fn parse_decimal(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    let b = s.as_bytes();
    if b[0] == b'0' && b.len() > 1 {
        return None;
    }
    for &c in b {
        if !c.is_ascii_digit() {
            return None;
        }
    }
    let v: u32 = s.parse().ok()?;
    if v < 1 || v > 3999 {
        return None;
    }
    Some(v)
}

fn process(line: &str) -> String {
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.iter().any(|t| t.is_empty()) {
        return "ERR".to_string();
    }
    match tokens.as_slice() {
        ["toroman", n] => {
            match parse_decimal(n) {
                Some(v) => int_to_roman(v),
                None => "ERR".to_string(),
            }
        }
        ["fromroman", s] => {
            match roman_to_int(s) {
                Some(v) => v.to_string(),
                None => "ERR".to_string(),
            }
        }
        ["add", a, b] => {
            let va = roman_to_int(a);
            let vb = roman_to_int(b);
            match (va, vb) {
                (Some(x), Some(y)) => {
                    let sum = x + y;
                    if sum < 1 || sum > 3999 {
                        "ERR".to_string()
                    } else {
                        int_to_roman(sum)
                    }
                }
                _ => "ERR".to_string(),
            }
        }
        _ => "ERR".to_string(),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).ok();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in input.lines() {
        let trimmed = line.trim_end_matches('\r');
        if trimmed.trim().is_empty() {
            continue;
        }
        let res = process(trimmed);
        writeln!(out, "{}", res).ok();
    }
    out.flush().ok();
    std::process::exit(0);
}
