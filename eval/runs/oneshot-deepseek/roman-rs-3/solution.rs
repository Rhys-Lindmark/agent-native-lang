use std::io::{self, Read, Write};

const VALUES: [(i32, &str); 13] = [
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

fn to_roman(mut n: i32) -> String {
    let mut s = String::new();
    for &(v, r) in VALUES.iter() {
        while n >= v {
            s.push_str(r);
            n -= v;
        }
    }
    s
}

fn parse_roman(s: &str) -> Option<i32> {
    if s.is_empty() {
        return None;
    }
    for c in s.chars() {
        if !matches!(c, 'I' | 'V' | 'X' | 'L' | 'C' | 'D' | 'M') {
            return None;
        }
    }
    let mut val = 0;
    let mut i = 0;
    let chars: Vec<char> = s.chars().collect();
    while i < chars.len() {
        let mut matched = false;
        for &(v, r) in VALUES.iter() {
            let rchars: Vec<char> = r.chars().collect();
            if i + rchars.len() <= chars.len() && chars[i..i + rchars.len()] == rchars[..] {
                val += v;
                i += rchars.len();
                matched = true;
                break;
            }
        }
        if !matched {
            return None;
        }
    }
    if val < 1 || val > 3999 {
        return None;
    }
    if to_roman(val) != s {
        return None;
    }
    Some(val)
}

fn parse_decimal(s: &str) -> Option<i32> {
    if s.is_empty() {
        return None;
    }
    for c in s.chars() {
        if !c.is_ascii_digit() {
            return None;
        }
    }
    if s.len() > 1 && s.starts_with('0') {
        return None;
    }
    let mut val: i64 = 0;
    for c in s.chars() {
        val = val * 10 + (c as i64 - '0' as i64);
        if val > 3999 {
            return None;
        }
    }
    if val < 1 || val > 3999 {
        return None;
    }
    Some(val as i32)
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
                Some(n) => to_roman(n),
                None => "ERR".to_string(),
            }
        }
        "fromroman" => {
            if tokens.len() != 2 {
                return "ERR".to_string();
            }
            match parse_roman(tokens[1]) {
                Some(n) => n.to_string(),
                None => "ERR".to_string(),
            }
        }
        "add" => {
            if tokens.len() != 3 {
                return "ERR".to_string();
            }
            match (parse_roman(tokens[1]), parse_roman(tokens[2])) {
                (Some(a), Some(b)) => {
                    let sum = a + b;
                    if sum < 1 || sum > 3999 {
                        "ERR".to_string()
                    } else {
                        to_roman(sum)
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
