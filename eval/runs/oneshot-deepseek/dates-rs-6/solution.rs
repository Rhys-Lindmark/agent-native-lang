use std::io::{self, BufRead, Write};

const MIN_YEAR: i32 = 1;
const MAX_YEAR: i32 = 9999;

fn is_leap(year: i32) -> bool {
    (year % 4 == 0 && year % 100 != 0) || (year % 400 == 0)
}

fn days_in_month(year: i32, month: i32) -> i32 {
    match month {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => if is_leap(year) { 29 } else { 28 },
        _ => 0,
    }
}

fn is_valid_date(y: i32, m: i32, d: i32) -> bool {
    if y < MIN_YEAR || y > MAX_YEAR {
        return false;
    }
    if m < 1 || m > 12 {
        return false;
    }
    if d < 1 || d > days_in_month(y, m) {
        return false;
    }
    true
}

// Days from 0001-01-01 to given date (0001-01-01 = day 0)
fn to_days(y: i32, m: i32, d: i32) -> i64 {
    let mut days: i64 = 0;
    // days in years before y
    let y_prev = (y - 1) as i64;
    days += y_prev * 365;
    days += y_prev / 4 - y_prev / 100 + y_prev / 400;
    // days in months before m
    for mm in 1..m {
        days += days_in_month(y, mm) as i64;
    }
    days += (d - 1) as i64;
    days
}

fn from_days(mut days: i64) -> Option<(i32, i32, i32)> {
    if days < 0 {
        return None;
    }
    // find year
    let mut y = 1i32;
    loop {
        let year_days = if is_leap(y) { 366 } else { 365 };
        if days < year_days as i64 {
            break;
        }
        days -= year_days as i64;
        y += 1;
        if y > MAX_YEAR {
            return None;
        }
    }
    // find month
    let mut m = 1i32;
    loop {
        let md = days_in_month(y, m) as i64;
        if days < md {
            break;
        }
        days -= md;
        m += 1;
    }
    let d = (days + 1) as i32;
    Some((y, m, d))
}

fn parse_date(s: &str) -> Option<(i32, i32, i32)> {
    let b = s.as_bytes();
    if b.len() != 10 {
        return None;
    }
    if b[4] != b'-' || b[7] != b'-' {
        return None;
    }
    for i in 0..10 {
        if i == 4 || i == 7 {
            continue;
        }
        if !b[i].is_ascii_digit() {
            return None;
        }
    }
    let y: i32 = s[0..4].parse().ok()?;
    let m: i32 = s[5..7].parse().ok()?;
    let d: i32 = s[8..10].parse().ok()?;
    if !is_valid_date(y, m, d) {
        return None;
    }
    Some((y, m, d))
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    let b = s.as_bytes();
    let start = if b[0] == b'-' || b[0] == b'+' { 1 } else { 0 };
    if start >= b.len() {
        return None;
    }
    for i in start..b.len() {
        if !b[i].is_ascii_digit() {
            return None;
        }
    }
    s.parse::<i64>().ok()
}

fn format_date(y: i32, m: i32, d: i32) -> String {
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn weekday_name(y: i32, m: i32, d: i32) -> &'static str {
    // 0001-01-01 is Monday in proleptic Gregorian
    let days = to_days(y, m, d);
    let idx = ((days % 7) + 7) % 7; // 0 = Monday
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

fn process_line(line: &str) -> String {
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.is_empty() || tokens.iter().any(|t| t.is_empty()) {
        return "ERR".to_string();
    }
    if tokens.len() == 3 && tokens[1] == "+" {
        let d = match parse_date(tokens[0]) {
            Some(x) => x,
            None => return "ERR".to_string(),
        };
        let n = match parse_int(tokens[2]) {
            Some(x) => x,
            None => return "ERR".to_string(),
        };
        let base = to_days(d.0, d.1, d.2);
        let target = base + n;
        match from_days(target) {
            Some((y, m, dd)) => format_date(y, m, dd),
            None => "ERR".to_string(),
        }
    } else if tokens.len() == 3 && tokens[1] == "-" {
        let d1 = match parse_date(tokens[0]) {
            Some(x) => x,
            None => return "ERR".to_string(),
        };
        let d2 = match parse_date(tokens[2]) {
            Some(x) => x,
            None => return "ERR".to_string(),
        };
        let diff = to_days(d1.0, d1.1, d1.2) - to_days(d2.0, d2.1, d2.2);
        format!("{}", diff)
    } else if tokens.len() == 2 && tokens[0] == "weekday" {
        let d = match parse_date(tokens[1]) {
            Some(x) => x,
            None => return "ERR".to_string(),
        };
        weekday_name(d.0, d.1, d.2).to_string()
    } else {
        "ERR".to_string()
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
        if line.trim().is_empty() {
            continue;
        }
        let result = process_line(&line);
        writeln!(out, "{}", result).unwrap();
    }
}
