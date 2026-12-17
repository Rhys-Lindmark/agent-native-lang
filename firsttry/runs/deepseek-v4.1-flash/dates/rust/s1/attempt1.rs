use std::io::{self, Read, Write};

const MIN_Y: i32 = 1;
const MAX_Y: i32 = 9999;

fn is_leap(y: i32) -> bool {
    (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0)
}

fn days_in_month(y: i32, m: i32) -> i32 {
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

fn valid_date(y: i32, m: i32, d: i32) -> bool {
    if y < MIN_Y || y > MAX_Y {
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

// Days since 0001-01-01 (day 0 = 0001-01-01)
fn days_from_civil(y: i32, m: i32, d: i32) -> i64 {
    // Compute days from 0001-01-01 to y-m-d
    let mut days: i64 = 0;
    // full years before y
    let y0 = y - 1;
    days += (y0 as i64) * 365;
    days += (y0 / 4) as i64;
    days -= (y0 / 100) as i64;
    days += (y0 / 400) as i64;
    // months before m in year y
    for mm in 1..m {
        days += days_in_month(y, mm) as i64;
    }
    days += (d - 1) as i64;
    days
}

fn civil_from_days(days: i64) -> (i32, i32, i32) {
    // Find year
    // Approximate year
    let mut y = (days / 365) as i32 + 1;
    // Adjust
    loop {
        let start = days_from_civil(y, 1, 1);
        if start > days {
            y -= 1;
        } else {
            let next_start = days_from_civil(y + 1, 1, 1);
            if next_start <= days {
                y += 1;
            } else {
                break;
            }
        }
    }
    let mut rem = days - days_from_civil(y, 1, 1);
    let mut m = 1;
    while rem >= days_in_month(y, m) as i64 {
        rem -= days_in_month(y, m) as i64;
        m += 1;
    }
    let d = rem as i32 + 1;
    (y, m, d)
}

fn parse_date(s: &str) -> Option<(i32, i32, i32)> {
    let b = s.as_bytes();
    if b.len() != 10 {
        return None;
    }
    if b[4] != b'-' || b[7] != b'-' {
        return None;
    }
    let mut y = 0i32;
    for i in 0..4 {
        let c = b[i];
        if !c.is_ascii_digit() {
            return None;
        }
        y = y * 10 + (c - b'0') as i32;
    }
    let mut m = 0i32;
    for i in 5..7 {
        let c = b[i];
        if !c.is_ascii_digit() {
            return None;
        }
        m = m * 10 + (c - b'0') as i32;
    }
    let mut d = 0i32;
    for i in 8..10 {
        let c = b[i];
        if !c.is_ascii_digit() {
            return None;
        }
        d = d * 10 + (c - b'0') as i32;
    }
    if !valid_date(y, m, d) {
        return None;
    }
    Some((y, m, d))
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    let b = s.as_bytes();
    let mut i = 0;
    let mut neg = false;
    if b[0] == b'-' {
        neg = true;
        i = 1;
        if b.len() == 1 {
            return None;
        }
    } else if b[0] == b'+' {
        i = 1;
        if b.len() == 1 {
            return None;
        }
    }
    let mut v: i64 = 0;
    while i < b.len() {
        let c = b[i];
        if !c.is_ascii_digit() {
            return None;
        }
        v = v.checked_mul(10)?.checked_add((c - b'0') as i64)?;
        i += 1;
    }
    Some(if neg { -v } else { v })
}

fn format_date(y: i32, m: i32, d: i32) -> String {
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn weekday_name(days: i64) -> &'static str {
    // 0001-01-01 is Monday
    let idx = ((days % 7) + 7) % 7;
    match idx {
        0 => "Monday",
        1 => "Tuesday",
        2 => "Wednesday",
        3 => "Thursday",
        4 => "Friday",
        5 => "Saturday",
        6 => "Sunday",
        _ => unreachable!(),
    }
}

fn process_line(line: &str) -> String {
    let parts: Vec<&str> = line.split(' ').collect();
    if parts.is_empty() {
        return "ERR".to_string();
    }
    // Check for empty tokens (double spaces)
    for p in &parts {
        if p.is_empty() {
            return "ERR".to_string();
        }
    }
    match parts.len() {
        3 => {
            if parts[1] == "+" {
                let date = match parse_date(parts[0]) {
                    Some(d) => d,
                    None => return "ERR".to_string(),
                };
                let n = match parse_int(parts[2]) {
                    Some(n) => n,
                    None => return "ERR".to_string(),
                };
                let base = days_from_civil(date.0, date.1, date.2);
                let target = base + n;
                // Range check
                let max_days = days_from_civil(MAX_Y, 12, 31);
                if target < 0 || target > max_days {
                    return "ERR".to_string();
                }
                let (y, m, d) = civil_from_days(target);
                format_date(y, m, d)
            } else if parts[1] == "-" {
                let d1 = match parse_date(parts[0]) {
                    Some(d) => d,
                    None => return "ERR".to_string(),
                };
                let d2 = match parse_date(parts[2]) {
                    Some(d) => d,
                    None => return "ERR".to_string(),
                };
                let days1 = days_from_civil(d1.0, d1.1, d1.2);
                let days2 = days_from_civil(d2.0, d2.1, d2.2);
                (days1 - days2).to_string()
            } else {
                "ERR".to_string()
            }
        }
        2 => {
            if parts[0] == "weekday" {
                let date = match parse_date(parts[1]) {
                    Some(d) => d,
                    None => return "ERR".to_string(),
                };
                let days = days_from_civil(date.0, date.1, date.2);
                weekday_name(days).to_string()
            } else {
                "ERR".to_string()
            }
        }
        _ => "ERR".to_string(),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).ok();
    let stdout = io::stdout();
    let mut out = stdout.lock();
    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let result = process_line(trimmed);
        writeln!(out, "{}", result).ok();
    }
}
