use std::io::{self, Read, Write};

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
    if s.is_empty() { return None; }
    let bytes = s.as_bytes();
    let mut total: u32 = 0;
    let mut i = 0;
    while i < bytes.len() {
        let c = bytes[i];
        // Try two-char subtractive first
        if i + 1 < bytes.len() {
            let pair = &s[i..i+2];
            let v = match pair {
                "CM" => Some(900),
                "CD" => Some(400),
                "XC" => Some(90),
                "XL" => Some(40),
                "IX" => Some(9),
                "IV" => Some(4),
                _ => None,
            };
            if let Some(v) = v {
                total += v;
                i += 2;
                continue;
            }
        }
        let v = match c {
            b'M' => 1000,
            b'D' => 500,
            b'C' => 100,
            b'L' => 50,
            b'X' => 10,
            b'V' => 5,
            b'I' => 1,
            _ => return None,
        };
        total += v;
        i += 1;
    }
    // Verify canonical: must be in range and round-trip
    if total < 1 || total > 3999 { return None; }
    if to_roman(total) != s { return None; }
    Some(total)
}

fn parse_dec(s: &str) -> Option<u32> {
    if s.is_empty() { return None; }
    if s.len() > 1 && s.as_bytes()[0] == b'0' { return None; }
    let mut n: u32 = 0;
    for &b in s.as_bytes() {
        if !b.is_ascii_digit() { return None; }
        n = n.checked_mul(10)?.checked_add((b - b'0') as u32)?;
    }
    Some(n)
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for line in input.lines() {
        let line = line.trim_end_matches('\r');
        if line.trim().is_empty() { continue; }
        let tokens: Vec<&str> = line.split(' ').collect();
        let result: String = match tokens.as_slice() {
            ["toroman", n] => {
                match parse_dec(n) {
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
                        let sum = a as u64 + b as u64;
                        if sum >= 1 && sum <= 3999 {
                            to_roman(sum as u32)
                        } else {
                            "ERR".to_string()
                        }
                    }
                    _ => "ERR".to_string(),
                }
            }
            _ => "ERR".to_string(),
        };
        writeln!(out, "{}", result).unwrap();
    }
}
