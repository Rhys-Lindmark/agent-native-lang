use std::io::{self, BufRead, Write};

fn is_leap_year(y: i32) -> bool {
    (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0)
}

fn days_in_month(y: i32, m: i32) -> i32 {
    match m {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => if is_leap_year(y) { 29 } else { 28 },
        _ => 0,
    }
}

fn parse_date(s: &str) -> Option<(i32, i32, i32)> {
    let bytes = s.as_bytes();
    if bytes.len() != 10 { return None; }
    if bytes[4] != b'-' || bytes[7] != b'-' { return None; }
    for &i in &[0,1,2,3,5,6,8,9] {
        if !bytes[i].is_ascii_digit() { return None; }
    }
    let y: i32 = s[0..4].parse().ok()?;
    let m: i32 = s[5..7].parse().ok()?;
    let d: i32 = s[8..10].parse().ok()?;
    if y < 1 || y > 9999 { return None; }
    if m < 1 || m > 12 { return None; }
    if d < 1 || d > days_in_month(y, m) { return None; }
    Some((y, m, d))
}

// Days since 0001-01-01 (day 0 = 0001-01-01)
fn to_days(y: i32, m: i32, d: i32) -> i64 {
    let mut days: i64 = 0;
    // Full years before y
    let yp = (y - 1) as i64;
    days += yp * 365 + yp / 4 - yp / 100 + yp / 400;
    // Months in current year
    for mm in 1..m {
        days += days_in_month(y, mm) as i64;
    }
    days += (d - 1) as i64;
    days
}

fn from_days(mut days: i64) -> Option<(i32, i32, i32)> {
    // Total days in range: 0001-01-01 to 9999-12-31
    let max_days = to_days(9999, 12, 31);
    if days < 0 || days > max_days { return None; }
    // Find year
    let mut y: i32 = 1;
    // Estimate
    let mut lo = 1i32;
    let mut hi = 9999i32;
    while lo < hi {
        let mid = (lo + hi + 1) / 2;
        if to_days(mid, 1, 1) <= days { lo = mid; } else { hi = mid - 1; }
    }
    y = lo;
    let mut rem = days - to_days(y, 1, 1);
    let mut m = 1;
    while m < 12 {
        let dim = days_in_month(y, m) as i64;
        if rem < dim { break; }
        rem -= dim;
        m += 1;
    }
    let d = (rem + 1) as i32;
    Some((y, m, d))
}

fn format_date(y: i32, m: i32, d: i32) -> String {
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn weekday_name(days: i64) -> &'static str {
    // 0001-01-01 is Monday
    let names = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];
    let idx = ((days % 7 + 7) % 7) as usize;
    names[idx]
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() { return None; }
    let (neg, digits) = if let Some(rest) = s.strip_prefix('-') {
        (true, rest)
    } else if let Some(rest) = s.strip_prefix('+') {
        (false, rest)
    } else {
        (false, s)
    };
    if digits.is_empty() { return None; }
    for c in digits.chars() {
        if !c.is_ascii_digit() { return None; }
    }
    let v: i64 = digits.parse().ok()?;
    Some(if neg { -v } else { v })
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in stdin.lock().lines() {
        let line = match line { Ok(l) => l, Err(_) => break };
        let trimmed = line.trim();
        if trimmed.is_empty() { continue; }
        let result = process(trimmed);
        match result {
            Some(s) => writeln!(out, "{}", s).unwrap(),
            None => writeln!(out, "ERR").unwrap(),
        }
    }
}

fn process(line: &str) -> Option<String> {
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.iter().any(|t| t.is_empty()) { return None; }
    if tokens.len() == 4 && tokens[1] == "+" {
        let (y, m, d) = parse_date(tokens[0])?;
        let n = parse_int(tokens[2])?;
        // tokens[3] should be empty? No — 4 tokens means D + N is 3 tokens.
        None
    } else if tokens.len() == 3 {
        if tokens[1] == "+" {
            let (y, m, d) = parse_date(tokens[0])?;
            let n = parse_int(tokens[2])?;
            let base = to_days(y, m, d);
            let target = base.checked_add(n)?;
            let (ry, rm, rd) = from_days(target)?;
            Some(format_date(ry, rm, rd))
        } else if tokens[1] == "-" {
            let (y1, m1, d1) = parse_date(tokens[0])?;
            let (y2, m2, d2) = parse_date(tokens[2])?;
            let diff = to_days(y1, m1, d1) - to_days(y2, m2, d2);
            Some(diff.to_string())
        } else if tokens[0] == "weekday" {
            let (y, m, d) = parse_date(tokens[1])?;
            let days = to_days(y, m, d);
            Some(weekday_name(days).to_string())
        } else {
            None
        }
    } else {
        None
    }
}
