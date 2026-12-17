use std::io::{self, Read};

fn parse_line(line: &str) -> Option<i64> {
    let bytes = line.as_bytes();
    if bytes.is_empty() {
        return None; // empty line, skip
    }
    let mut start = 0;
    let mut neg = false;
    if bytes[0] == b'-' {
        neg = true;
        start = 1;
    }
    if start >= bytes.len() {
        return Some(i64::MIN); // sentinel for invalid; we'll use Option differently
    }
    for &b in &bytes[start..] {
        if b < b'0' || b > b'9' {
            return Some(i64::MIN); // invalid
        }
    }
    // parse with overflow check
    let mut val: i64 = 0;
    for &b in &bytes[start..] {
        let d = (b - b'0') as i64;
        val = match val.checked_mul(10).and_then(|v| v.checked_add(d)) {
            Some(v) => v,
            None => return Some(i64::MIN), // invalid (overflow)
        };
    }
    if neg {
        val = -val;
    }
    if val < -1_000_000_000 || val > 1_000_000_000 {
        return Some(i64::MIN); // invalid range
    }
    Some(val)
}

fn gcd(a: i64, b: i64) -> i64 {
    let (mut a, mut b) = (a.abs(), b.abs());
    while b != 0 {
        let t = a % b;
        a = b;
        b = t;
    }
    a
}

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        // shouldn't happen; exit 0 anyway
        return;
    }

    // Split into lines: handle last line without newline
    let mut lines: Vec<&str> = Vec::new();
    if !input.is_empty() {
        let mut start = 0;
        let bytes = input.as_bytes();
        for i in 0..bytes.len() {
            if bytes[i] == b'\n' {
                lines.push(&input[start..i]);
                start = i + 1;
            }
        }
        if start < bytes.len() {
            lines.push(&input[start..]);
        }
    }

    let mut nums: Vec<i64> = Vec::new();
    for (idx, line) in lines.iter().enumerate() {
        if line.is_empty() {
            continue;
        }
        match parse_line(line) {
            Some(v) if v != i64::MIN => nums.push(v),
            _ => {
                println!("ERR {}", idx + 1);
                return;
            }
        }
    }

    if nums.is_empty() {
        println!("EMPTY");
        return;
    }

    let mut sum: i64 = 0;
    let mut min = i64::MAX;
    let mut max = i64::MIN;
    for &v in &nums {
        sum += v;
        if v < min { min = v; }
        if v > max { max = v; }
    }

    let mut sorted = nums.clone();
    sorted.sort();
    let count = sorted.len();
    let median = sorted[(count - 1) / 2];

    let n = count as i64;
    let g = gcd(sum, n);
    let p = sum / g;
    let q = n / g;

    println!("sum {}", sum);
    println!("min {} max {}", min, max);
    println!("median {}", median);
    if q == 1 {
        println!("mean {}/1", p);
    } else {
        println!("mean {}/{}", p, q);
    }
}
