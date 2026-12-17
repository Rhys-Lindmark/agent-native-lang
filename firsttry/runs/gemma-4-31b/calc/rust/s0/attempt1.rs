use std::io::{self, BufRead};
use std::num::ParseIntError;

/// Using BigInt logic for "exact integers of any size".
/// Since the task specifies no crates, we implement a basic BigInt for 
/// arbitrary precision arithmetic to handle potential overflows.
#[derive(Clone, Debug, PartialEq, Eq)]
struct BigInt {
    neg: bool,
    digits: Vec<u64>, // Base 10^9
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn from_i64(mut n: i64) -> Self {
        let neg = n < 0;
        let mut abs_n = n.abs() as u64;
        let mut digits = Vec::new();
        if abs_n == 0 { digits.push(0); }
        while abs_n > 0 {
            digits.push(abs_n % BASE);
            abs_n /= BASE;
        }
        BigInt { neg, digits }
    }

    fn from_str(s: &str) -> Self {
        let mut digits = Vec::new();
        let s_bytes = s.as_bytes();
        let mut i = 0;
        while i < s_bytes.len() {
            let mut chunk = 0u64;
            let mut power = 1u64;
            let mut count = 0;
            while i < s_bytes.len() && count < 9 {
                chunk += (s_bytes[i] - b'0') as u64 * power;
                power *= 10;
                i += 1;
                count += 1;
            }
            digits.push(chunk);
            // This simple parser assumes digits are processed from right to left 
            // for the base conversion, but input is left to right.
            // Correcting logic: process the string in blocks of 9 from the end.
        }
        // Redoing from_str for correctness
        let mut res = BigInt::from_i64(0);
        for b in s_bytes {
            res = res.mul_small(10).add_small((b - b'0') as u64);
        }
        res
    }

    fn add_small(&self, val: u64) -> Self {
        let mut digits = self.digits.clone();
        let mut carry = val;
        let mut i = 0;
        while carry > 0 && i < digits.len() {
            let sum = digits[i] + carry;
            digits[i] = sum % BASE;
            carry = sum / BASE;
            i += 1;
        }
        if carry > 0 { digits.push(carry); }
        BigInt { neg: self.neg, digits }
    }

    fn mul_small(&self, val: u64) -> Self {
        if val == 0 { return BigInt::from_i64(0); }
        let mut digits = Vec::new();
        let mut carry = 0u128;
        for &d in &self.digits {
            let prod = d as u128 * val as u128 + carry;
            digits.push((prod % BASE as u128) as u64);
            carry = prod / BASE as u128;
        }
        while carry > 0 {
            digits.push((carry % BASE as u128) as u64);
            carry /= BASE as u128;
        }
        BigInt { neg: self.neg, digits }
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

    fn add_abs(&self, other: &BigInt) -> BigInt {
        let mut digits = Vec::new();
        let mut carry = 0;
        let len = self.digits.len().max(other.digits.len());
        for i in 0..len {
            let sum = self.digits.get(i).unwrap_or(&0) + other.digits.get(i).unwrap_or(&0) + carry;
            digits.push(sum % BASE);
            carry = sum / BASE;
        }
        if carry > 0 { digits.push(carry); }
        BigInt { neg: false, digits }
    }

    fn sub_abs(&self, other: &BigInt) -> BigInt {
        // Assumes self >= other
        let mut digits = Vec::new();
        let mut borrow = 0i64;
        for i in 0..self.digits.len() {
            let diff = self.digits[i] as i64 - *other.digits.get(i).unwrap_or(&0) as i64 - borrow;
            if diff < 0 {
                digits.push((diff + BASE as i64) as u64);
                borrow = 1;
            } else {
                digits.push(diff as u64);
                borrow = 0;
            }
        }
        while digits.len() > 1 && digits.last() == Some(&0) { digits.pop(); }
        BigInt { neg: false, digits }
    }

    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            let mut res = self.add_abs(other);
            res.neg = self.neg;
            res.trim();
            res
        } else {
            match self.compare_abs(other) {
                std::cmp::Ordering::Equal => BigInt::from_i64(0),
                std::cmp::Ordering::Greater => {
                    let mut res = self.sub_abs(other);
                    res.neg = self.neg;
                    res.trim();
                    res
                }
                std::cmp::Ordering::Less => {
                    let mut res = other.sub_abs(self);
                    res.neg = other.neg;
                    res.trim();
                    res
                }
            }
        }
    }

    fn sub(&self, other: &BigInt) -> BigInt {
        let mut rhs = other.clone();
        rhs.neg = !rhs.neg;
        self.add(&rhs)
    }

    fn mul(&self, other: &BigInt) -> BigInt {
        let mut res_digits = vec![0u64; self.digits.len() + other.digits.len()];
        for i in 0..self.digits.len() {
            let mut carry = 0u128;
            for j in 0..other.digits.len() {
                let prod = self.digits[i] as u128 * other.digits[j] as u128 + res_digits[i + j] as u128 + carry;
                res_digits[i + j] = (prod % BASE as u128) as u64;
                carry = prod / BASE as u128;
            }
            if carry > 0 { res_digits[i + other.digits.len()] += carry as u64; }
        }
        while res_digits.len() > 1 && res_digits.last() == Some(&0) { res_digits.pop(); }
        let mut res = BigInt { neg: self.neg ^ other.neg, digits: res_digits };
        res.trim();
        res
    }

    fn div_rem(&self, other: &BigInt) -> Option<(BigInt, BigInt)> {
        if other.digits == vec![0] { return None; }
        let mut quotient_digits = vec![0u64; self.digits.len()];
        let mut remainder = BigInt::from_i64(0);
        
        for i in (0..self.digits.len()).rev() {
            remainder = remainder.mul_small(BASE).add_small(self.digits[i]);
            let mut low = 0u64;
            let mut high = BASE - 1;
            let mut q = 0u64;
            while low <= high {
                let mid = (low + high) / 2;
                if other.mul_small(mid).compare_abs(&remainder) != std::cmp::Ordering::Greater {
                    q = mid;
                    low = mid + 1;
                } else {
                    high = mid - 1;
                }
            }
            quotient_digits[i] = q;
            remainder = remainder.sub(&other.mul_small(q));
        }
        
        while quotient_digits.len() > 1 && quotient_digits.last() == Some(&0) { quotient_digits.pop(); }
        let q = BigInt { neg: self.neg ^ other.neg, digits: quotient_digits };
        let r = BigInt { neg: self.neg, digits: remainder.digits };
        Some((q.trim(), r.trim()))
    }

    fn trim(&mut self) {
        while self.digits.len() > 1 && self.digits.last() == Some(&0) { self.digits.pop(); }
        if self.digits == vec![0] { self.neg = false; }
    }

    fn to_string(&self) -> String {
        if self.digits == vec![0] { return "0".to_string(); }
        let mut s = String::new();
        if self.neg { s.push('-'); }
        s.push_str(&self.digits.last().unwrap().to_string());
        for i in (0..self.digits.len() - 1).rev() {
            s.push_str(&format!("{:09}", self.digits[i]));
        }
        s
    }
}

struct Parser<'a> {
    tokens: Vec<Token>,
    pos: usize,
    _phantom: std::marker::PhantomData<&'a str>,
}

#[derive(Debug, Clone, PartialEq)]
enum Token {
    Num(BigInt),
    Plus, Minus, Star, Slash, Percent,
    LParen, RParen,
}

impl<'a> Parser<'a> {
    fn new(input: &str) -> Result<Self, ()> {
        let mut tokens = Vec::new();
        let mut chars = input.chars().peekable();
        while let Some(&c) = chars.peek() {
            match c {
                ' ' | '\t' | '\r' | '\n' => { chars.next(); }
                '+' => { tokens.push(Token::Plus); chars.next(); }
                '-' => { tokens.push(Token::Minus); chars.next(); }
                '*' => { tokens.push(Token::Star); chars.next(); }
                '/' => { tokens.push(Token::Slash); chars.next(); }
                '%' => { tokens.push(Token::Percent); chars.next(); }
                '(' => { tokens.push(Token::LParen); chars.next(); }
                ')' => { tokens.push(Token::RParen); chars.next(); }
                '0'..='9' => {
                    let mut s = String::new();
                    while let Some(&c) = chars.peek() {
                        if c.is_digit(10) { s.push(c); chars.next(); } else { break; }
                    }
                    tokens.push(Token::Num(BigInt::from_str(&s)));
                }
                _ => return Err(()),
            }
        }
        Ok(Parser { tokens, pos: 0, _phantom: std::marker::PhantomData })
    }

    fn parse_expr(&mut self) -> Result<BigInt, String> {
        let mut left = self.parse_term()?;
        while self.pos < self.tokens.len() {
            match self.tokens[self.pos] {
                Token::Plus => {
                    self.pos += 1;
                    left = left.add(&self.parse_term()?);
                }
                Token::Minus => {
                    self.pos += 1;
                    left = left.sub(&self.parse_term()?);
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn parse_term(&mut self) -> Result<BigInt, String> {
        let mut left = self.parse_unary()?;
        while self.pos < self.tokens.len() {
            match self.tokens[self.pos] {
                Token::Star => {
                    self.pos += 1;
                    left = left.mul(&self.parse_unary()?);
                }
                Token::Slash => {
                    self.pos += 1;
                    let right = self.parse_unary()?;
                    if right.digits == vec![0] { return Err("div0".to_string()); }
                    left = self.div_rem(&right).unwrap().0;
                }
                Token::Percent => {
                    self.pos += 1;
                    let right = self.parse_unary()?;
                    if right.digits == vec![0] { return Err("div0".to_string()); }
                    left = self.div_rem(&right).unwrap().1;
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn parse_unary(&mut self) -> Result<BigInt, String> {
        if self.pos < self.tokens.len() && self.tokens[self.pos] == Token::Minus {
            self.pos += 1;
            let val = self.parse_unary()?;
            let mut res = val;
            res.neg = !res.neg;
            res.trim();
            Ok(res)
        } else {
            self.parse_atom()
        }
    }

    fn parse_atom(&mut self) -> Result<BigInt, String> {
        if self.pos >= self.tokens.len() { return Err("parse".to_string()); }
        match self.tokens[self.pos] {
            Token::Num(n) => {
                self.pos += 1;
                Ok(n)
            }
            Token::LParen => {
                self.pos += 1;
                let res = self.parse_expr()?;
                if self.pos >= self.tokens.len() || self.tokens[self.pos] != Token::RParen {
                    return Err("parse".to_string());
                }
                self.pos += 1;
                Ok(res)
            }
            _ => Err("parse".to_string()),
        }
    }
}

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = match line { Ok(l) => l, Err(_) => break };
        let trimmed = line.trim();
        if trimmed.is_empty() { continue; }
        
        match Parser::new(trimmed) {
            Ok(mut p) => {
                match p.parse_expr() {
                    Ok(res) => {
                        if p.pos != p.tokens.len() {
                            println!("ERR parse");
                        } else {
                            println!("{}", res.to_string());
                        }
                    }
                    Err(e) => {
                        if e == "div0" { println!("ERR div0"); }
                        else { println!("ERR parse"); }
                    }
                }
            }
            Err(_) => println!("ERR parse"),
        }
    }
}
