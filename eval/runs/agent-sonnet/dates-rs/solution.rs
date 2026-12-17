use std::io::{self, Read, Write};

fn leap(y: i64) -> bool {
    (y % 4 == 0 && y % 100 != 0) || y % 400 == 0
}

fn dim(y: i64, m: i64) -> i64 {
    match m {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        _ => if leap(y) { 29 } else { 28 },
    }
}

fn parse_date(s: &str) -> Option<(i64, i64, i64)> {
    let b = s.as_bytes();
    if b.len() != 10 || b[4] != b'-' || b[7] != b'-' {
        return None;
    }
    for (i, c) in b.iter().enumerate() {
        if i != 4 && i != 7 && !c.is_ascii_digit() {
            return None;
        }
    }
    let y: i64 = s[0..4].parse().ok()?;
    let m: i64 = s[5..7].parse().ok()?;
    let d: i64 = s[8..10].parse().ok()?;
    if y < 1 || m < 1 || m > 12 || d < 1 || d > dim(y, m) {
        return None;
    }
    Some((y, m, d))
}

// days since 0001-01-01
fn to_days(y: i64, m: i64, d: i64) -> i64 {
    let y1 = y - 1;
    let mut n = y1 * 365 + y1 / 4 - y1 / 100 + y1 / 400;
    for mm in 1..m {
        n += dim(y, mm);
    }
    n + d - 1
}

fn from_days(n: i64) -> Option<(i64, i64, i64)> {
    if n < 0 || n > to_days(9999, 12, 31) {
        return None;
    }
    let mut y = n / 366 + 1;
    while to_days(y + 1, 1, 1) <= n {
        y += 1;
    }
    let mut rem = n - to_days(y, 1, 1);
    let mut m = 1;
    while rem >= dim(y, m) {
        rem -= dim(y, m);
        m += 1;
    }
    Some((y, m, rem + 1))
}

fn date_days(s: &str) -> Option<i64> {
    let (y, m, d) = parse_date(s)?;
    Some(to_days(y, m, d))
}

fn solve(line: &str) -> Option<String> {
    let t: Vec<&str> = line.split(' ').collect();
    if t.len() == 2 && t[0] == "weekday" {
        let n = date_days(t[1])?;
        let names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
        return Some(names[(n % 7) as usize].to_string());
    }
    if t.len() == 3 && t[1] == "+" {
        let n = date_days(t[0])?;
        let k = t[2];
        let digits = k.strip_prefix('-').unwrap_or(k);
        if digits.is_empty() || !digits.bytes().all(|c| c.is_ascii_digit()) {
            return None;
        }
        let k: i64 = k.parse().ok()?;
        let r = n.checked_add(k)?;
        let (y, m, d) = from_days(r)?;
        return Some(format!("{:04}-{:02}-{:02}", y, m, d));
    }
    if t.len() == 3 && t[1] == "-" {
        let a = date_days(t[0])?;
        let b = date_days(t[2])?;
        return Some((a - b).to_string());
    }
    None
}

fn main() {
    let mut s = String::new();
    io::stdin().read_to_string(&mut s).unwrap();
    let mut out = String::new();
    for line in s.lines() {
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.trim().is_empty() {
            continue;
        }
        match solve(line) {
            Some(r) => out.push_str(&r),
            None => out.push_str("ERR"),
        }
        out.push('\n');
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}
