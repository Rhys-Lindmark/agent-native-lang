use std::io::{self, BufRead};

fn to_roman(mut num: u32) -> Option<String> {
    if num < 1 || num > 3999 {
        return None;
    }

    let values = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1];
    let symbols = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"];

    let mut result = String::new();
    for (i, &value) in values.iter().enumerate() {
        while num >= value {
            num -= value;
            result.push_str(symbols[i]);
        }
    }
    Some(result)
}

fn from_roman(s: &str) -> Option<u32> {
    let roman_map: std::collections::HashMap<char, u32> = [
        ('I', 1),
        ('V', 5),
        ('X', 10),
        ('L', 50),
        ('C', 100),
        ('D', 500),
        ('M', 1000),
    ]
    .iter()
    .cloned()
    .collect();

    let mut total = 0;
    let mut prev_value = 0;

    for c in s.chars().rev() {
        if let Some(&value) = roman_map.get(&c) {
            if value < prev_value {
                total -= value;
            } else {
                total += value;
            }
            prev_value = value;
        } else {
            return None;
        }
    }

    // Validate the numeral is in canonical form
    if let Some(roman) = to_roman(total) {
        if roman != s {
            return None;
        }
    } else {
        return None;
    }

    Some(total)
}

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(line) => line,
            Err(_) => continue,
        };

        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }

        match parts[0] {
            "toroman" => {
                if parts.len() != 2 {
                    println!("ERR");
                    continue;
                }
                if let Ok(num) = parts[1].parse::<u32>() {
                    if let Some(roman) = to_roman(num) {
                        println!("{}", roman);
                    } else {
                        println!("ERR");
                    }
                } else {
                    println!("ERR");
                }
            }
            "fromroman" => {
                if parts.len() != 2 {
                    println!("ERR");
                    continue;
                }
                if let Some(num) = from_roman(parts[1]) {
                    println!("{}", num);
                } else {
                    println!("ERR");
                }
            }
            "add" => {
                if parts.len() != 3 {
                    println!("ERR");
                    continue;
                }
                if let (Some(num1), Some(num2)) = (from_roman(parts[1]), from_roman(parts[2])) {
                    if let Some(sum) = to_roman(num1 + num2) {
                        println!("{}", sum);
                    } else {
                        println!("ERR");
                    }
                } else {
                    println!("ERR");
                }
            }
            _ => println!("ERR"),
        }
    }
}
