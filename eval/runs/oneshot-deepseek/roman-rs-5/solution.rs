use std::io::{self, Read, Write};

fn to_roman(mut n: u32) -> String {
    if n < 1 || n > 3999 {
        return String::new();
    }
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
    let mut s = String::new();
    for (v, r) in table.iter() {
        while n >= *v {
            s.push_str(r);
            n -= *v;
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
    if to_roman(total) == s {
        Some(total)
    } else {
        None
    }
}

fn parse_decimal(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    if s.len() > 1 && s.starts_with('0') {
        return None;
    }
    let mut v: u32 = 0;
    for c in s.bytes() {
        if !c.is_ascii_digit() {
            return None;
        }
        v = v.checked_mul(10)?.checked_add((c - b'0') as u32)?;
    }
    Some(v)
}

fn process(line: &str) -> String {
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.is_empty() || tokens.iter().any(|t| t.is_empty()) {
        return "ERR".to_string();
    }
    match tokens[0] {
        "toroman" => {
            if tokens.len() != 2 {
                return "ERR".to_string();
            }
            match parse_decimal(tokens[1]) {
                Some(n) if n >= 1 && n <= 3999 => to_roman(n),
                _ => "ERR".to_string(),
            }
        }
        "fromroman" => {
            if tokens.len() != 2 {
                return "ERR".to_string();
            }
            match from_roman(tokens[1]) {
                Some(n) => n.to_string(),
                None => "ERR".to_string(),
            }
        }
        "add" => {
            if tokens.len() != 3 {
                return "ERR".to_string();
            }
            let a = match from_roman(tokens[1]) {
                Some(n) => n,
                None => return "ERR".to_string(),
            };
            let b = match from_roman(tokens[2]) {
                Some(n) => n,
                None => return "ERR".to_string(),
            };
            let sum = a + b;
            if sum < 1 || sum > 3999 {
                return "ERR".to_string();
            }
            to_roman(sum)
        }
        _ => "ERR".to_string(),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        writeln!(out, "{}", process(trimmed)).unwrap();
    }
}
