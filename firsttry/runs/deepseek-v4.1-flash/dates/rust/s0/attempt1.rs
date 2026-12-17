use std::io::{self, Read, Write};

fn is_leap(y: i64) -> bool {
    (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0)
}

fn days_in_month(y: i64, m: i64) -> i64 {
    match m {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => if is_leap(y) { 29 } else { 28 },
        _ => 0,
    }
}

// Days from 0001-01-01 (day 1) as an absolute count starting at 0 for 0001-01-01.
fn to_days(y: i64, m: i64, d: i64) -> i64 {
    let mut days = 0i64;
    // days in full years before y
    let y0 = y - 1;
    days += y0 * 365 + y0 / 4 - y0 / 100 + y0 / 400;
    for mm in 1..m {
        days += days_in_month(y, mm);
    }
    days += d - 1;
    days
}

fn from_days(mut days: i64) -> (i64, i64, i64) {
    // find year
    // binary search for largest y such that to_days(y,1,1) <= days
    let mut lo = 1i64;
    let mut hi = 10000i64;
    // find year
    while lo < hi {
        let mid = (lo + hi + 1) / 2;
        if to_days(mid, 1, 1) <= days {
            lo = mid;
        } else {
            hi = mid - 1;
        }
    }
    let y = lo;
    days -= to_days(y, 1, 1);
    let mut m = 1i64;
    while days >= days_in_month(y, m) {
        days -= days_in_month(y, m);
        m += 1;
    }
    let d = days + 1;
    (y, m, d)
}

fn parse_date(s: &str) -> Option<(i64, i64, i64)> {
    let b = s.as_bytes();
    if b.len() != 10 { return None; }
    if b[4] != b'-' || b[7] != b'-' { return None; }
    for i in [0usize,1,2,3,5,6,8,9] {
        if !b[i].is_ascii_digit() { return None; }
    }
    let y: i64 = s[0..4].parse().ok()?;
    let m: i64 = s[5..7].parse().ok()?;
    let d: i64 = s[8..10].parse().ok()?;
    if y < 1 || y > 9999 { return None; }
    if m < 1 || m > 12 { return None; }
    if d < 1 || d > days_in_month(y, m) { return None; }
    Some((y, m, d))
}

fn in_range(y: i64, m: i64, d: i64) -> bool {
    y >= 1 && y <= 9999 && m >= 1 && m <= 12 && d >= 1 && d <= days_in_month(y, m)
}

fn fmt_date(y: i64, m: i64, d: i64) -> String {
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() { return None; }
    let b = s.as_bytes();
    let mut i = 0;
    let neg = if b[0] == b'-' { i = 1; true } else if b[0] == b'+' { i = 1; false } else { false };
    if i >= b.len() { return None; }
    for j in i..b.len() {
        if !b[j].is_ascii_digit() { return None; }
    }
    s.parse::<i64>().ok()
}

fn weekday_name(y: i64, m: i64, d: i64) -> &'static str {
    // 0001-01-01 is Monday
    let days = to_days(y, m, d);
    let idx = ((days % 7) + 7) % 7;
    match idx {
        0 => "Monday",
        1 => "Tuesday",
        2 => "Wednesday",
        3 => "Thursday",
        4 => "Friday",
        5 => "Saturday",
        _ => "Sunday",
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut out = io::BufWriter::new(io::stdout());
    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() { continue; }
        let tokens: Vec<&str> = trimmed.split(' ').collect();
        let result = process(&tokens);
        match result {
            Some(s) => { let _ = writeln!(out, "{}", s); }
            None => { let _ = writeln!(out, "ERR"); }
        }
    }
}

fn process(tokens: &[&str]) -> Option<String> {
    if tokens.is_empty() { return None; }
    if tokens[0] == "weekday" {
        if tokens.len() != 2 { return None; }
        let (y, m, d) = parse_date(tokens[1])?;
        Some(weekday_name(y, m, d).to_string())
    } else {
        // date op ...
        if tokens.len() != 3 { return None; }
        let (y, m, d) = parse_date(tokens[0])?;
        let op = tokens[1];
        if op == "+" {
            let n = parse_int(tokens[2])?;
            let base = to_days(y, m, d);
            let target = base.checked_add(n)?;
            // range check: 0001-01-01 .. 9999-12-31
            let min_days = 0i64;
            let max_days = to_days(9999, 12, 31);
            if target < min_days || target > max_days { return None; }
            let (ny, nm, nd) = from_days(target);
            if !in_range(ny, nm, nd) { return None; }
            Some(fmt_date(ny, nm, nd))
        } else if op == "-" {
            let (y2, m2, d2) = parse_date(tokens[2])?;
            let a = to_days(y, m, d);
            let b = to_days(y2, m2, d2);
            Some((a - b).to_string())
        } else {
            None
        }
    }
}
