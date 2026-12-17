use std::io::{self, BufRead, Write};

fn parse_base(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    // no sign, no leading zeros (except "0" itself is invalid since base>=2)
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        return None;
    }
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    let mut val: u32 = 0;
    for &b in bytes {
        val = val.checked_mul(10)?;
        val = val.checked_add((b - b'0') as u32)?;
        if val > 36 {
            return None;
        }
    }
    if val < 2 {
        return None;
    }
    Some(val)
}

fn digit_value(b: u8) -> Option<u32> {
    match b {
        b'0'..=b'9' => Some((b - b'0') as u32),
        b'a'..=b'z' => Some((b - b'a') as u32 + 10),
        b'A'..=b'Z' => Some((b - b'A') as u32 + 10),
        _ => None,
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let reader = stdin.lock();

    for line in reader.lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => {
                let _ = writeln!(out, "ERR");
                continue;
            }
        };
        // Strip possible trailing \r
        let line = line.trim_end_matches('\r');

        let tokens: Vec<&str> = line.split(' ').collect();
        if tokens.len() != 3 {
            let _ = writeln!(out, "ERR");
            continue;
        }
        let f_str = tokens[0];
        let t_str = tokens[1];
        let d_str = tokens[2];

        let f = match parse_base(f_str) {
            Some(v) => v,
            None => {
                let _ = writeln!(out, "ERR");
                continue;
            }
        };
        let t = match parse_base(t_str) {
            Some(v) => v,
            None => {
                let _ = writeln!(out, "ERR");
                continue;
            }
        };

        // Validate D and compute value, checking overflow
        if d_str.is_empty() {
            let _ = writeln!(out, "ERR");
            continue;
        }
        let mut value: u64 = 0;
        let mut overflow = false;
        let mut invalid = false;
        for &b in d_str.as_bytes() {
            match digit_value(b) {
                Some(dv) if dv < f => {
                    if !overflow {
                        match value.checked_mul(f as u64) {
                            Some(v1) => match v1.checked_add(dv as u64) {
                                Some(v2) => value = v2,
                                None => overflow = true,
                            },
                            None => overflow = true,
                        }
                    }
                }
                _ => {
                    invalid = true;
                    break;
                }
            }
        }
        if invalid {
            let _ = writeln!(out, "ERR");
            continue;
        }
        if overflow {
            let _ = writeln!(out, "OVERFLOW");
            continue;
        }

        // Convert value to base t, lowercase
        if value == 0 {
            let _ = writeln!(out, "0");
            continue;
        }
        let mut digits: Vec<u8> = Vec::new();
        let mut v = value;
        let tb = t as u64;
        while v > 0 {
            let d = (v % tb) as u8;
            let c = if d < 10 {
                b'0' + d
            } else {
                b'a' + (d - 10)
            };
            digits.push(c);
            v /= tb;
        }
        digits.reverse();
        let s = String::from_utf8(digits).unwrap();
        let _ = writeln!(out, "{}", s);
    }
}
