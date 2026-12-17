use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut reader = stdin.lock();
    let mut sum = BigInt::new();
    let mut max_prefix = BigInt::new();
    let mut current_prefix = BigInt::new();

    let mut line = String::new();
    while reader.read_line(&mut line).is_ok() {
        if line.trim().is_empty() {
            line.clear();
            continue;
        }

        if let Ok(num) = line.trim().parse::<i128>() {
            sum.add(num);
            current_prefix.add(num);
            if current_prefix > max_prefix {
                max_prefix = current_prefix.clone();
            }
        }
        line.clear();
    }

    println!("{}", sum);
    println!("{}", max_prefix);
}

// Simple big integer implementation for numbers with absolute value <= 10^18
// and at most 100000 of them (sum can be up to 10^23)
#[derive(Clone, PartialEq, Eq, PartialOrd, Ord)]
struct BigInt {
    digits: Vec<i8>,
    negative: bool,
}

impl BigInt {
    fn new() -> Self {
        BigInt {
            digits: vec![0],
            negative: false,
        }
    }

    fn add(&mut self, num: i128) {
        let num_abs = num.abs() as u128;
        let digits: Vec<i8> = num_abs.to_string()
            .chars()
            .map(|c| c as i8 - '0' as i8)
            .collect();

        if !self.negative && num >= 0 {
            self.add_unsigned(&digits);
        } else if self.negative && num < 0 {
            self.sub_unsigned(&digits);
            if self.digits == vec![0] {
                self.negative = false;
            }
        } else if self.negative && num >= 0 {
            if self.abs_compare(&digits) >= 0 {
                self.sub_unsigned(&digits);
            } else {
                let mut new_digits = digits;
                self.sub_unsigned(&self.digits);
                self.digits = new_digits;
                self.negative = false;
            }
        } else { // !self.negative && num < 0
            if self.abs_compare(&digits) >= 0 {
                self.sub_unsigned(&digits);
            } else {
                let mut new_digits = digits;
                self.sub_unsigned(&self.digits);
                self.digits = new_digits;
                self.negative = true;
            }
        }
    }

    fn add_unsigned(&mut self, other: &[i8]) {
        let mut carry = 0;
        let mut i = self.digits.len();
        let mut j = other.len();

        while j > 0 || carry > 0 {
            i -= 1;
            j -= 1;
            let digit_self = if i < self.digits.len() { self.digits[i] } else { 0 };
            let digit_other = if j < other.len() { other[j] } else { 0 };

            let sum = digit_self + digit_other + carry;
            let new_digit = sum % 10;
            carry = sum / 10;

            if i < self.digits.len() {
                self.digits[i] = new_digit;
            } else {
                self.digits.insert(0, new_digit);
            }
        }
    }

    fn sub_unsigned(&mut self, other: &[i8]) {
        let mut borrow = 0;
        let mut i = self.digits.len();
        let mut j = other.len();

        while j > 0 {
            i -= 1;
            j -= 1;
            let digit_self = self.digits[i] - borrow;
            let digit_other = other[j];

            if digit_self >= digit_other {
                self.digits[i] = digit_self - digit_other;
                borrow = 0;
            } else {
                self.digits[i] = digit_self + 10 - digit_other;
                borrow = 1;
            }
        }

        while i > 0 && self.digits[i - 1] == 0 && self.digits.len() > 1 {
            self.digits.remove(i - 1);
            i -= 1;
        }
    }

    fn abs_compare(&self, other: &[i8]) -> std::cmp::Ordering {
        if self.digits.len() != other.len() {
            return self.digits.len().cmp(&other.len());
        }
        for (a, b) in self.digits.iter().zip(other.iter()) {
            if a != b {
                return a.cmp(b);
            }
        }
        std::cmp::Ordering::Equal
    }
}

impl std::fmt::Display for BigInt {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        if self.negative {
            write!(f, "-")?;
        }
        for &digit in &self.digits {
            write!(f, "{}", digit)?;
        }
        Ok(())
    }
}
