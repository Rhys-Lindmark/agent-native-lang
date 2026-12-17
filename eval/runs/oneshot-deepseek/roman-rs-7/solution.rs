use std::io::{self, Read};

fn to_roman(mut n: u32) -> String {
    const VALS: [(u32, &str); 13] = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    ];
    let mut s = String::new();
    for &(v, r) in VALS.iter() {
        while n >= v {
            s.push_str(r);
            n -= v;
        }
    }
    s
}

fn from_roman(s: &str) -> Option<u32> {
    let bytes = s.as_bytes();
    if bytes.is_empty() { return None; }
    // Canonical: must equal to_roman(value)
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
    if total == 0 || total > 3999 { return None; }
    if to_roman(total) == s { Some(total) } else { None }
}

fn parse_num(s: &str) -> Option<u32> {
    if s.is_empty() { return None; }
    if s.len() > 1 && s.starts_with('0') { return None; }
    let mut n: u32 = 0;
    for c in s.bytes() {
        if !c.is_ascii_digit() { return None; }
        n = n.checked_mul(10)?.checked_add((c - b'0') as u32)?;
    }
    Some(n)
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();
    for line in input.lines() {
        let line = line.trim_end_matches('\r');
        if line.trim().is_empty() { continue; }
        let parts: Vec<&str> = line.split(' ').collect();
        let result = match parts.as_slice() {
            ["toroman", n] => {
                match parse_num(n) {
                    Some(v) if (1..=3999).contains(&v) => to_roman(v),
                    _ => "ERR".to_string(),
                }
            }
            ["fromroman", s] => {
                match from_roman(s) {
                    Some(v) => v.to_string(),
                    None => "ERR".to_string(),
                }
            }
            ["add", s, t] => {
                match (from_roman(s), from_roman(t)) {
                    (Some(a), Some(b)) => {
                        let sum = a + b;
                        if (1..=3999).contains(&sum) {
                            to_roman(sum)
                        } else {
                            "ERR".to_string()
                        }
                    }
                    _ => "ERR".to_string(),
                }
            }
            _ => "ERR".to_string(),
        };
        out.push_str(&result);
        out.push('\n');
    }
    print!("{}", out);
}
