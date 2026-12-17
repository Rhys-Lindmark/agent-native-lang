use std::io::{self, BufRead};

const DAYS_IN_MONTH: [i32; 12] = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
const WEEKDAYS: [&str; 7] = [
    "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday",
];

struct Date {
    year: i32,
    month: i32,
    day: i32,
}

impl Date {
    fn parse(s: &str) -> Option<Self> {
        if s.len() != 10 || s.as_bytes()[4] != b'-' || s.as_bytes()[7] != b'-' {
            return None;
        }
        let y = s[0..4].parse::<i32>().ok()?;
        let m = s[5..7].parse::<i32>().ok()?;
        let d = s[8..10].parse::<i32>().ok()?;

        if y < 1 || y > 9999 || m < 1 || m > 12 || d < 1 {
            return None;
        }

        let mut days_in_m = DAYS_IN_MONTH[(m - 1) as usize];
        if m == 2 && Date::is_leap(y) {
            days_in_m = 29;
        }

        if d > days_in_m {
            return None;
        }

        Some(Date { year: y, month: m, day: d })
    }

    fn is_leap(y: i32) -> bool {
        (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0)
    }

    // Convert date to absolute days since 0001-01-01
    fn to_absolute_days(&self) -> i64 {
        let y = self.year as i64 - 1;
        let mut days = y * 365 + y / 4 - y / 100 + y / 400;
        for i in 0..(self.month - 1) as usize {
            days += DAYS_IN_MONTH[i] as i64;
        }
        if self.month > 2 && Date::is_leap(self.year) {
            days += 1;
        }
        days + (self.day - 1) as i64
    }

    fn from_absolute_days(abs_days: i64) -> Option<Self> {
        if abs_days < 0 {
            return None;
        }

        // Estimate year
        let mut y = (abs_days / 365) as i32 + 1;
        // Adjust estimate for leap years
        let mut current_abs = Date { year: y, month: 1, day: 1 }.to_absolute_days();
        
        while current_abs <= abs_days {
            y += 1;
            current_abs = Date { year: y, month: 1, day: 1 }.to_absolute_days();
        }
        y -= 1;
        let mut remaining_days = (abs_days - Date { year: y, month: 1, day: 1 }.to_absolute_days()) as i32;
        
        let mut m = 1;
        loop {
            let dim = if m == 2 && Date::is_leap(y) { 29 } else { DAYS_IN_MONTH[(m - 1) as usize] };
            if remaining_days < dim {
                break;
            }
            remaining_days -= dim;
            m += 1;
            if m > 12 { return None; }
        }
        
        let d = remaining_days + 1;
        if y < 1 || y > 9999 { return None; }
        Some(Date { year: y, month: m, day: d })
    }

    fn format(&self) -> String {
        format!("{:04}-{:02}-{:02}", self.year, self.month, self.day)
    }
}

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let parts: Vec<&str> = trimmed.split(' ').collect();
        let mut error = false;

        if parts.len() == 3 {
            if parts[1] == "+" {
                if let Some(d1) = Date::parse(parts[0]) {
                    if let Ok(n) = parts[2].parse::<i64>() {
                        let abs = d1.to_absolute_days() + n;
                        if let Some(res) = Date::from_absolute_days(abs) {
                            println!("{}", res.format());
                        } else {
                            error = true;
                        }
                    } else { error = true; }
                } else { error = true; }
            } else if parts[1] == "-" {
                if let (Some(d1), Some(d2)) = (Date::parse(parts[0]), Date::parse(parts[2])) {
                    println!("{}", d1.to_absolute_days() - d2.to_absolute_days());
                } else { error = true; }
            } else {
                error = true;
            }
        } else if parts.len() == 2 && parts[0] == "weekday" {
            if let Some(d) = Date::parse(parts[1]) {
                // 0001-01-01 was a Monday. 
                // (abs_days + 1) % 7: 0=Sun, 1=Mon...
                let abs = d.to_absolute_days();
                let wd = (abs + 1) % 7;
                println!("{}", WEEKDAYS[wd as usize]);
            } else {
                error = true;
            }
        } else {
            error = true;
        }

        if error {
            println!("ERR");
        }
    }
}

