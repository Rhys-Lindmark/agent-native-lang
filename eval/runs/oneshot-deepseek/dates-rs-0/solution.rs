use std::io::{self, BufRead, Write};

fn is_leap(y: i32) -> bool { (y % 4 == 0 && y % 100 != 0) || y % 400 == 0 }

fn dim(y: i32, m: i32) -> i32 {
    match m {
        1|3|5|7|8|10|12 => 31,
        4|6|9|11 => 30,
        2 => if is_leap(y) { 29 } else { 28 },
        _ => 0,
    }
}

fn parse_date(s: &str) -> Option<(i32,i32,i32)> {
    let b = s.as_bytes();
    if b.len() != 10 || b[4] != b'-' || b[7] != b'-' { return None; }
    for &i in &[0,1,2,3,5,6,8,9] { if !b[i].is_ascii_digit() { return None; } }
    let y: i32 = s[0..4].parse().ok()?;
    let m: i32 = s[5..7].parse().ok()?;
    let d: i32 = s[8..10].parse().ok()?;
    if !(1..=9999).contains(&y) || !(1..=12).contains(&m) { return None; }
    if d < 1 || d > dim(y,m) { return None; }
    Some((y,m,d))
}

fn to_days(y: i32, m: i32, d: i32) -> i64 {
    let yp = (y - 1) as i64;
    let mut days = yp*365 + yp/4 - yp/100 + yp/400;
    for mm in 1..m { days += dim(y, mm) as i64; }
    days + (d - 1) as i64
}

fn from_days(days: i64) -> Option<(i32,i32,i32)> {
    if days < 0 || days > to_days(9999,12,31) { return None; }
    let (mut lo, mut hi) = (1i32, 9999i32);
    while lo < hi {
        let mid = (lo + hi + 1) / 2;
        if to_days(mid,1,1) <= days { lo = mid; } else { hi = mid - 1; }
    }
    let y = lo;
    let mut rem = days - to_days(y,1,1);
    let mut m = 1;
    while m < 12 {
        let d = dim(y,m) as i64;
        if rem < d { break; }
        rem -= d; m += 1;
    }
    Some((y, m, (rem+1) as i32))
}

fn weekday(days: i64) -> &'static str {
    let n = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];
    n[((days % 7 + 7) % 7) as usize]
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() { return None; }
    let (neg, rest) = if let Some(r) = s.strip_prefix('-') { (true, r) }
        else if let Some(r) = s.strip_prefix('+') { (false, r) }
        else { (false, s) };
    if rest.is_empty() || !rest.bytes().all(|c| c.is_ascii_digit()) { return None; }
    let v: i64 = rest.parse().ok()?;
    Some(if neg { -v } else { v })
}

fn process(line: &str) -> Option<String> {
    let t: Vec<&str> = line.split(' ').collect();
    if t.iter().any(|x| x.is_empty()) { return None; }
    if t.len() == 2 && t[0] == "weekday" {
        let (y,m,d) = parse_date(t[1])?;
        return Some(weekday(to_days(y,m,d)).to_string());
    }
    if t.len() == 3 && t[1] == "+" {
        let (y,m,d) = parse_date(t[0])?;
        let n = parse_int(t[2])?;
        let target = to_days(y,m,d).checked_add(n)?;
        let (ry,rm,rd) = from_days(target)?;
        return Some(format!("{:04}-{:02}-{:02}", ry, rm, rd));
    }
    if t.len() == 3 && t[1] == "-" {
        let (y1,m1,d1) = parse_date(t[0])?;
        let (y2,m2,d2) = parse_date(t[2])?;
        return Some((to_days(y1,m1,d1) - to_days(y2,m2,d2)).to_string());
    }
    None
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in stdin.lock().lines() {
        let line = match line { Ok(l) => l, Err(_) => break };
        let s = line.trim();
        if s.is_empty() { continue; }
        match process(s) {
            Some(r) => writeln!(out, "{}", r).unwrap(),
            None => writeln!(out, "ERR").unwrap(),
        }
    }
}
