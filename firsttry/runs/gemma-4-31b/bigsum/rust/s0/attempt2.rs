use std::io::{self, BufRead};

#[derive(Clone, Debug, Eq)]
struct BigInt {
    negative: bool,
    digits: Vec<u64>, // Base 10^9, stored little-endian
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self {
        BigInt { negative: false, digits: vec![] }
    }

    fn from_i64(n: i64) -> Self {
        if n == 0 { return Self::zero(); }
        let negative = n < 0;
        let mut abs_n = n.unsigned_abs();
        let mut digits = Vec::new();
        while abs_n > 0 {
            digits.push(abs_n % BASE);
            abs_n /= BASE;
        }
        BigInt { negative, digits }
    }

    fn is_zero(&self) -> bool {
        self.digits.is_empty()
    }

    fn compare_abs(&self, other: &BigInt) -> std::cmp::Ordering {
        if self.digits.len() != other.digits.len() {
            return self.digits.len().cmp(&other.digits.len());
        }
        for i in (0..self.digits.len()).rev() {
            if self.digits[i] != other.digits[i] {
                return self.digits[i].cmp(&other.digits[i]);
            }
        }
        std::cmp::Ordering::Equal
    }

    fn add_abs(&mut self, other: &BigInt) {
        let mut carry = 0;
        let len = self.digits.len().max(other.digits.len());
        for i in 0..len {
            if i < self.digits.len() {
                let sum = self.digits[i] + carry + if i < other.digits.len() { other.digits[i] } else { 0 };
                self.digits[i] = sum % BASE;
                carry = sum / BASE;
            } else {
                let sum = carry + if i < other.digits.len() { other.digits[i] } else { 0 };
                self.digits.push(sum % BASE);
                carry = sum / BASE;
            }
        }
        if carry > 0 { self.digits.push(carry); }
    }

    fn sub_abs(&mut self, other: &BigInt) {
        let mut borrow = 0;
        for i in 0..self.digits.len() {
            let sub = if i < other.digits.len() { other.digits[i] } else { 0 };
            if self.digits[i] < sub + borrow {
                self.digits[i] = self.digits[i] + BASE - sub - borrow;
                borrow = 1;
            } else {
                self.digits[i] = self.digits[i] - sub - borrow;
                borrow = 0;
            }
        }
        while self.digits.len() > 0 && *self.digits.last().unwrap() == 0 {
            self.digits.pop();
        }
    }

    fn add(&self, other: &BigInt) -> BigInt {
        if self.negative == other.negative {
            let mut res = self.clone();
            res.add_abs(other);
            res
        } else {
            match self.compare_abs(other) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    let mut res = self.clone();
                    res.sub_abs(other);
                    res.negative = if res.is_zero() { false } else { self.negative };
                    res
                }
                std::cmp::Ordering::Less => {
                    let mut res = other.clone();
                    res.sub_abs(self);
                    res.negative = other.negative;
                    if res.is_zero() { res.negative = false; }
                    res
                }
            }
        }
    }

    fn to_string(&self) -> String {
        if self.is_zero() { return "0".to_string(); }
        let mut s = String::new();
        if self.negative { s.push('-'); }
        let mut digits = self.digits.clone();
        s.push_str(&digits.last().unwrap().to_string());
        for i in (0..digits.len() - 1).rev() {
            s.push_str(&format!("{:09}", digits[i]));
        }
        s
    }
}

impl PartialOrd for BigInt {
    fn partial_cmp(&self, other: &Self) -> Option<std::cmp::Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for BigInt {
    fn cmp(&self, other: &Self) -> std::cmp::Ordering {
        if self.negative != other.negative {
            return if self.negative { std::cmp::Ordering::Less } else { std::cmp::Ordering::Greater };
        }
        let abs_cmp = self.compare_abs(other);
        if self.negative {
            abs_cmp.reverse()
        } else {
            abs_cmp
        }
    }
}

impl std::fmt::Display for BigInt {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}", self.to_string())
    }
}

fn main() {
    let stdin = io::stdin();
    let mut total_sum = BigInt::zero();
    let mut max_prefix = BigInt::zero();
    let mut current_prefix = BigInt::zero();

    for line in stdin.lock().lines() {
        if let Ok(text) = line {
            let trimmed = text.trim();
            if trimmed.is_empty() { continue; }
            if let Ok(val) = trimmed.parse::<i64>() {
                let b_val = BigInt::from_i64(val);
                total_sum = total_sum.add(&b_val);
                current_prefix = current_prefix.add(&b_val);
                if current_prefix > max_prefix {
                    max_prefix = current_prefix.clone();
                }
            }
        }
    }

    println!("{}", total_sum);
    println!("{}", max_prefix);
}
