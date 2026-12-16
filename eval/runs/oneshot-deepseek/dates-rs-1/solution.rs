use std::io::{self, BufRead, Write};

const MIN_ORD: i64 = 0; // 0001-01-01
const MAX_ORD: i64 = 3652058; // 9999-12-31

fn is_leap(y: i64) -> bool {
    (y % 4 == 0 && y % 100 != 0) || y % 400 == 0
}

fn days_in_month(y: i64, m: i64) -> i64 {
    match m {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => {
            if is_leap(y) {
                29
            } else {
                28
            }
        }
        _ => 0,
    }
}

fn days_before_year(y: i64) -> i64 {
    let y1 = y - 1;
    y1 * 365 + y1 / 4 - y1 / 100 + y1 / 400
}

fn to_ordinal(y: i64, m: i64, d: i64) -> i64 {
    let mut ord = days_before_year(y);
    let mut mm = 1;
    while mm < m {
        ord += days_in_month(y, mm);
        mm += 1;
    }
    ord + d - 1
}

fn from_ordinal(mut ord: i64) -> (i64, i64, i64) {
    // find year
    let mut y = 1;
    // estimate
    let mut lo = 1i64;
    let mut hi = 10000i64;
    while lo < hi {
        let mid = (lo + hi) / 2;
        if days_before_year(mid + 1) <= ord {
            lo = mid + 1;
        } else {
            hi = mid;
        }
    }
    y = lo;
    ord -= days_before_year(y);
    let mut m = 1;
    while m <= 12 {
        let dim = days_in_month(y, m);
        if ord < dim {
            return (y, m, ord + 1);
        }
        ord -= dim;
        m += 1;
    }
    unreachable!()
}

fn parse_date(s: &str) -> Option<(i64, i64, i64)> {
    let b = s.as_bytes();
    if b.len() != 10 {
        return None;
    }
    if b[4] != b'-' || b[7] != b'-' {
        return None;
    }
    for (i, &c) in b.iter().enumerate() {
        if i == 4 || i == 7 {
            continue;
        }
        if !c.is_ascii_digit() {
            return None;
        }
    }
    let y: i64 = s[0..4].parse().ok()?;
    let m: i64 = s[5..7].parse().ok()?;
    let d: i64 = s[8..10].parse().ok()?;
    if y < 1 || y > 9999 || m < 1 || m > 12 || d < 1 || d > days_in_month(y, m) {
        return None;
    }
    Some((y, m, d))
}

fn format_date(y: i64, m: i64, d: i64) -> String {
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn weekday_name(ord: i64) -> &'static str {
    // 0001-01-01 is Monday
    let names = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ];
    names[(ord % 7) as usize]
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    // allow optional leading '-'
    let (neg, digits) = if let Some(rest) = s.strip_prefix('-') {
        (true, rest)
    } else {
        (false, s)
    };
    if digits.is_empty() {
        return None;
    }
    for &c in digits.as_bytes() {
        if !c.is_ascii_digit() {
            return None;
        }
    }
    let v: i64 = digits.parse().ok()?;
    Some(if neg { -v } else { v })
}

fn process(line: &str) -> Option<String> {
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.iter().any(|t| t.is_empty()) {
        return None;
    }
    match tokens.len() {
        3 => {
            let d = parse_date(tokens[0])?;
            let op = tokens[1];
            let n = parse_int(tokens[2])?;
            if op == "+" {
                let ord = to_ordinal(d.0, d.1, d.2);
                let new_ord = ord.checked_add(n)?;
                if new_ord < MIN_ORD || new_ord > MAX_ORD {
                    return None;
                }
                let (y, m, dd) = from_ordinal(new_ord);
                Some(format_date(y, m, dd))
            } else if op == "-" {
                // D + (-N) effectively; but token is D - N where N integer
                let ord = to_ordinal(d.0, d.1, d.2);
                let new_ord = ord.checked_sub(n)?;
                if new_ord < MIN_ORD || new_ord > MAX_ORD {
                    return None;
                }
                let (y, m, dd) = from_ordinal(new_ord);
                Some(format_date(y, m, dd))
            } else {
                None
            }
        }
        2 => {
            if tokens[0] == "weekday" {
                let d = parse_date(tokens[1])?;
                let ord = to_ordinal(d.0, d.1, d.2);
                Some(weekday_name(ord).to_string())
            } else {
                None
            }
        }
        _ => None,
    }
}

fn process_line(line: &str) -> String {
    // handle D1 - D2 form: 5 tokens where tokens[1]=="-" and tokens[3]=="-"?? Actually D1 - D2 is 3 tokens: date, "-", date
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.len() == 3 && tokens[1] == "-" {
        if let (Some(d1), Some(d2)) = (parse_date(tokens[0]), parse_date(tokens[2])) {
            let o1 = to_ordinal(d1.0, d1.1, d1.2);
            let o2 = to_ordinal(d2.0, d2.1, d2.2);
            return (o1 - o2).to_string();
        } else {
            return "ERR".to_string();
        }
    }
    match process(line) {
        Some(s) => s,
        None => "ERR".to_string(),
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim_end_matches('\r');
        if trimmed.trim().is_empty() {
            continue;
        }
        let result = process_line(trimmed);
        let _ = writeln!(out, "{}", result);
    }
}
