use std::io::{self, Read};

fn add_limbs(a: &mut Vec<u64>, b: &[u64]) {
    let mut carry = 0u64;
    let n = a.len().max(b.len());
    a.resize(n, 0);
    for i in 0..n {
        let av = a[i] as u128;
        let bv = if i < b.len() { b[i] as u128 } else { 0 };
        let s = av + bv + carry as u128;
        a[i] = (s & 0xFFFF_FFFF_FFFF_FFFF) as u64;
        carry = (s >> 64) as u64;
    }
    if carry != 0 {
        a.push(carry);
    }
}

fn sub_limbs(a: &mut Vec<u64>, b: &[u64]) {
    let mut borrow = 0i128;
    for i in 0..a.len() {
        let av = a[i] as i128;
        let bv = if i < b.len() { b[i] as i128 } else { 0 };
        let mut d = av - bv - borrow;
        if d < 0 {
            d += 1i128 << 64;
            borrow = 1;
        } else {
            borrow = 0;
        }
        a[i] = d as u64;
    }
    while a.len() > 1 && *a.last().unwrap() == 0 {
        a.pop();
    }
}

fn cmp_limbs(a: &[u64], b: &[u64]) -> std::cmp::Ordering {
    if a.len() != b.len() {
        return a.len().cmp(&b.len());
    }
    for i in (0..a.len()).rev() {
        if a[i] != b[i] {
            return a[i].cmp(&b[i]);
        }
    }
    std::cmp::Ordering::Equal
}

fn to_limbs(mut x: u128) -> Vec<u64> {
    let mut v = Vec::new();
    if x == 0 {
        return vec![0];
    }
    while x > 0 {
        v.push((x & 0xFFFF_FFFF_FFFF_FFFF) as u64);
        x >>= 64;
    }
    v
}

fn parse_int(s: &str) -> (bool, Vec<u64>) {
    let s = s.trim();
    let (neg, digits) = if let Some(rest) = s.strip_prefix('-') {
        (true, rest)
    } else if let Some(rest) = s.strip_prefix('+') {
        (false, rest)
    } else {
        (false, s)
    };
    let mut v: u128 = 0;
    for c in digits.chars() {
        v = v * 10 + (c as u128 - '0' as u128);
    }
    (neg && v != 0, to_limbs(v))
}

fn add_signed(sum_neg: &mut bool, sum: &mut Vec<u64>, x_neg: bool, x: &[u64]) {
    if *sum_neg == x_neg {
        add_limbs(sum, x);
    } else {
        match cmp_limbs(sum, x) {
            std::cmp::Ordering::Equal => {
                *sum = vec![0];
                *sum_neg = false;
            }
            std::cmp::Ordering::Greater => {
                sub_limbs(sum, x);
            }
            std::cmp::Ordering::Less => {
                let mut tmp = x.to_vec();
                sub_limbs(&mut tmp, sum);
                *sum = tmp;
                *sum_neg = x_neg;
            }
        }
    }
    if *sum == [0u64] {
        *sum_neg = false;
    }
}

fn print_signed(neg: bool, limbs: &[u64]) {
    if limbs == [0u64] {
        print!("0");
        return;
    }
    if neg {
        print!("-");
    }
    let mut s = String::new();
    let mut tmp = limbs.to_vec();
    while !(tmp.len() == 1 && tmp[0] == 0) {
        let mut rem: u128 = 0;
        for i in (0..tmp.len()).rev() {
            let cur = (rem << 64) | (tmp[i] as u128);
            tmp[i] = (cur / 10) as u64;
            rem = cur % 10;
        }
        s.push((b'0' + rem as u8) as char);
        while tmp.len() > 1 && *tmp.last().unwrap() == 0 {
            tmp.pop();
        }
    }
    let rev: String = s.chars().rev().collect();
    print!("{}", rev);
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut sum_neg = false;
    let mut sum: Vec<u64> = vec![0];

    let mut max_neg = false;
    let mut max_val: Vec<u64> = vec![0];

    for line in input.lines() {
        let t = line.trim();
        if t.is_empty() {
            continue;
        }
        let (x_neg, x) = parse_int(t);

        add_signed(&mut sum_neg, &mut sum, x_neg, &x);

        // update max prefix sum
        if sum_neg {
            // negative, cannot beat non-negative max
        } else {
            match cmp_limbs(&sum, &max_val) {
                std::cmp::Ordering::Greater => {
                    max_val = sum.clone();
                    max_neg = false;
                }
                _ => {}
            }
        }
    }

    print_signed(sum_neg, &sum);
    println!();
    print_signed(max_neg, &max_val);
    println!();
}
