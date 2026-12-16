use std::io::{self, BufRead, Write};

const MIN_YEAR: i32 = 1;
const MAX_YEAR: i32 = 9999;

fn is_leap(y: i32) -> bool {
    (y % 4 == 0 && y % 100 != 0) || y % 400 == 0
}

fn days_in_month(y: i32, m: i32) -> i32 {
    match m {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => if is_leap(y) { 29 } else { 28 },
        _ => 0,
    }
}

fn valid_date(y: i32, m: i32, d: i32) -> bool {
    if y < MIN_YEAR || y > MAX_YEAR { return false; }
    if m < 1 || m > 12 { return false; }
    if d < 1 || d > days_in_month(y, m) { return false; }
    true
}

// Days since 0001-01-01 (proleptic Gregorian). 0001-01-01 -> 0.
fn days_from_civil(y: i32, m: i32, d: i32) -> i64 {
    // Number of days before year y (from year 1 to y-1).
    let yp = (y - 1) as i64;
    let mut days = yp * 365 + yp / 4 - yp / 100 + yp / 400;
    for mm in 1..m {
        days += days_in_month(y, mm) as i64;
    }
    days + (d as i64 - 1)
}

fn civil_from_days(mut z: i64) -> (i32, i32, i32) {
    // Inverse of days_from_civil, adapted from Howard Hinnant's algorithm.
    // Here z is days since 0001-01-01. Shift to epoch 0000-03-01 style.
    // We'll compute year directly.
    // Estimate year.
    let mut y: i64 = (z / 365) + 1;
    // Adjust
    loop {
        let start = days_from_civil(y as i32, 1, 1);
        let next_start = days_from_civil((y + 1) as i32, 1, 1);
        if z < start {
            y -= 1;
        } else if z >= next_start {
            y += 1;
        } else {
            break;
        }
        // Safety bound
        if y < 0 { y = 0; break; }
        if y > 10000 { y = 10000; break; }
    }
    let mut rem = z - days_from_civil(y as i32, 1, 1);
    let mut m = 1;
    loop {
        let dim = days_in_month(y as i32, m) as i64;
        if rem < dim { break; }
        rem -= dim;
        m += 1;
    }
    (y as i32, m, (rem + 1) as i32)
}

fn parse_date(s: &str) -> Option<(i32, i32, i32)> {
    let b = s.as_bytes();
    if b.len() != 10 { return None; }
    if b[4] != b'-' || b[7] != b'-' { return None; }
    for &i in &[0usize, 1, 2, 3, 5, 6, 8, 9] {
        if !b[i].is_ascii_digit() { return None; }
    }
    let y = s[0..4].parse::<i32>().ok()?;
    let m = s[5..7].parse::<i32>().ok()?;
    let d = s[8..10].parse::<i32>().ok()?;
    if !valid_date(y, m, d) { return None; }
    Some((y, m, d))
}

fn fmt_date(y: i32, m: i32, d: i32) -> String {
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn weekday_name(days: i64) -> &'static str {
    // 0001-01-01 is Monday.
    let names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
    let idx = ((days % 7) + 7) % 7;
    names[idx as usize]
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() { return None; }
    let b = s.as_bytes();
    let mut i = 0;
    let mut neg = false;
    if b[0] == b'-' {
        neg = true;
        i = 1;
        if b.len() == 1 { return None; }
    } else if b[0] == b'+' {
        i = 1;
        if b.len() == 1 { return None; }
    }
    let mut val: i64 = 0;
    while i < b.len() {
        if !b[i].is_ascii_digit() { return None; }
        val = val.checked_mul(10)?;
        val = val.checked_add((b[i] - b'0') as i64)?;
        i += 1;
    }
    Some(if neg { -val } else { val })
}

fn process_line(line: &str) -> String {
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.is_empty() || tokens.iter().any(|t| t.is_empty()) {
        return "ERR".to_string();
    }
    // Determine form
    if tokens.len() == 4 && tokens[1] == "+" {
        // D + N
        let d = match parse_date(tokens[0]) { Some(x) => x, None => return "ERR".into() };
        let n = match parse_int(tokens[2]) { Some(x) => x, None => return "ERR".into() };
        let base = days_from_civil(d.0, d.1, d.2);
        let target = base.checked_add(n);
        let target = match target { Some(x) => x, None => return "ERR".into() };
        let max_days = days_from_civil(MAX_YEAR, 12, 31);
        if target < 0 || target > max_days { return "ERR".into(); }
        let (y, m, dd) = civil_from_days(target);
        if !valid_date(y, m, dd) { return "ERR".into(); }
        fmt_date(y, m, dd)
    } else if tokens.len() == 3 && tokens[1] == "-" {
        // D1 - D2
        let d1 = match parse_date(tokens[0]) { Some(x) => x, None => return "ERR".into() };
        let d2 = match parse_date(tokens[2]) { Some(x) => x, None => return "ERR".into() };
        let a = days_from_civil(d1.0, d1.1, d1.2);
        let b = days_from_civil(d2.0, d2.1, d2.2);
        format!("{}", a - b)
    } else if tokens.len() == 2 && tokens[0] == "weekday" {
        let d = match parse_date(tokens[1]) { Some(x) => x, None => return "ERR".into() };
        let days = days_from_civil(d.0, d.1, d.2);
        weekday_name(days).to_string()
    } else {
        "ERR".to_string()
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in stdin.lock().lines() {
        let line = match line { Ok(l) => l, Err(_) => break };
        let trimmed = line.trim_end_matches('\r');
        if trimmed.trim().is_empty() { continue; }
        let res = process_line(trimmed);
        let _ = writeln!(out, "{}", res);
    }
}
