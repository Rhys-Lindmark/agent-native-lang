use std::io::{self, BufRead, Write};

const MIN_DAYS: i64 = 0; // 0001-01-01
// days from 0001-01-01 to 9999-12-31 inclusive
fn max_days() -> i64 {
    days_from_civil(9999, 12, 31)
}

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

// Days since 0001-01-01 (which is day 0). proleptic Gregorian.
fn days_from_civil(y: i64, m: i64, d: i64) -> i64 {
    // Howard Hinnant's algorithm, adjusted so 0001-01-01 = 0.
    let y = if m <= 2 { y - 1 } else { y };
    let era = if y >= 0 { y } else { y - 399 } / 400;
    let yoe = y - era * 400; // [0, 399]
    let mp = (m + 9) % 12; // Mar=0..Feb=11
    let doy = (153 * mp + 2) / 5 + d - 1; // [0, 365]
    let doe = yoe * 365 + yoe / 4 - yoe / 100 + doy; // [0, 146096]
    let days_since_0000_03_01 = era * 146097 + doe;
    // 0000-03-01 is day -306 relative to 0001-01-01? Let's compute offset.
    // Easier: compute days since 1970-01-01 using Hinnant, then shift.
    let _ = days_since_0000_03_01;
    // Use direct: days from 0001-01-01.
    // Compute via known: 0000-03-01 -> ...
    // Let's just compute relative to 0000-01-01 using standard formula then subtract.
    // Standard: days_from_civil gives days since 1970-01-01.
    let y2 = if m <= 2 { y - 1 } else { y };
    let era2 = if y2 >= 0 { y2 } else { y2 - 399 } / 400;
    let yoe2 = y2 - era2 * 400;
    let mp2 = (m + 9) % 12;
    let doy2 = (153 * mp2 + 2) / 5 + d - 1;
    let doe2 = yoe2 * 365 + yoe2 / 4 - yoe2 / 100 + doy2;
    let days_since_1970 = era2 * 146097 + doe2 - 719468;
    // days from 0001-01-01 to 1970-01-01
    let offset = 719162; // 719468 - 306? let's compute: 1970-01-01 - 0001-01-01
    // Actually days from 0001-01-01 to 1970-01-01 = 719162 (known).
    days_since_1970 + offset
}

fn civil_from_days(z: i64) -> (i64, i64, i64) {
    // z = days since 0001-01-01
    let z = z + 719162; // days since 1970-01-01
    let z = z + 719468;
    let era = if z >= 0 { z } else { z - 146096 } / 146097;
    let doe = z - era * 146097;
    let yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    let y = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let y = if m <= 2 { y + 1 } else { y };
    (y, m, d)
}

fn parse_date(s: &str) -> Option<(i64, i64, i64)> {
    let b = s.as_bytes();
    if b.len() != 10 { return None; }
    if b[4] != b'-' || b[7] != b'-' { return None; }
    let mut y = 0i64;
    for i in 0..4 {
        let c = b[i];
        if !c.is_ascii_digit() { return None; }
        y = y * 10 + (c - b'0') as i64;
    }
    let mut m = 0i64;
    for i in 5..7 {
        let c = b[i];
        if !c.is_ascii_digit() { return None; }
        m = m * 10 + (c - b'0') as i64;
    }
    let mut d = 0i64;
    for i in 8..10 {
        let c = b[i];
        if !c.is_ascii_digit() { return None; }
        d = d * 10 + (c - b'0') as i64;
    }
    if y < 1 || y > 9999 { return None; }
    if m < 1 || m > 12 { return None; }
    if d < 1 || d > days_in_month(y, m) { return None; }
    Some((y, m, d))
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() { return None; }
    let b = s.as_bytes();
    let mut i = 0;
    let neg = if b[0] == b'-' { i = 1; true }
              else if b[0] == b'+' { i = 1; false }
              else { false };
    if i >= b.len() { return None; }
    let mut v: i64 = 0;
    while i < b.len() {
        let c = b[i];
        if !c.is_ascii_digit() { return None; }
        v = v.checked_mul(10)?.checked_add((c - b'0') as i64)?;
        i += 1;
    }
    Some(if neg { -v } else { v })
}

fn fmt_date(y: i64, m: i64, d: i64) -> String {
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn weekday_name(days: i64) -> &'static str {
    // 0001-01-01 is Monday.
    let names = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];
    let idx = ((days % 7) + 7) % 7;
    names[idx as usize]
}

fn process_line(line: &str, out: &mut String) {
    let parts: Vec<&str> = line.split(' ').collect();
    // tokens separated by single spaces
    // check no empty tokens
    for p in &parts {
        if p.is_empty() {
            out.push_str("ERR\n");
            return;
        }
    }
    if parts.len() == 3 && parts[1] == "+" {
        let d = match parse_date(parts[0]) { Some(x) => x, None => { out.push_str("ERR\n"); return; } };
        let n = match parse_int(parts[2]) { Some(x) => x, None => { out.push_str("ERR\n"); return; } };
        let base = days_from_civil(d.0, d.1, d.2);
        let target = match base.checked_add(n) { Some(x) => x, None => { out.push_str("ERR\n"); return; } };
        if target < MIN_DAYS || target > max_days() {
            out.push_str("ERR\n");
            return;
        }
        let (y, m, dd) = civil_from_days(target);
        out.push_str(&fmt_date(y, m, dd));
        out.push('\n');
    } else if parts.len() == 3 && parts[1] == "-" {
        let d1 = match parse_date(parts[0]) { Some(x) => x, None => { out.push_str("ERR\n"); return; } };
        let d2 = match parse_date(parts[2]) { Some(x) => x, None => { out.push_str("ERR\n"); return; } };
        let a = days_from_civil(d1.0, d1.1, d1.2);
        let b = days_from_civil(d2.0, d2.1, d2.2);
        out.push_str(&(a - b).to_string());
        out.push('\n');
    } else if parts.len() == 2 && parts[0] == "weekday" {
        let d = match parse_date(parts[1]) { Some(x) => x, None => { out.push_str("ERR\n"); return; } };
        let days = days_from_civil(d.0, d.1, d.2);
        out.push_str(weekday_name(days));
        out.push('\n');
    } else {
        out.push_str("ERR\n");
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut buf = String::new();
    let mut reader = stdin.lock();
    loop {
        buf.clear();
        match reader.read_line(&mut buf) {
            Ok(0) => break,
            Ok(_) => {}
            Err(_) => break,
        }
        let line = buf.trim_end_matches('\n').trim_end_matches('\r');
        if line.trim().is_empty() {
            continue;
        }
        let mut result = String::new();
        process_line(line, &mut result);
        let _ = out.write_all(result.as_bytes());
    }
    let _ = out.flush();
}
