use std::io::{self, Read};

fn to_roman(mut n: u32) -> String {
    const VALS: [(u32, &str); 13] = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    ];
    let mut s = String::new();
    for (v, r) in VALS {
        while n >= v {
            s.push_str(r);
            n -= v;
        }
    }
    s
}

fn from_roman(s: &str) -> Option<u32> {
    let bytes = s.as_bytes();
    let mut i = 0;
    let mut total: u32 = 0;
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
        let c = bytes[i];
        let v = val(c)?;
        if i + 1 < bytes.len() {
            let v2 = val(bytes[i + 1])?;
            if v < v2 {
                total += v2 - v;
                i += 2;
                continue;
            }
        }
        total += v;
        i += 1;
    }
    if total >= 1 && total <= 3999 && to_roman(total) == s {
        Some(total)
    } else {
        None
    }
}

fn parse_dec(s: &str) -> Option<u32> {
    if s.is_empty() { return None; }
    let b = s.as_bytes();
    if b[0] == b'0' { return None; }
    let mut n: u32 = 0;
    for &c in b {
        if !c.is_ascii_digit() { return None; }
        n = n.checked_mul(10)?.checked_add((c - b'0') as u32)?;
    }
    if n >= 1 && n <= 3999 { Some(n) } else { None }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).ok();
    let mut out = String::new();
    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() { continue; }
        let tokens: Vec<&str> = trimmed.split(' ').collect();
        let result: Option<String> = match tokens.as_slice() {
            ["toroman", n] => parse_dec(n).map(to_roman),
            ["fromroman", s] => from_roman(s).map(|v| v.to_string()),
            ["add", a, b] => {
                match (from_roman(a), from_roman(b)) {
                    (Some(x), Some(y)) => {
                        let sum = x + y;
                        if sum >= 1 && sum <= 3999 { Some(to_roman(sum)) } else { None }
                    }
                    _ => None,
                }
            }
            _ => None,
        };
        match result {
            Some(s) => out.push_str(&s),
            None => out.push_str("ERR"),
        }
        out.push('\n');
    }
    print!("{}", out);
}
