use std::io::{self, BufRead};

fn is_leap(year: i64) -> bool {
    (year % 4 == 0 && year % 100 != 0) || (year % 400 == 0)
}

fn days_in_month(year: i64, month: i64) -> i64 {
    match month {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => if is_leap(year) { 29 } else { 28 },
        _ => -1,
    }
}

// Convert date to days since 0001-01-01 (which is day 0)
fn date_to_days(year: i64, month: i64, day: i64) -> Option<i64> {
    if year < 1 || year > 9999 {
        return None;
    }
    if month < 1 || month > 12 {
        return None;
    }
    let dim = days_in_month(year, month);
    if dim < 0 {
        return None;
    }
    if day < 1 || day > dim {
        return None;
    }

    // Days from years 1 to year-1
    let y = year - 1;
    let mut total_days = y * 365 + y / 4 - y / 100 + y / 400;

    // Add days for months before current month in current year
    for m in 1..month {
        total_days += days_in_month(year, m);
    }

    // Add the day itself (day 1 means 0 extra days after start of month)
    total_days += day - 1;

    Some(total_days)
}

// Convert days since 0001-01-01 back to date
fn days_to_date(days: i64) -> Option<(i64, i64, i64)> {
    if days < 0 {
        return None;
    }

    // Estimate year
    let mut year = 1i64;
    let mut remaining = days;

    // Binary search or iterative approach for year
    // Max year is 9999, so we can iterate but that's slow. Use approximation.
    // Average days per year ~ 365.2425
    let approx_year = (remaining as f64 / 365.2425) as i64 + 1;
    if approx_year > 1 {
        year = approx_year;
        if year > 9999 {
            year = 9999;
        }
    }

    // Adjust year down if too high
    loop {
        let y = year - 1;
        let days_before_year = y * 365 + y / 4 - y / 100 + y / 400;
        if days_before_year <= remaining {
            break;
        }
        year -= 1;
        if year < 1 {
            return None;
        }
    }

    // Adjust year up if too low
    loop {
        let y = year;
        let days_up_to_end_of_year = y * 365 + y / 4 - y / 100 + y / 400;
        if days_up_to_end_of_year > remaining {
            break;
        }
        year += 1;
        if year > 9999 {
            return None;
        }
    }

    let y = year - 1;
    let days_before_year = y * 365 + y / 4 - y / 100 + y / 400;
    let mut day_in_year = remaining - days_before_year; // 0-based day within the year

    let mut month = 1i64;
    while month <= 12 {
        let dim = days_in_month(year, month);
        if day_in_year < dim {
            break;
        }
        day_in_year -= dim;
        month += 1;
    }

    if month > 12 {
        return None;
    }

    let day = day_in_year + 1;

    if year < 1 || year > 9999 {
        return None;
    }

    Some((year, month, day))
}

fn parse_date(s: &str) -> Option<(i64, i64, i64)> {
    let parts: Vec<&str> = s.split('-').collect();
    if parts.len() != 3 {
        return None;
    }
    let year_str = parts[0];
    let month_str = parts[1];
    let day_str = parts[2];

    if year_str.len() != 4 || month_str.len() != 2 || day_str.len() != 2 {
        return None;
    }

    let year: i64 = year_str.parse().ok()?;
    let month: i64 = month_str.parse().ok()?;
    let day: i64 = day_str.parse().ok()?;

    Some((year, month, day))
}

fn format_date(year: i64, month: i64, day: i64) -> String {
    format!("{:04}-{:02}-{:02}", year, month, day)
}

fn weekday_name(days_since_epoch: i64) -> &'static str {
    // 0001-01-01 was a Monday (proleptic Gregorian calendar convention)
    // Actually, let me verify: In proleptic Gregorian, January 1, 1 AD was a Monday? 
    // Let's check with known date: 2024-01-01 is Monday.
    // We need to figure out what day of week corresponds to our epoch.
    
    // Known: 2024-01-01 is Monday.
    // Let's compute days from 0001-01-01 to 2024-01-01
    // If that gives us N, then N mod 7 should correspond to Monday.
    
    // Let's just use a reference: 0001-01-01 in proleptic Gregorian is a Monday.
    // This is the standard convention used in many implementations.
    // Actually, I recall that in the proleptic Gregorian calendar, January 1, 1 AD is considered a Monday by some conventions, 
    // but let me double-check with the example: weekday 2024-01-01 should be Monday.
    
    // Let me compute days from 0001-01-01 to 2024-01-01:
    // Year 1 to 2023 complete years.
    // y = 2023
    // days = 2023*365 + 2023/4 - 2023/100 + 2023/400
    // = 738395 + 505 - 20 + 5 = 738885
    // So 2024-01-01 is day 738885 (0-indexed from 0001-01-01=0)
    // 738885 mod 7 = ?
    // 738885 / 7 = 105555 exactly? 7*105555 = 738885. Yes!
    // So 738885 mod 7 = 0. And 2024-01-01 is Monday.
    // Therefore day 0 (0001-01-01) is also Monday.
    
    let dow = days_since_epoch % 7;
    match dow {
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

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => {
                println!("ERR");
                continue;
            }
        };

        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let tokens: Vec<&str> = trimmed.split(' ').collect();

        if tokens.len() < 2 {
            println!("ERR");
            continue;
        }

        // Check for weekday query
        if tokens[0] == "weekday" {
            if tokens.len() != 2 {
                println!("ERR");
                continue;
            }
            let date_str = tokens[1];
            let (y, m, d) = match parse_date(date_str) {
                Some(t) => t,
                None => {
                    println!("ERR");
                    continue;
                }
            };
            let days = match date_to_days(y, m, d) {
                Some(d) => d,
                None => {
                    println!("ERR");
                    continue;
                }
            };
            println!("{}", weekday_name(days));
            continue;
        }

        // For D + N or D1 - D2, we expect at least 3 tokens
        if tokens.len() != 3 {
            println!("ERR");
            continue;
        }

        let first_token = tokens[0];
        let op = tokens[1];
        let second_token = tokens[2];

        if op == "+" {
            // D + N
            let (y, m, d) = match parse_date(first_token) {
                Some(t) => t,
                None => {
                    println!("ERR");
                    continue;
                }
            };
            let n: i64 = match second_token.parse() {
                Ok(v) => v,
                Err(_) => {
                    println!("ERR");
                    continue;
                }
            };
            let base_days = match date_to_days(y, m, d) {
                Some(dd) => dd,
                None => {
                    println!("ERR");
                    continue;
                }
            };
            let result_days = base_days + n;
            if result_days < 0 {
                println!("ERR");
                continue;
            }
            let (ry, rm, rd) = match days_to_date(result_days) {
                Some(t) => t,
                None => {
                    println!("ERR");
                    continue;
                }
            };
            if ry < 1 || ry > 9999 {
                println!("ERR");
                continue;
            }
            println!("{}", format_date(ry, rm, rd));
        } else if op == "-" {
            // D1 - D2
            let (y1, m1, d1) = match parse_date(first_token) {
                Some(t) => t,
                None => {
                    println!("ERR");
                    continue;
                }
            };
            let (y2, m2, d2) = match parse_date(second_token) {
                Some(t) => t,
                None => {
                    println!("ERR");
                    continue;
                }
            };
            let days1 = match date_to_days(y1, m1, d1) {
                Some(dd) => dd,
                None => {
                    println!("ERR");
                    continue;
                }
            };
            let days2 = match date_to_days(y2, m2, d2) {
                Some(dd) => dd,
                None => {
                    println!("ERR");
                    continue;
                }
            };
            println!("{}", days1 - days2);
        } else {
            println!("ERR");
        }
    }
}
