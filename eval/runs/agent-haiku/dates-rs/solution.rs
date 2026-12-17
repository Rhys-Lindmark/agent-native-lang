use std::io::{self, BufRead, BufWriter, Write};

const WEEKDAYS: [&str; 7] = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
];

// Days since 1970-01-01 for a proleptic Gregorian date (Howard Hinnant's algorithm).
fn days_from_civil(y: i64, m: i64, d: i64) -> i64 {
    let y = if m <= 2 { y - 1 } else { y };
    let era = (if y >= 0 { y } else { y - 399 }) / 400;
    let yoe = y - era * 400;
    let mp = if m > 2 { m - 3 } else { m + 9 };
    let doy = (153 * mp + 2) / 5 + d - 1;
    let doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    era * 146097 + doe - 719468
}

fn civil_from_days(z: i64) -> (i64, i64, i64) {
    let z = z + 719468;
    let era = (if z >= 0 { z } else { z - 146096 }) / 146097;
    let doe = z - era * 146097;
    let yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    let y = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    (if m <= 2 { y + 1 } else { y }, m, d)
}

// Day index where 0 is 0001-01-01 (a Monday).
fn base() -> i64 {
    days_from_civil(1, 1, 1)
}

fn max_day() -> i128 {
    (days_from_civil(9999, 12, 31) - base()) as i128
}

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

fn all_digits(s: &[u8]) -> bool {
    !s.is_empty() && s.iter().all(|c| c.is_ascii_digit())
}

fn num(s: &[u8]) -> i64 {
    s.iter().fold(0i64, |acc, c| acc * 10 + (c - b'0') as i64)
}

fn parse_date(s: &str) -> Option<i64> {
    let b = s.as_bytes();
    if b.len() != 10 || b[4] != b'-' || b[7] != b'-' {
        return None;
    }
    let (ys, ms, ds) = (&b[0..4], &b[5..7], &b[8..10]);
    if !all_digits(ys) || !all_digits(ms) || !all_digits(ds) {
        return None;
    }
    let y = num(ys);
    let m = num(ms);
    let d = num(ds);
    if y < 1 || y > 9999 || m < 1 || m > 12 || d < 1 || d > days_in_month(y, m) {
        return None;
    }
    Some(days_from_civil(y, m, d) - base())
}

fn parse_int(s: &str) -> Option<i128> {
    let (neg, digits) = match s.strip_prefix('-') {
        Some(rest) => (true, rest),
        None => (false, s),
    };
    if !all_digits(digits.as_bytes()) {
        return None;
    }
    let v: i128 = digits.parse().ok()?;
    Some(if neg { -v } else { v })
}

fn format_day(n: i128) -> String {
    let (y, m, d) = civil_from_days(n as i64 + base());
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn process(line: &str) -> Option<String> {
    let toks: Vec<&str> = line.split(' ').collect();
    match toks.as_slice() {
        ["weekday", d] => {
            let n = parse_date(d)?;
            Some(WEEKDAYS[(n % 7) as usize].to_string())
        }
        [d, "+", k] => {
            let n = parse_date(d)? as i128;
            let k = parse_int(k)?;
            let t = n + k;
            if t < 0 || t > max_day() {
                return None;
            }
            Some(format_day(t))
        }
        [a, "-", b] => {
            let da = parse_date(a)?;
            let db = parse_date(b)?;
            Some((da - db).to_string())
        }
        _ => None,
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = BufWriter::new(stdout.lock());
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        if line.trim().is_empty() {
            continue;
        }
        let res = process(&line).unwrap_or_else(|| "ERR".to_string());
        writeln!(out, "{}", res).unwrap();
    }
    out.flush().unwrap();
}
