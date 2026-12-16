use std::io::{self, Read, Write};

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

// Days since 0001-01-01 (day 0). Range: y in 1..=9999.
fn to_days(y: i32, m: i32, d: i32) -> i64 {
    let mut days: i64 = 0;
    // Full years before y
    let yp = (y - 1) as i64;
    days += yp * 365;
    days += yp / 4 - yp / 100 + yp / 400;
    // Months before m in year y
    for mm in 1..m {
        days += days_in_month(y, mm) as i64;
    }
    days += (d - 1) as i64;
    days
}

fn from_days(days: i64) -> Option<(i32, i32, i32)> {
    // Find year via binary search
    let mut lo = 1i32;
    let mut hi = 10_000i32;
    // find largest y such that to_days(y,1,1) <= days
    while lo < hi {
        let mid = (lo + hi + 1) / 2;
        if to_days(mid, 1, 1) <= days {
            lo = mid;
        } else {
            hi = mid - 1;
        }
    }
    let y = lo;
    let mut rem = days - to_days(y, 1, 1);
    let mut m = 1i32;
    loop {
        let dim = days_in_month(y, m) as i64;
        if rem < dim {
            break;
        }
        rem -= dim;
        m += 1;
    }
    let d = rem as i32 + 1;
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
    let mut digits = [0i32; 8];
    let idxs = [0usize, 1, 2, 3, 5, 6, 8, 9];
    for (i, &ix) in idxs.iter().enumerate() {
        let c = b[ix];
        if !(b'0'..=b'9').contains(&c) {
            return None;
        }
        digits[i] = (c - b'0') as i32;
    }
    let y = digits[0] * 1000 + digits[1] * 100 + digits[2] * 10 + digits[3];
    let m = digits[4] * 10 + digits[5];
    let d = digits[6] * 10 + digits[7];
    if y < 1 || y > 9999 {
        return None;
    }
    if m < 1 || m > 12 {
        return None;
    }
    if d < 1 || d > days_in_month(y, m) {
        return None;
    }
    Some((y, m, d))
}

fn format_date(y: i32, m: i32, d: i32) -> String {
    format!("{:04}-{:02}-{:02}", y, m, d)
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    let b = s.as_bytes();
    let mut i = 0;
    let neg = if b[0] == b'-' {
        i = 1;
        true
    } else if b[0] == b'+' {
        i = 1;
        false
    } else {
        false
    };
    if i >= b.len() {
        return None;
    }
    let mut v: i64 = 0;
    while i < b.len() {
        let c = b[i];
        if !(b'0'..=b'9').contains(&c) {
            return None;
        }
        v = v * 10 + (c - b'0') as i64;
        if v > 1_000_000_000_000 {
            return None;
        }
        i += 1;
    }
    Some(if neg { -v } else { v })
}

fn weekday_name(days: i64) -> &'static str {
    // 0001-01-01 is a Monday.
    let names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
    let idx = ((days % 7) + 7) % 7;
    names[idx as usize]
}

fn process_line(line: &str) -> String {
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.is_empty() {
        return "ERR".to_string();
    }
    // Check for empty tokens (double spaces or leading/trailing)
    for t in &tokens {
        if t.is_empty() {
            return "ERR".to_string();
        }
    }
    if tokens.len() == 4 {
        if tokens[1] == "+" {
            let d = match parse_date(tokens[0]) {
                Some(d) => d,
                None => return "ERR".to_string(),
            };
            let n = match parse_int(tokens[3]) {
                Some(n) => n,
                None => return "ERR".to_string(),
            };
            let base = to_days(d.0, d.1, d.2);
            let target = base + n;
            let max_days = to_days(9999, 12, 31);
            if target < 0 || target > max_days {
                return "ERR".to_string();
            }
            match from_days(target) {
                Some((y, m, dd)) => format_date(y, m, dd),
                None => "ERR".to_string(),
            }
        } else if tokens[1] == "-" {
            let d1 = match parse_date(tokens[0]) {
                Some(d) => d,
                None => return "ERR".to_string(),
            };
            let d2 = match parse_date(tokens[2]) {
                Some(d) => d,
                None => return "ERR".to_string(),
            };
            // tokens[3] should be empty? No—4 tokens means format "D1 - D2" is 3 tokens.
            // Actually "D1 - D2" is 3 tokens. 4 tokens only for "D + N".
            let _ = d2;
            return "ERR".to_string();
        } else {
            return "ERR".to_string();
        }
    } else if tokens.len() == 3 {
        if tokens[1] == "-" {
            let d1 = match parse_date(tokens[0]) {
                Some(d) => d,
                None => return "ERR".to_string(),
            };
            let d2 = match parse_date(tokens[2]) {
                Some(d) => d,
                None => return "ERR".to_string(),
            };
            let diff = to_days(d1.0, d1.1, d1.2) - to_days(d2.0, d2.1, d2.2);
            return diff.to_string();
        } else {
            return "ERR".to_string();
        }
    } else if tokens.len() == 2 {
        if tokens[0] == "weekday" {
            let d = match parse_date(tokens[1]) {
                Some(d) => d,
                None => return "ERR".to_string(),
            };
            let days = to_days(d.0, d.1, d.2);
            return weekday_name(days).to_string();
        } else {
            return "ERR".to_string();
        }
    }
    "ERR".to_string()
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();
    for line in input.lines() {
        let trimmed = line.trim_end_matches('\r');
        if trimmed.trim().is_empty() {
            continue;
        }
        out.push_str(&process_line(trimmed));
        out.push('\n');
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}
