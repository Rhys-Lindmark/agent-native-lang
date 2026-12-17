use std::io::{self, BufRead};

#[derive(Clone, Debug)]
struct BigInt {
    negative: bool,
    digits: Vec<u64>, // Base 10^9
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self {
        BigInt { negative: false, digits: vec![] }
    }

    fn from_i64(mut n: i64) -> Self {
        if n == 0 { return BigInt::zero(); }
        let negative = n < 0;
        let mut abs_n = n.abs() as u64;
        let mut digits = Vec::new();
        while abs_n > 0 {
            digits.push(abs_n % BASE);
            abs_n /= BASE;
        }
        BigInt { negative, digits }
    }

    fn add(&self, other: &BigInt) -> BigInt {
        if self.negative == other.negative {
            let mut res_digits = Vec::new();
            let mut carry = 0;
            let len = self.digits.len().max(other.digits.len());
            for i in 0..len {
                let sum = self.digits.get(i).cloned().unwrap_or(0) 
                        + other.digits.get(i).cloned().unwrap_or(0) 
                        + carry;
                res_digits.push(sum % BASE);
                carry = sum / BASE;
            }
            if carry > 0 { res_digits.push(carry); }
            BigInt { negative: self.negative, digits: res_digits }
        } else {
            // Different signs: subtraction
            let (larger, smaller) = if self.abs_cmp(other) >= 0 { (self, other) } else { (other, self) };
            let mut res_digits = Vec::new();
            let mut borrow = 0;
            for i in 0..larger.digits.len() {
                let sub = larger.digits[i] as i64 - borrow - smaller.digits.get(i).cloned().unwrap_or(0) as i64;
                if sub < 0 {
                    res_digits.push((sub + BASE as i64) as u64);
                    borrow = 1;
                } else {
                    res_digits.push(sub as u64);
                    borrow = 0;
                }
            }
            while res_digits.len() > 0 && res_digits[res_digits.len() - 1] == 0 {
                res_digits.pop();
            }
            if res_digits.is_empty() {
                BigInt::zero()
            } else {
                BigInt { negative: larger.negative, digits: res_digits }
            }
        }
    }

    fn abs_cmp(&self, other: &BigInt) -> i8 {
        if self.digits.len() > other.digits.len() { return 1; }
        if self.digits.len() < other.digits.len() { return -1; }
        for i in (0..self.digits.len()).rev() {
            if self.digits[i] > other.digits[i] { return 1; }
            if self.digits[i] < other.digits[i] { return -1; }
        }
        0
    }

    fn to_string(&self) -> String {
        if self.digits.is_empty() { return "0".to_string(); }
        let mut s = String::new();
        if self.negative { s.push('-'); }
        s.push_str(&self.digits.last().unwrap().to_string());
        for i in (0..self.digits.len() - 1).rev() {
            s.push_str(&format!("{:09}", self.digits[i]));
        }
        s
    }
}

fn main() {
    let stdin = io::stdin();
    let mut current_sum = BigInt::zero();
    let mut max_prefix_sum = BigInt::zero();

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() { continue; }

        if let Ok(val) = trimmed.parse::<i64>() {
            let val_bi = BigInt::from_i64(val);
            current_sum = current_sum.add(&val_bi);
            
            // Update max_prefix_sum if current_sum > max_prefix_sum
            // max_prefix_sum is always >= 0
            if !current_sum.negative && current_sum.abs_cmp(&max_prefix_sum) > 0 {
                max_prefix_sum = current_sum.clone();
            }
        }
    }

    println!("{}", current_sum.to_string());
    println!("{}", max_prefix_sum.to_string());
}
