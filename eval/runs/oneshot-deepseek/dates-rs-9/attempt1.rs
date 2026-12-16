use std::io::{self, Read, Write};

const MIN_ORD: i64 = 1; // 0001-01-01
const MAX_ORD: i64 = 3652059; // 9999-12-31

fn is_leap(y: i64) -> bool {
    (y % 4 == 0 && y % 100 != 0) || y % 400 == 0
}

fn days_in_month(y: i64, m: i64) -> i64 {
    match m {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => if is_leap(y) { 29 } else { 28 },
        _ => 0,
    }
}

fn days_before_year(y: i64) -> i64 {
    // days from 0001-01-01 to y-01-01
    let y = y - 1;
    y * 365 + y / 4 - y / 100 + y / 400
}

fn to_ord(y: i64, m: i64, d: i64) -> i64 {
    let mut ord = days_before_year(y);
    for mm in 1..m {
        ord += days_in_month(y, mm);
    }
    ord + d
}

fn from_ord(mut ord: i64) -> (i64, i64, i64) {
    // binary search year
    let mut lo = 1i64;
    let mut hi = 9999i64;
    while lo < hi {
        let mid = (lo + hi + 1) / 2;
        if days_before_year(mid) < ord {
            lo = mid;
        } else {
            hi = mid - 1;
        }
    }
    let y = lo;
    ord -= days_before_year(y);
    let mut m = 1i64;
    while ord > days_in_month(y, m) {
        ord -= days_in_month(y, m);
        m += 1;
    }
    (y, m, ord)
}

fn parse_date(s: &str) -> Option<(i64, i64, i64)> {
    let b = s.as_bytes();
    if b.len() != 10 {
        return None;
    }
    if b[4] != b'-' || b[7] != b'-' {
        return None;
    }
    let mut parts = [0i64; 3];
    let mut idx = 0;
    let mut cur: i64 = 0;
    let mut count = 0;
    for i in 0..10 {
        let c = b[i];
        if c == b'-' {
            if count == 0 {
                return None;
            }
            parts[idx] = cur;
            idx += 1;
            cur = 0;
            count = 0;
        } else if c.is_ascii_digit() {
            cur = cur * 10 + (c - b'0') as i64;
            count += 1;
        } else {
            return None;
        }
    }
    if count == 0 {
        return None;
    }
    parts[2] = cur;
    let (y, m, d) = (parts[0], parts[1], parts[2]);
    if y < 1 || y > 9999 {
        return None;
    }
    if m < 1 || m > 12 {
        return None;
    }
    if d < 1 || d > days_in_month(y, m) {
        return None;
    }
    Some((y, m, d))
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    let b = s.as_bytes();
    let (neg, start) = if b[0] == b'-' {
        (true, 1)
    } else if b[0] == b'+' {
        (false, 1)
    } else {
        (false, 0)
    };
    if start >= b.len() {
        return None;
    }
    let mut v: i64 = 0;
    for i in start..b.len() {
        let c = b[i];
        if !c.is_ascii_digit() {
            return None;
        }
        v = v.checked_mul(10)?;
        v = v.checked_add((c - b'0') as i64)?;
    }
    Some(if neg { -v } else { v })
}

fn format_date(y: i64, m: i64, d: i64) -> String {
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn weekday_name(ord: i64) -> &'static str {
    // 0001-01-01 is Monday
    let names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
    let idx = ((ord - 1) % 7) as usize;
    names[idx]
}

fn process(line: &str) -> String {
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.iter().any(|t| t.is_empty()) {
        return "ERR".to_string();
    }
    if tokens.len() == 3 && tokens[1] == "+" {
        let d = match parse_date(tokens[0]) {
            Some(d) => d,
            None => return "ERR".to_string(),
        };
        let n = match parse_int(tokens[2]) {
            Some(n) => n,
            None => return "ERR".to_string(),
        };
        let ord = to_ord(d.0, d.1, d.2);
        let new_ord = match ord.checked_add(n) {
            Some(x) => x,
            None => return "ERR".to_string(),
        };
        if new_ord < MIN_ORD || new_ord > MAX_ORD {
            return "ERR".to_string();
        }
        let (y, m, dd) = from_ord(new_ord);
        format_date(y, m, dd)
    } else if tokens.len() == 3 && tokens[1] == "-" {
        let d1 = match parse_date(tokens[0]) {
            Some(d) => d,
            None => return "ERR".to_string(),
        };
        let d2 = match parse_date(tokens[2]) {
            Some(d) => d,
            None => return "ERR".to_string(),
        };
        let o1 = to_ord(d1.0, d1.1, d1.2);
        let o2 = to_ord(d2.0, d2.1, d2.2);
        format!("{}", o1 - o2)
    } else if tokens.len() == 2 && tokens[0] == "weekday" {
        let d = match parse_date(tokens[1]) {
            Some(d) => d,
            None => return "ERR".to_string(),
        };
        let ord = to_ord(d.0, d.1, d.2);
        weekday_name(ord).to_string()
    } else {
        "ERR".to_string()
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in input.lines() {
        let trimmed = line.trim_end_matches('\r');
        if trimmed.trim().is_empty() {
            continue;
        }
        let result = process(trimmed);
        writeln!(out, "{}", result).unwrap();
    }
}
