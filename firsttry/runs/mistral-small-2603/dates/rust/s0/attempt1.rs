use std::io::{self, BufRead};

fn is_leap_year(year: i32) -> bool {
    if year % 4 != 0 {
        false
    } else if year % 100 != 0 {
        true
    } else {
        year % 400 == 0
    }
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
    if s.len() != 10 || s.chars().nth(4) != Some('-') || s.chars().nth(7) != Some('-') {
        return None;
    }

    let year = s[0..4].parse::<i32>().ok()?;
    let month = s[5..7].parse::<u32>().ok()?;
    let day = s[8..10].parse::<u32>().ok()?;

    if year < 1 || year > 9999 || month < 1 || month > 12 || day < 1 || day > days_in_month(year, month) {
        None
    } else {
        Some((year, month, day))
    }
}

fn format_date(year: i32, month: u32, day: u32) -> String {
    format!("{:04}-{:02}-{:02}", year, month, day)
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
        if days < days_in_year as i64 {
            break;
        }
        days -= days_in_year as i64;
        year += 1;
        if year > 9999 {
            return None;
        }
    }

    let mut month = 1;
    loop {
        let days_in_m = days_in_month(year, month) as i64;
        if days < days_in_m {
            break;
        }
        days -= days_in_m;
        month += 1;
    }

    let day = days as u32 + 1;
    Some((year, month, day))
}

fn weekday_name(days: i64) -> &'static str {
    match days % 7 {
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
    for line in stdin.lock().lines() {
        let line = line.unwrap().trim().to_string();
        if line.is_empty() {
            continue;
        }

        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            println!("ERR");
            continue;
        }

        match parts[0] {
            "weekday" => {
                if parts.len() != 2 {
                    println!("ERR");
                    continue;
                }
                if let Some((year, month, day)) = parse_date(parts[1]) {
                    let days = date_to_days(year, month, day);
                    println!("{}", weekday_name(days));
                } else {
                    println!("ERR");
                }
            }
            op @ ("+" | "-") => {
                if parts.len() != 3 || op == "-" && parts[1] != "-" {
                    println!("ERR");
                    continue;
                }

                if op == "+" {
                    if let Ok(n) = parts[2].parse::<i64>() {
                        if let Some((year, month, day)) = parse_date(parts[1]) {
                            let days = date_to_days(year, month, day);
                            if let Some((new_year, new_month, new_day)) = days_to_date(days + n) {
                                println!("{}", format_date(new_year, new_month, new_day));
                            } else {
                                println!("ERR");
                            }
                        } else {
                            println!("ERR");
                        }
                    } else {
                        println!("ERR");
                    }
                } else {
                    if let (Some((y1, m1, d1)), Some((y2, m2, d2))) = (parse_date(parts[1]), parse_date(parts[2])) {
                        let days1 = date_to_days(y1, m1, d1);
                        let days2 = date_to_days(y2, m2, d2);
                        println!("{}", days1 - days2);
                    } else {
                        println!("ERR");
                    }
                }
            }
            _ => println!("ERR"),
        }
    }
}
