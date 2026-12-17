use std::io::{self, Read};

fn is_leap(y: i64) -> bool {
    (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0)
}

fn days_in_month(y: i64, m: u32) -> u32 {
    match m {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => if is_leap(y) { 29 } else { 28 },
        _ => 0,
    }
}

// Returns days since epoch (0001-01-01 = day 0), or None if invalid/out of range.
fn date_to_days(y: i64, m: u32, d: u32) -> Option<i64> {
    if y < 1 || y > 9999 { return None; }
    if m < 1 || m > 12 { return None; }
    let dim = days_in_month(y, m);
    if d < 1 || d > dim { return None; }
    
    // Compute days from 0001-01-01 to y-m-d
    // Days in years before y
    let mut total: i64 = 0;
    for yr in 1..y {
        total += if is_leap(yr) { 366 } else { 365 };
    }
    // Days in months before m in year y
    for mo in 1..m {
        total += days_in_month(y, mo) as i64;
    }
    // Days remaining in current month
    total += (d - 1) as i64;
    
    Some(total)
}

// Inverse: days since epoch to (year, month, day). Returns None if out of range.
fn days_to_date(days: i64) -> Option<(i64, u32, u32)> {
    if days < 0 { return None; }
    
    let mut y: i64 = 1;
    let mut remaining = days;
    
    // Find the year
    loop {
        let dy = if is_leap(y) { 366 } else { 365 };
        if remaining < dy { break; }
        remaining -= dy;
        y += 1;
        if y > 9999 { return None; }
    }
    
    if y > 9999 { return None; }
    
    // Find the month
    let mut m: u32 = 1;
    loop {
        let dm = days_in_month(y, m);
        if remaining < dm as i64 { break; }
        remaining -= dm as i64;
        m += 1;
        if m > 12 { return None; }
    }
    
    let d = (remaining + 1) as u32;
    
    // Verify result is within valid range
    if y < 1 || y > 9999 { return None; }
    if m < 1 || m > 12 { return None; }
    let dim = days_in_month(y, m);
    if d < 1 || d > dim { return None; }
    
    Some((y, m, d))
}

fn parse_date(s: &str) -> Option<(i64, u32, u32)> {
    // Expect YYYY-MM-DD format exactly
    if s.len() != 10 { return None; }
    let bytes = s.as_bytes();
    if bytes[4] != b'-' || bytes[7] != b'-' { return None; }
    
    // Parse year
    let y_str = &s[0..4];
    let m_str = &s[5..7];
    let d_str = &s[8..10];
    
    // Validate all are digits
    for c in y_str.bytes().chain(m_str.bytes()).chain(d_str.bytes()) {
        if !c.is_ascii_digit() { return None; }
    }
    
    let y: i64 = y_str.parse().ok()?;
    let m: u32 = m_str.parse().ok()?;
    let d: u32 = d_str.parse().ok()?;
    
    // Check validity
    if y < 1 || y > 9999 { return None; }
    if m < 1 || m > 12 { return None; }
    let dim = days_in_month(y, m);
    if d < 1 || d > dim { return None; }
    
    Some((y, m, d))
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap_or(());
    
    for line in input.lines() {
        let trimmed = line.trim_end_matches('\r');
        
        // Skip blank lines? The problem says "Each non-blank input line is one query"
        // But we should probably still process them... Actually re-reading: 
        // "Each non-blank input line is one query; print one line per query"
        // So blank lines produce no output.
        if trimmed.trim().is_empty() {
            continue;
        }
        
        let tokens: Vec<&str> = trimmed.split(' ').collect();
        
        if tokens.len() < 2 {
            println!("ERR");
            continue;
        }
        
        let first = tokens[0];
        
        if first == "weekday" {
            if tokens.len() != 2 {
                println!("ERR");
                continue;
            }
            let date_str = tokens[1];
            match parse_date(date_str) {
                Some((y, m, d)) => {
                    match date_to_days(y, m, d) {
                        Some(days) => {
                            // Jan 1, 0001 was a Monday. Day 0 = Monday.
                            // 0=Mon, 1=Tue, ..., 6=Sun
                            let wd = (days % 7) as usize;
                            let names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
                            println!("{}", names[wd]);
                        }
                        None => println!("ERR"),
                    }
                }
                None => println!("ERR"),
            }
        } else {
            // Date operation: D op N or D1 - D2
            // First token must be a date
            let (y1, m1, d1) = match parse_date(first) {
                Some(v) => v,
                None => { println!("ERR"); continue; }
            };
            
            if tokens.len() != 3 {
                println!("ERR");
                continue;
            }
            
            let op = tokens[1];
            let second = tokens[2];
            
            if op == "+" {
                // D + N
                let n: i64 = match second.parse() {
                    Ok(v) => v,
                    Err(_) => { println!("ERR"); continue; }
                };
                
                match date_to_days(y1, m1, d1) {
                    Some(base_days) => {
                        let new_days = base_days + n;
                        match days_to_date(new_days) {
                            Some((ny, nm, nd)) => {
                                println!("{:04}-{:02}-{:02}", ny, nm, nd);
                            }
                            None => println!("ERR"),
                        }
                    }
                    None => println!("ERR"),
                }
            } else if op == "-" {
                // D1 - D2
                let (y2, m2, d2) = match parse_date(second) {
                    Some(v) => v,
                    None => { println!("ERR"); continue; }
                };
                
                let days1 = match date_to_days(y1, m1, d1) {
                    Some(v) => v,
                    None => { println!("ERR"); continue; }
                };
                let days2 = match date_to_days(y2, m2, d2) {
                    Some(v) => v,
                    None => { println!("ERR"); continue; }
                };
                
                println!("{}", days1 - days2);
            } else {
                println!("ERR");
            }
        }
    }
}
