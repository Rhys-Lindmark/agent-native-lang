use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        if line.trim().is_empty() {
            continue;
        }
        let tokens: Vec<&str> = line.split(' ').collect();
        let result = process(&tokens);
        writeln!(out, "{}", result).unwrap();
    }
}

fn process(tokens: &[&str]) -> String {
    if tokens.is_empty() {
        return "ERR".to_string();
    }
    match tokens[0] {
        "toroman" => {
            if tokens.len() != 2 {
                return "ERR".to_string();
            }
            match parse_decimal(tokens[1]) {
                Some(n) if (1..=3999).contains(&n) => to_roman(n),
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
            let a = from_roman(tokens[1]);
            let b = from_roman(tokens[2]);
            match (a, b) {
                (Some(x), Some(y)) => {
                    let s = x + y;
                    if (1..=3999).contains(&s) {
                        to_roman(s)
                    } else {
                        "ERR".to_string()
                    }
                }
                _ => "ERR".to_string(),
            }
        }
        _ => "ERR".to_string(),
    }
}

fn parse_decimal(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    // no sign, no leading zero (except "0" itself, but 0 is out of range anyway)
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        // "0" alone is technically valid decimal but out of range; still reject leading zeros
        if s.len() > 1 {
            return None;
        }
    }
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    s.parse::<u32>().ok()
}

fn to_roman(mut n: u32) -> String {
    const VALS: [(u32, &str); 13] = [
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
    let mut result = String::new();
    for &(val, sym) in VALS.iter() {
        while n >= val {
            result.push_str(sym);
            n -= val;
        }
    }
    result
}

fn from_roman(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    // Validate characters
    for c in s.chars() {
        match c {
            'I' | 'V' | 'X' | 'L' | 'C' | 'D' | 'M' => {}
            _ => return None,
        }
    }
    // Compute value
    let mut total: i64 = 0;
    let chars: Vec<char> = s.chars().collect();
    let val = |c: char| -> i64 {
        match c {
            'I' => 1,
            'V' => 5,
            'X' => 10,
            'L' => 50,
            'C' => 100,
            'D' => 500,
            'M' => 1000,
            _ => 0,
        }
    };
    let mut i = 0;
    while i < chars.len() {
        let cur = val(chars[i]);
        if i + 1 < chars.len() {
            let next = val(chars[i + 1]);
            if cur < next {
                total += next - cur;
                i += 2;
                continue;
            }
        }
        total += cur;
        i += 1;
    }
    if !(1..=3999).contains(&total) {
        return None;
    }
    let n = total as u32;
    // Canonical check: must equal to_roman(n)
    if to_roman(n) == s {
        Some(n)
    } else {
        None
    }
}
