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

// Days from 0001-01-01 (day 0) to y-m-d.
fn to_days(y: i64, m: i64, d: i64) -> i64 {
    let yy = y - 1;
    let mut days = 365 * yy + yy / 4 - yy / 100 + yy / 400;
    for mm in 1..m {
        days += days_in_month(y, mm);
    }
    days + (d - 1)
}

fn from_days(mut n: i64) -> Option<(i64, i64, i64)> {
    if n < 0 {
        return None;
    }
    // Find year
    let mut y = 1 + (n / 366);
    // Adjust
    loop {
        let start = to_days(y, 1, 1);
        if start > n {
            y -= 1;
        } else {
            let next = to_days(y + 1, 1, 1);
            if next <= n {
                y += 1;
            } else {
                break;
            }
        }
    }
    let mut rem = n - to_days(y, 1, 1);
    let mut m = 1;
    while rem >= days_in_month(y, m) {
        rem -= days_in_month(y, m);
        m += 1;
    }
    let d = rem + 1;
    Some((y, m, d))
}

fn parse_date(s: &str) -> Option<(i64, i64, i64)> {
    let b = s.as_bytes();
    if b.len() != 10 || b[4] != b'-' || b[7] != b'-' {
        return None;
    }
    let y: i64 = s[0..4].parse().ok()?;
    let m: i64 = s[5..7].parse().ok()?;
    let d: i64 = s[8..10].parse().ok()?;
    if !(1..=9999).contains(&y) || !(1..=12).contains(&m) {
        return None;
    }
    if !(1..=days_in_month(y, m)).contains(&d) {
        return None;
    }
    Some((y, m, d))
}

fn format_date(y: i64, m: i64, d: i64) -> String {
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    let b = s.as_bytes();
    let mut i = 0;
    if b[0] == b'+' || b[0] == b'-' {
        i = 1;
        if b.len() == 1 {
            return None;
        }
    }
    for &c in &b[i..] {
        if !c.is_ascii_digit() {
            return None;
        }
    }
    s.parse().ok()
}

fn weekday_name(days: i64) -> &'static str {
    // 0001-01-01 is Monday (proleptic Gregorian).
    let names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
    names[(days.rem_euclid(7)) as usize]
}

fn process(line: &str) -> String {
    let parts: Vec<&str> = line.split(' ').collect();
    if parts.is_empty() {
        return "ERR".to_string();
    }
    match parts.len() {
        2 => {
            if parts[0] == "weekday" {
                if let Some((y, m, d)) = parse_date(parts[1]) {
                    let days = to_days(y, m, d);
                    return weekday_name(days).to_string();
                }
                return "ERR".to_string();
            }
            "ERR".to_string()
        }
        3 => {
            let op = parts[1];
            if op == "+" {
                if let Some((y, m, d)) = parse_date(parts[0]) {
                    if let Some(n) = parse_int(parts[2]) {
                        let total = to_days(y, m, d) + n;
                        if let Some((ry, rm, rd)) = from_days(total) {
                            if (1..=9999).contains(&ry) {
                                return format_date(ry, rm, rd);
                            }
                        }
                    }
                }
                "ERR".to_string()
            } else if op == "-" {
                if let Some((y1, m1, d1)) = parse_date(parts[0]) {
                    if let Some((y2, m2, d2)) = parse_date(parts[2]) {
                        let diff = to_days(y1, m1, d1) - to_days(y2, m2, d2);
                        return diff.to_string();
                    }
                }
                "ERR".to_string()
            } else {
                "ERR".to_string()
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
        if line.trim().is_empty() {
            continue;
        }
        let res = process(line);
        writeln!(out, "{}", res).unwrap();
    }
}
