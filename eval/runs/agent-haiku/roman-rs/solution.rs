use std::io::{self, Read, Write};

const TABLE: [(u32, &str); 13] = [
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

const MIN: u32 = 1;
const MAX: u32 = 3999;

/// Canonical numeral for a value in 1..=3999.
fn to_roman(mut n: u32) -> String {
    let mut out = String::new();
    for &(value, sym) in TABLE.iter() {
        while n >= value {
            out.push_str(sym);
            n -= value;
        }
    }
    out
}

fn char_value(c: u8) -> Option<i64> {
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
}

/// Parse a canonical numeral. Returns None unless `s` is exactly the
/// standard form of some value in 1..=3999.
fn parse_canonical(s: &str) -> Option<u32> {
    // The longest canonical numeral for 1..=3999 is 15 characters
    // (MMMDCCCLXXXVIII), so anything longer is invalid.
    if s.is_empty() || s.len() > 15 {
        return None;
    }
    let bytes = s.as_bytes();
    let mut vals = Vec::with_capacity(bytes.len());
    for &b in bytes {
        vals.push(char_value(b)?);
    }
    let mut total: i64 = 0;
    for i in 0..vals.len() {
        if i + 1 < vals.len() && vals[i] < vals[i + 1] {
            total -= vals[i];
        } else {
            total += vals[i];
        }
    }
    if total < MIN as i64 || total > MAX as i64 {
        return None;
    }
    let value = total as u32;
    if to_roman(value) == s {
        Some(value)
    } else {
        None
    }
}

/// Parse a decimal integer with no sign and no leading zero.
fn parse_decimal(s: &str) -> Option<u32> {
    if s.is_empty() || s.len() > 4 {
        return None;
    }
    if !s.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    if s.starts_with('0') {
        return None;
    }
    let value: u32 = s.parse().ok()?;
    if (MIN..=MAX).contains(&value) {
        Some(value)
    } else {
        None
    }
}

fn process(line: &str) -> String {
    let tokens: Vec<&str> = line.split(' ').collect();
    match tokens.as_slice() {
        ["toroman", n] => match parse_decimal(n) {
            Some(v) => to_roman(v),
            None => "ERR".to_string(),
        },
        ["fromroman", s] => match parse_canonical(s) {
            Some(v) => v.to_string(),
            None => "ERR".to_string(),
        },
        ["add", s, t] => match (parse_canonical(s), parse_canonical(t)) {
            (Some(a), Some(b)) => {
                let sum = a + b;
                if (MIN..=MAX).contains(&sum) {
                    to_roman(sum)
                } else {
                    "ERR".to_string()
                }
            }
            _ => "ERR".to_string(),
        },
        _ => "ERR".to_string(),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin()
        .read_to_string(&mut input)
        .expect("failed to read stdin");

    let mut out = String::new();
    for line in input.lines() {
        if line.trim().is_empty() {
            continue;
        }
        out.push_str(&process(line));
        out.push('\n');
    }

    let stdout = io::stdout();
    let mut handle = stdout.lock();
    handle
        .write_all(out.as_bytes())
        .expect("failed to write stdout");
    handle.flush().expect("failed to flush stdout");
}
