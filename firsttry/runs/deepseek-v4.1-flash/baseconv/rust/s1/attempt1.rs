use std::io::{self, Read, Write};

fn parse_base(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    if s.len() > 1 && s.starts_with('0') {
        return None;
    }
    for c in s.chars() {
        if !c.is_ascii_digit() {
            return None;
        }
    }
    let v: u64 = s.parse().ok()?;
    if (2..=36).contains(&v) {
        Some(v as u32)
    } else {
        None
    }
}

fn digit_val(c: char) -> Option<u32> {
    if c.is_ascii_digit() {
        Some(c as u32 - '0' as u32)
    } else if c.is_ascii_lowercase() {
        Some(c as u32 - 'a' as u32 + 10)
    } else if c.is_ascii_uppercase() {
        Some(c as u32 - 'A' as u32 + 10)
    } else {
        None
    }
}

fn parse_value(d: &str, base: u32) -> Result<Option<u64>, ()> {
    // Returns Err(()) if invalid digit; Ok(None) if overflow; Ok(Some(v)) otherwise
    if d.is_empty() {
        return Err(());
    }
    let limit = u64::MAX;
    let mut val: u64 = 0;
    let mut overflow = false;
    for c in d.chars() {
        let dv = match digit_val(c) {
            Some(v) => v,
            None => return Err(()),
        };
        if dv >= base {
            return Err(());
        }
        if !overflow {
            // check val * base + dv <= u64::MAX
            let b = base as u64;
            if val > (limit - dv as u64) / b {
                overflow = true;
            } else {
                val = val * b + dv as u64;
            }
        }
    }
    if overflow {
        Ok(None)
    } else {
        Ok(Some(val))
    }
}

fn to_base(mut v: u64, base: u32) -> String {
    if v == 0 {
        return "0".to_string();
    }
    let digits = b"0123456789abcdefghijklmnopqrstuvwxyz";
    let mut out = Vec::new();
    let b = base as u64;
    while v > 0 {
        let d = (v % b) as usize;
        out.push(digits[d]);
        v /= b;
    }
    out.reverse();
    String::from_utf8(out).unwrap()
}

fn process_line(line: &str) -> String {
    let tokens: Vec<&str> = line.split(' ').collect();
    // Note: split(' ') on "a b c" gives exactly tokens; but multiple spaces yield empty tokens
    // We must have exactly three tokens separated by single spaces.
    // Let's verify: tokens must be non-empty and exactly 3, and rejoining with single space equals line.
    if tokens.len() != 3 || tokens.iter().any(|t| t.is_empty()) {
        return "ERR".to_string();
    }
    // Also ensure line has no leading/trailing spaces (split would give empty tokens already)
    // and exactly single spaces: check by rejoin
    let rejoined = format!("{} {} {}", tokens[0], tokens[1], tokens[2]);
    if rejoined != line {
        return "ERR".to_string();
    }
    let f = match parse_base(tokens[0]) {
        Some(b) => b,
        None => return "ERR".to_string(),
    };
    let t = match parse_base(tokens[1]) {
        Some(b) => b,
        None => return "ERR".to_string(),
    };
    let d = tokens[2];
    match parse_value(d, f) {
        Err(()) => "ERR".to_string(),
        Ok(None) => "OVERFLOW".to_string(),
        Ok(Some(v)) => to_base(v, t),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).ok();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut first = true;
    for line in input.split('\n') {
        // Handle trailing newline: split gives an empty last element if input ends with \n
        if !first {
            // nothing
        }
        first = false;
        let _ = line;
    }
    // Better: iterate lines properly
    let mut result = String::new();
    let mut first_line = true;
    for line in input.lines() {
        if !first_line {
            result.push('\n');
        }
        first_line = false;
        result.push_str(&process_line(line));
    }
    // If input is empty, nothing to output. If input ends with newline, lines() handles correctly.
    // But if input has content without trailing newline, lines() still yields it.
    // Edge: empty input -> no lines -> empty output.
    let _ = out.write_all(result.as_bytes());
    let _ = out.flush();
}
