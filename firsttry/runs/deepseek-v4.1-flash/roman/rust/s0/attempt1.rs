use std::io::{self, Read};

fn val(c: char) -> i32 {
    match c {
        'I' => 1,
        'V' => 5,
        'X' => 10,
        'L' => 50,
        'C' => 100,
        'D' => 500,
        'M' => 1000,
        _ => 0,
    }
}

fn to_roman(n: i32) -> String {
    let mut n = n;
    let mut s = String::new();
    let table = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    ];
    for (v, sym) in table.iter() {
        while n >= *v {
            s.push_str(sym);
            n -= *v;
        }
    }
    s
}

fn parse_roman(s: &str) -> Option<i32> {
    if s.is_empty() {
        return None;
    }
    let mut total = 0;
    let mut prev = 0;
    for c in s.chars() {
        let v = val(c);
        if v == 0 {
            return None;
        }
        if v > prev {
            total += v - 2 * prev;
        } else {
            total += v;
        }
        prev = v;
    }
    if total < 1 || total > 3999 {
        return None;
    }
    // verify canonical
    if to_roman(total) != s {
        return None;
    }
    Some(total)
}

fn parse_int(s: &str) -> Option<i32> {
    if s.is_empty() {
        return None;
    }
    if s.len() > 1 && s.starts_with('0') {
        return None;
    }
    for c in s.chars() {
        if !c.is_ascii_digit() {
            return None;
        }
    }
    let n: i32 = s.parse().unwrap_or(-1);
    if n < 1 || n > 3999 {
        return None;
    }
    Some(n)
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();
    for line in input.lines() {
        if line.trim().is_empty() {
            continue;
        }
        let parts: Vec<&str> = line.split(' ').collect();
        let res = handle(&parts);
        out.push_str(&res);
        out.push('\n');
    }
    print!("{}", out);
}

fn handle(parts: &[&str]) -> String {
    match parts[0] {
        "toroman" => {
            if parts.len() != 2 {
                return "ERR".to_string();
            }
            match parse_int(parts[1]) {
                Some(n) => to_roman(n),
                None => "ERR".to_string(),
            }
        }
        "fromroman" => {
            if parts.len() != 2 {
                return "ERR".to_string();
            }
            match parse_roman(parts[1]) {
                Some(n) => n.to_string(),
                None => "ERR".to_string(),
            }
        }
        "add" => {
            if parts.len() != 3 {
                return "ERR".to_string();
            }
            let a = parse_roman(parts[1]);
            let b = parse_roman(parts[2]);
            match (a, b) {
                (Some(x), Some(y)) => {
                    let s = x + y;
                    if s > 3999 {
                        "ERR".to_string()
                    } else {
                        to_roman(s)
                    }
                }
                _ => "ERR".to_string(),
            }
        }
        _ => "ERR".to_string(),
    }
}
