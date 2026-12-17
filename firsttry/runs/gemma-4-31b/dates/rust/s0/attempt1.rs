use std::io::{self, BufRead};

struct Date {
    year: i32,
    month: i32,
    day: i32,
}

impl Date {
    fn parse(s: &str) -> Result<Date, ()> {
        if s.len() != 10 { return Err(()); }
        let bytes = s.as_bytes();
        if bytes[4] != b'-' || bytes[7] != b'-' { return Err(()); }
        
        let year = s[0..4].parse::<i32>().map_err(|_| ())?;
        let month = s[5..7].parse::<i32>().map_err(|_| ())?;
        let day = s[8..10].parse::<i32>().map_err(|_| ())?;
        
        if year < 1 || year > 9999 || month < 1 || month > 12 || day < 1 {
            return Err(());
        }

        let days_in_month = match month {
            1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
            4 | 6 | 9 | 11 => 30,
            2 => if Date::is_leap(year) { 29 } else { 28 },
            _ => return Err(()),
        };

        if day > days_in_month { return Err(()); }
        Ok(Date { year, month, day })
    }

    fn is_leap(y: i32) -> bool {
        (y % 4 == 0 && y % 100 != 0) || (y % 400 == 0)
    }

    // Convert date to absolute day number from 0001-01-01
    fn to_abs_days(&self) -> i64 {
        let y = self.year as i64 - 1;
        let m = self.month as i64;
        let d = self.day as i64;
        
        // Gregorian calculation: days since 0000-03-01
        // We adjust the year and month so that March is the first month of the year
        // and February is the last month of the previous year.
        let year_adj = if m <= 2 { y - 1 } else { y };
        let month_adj = if m <= 2 { m + 12 } else { m };
        
        let days = (year_adj * 365) 
                 + (year_adj / 4) 
                 - (year_adj / 100) 
                 + (year_adj / 400) 
                 + ((month_adj * 306 + 5) / 10) // Simplified month offset
                 - 122 // Offset to align with 0001-01-01
                 + d;
        
        // The formula above is a variant of the Julian Day calculation.
        // Let's use a more robust manual sum for clarity and accuracy.
        let mut total = 0i64;
        total += (self.year as i64 - 1) * 365;
        total += (self.year as i64 - 1) / 4;
        total -= (self.year as i64 - 1) / 100;
        total += (self.year as i64 - 1) / 400;
        
        let month_days = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
        for m_idx in 1..self.month as usize {
            total += month_days[m_idx] as i64;
        }
        if self.month > 2 && Date::is_leap(self.year) {
            total += 1;
        }
        total += (self.day - 1) as i64;
        total
    }

    fn from_abs_days(mut days: i64) -> Result<Date, ()> {
        if days < 0 { return Err(()); }
        
        // Approximate year
        let mut y = (days / 365) as i32;
        // Refine year based on leap rules
        while Date::calculate_abs_days_for_year(y + 1) <= days {
            y += 1;
        }
        while y > 0 && Date::calculate_abs_days_for_year(y) > days {
            y -= 1;
        }
        
        if y < 1 || y > 9999 { return Err(()); }
        
        let day_of_year = (days - Date::calculate_abs_days_for_year(y)) as i32 + 1;
        let month_days = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
        let mut m = 1;
        let mut current_day_sum = 0;
        
        while m <= 12 {
            let limit = if m == 2 && Date::is_leap(y) { 29 } else { month_days[m] };
            if day_of_year <= current_day_sum + limit {
                break;
            }
            current_day_sum += limit;
            m += 1;
        }
        
        if m > 12 { return Err(()); }
        
        let d = day_of_year - current_day_sum;
        Ok(Date { year: y, month: m, day: d })
    }

    fn calculate_abs_days_for_year(y: i32) -> i64 {
        let y64 = y as i64 - 1;
        y64 * 365 + y64 / 4 - y64 / 100 + y64 / 400
    }
}

fn main() {
    let stdin = io::stdin();
    let reader = stdin.lock();
    
    for line in reader.lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() { continue; }

        let parts: Vec<&str> = trimmed.split_whitespace().collect();
        
        let result = match parts.as_slice() {
            ["weekday", d_str] => {
                match Date::parse(d_str) {
                    Ok(d) => {
                        let abs = d.to_abs_days();
                        // 0001-01-01 was a Monday
                        let days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
                        let idx = (abs % 7) as usize;
                        format!("{}", days[idx]).into()
                    },
                    _ => "ERR".to_string(),
                }
            },
            [d_str, "+", n_str] => {
                match (Date::parse(d_str), n_str.parse::<i64>()) {
                    (Ok(d), Ok(n)) => {
                        let abs = d.to_abs_days() + n;
                        match Date::from_abs_days(abs) {
                            Ok(res) => format!("{:04}-{:02}-{:02}", res.year, res.month, res.day).into(),
                            _ => "ERR".to_string(),
                        }
                    },
                    _ => "ERR".to_string(),
                }
            },
            [d1_str, "-", d2_str] => {
                match (Date::parse(d1_str), Date::parse(d2_str)) {
                    (Ok(d1), Ok(d2)) => {
                        (d1.to_abs_days() - d2.to_abs_days()).to_string(),
                    },
                    _ => "ERR".to_string(),
                }
            },
            _ => "ERR".to_string(),
        };
        
        println!("{}", result);
    }
}
