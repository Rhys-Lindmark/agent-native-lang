use std::io::{self, Read, Write};

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
struct Date {
    y: i32,
    m: u32,
    d: u32,
}

fn is_leap(y: i32) -> bool {
    (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0)
}

fn days_in_month(y: i32, m: u32) -> u32 {
    match m {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => if is_leap(y) { 29 } else { 28 },
        _ => 0,
    }
}

fn valid_date(y: i32, m: u32, d: u32) -> bool {
    if y < 1 || y > 9999 || m < 1 || m > 12 || d < 1 {
        return false;
    }
    d <= days_in_month(y, m)
}

// Days since 0001-01-01 (which is day 0).  Only valid for dates in range.
fn to_days(dt: Date) -> i64 {
    let y = dt.y as i64;
    let m = dt.m as i64;
    let d = dt.d as i64;
    // days from 0001-01-01 to start of year y
    let y0 = y - 1;
    let mut days = y0 * 365 + y0 / 4 - y0 / 100 + y0 / 400;
    // days from start of year to start of month m
    for mm in 1..m {
        days += days_in_month(dt.y, mm as u32) as i64;
    }
    days + d - 1
}

fn from_days(mut days: i64) -> Option<Date> {
    let total = to_days(Date { y: 9999, m: 12, d: 31 });
    if days < 0 || days > total {
        return None;
    }
    // find year
    let mut y: i64 = 1;
    // approximate
    y += days / 366;
    if y < 1 { y = 1; }
    while y <= 9999 && to_days(Date { y: y as i32, m: 1, d: 1 }) > days {
        y -= 1;
    }
    while y < 9999 && to_days(Date { y: (y + 1) as i32, m: 1, d: 1 }) <= days {
        y += 1;
    }
    let mut rem = days - to_days(Date { y: y as i32, m: 1, d: 1 });
    let mut m: u32 = 1;
    loop {
        let dim = days_in_month(y as i32, m) as i64;
        if rem < dim {
            break;
        }
        rem -= dim;
        m += 1;
    }
    let d = (rem + 1) as u32;
    Some(Date { y: y as i32, m, d })
}

fn parse_date(s: &str) -> Option<Date> {
    let b = s.as_bytes();
    if b.len() != 10 {
        return None;
    }
    if b[4] != b'-' || b[7] != b'-' {
        return None;
    }
    for i in [0, 1, 2, 3, 5, 6, 8, 9] {
        if !b[i].is_ascii_digit() {
            return None;
        }
    }
    let y: i32 = s[0..4].parse().ok()?;
    let m: u32 = s[5..7].parse().ok()?;
    let d: u32 = s[8..10].parse().ok()?;
    if !valid_date(y, m, d) {
        return None;
    }
    Some(Date { y, m, d })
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
        if !b[i].is_ascii_digit() {
            return None;
        }
        v = v.checked_mul(10)?.checked_add((b[i] - b'0') as i64)?;
        i += 1;
    }
    if neg { v = -v; }
    Some(v)
}

fn fmt_date(dt: Date) -> String {
    format!("{:04}-{:02}-{:02}", dt.y, dt.m, dt.d)
}

fn weekday_name(dt: Date) -> &'static str {
    // 0001-01-01 is Monday.
    let days = to_days(dt);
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

fn process(line: &str) -> String {
    let line = line.trim();
    if line.is_empty() {
        return String::new();
    }
    let parts: Vec<&str> = line.split(' ').collect();
    // Tokens separated by single spaces: check no empty tokens.
    if parts.iter().any(|p| p.is_empty()) {
        return "ERR".to_string();
    }

    if parts.len() == 4 && parts[1] == "+" {
        let d = match parse_date(parts[0]) { Some(x) => x, None => return "ERR".into() };
        let n = match parse_int(parts[3]) { Some(x) => x, None => return "ERR".into() };
        let base = to_days(d);
        let target = match base.checked_add(n) { Some(x) => x, None => return "ERR".into() };
        match from_days(target) {
            Some(r) => fmt_date(r),
            None => "ERR".into(),
        }
    } else if parts.len() == 4 && parts[1] == "-" {
        // Could be D1 - D2 (date minus date) or D - N (date minus integer).
        // Determine by parsing right operand.
        let d1 = match parse_date(parts[0]) { Some(x) => x, None => return "ERR".into() };
        if let Some(d2) = parse_date(parts[3]) {
            let diff = to_days(d1) - to_days(d2);
            diff.to_string()
        } else if let Some(n) = parse_int(parts[3]) {
            let base = to_days(d1);
            let target = match base.checked_sub(n) { Some(x) => x, None => return "ERR".into() };
            match from_days(target) {
                Some(r) => fmt_date(r),
                None => "ERR".into(),
            }
        } else {
            "ERR".into()
        }
    } else if parts.len() == 2 && parts[0] == "weekday" {
        match parse_date(parts[1]) {
            Some(d) => weekday_name(d).to_string(),
            None => "ERR".into(),
        }
    } else {
        "ERR".into()
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in input.lines() {
        let res = process(line);
        if !res.is_empty() {
            writeln!(out, "{}", res).unwrap();
        }
    }
}
