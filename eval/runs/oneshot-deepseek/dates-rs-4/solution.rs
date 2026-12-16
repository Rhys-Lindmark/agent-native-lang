use std::io::{self, Read, Write};

const MIN_Y: i64 = 1;
const MAX_Y: i64 = 9999;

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

fn valid_date(y: i64, m: i64, d: i64) -> bool {
    if y < MIN_Y || y > MAX_Y { return false; }
    if m < 1 || m > 12 { return false; }
    if d < 1 || d > days_in_month(y, m) { return false; }
    true
}

// Days since 0001-01-01 (which is day 1 in our counting; we use 0-based offset)
fn to_ordinal(y: i64, m: i64, d: i64) -> i64 {
    let mut days: i64 = 0;
    // years before y
    let yp = y - 1;
    days += yp * 365 + yp / 4 - yp / 100 + yp / 400;
    for mm in 1..m {
        days += days_in_month(y, mm);
    }
    days + (d - 1)
}

fn from_ordinal(mut n: i64) -> (i64, i64, i64) {
    // find year
    // binary search year in [1, 9999]
    let mut lo = 1i64;
    let mut hi = 10000i64;
    while lo < hi {
        let mid = (lo + hi + 1) / 2;
        if to_ordinal(mid, 1, 1) <= n {
            lo = mid;
        } else {
            hi = mid - 1;
        }
    }
    let y = lo;
    n -= to_ordinal(y, 1, 1);
    let mut m = 1i64;
    while m <= 12 {
        let dim = days_in_month(y, m);
        if n < dim { break; }
        n -= dim;
        m += 1;
    }
    (y, m, n + 1)
}

fn parse_date(s: &str) -> Option<(i64, i64, i64)> {
    let b = s.as_bytes();
    if b.len() != 10 { return None; }
    if b[4] != b'-' || b[7] != b'-' { return None; }
    if !b[0..4].iter().all(|c| c.is_ascii_digit()) { return None; }
    if !b[5..7].iter().all(|c| c.is_ascii_digit()) { return None; }
    if !b[8..10].iter().all(|c| c.is_ascii_digit()) { return None; }
    let y: i64 = s[0..4].parse().ok()?;
    let m: i64 = s[5..7].parse().ok()?;
    let d: i64 = s[8..10].parse().ok()?;
    if !valid_date(y, m, d) { return None; }
    Some((y, m, d))
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() { return None; }
    let b = s.as_bytes();
    let mut i = 0;
    if b[0] == b'-' || b[0] == b'+' {
        if b[0] == b'+' { return None; } // only '-' allowed for negatives; but N may be positive without sign
        i = 1;
        if i >= b.len() { return None; }
    }
    if !b[i..].iter().all(|c| c.is_ascii_digit()) { return None; }
    s.parse().ok()
}

fn weekday_name(y: i64, m: i64, d: i64) -> &'static str {
    // 0001-01-01 is Monday
    let n = to_ordinal(y, m, d);
    let wd = ((n % 7) + 7) % 7; // 0 = Monday
    match wd {
        0 => "Monday",
        1 => "Tuesday",
        2 => "Wednesday",
        3 => "Thursday",
        4 => "Friday",
        5 => "Saturday",
        _ => "Sunday",
    }
}

fn fmt_date(y: i64, m: i64, d: i64) -> String {
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn process_line(line: &str) -> String {
    let parts: Vec<&str> = line.split(' ').collect();
    if parts.is_empty() { return "ERR".to_string(); }
    // Reject empty tokens (double spaces) - split with single space yields empty strings
    for p in &parts {
        if p.is_empty() { return "ERR".to_string(); }
    }

    if parts.len() == 3 && parts[1] == "+" {
        let d = match parse_date(parts[0]) { Some(x) => x, None => return "ERR".to_string() };
        let n = match parse_int(parts[2]) { Some(x) => x, None => return "ERR".to_string() };
        let ord = to_ordinal(d.0, d.1, d.2);
        let new_ord = ord.checked_add(n);
        let new_ord = match new_ord { Some(x) => x, None => return "ERR".to_string() };
        // range check
        let min_ord = to_ordinal(MIN_Y, 1, 1);
        let max_ord = to_ordinal(MAX_Y, 12, 31);
        if new_ord < min_ord || new_ord > max_ord { return "ERR".to_string(); }
        let (y, m, dd) = from_ordinal(new_ord);
        fmt_date(y, m, dd)
    } else if parts.len() == 3 && parts[1] == "-" {
        // Could be D1 - D2 (two dates) or D - N (date minus number)
        if let Some(d1) = parse_date(parts[0]) {
            if let Some(d2) = parse_date(parts[2]) {
                let o1 = to_ordinal(d1.0, d1.1, d1.2);
                let o2 = to_ordinal(d2.0, d2.1, d2.2);
                return format!("{}", o1 - o2);
            }
        }
        // D - N
        if let Some(d) = parse_date(parts[0]) {
            if let Some(n) = parse_int(parts[2]) {
                let ord = to_ordinal(d.0, d.1, d.2);
                let new_ord = ord.checked_sub(n);
                let new_ord = match new_ord { Some(x) => x, None => return "ERR".to_string() };
                let min_ord = to_ordinal(MIN_Y, 1, 1);
                let max_ord = to_ordinal(MAX_Y, 12, 31);
                if new_ord < min_ord || new_ord > max_ord { return "ERR".to_string(); }
                let (y, m, dd) = from_ordinal(new_ord);
                return fmt_date(y, m, dd);
            }
        }
        "ERR".to_string()
    } else if parts.len() == 2 && parts[0] == "weekday" {
        let d = match parse_date(parts[1]) { Some(x) => x, None => return "ERR".to_string() };
        weekday_name(d.0, d.1, d.2).to_string()
    } else {
        "ERR".to_string()
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = stdout.lock();
    let mut first = true;
    for line in input.lines() {
        let trimmed = line;
        if trimmed.trim().is_empty() { continue; }
        // non-blank lines: process. Use raw line (no trim) since tokens are exact
        let result = process_line(trimmed);
        if !first {
            let _ = out.write_all(b"\n");
        }
        first = false;
        let _ = out.write_all(result.as_bytes());
    }
    if !first {
        let _ = out.write_all(b"\n");
    }
}
