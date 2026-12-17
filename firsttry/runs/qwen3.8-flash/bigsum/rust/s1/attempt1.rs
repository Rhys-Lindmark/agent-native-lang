use std::io::{self, BufRead};

/// Arbitrary precision integer stored as sign + magnitude (Vec<u32> little-endian base 1e9).
#[derive(Clone)]
struct BigInt {
    negative: bool,
    digits: Vec<u32>, // least significant first, each < 1_000_000_000
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self {
        BigInt { negative: false, digits: vec![] }
    }

    fn from_i128(mut v: i128) -> Self {
        let neg = v < 0;
        if neg {
            // handle i128::MIN carefully
            v = -v;
        }
        let mut digits = Vec::new();
        while v > 0 {
            digits.push((v % BASE as i128) as u32);
            v /= BASE as i128;
        }
        BigInt { negative: neg && !digits.is_empty(), digits }
    }

    fn is_zero(&self) -> bool {
        self.digits.is_empty()
    }

    /// Remove leading zeros from digits vector.
    fn normalize(&mut self) {
        while let Some(&last) = self.digits.last() {
            if last == 0 {
                self.digits.pop();
            } else {
                break;
            }
        }
        if self.digits.is_empty() {
            self.negative = false;
        }
    }

    /// Compare magnitudes of two BigInts. Returns Ordering.
    fn cmp_mag(&self, other: &BigInt) -> std::cmp::Ordering {
        use std::cmp::Ordering;
        if self.digits.len() != other.digits.len() {
            return self.digits.len().cmp(&other.digits.len());
        }
        for i in (0..self.digits.len()).rev() {
            if self.digits[i] != other.digits[i] {
                return self.digits[i].cmp(&other.digits[i]);
            }
        }
        Ordering::Equal
    }

    /// Add magnitudes: returns a new BigInt with the sum of |self| + |other|, with given sign.
    fn add_mags(a: &BigInt, b: &BigInt) -> Vec<u32> {
        let n = a.digits.len().max(b.digits.len());
        let mut result = Vec::with_capacity(n + 1);
        let mut carry = 0u64;
        for i in 0..n {
            let da = if i < a.digits.len() { a.digits[i] as u64 } else { 0 };
            let db = if i < b.digits.len() { b.digits[i] as u64 } else { 0 };
            let s = da + db + carry;
            carry = s / BASE;
            result.push((s % BASE) as u32);
        }
        if carry > 0 {
            result.push(carry as u32);
        }
        result
    }

    /// Subtract magnitudes: assumes |a| >= |b|. Returns a - b magnitude.
    fn sub_mags(a: &BigInt, b: &BigInt) -> Vec<u32> {
        let mut borrow = 0i64;
        let mut result = Vec::with_capacity(a.digits.len());
        for i in 0..a.digits.len() {
            let da = a.digits[i] as i64;
            let db = if i < b.digits.len() { b.digits[i] as i64 } else { 0 };
            let mut diff = da - db - borrow;
            if diff < 0 {
                diff += BASE as i64;
                borrow = 1;
            } else {
                borrow = 0;
            }
            result.push(diff as u32);
        }
        // Normalize by removing trailing zeros
        while let Some(&last) = result.last() {
            if last == 0 {
                result.pop();
            } else {
                break;
            }
        }
        result
    }

    fn add(&self, other: &BigInt) -> BigInt {
        // If signs are the same, add magnitudes and keep sign.
        if self.negative == other.negative {
            let digits = BigInt::add_mags(self, other);
            let mut r = BigInt { negative: self.negative && !digits.is_empty(), digits };
            r.normalize();
            return r;
        }
        // Different signs: subtract smaller magnitude from larger.
        match self.cmp_mag(other) {
            std::cmp::Ordering::Greater => {
                let digits = BigInt::sub_mags(self, other);
                let mut r = BigInt { negative: self.negative, digits };
                r.normalize();
                r
            }
            std::cmp::Ordering::Less => {
                let digits = BigInt::sub_mags(other, self);
                let mut r = BigInt { negative: other.negative, digits };
                r.normalize();
                r
            }
            std::cmp::Ordering::Equal => {
                BigInt::zero()
            }
        }
    }

    /// Compare two BigInts numerically.
    fn cmp_val(&self, other: &BigInt) -> std::cmp::Ordering {
        use std::cmp::Ordering;
        // Handle zero cases
        let self_neg = self.negative;
        let other_neg = other.negative;
        let self_zero = self.is_zero();
        let other_zero = other.is_zero();

        if self_zero && other_zero {
            return Ordering::Equal;
        }
        if self_zero {
            return if other_neg { Ordering::Greater } else { Ordering::Less };
        }
        if other_zero {
            return if self_neg { Ordering::Less } else { Ordering::Greater };
        }
        // Both non-zero
        if self_neg != other_neg {
            return if self_neg { Ordering::Less } else { Ordering::Greater };
        }
        // Same sign
        let ord = self.cmp_mag(other);
        if self_neg {
            ord.reverse()
        } else {
            ord
        }
    }

    fn to_string(&self) -> String {
        if self.is_zero() {
            return "0".to_string();
        }
        let mut s = String::new();
        if self.negative {
            s.push('-');
        }
        // Most significant digit has no leading zeros
        s.push_str(&self.digits[self.digits.len() - 1].to_string());
        for i in (0..self.digits.len() - 1).rev() {
            s.push_str(&format!("{:09}", self.digits[i]));
        }
        s
    }
}

fn parse_bigint(s: &str) -> Option<BigInt> {
    let s = s.trim();
    if s.is_empty() {
        return None;
    }
    let (neg, rest) = if s.starts_with('-') {
        (true, &s[1..])
    } else if s.starts_with('+') {
        (false, &s[1..])
    } else {
        (false, s)
    };
    if rest.is_empty() {
        return None;
    }
    // Validate all chars are digits
    if !rest.bytes().all(|c| c.is_ascii_digit()) {
        return None;
    }
    // Parse into BigInt directly from string in base 1e9 chunks
    let mut digits = Vec::new();
    let bytes = rest.as_bytes();
    let len = bytes.len();
    let mut pos = len;
    while pos > 0 {
        let start = if pos > 9 { pos - 9 } else { 0 };
        let chunk = &bytes[start..pos];
        let val: u32 = std::str::from_utf8(chunk).unwrap().parse().ok()?;
        digits.push(val);
        pos = start;
    }
    let mut bi = BigInt { negative: neg, digits };
    bi.normalize();
    Some(bi)
}

fn main() {
    let stdin = io::stdin();
    let mut total_sum = BigInt::zero();
    let mut current_prefix = BigInt::zero();
    let mut max_prefix = BigInt::zero(); // empty prefix = 0

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => continue,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let x = match parse_bigint(trimmed) {
            Some(v) => v,
            None => {
                println!("ERR");
                return;
            }
        };
        total_sum = total_sum.add(&x);
        current_prefix = current_prefix.add(&x);
        if current_prefix.cmp_val(&max_prefix) == std::cmp::Ordering::Greater {
            max_prefix = current_prefix.clone();
        }
    }

    println!("{}", total_sum.to_string());
    println!("{}", max_prefix.to_string());
}
