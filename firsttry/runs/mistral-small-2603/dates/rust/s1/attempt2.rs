use std::io::{self, BufRead};

fn is_leap_year(year: i32) -> bool {
    (year % 4 == 0 && year % 100 != 0) || year % 400 == 0
}

fn days_in_month(year: i32, month: u32) -> u32 {
    match month {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => {
            if is_leap_year(year) {
                29
            } else {
                28
            }
        }
        _ => 0,
    }
}

fn parse_date(s: &str) -> Option<(i32, u32, u32)> {
    let parts: Vec<&str> = s.split('-').collect();
    if parts.len() != 3 {
        return None;
    }
    let year = parts[0].parse::<i32>().ok()?;
    let month = parts[1].parse::<u32>().ok()?;
    let day = parts[2].parse::<u32>().ok()?;
    if year < 1 || year > 9999 || month < 1 || month > 12 || day < 1 || day > days_in_month(year, month) as u32 {
        None
    } else {
        Some((year, month, day))
    }
}

fn date_to_days(year: i32, month: u32, day: u32) -> i64 {
    let mut days = 0;
    for y in 1..year {
        days += if is_leap_year(y) { 366 } else { 365 };
    }
    for m in 1..month {
        days += days_in_month(year, m) as i64;
    }
    days + day as i64 - 1
}

fn days_to_date(mut days: i64) -> Option<(i32, u32, u32)> {
    if days < 0 {
        return None;
    }
    let mut year = 1;
    loop {
        let days_in_year = if is_leap_year(year) { 366 } else { 365 };
        if days < days_in_year {
            break;
        }
        days -= days_in_year;
        year += 1;
        if year > 9999 {
            return None;
        }
    }
    let mut month = 1;
    loop {
        let dim = days_in_month(year, month) as i64;
        if days < dim {
            break;
        }
        days -= dim;
        month += 1;
    }
    let day = days + 1;
    if day < 1 || day > days_in_month(year, month) as i64 {
        None
    } else {
        Some((year, month, day as u32))
    }
}

fn format_date(year: i32, month: u32, day: u32) -> String {
    format!("{:04}-{:02}-{:02}", year, month, day)
}

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() {
            continue;
        }
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.len() == 3 {
            if let Ok(n) = parts[2].parse::<i64>() {
                if let Some((year, month, day)) = parse_date(parts[0]) {
                    if parts[1] == "+" {
                        if let Some((y, m, d)) = days_to_date(date_to_days(year, month, day) + n) {
                            if y >= 1 && y <= 9999 {
                                println!("{}", format_date(y, m, d));
                                continue;
                            }
                        }
                    }
                }
            } else if let Some((y2, m2, d2)) = parse_date(parts[2]) {
                if let Some((y1, m1, d1)) = parse_date(parts[0]) {
                    if parts[1] == "-" {
                        let days1 = date_to_days(y1, m1, d1);
                        let days2 = date_to_days(y2, m2, d2);
                        if let Some(diff) = days1.checked_sub(days2) {
                            if diff >= -10_000_000 && diff <= 10_000_000 {
                                println!("{}", diff);
                                continue;
                            }
                        }
                    }
                }
            }
        } else if parts.len() == 2 && parts[0] == "weekday" {
            if let Some((year, month, day)) = parse_date(parts[1]) {
                let days = date_to_days(year, month, day);
                let weekday = (days + 1) % 7;
                let weekday_name = match weekday {
                    0 => "Monday",
                    1 => "Tuesday",
                    2 => "Wednesday",
                    3 => "Thursday",
                    4 => "Friday",
                    5 => "Saturday",
                    6 => "Sunday",
                    _ => unreachable!(),
                };
                println!("{}", weekday_name);
                continue;
            }
        }
        println!("ERR");
    }
}
