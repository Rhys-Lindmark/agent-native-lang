use std::io::{self, Read, Write};

fn to_roman(mut n: u32) -> String {
    const VALS: &[(u32, &str)] = &[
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
    for &(v, r) in VALS {
        while n >= v {
            n -= v;
            s.push_str(r);
        }
    }
    s
}

fn from_roman(s: &str) -> Option<u32> {
    let bytes = s.as_bytes();
    if bytes.is_empty() {
        return None;
    }
    // Parse greedily from left using longest match among tokens.
    const VALS: &[(u32, &str)] = &[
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
    let mut i = 0;
    let mut total: u32 = 0;
    while i < bytes.len() {
        let rest = &s[i..];
        let mut matched = false;
        for &(v, r) in VALS {
            if rest.starts_with(r) {
                total += v;
                i += r.len();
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
    // Verify canonical
    if to_roman(total) != s {
        return None;
    }
    Some(total)
}

fn parse_int(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        // no leading zero allowed; "0" itself is invalid too
        return None;
    }
    let mut val: u32 = 0;
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
        val = val.checked_mul(10)?.checked_add((b - b'0') as u32)?;
        if val > 3999 {
            return None;
        }
    }
    if val < 1 {
        return None;
    }
    Some(val)
}

fn process(line: &str) -> Option<String> {
    let parts: Vec<&str> = line.split(' ').collect();
    if parts.is_empty() {
        return None;
    }
    match parts[0] {
        "toroman" => {
            if parts.len() != 2 {
                return None;
            }
            let n = parse_int(parts[1])?;
            Some(to_roman(n))
        }
        "fromroman" => {
            if parts.len() != 2 {
                return None;
            }
            let v = from_roman(parts[1])?;
            Some(v.to_string())
        }
        "add" => {
            if parts.len() != 3 {
                return None;
            }
            let a = from_roman(parts[1])?;
            let b = from_roman(parts[2])?;
            let sum = a + b;
            if sum < 1 || sum > 3999 {
                return None;
            }
            Some(to_roman(sum))
        }
        _ => None,
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in input.lines() {
        if line.trim().is_empty() {
            continue;
        }
        match process(line) {
            Some(res) => {
                let _ = writeln!(out, "{}", res);
            }
            None => {
                let _ = writeln!(out, "ERR");
            }
        }
    }
}
