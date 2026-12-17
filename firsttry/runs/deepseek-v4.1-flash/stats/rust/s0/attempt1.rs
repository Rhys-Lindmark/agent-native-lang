use std::io::{self, Read};

fn gcd(a: i128, b: i128) -> i128 {
    let (mut a, mut b) = (a.abs(), b.abs());
    while b != 0 {
        let t = b;
        b = a % b;
        a = t;
    }
    a
}

fn parse_line(line: &str) -> Option<i64> {
    let bytes = line.as_bytes();
    if bytes.is_empty() {
        return None;
    }
    let mut i = 0;
    let neg = if bytes[0] == b'-' {
        i = 1;
        if bytes.len() == 1 {
            return None;
        }
        true
    } else {
        false
    };
    // must be all digits from i
    for &b in &bytes[i..] {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    // parse value, check range
    let digits = &line[i..];
    // strip leading zeros for overflow check but keep value
    let trimmed = digits.trim_start_matches('0');
    let trimmed = if trimmed.is_empty() { "0" } else { trimmed };
    if trimmed.len() > 10 {
        return None;
    }
    let val: i128 = match trimmed.parse::<i128>() {
        Ok(v) => v,
        Err(_) => return None,
    };
    let val = if neg { -val } else { val };
    if val < -1_000_000_000 || val > 1_000_000_000 {
        return None;
    }
    Some(val as i64)
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split into lines, handling trailing newline properly.
    // We need to count lines as they appear. A trailing newline means
    // the last line ended; there's no extra empty line after it.
    let mut lines: Vec<&str> = Vec::new();
    if input.is_empty() {
        // no lines at all
    } else {
        let bytes = input.as_bytes();
        let mut start = 0;
        for (idx, &b) in bytes.iter().enumerate() {
            if b == b'\n' {
                let mut end = idx;
                // handle \r\n
                if end > start && bytes[end - 1] == b'\r' {
                    end -= 1;
                }
                lines.push(&input[start..end]);
                start = idx + 1;
            }
        }
        if start < bytes.len() {
            let mut end = bytes.len();
            if end > start && bytes[end - 1] == b'\r' {
                end -= 1;
            }
            lines.push(&input[start..end]);
        }
    }

    let mut values: Vec<i64> = Vec::new();

    for (idx, line) in lines.iter().enumerate() {
        if line.is_empty() {
            continue;
        }
        match parse_line(line) {
            Some(v) => values.push(v),
            None => {
                println!("ERR {}", idx + 1);
                return;
            }
        }
    }

    if values.is_empty() {
        println!("EMPTY");
        return;
    }

    let sum: i128 = values.iter().map(|&v| v as i128).sum();
    let min = *values.iter().min().unwrap();
    let max = *values.iter().max().unwrap();

    let mut sorted = values.clone();
    sorted.sort();
    let count = sorted.len();
    let median = sorted[(count - 1) / 2];

    let n = count as i128;
    let mut p = sum;
    let mut q = n;
    let g = gcd(p, q);
    if g != 0 {
        p /= g;
        q /= g;
    }
    // normalize sign: q >= 1
    if q < 0 {
        p = -p;
        q = -q;
    }

    println!("sum {}", sum);
    println!("min {} max {}", min, max);
    println!("median {}", median);
    println!("mean {}/{}", p, q);
}
