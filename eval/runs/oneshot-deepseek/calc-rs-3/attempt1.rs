use std::io::{self, BufRead, Write};
use std::collections::HashMap;

#[derive(Debug, Clone, PartialEq)]
enum Token {
    Num(String),
    Plus,
    Minus,
    Star,
    Slash,
    Percent,
    LParen,
    RParen,
}

struct Lexer<'a> {
    chars: Vec<char>,
    pos: usize,
    _phantom: std::marker::PhantomData<&'a ()>,
}

impl<'a> Lexer<'a> {
    fn new(s: &'a str) -> Self {
        Lexer {
            chars: s.chars().collect(),
            pos: 0,
            _phantom: std::marker::PhantomData,
        }
    }

    fn tokenize(&mut self) -> Result<Vec<Token>, ()> {
        let mut tokens = Vec::new();
        while self.pos < self.chars.len() {
            let c = self.chars[self.pos];
            match c {
                ' ' | '\t' => {
                    self.pos += 1;
                }
                '+' => {
                    tokens.push(Token::Plus);
                    self.pos += 1;
                }
                '-' => {
                    tokens.push(Token::Minus);
                    self.pos += 1;
                }
                '*' => {
                    tokens.push(Token::Star);
                    self.pos += 1;
                }
                '/' => {
                    tokens.push(Token::Slash);
                    self.pos += 1;
                }
                '%' => {
                    tokens.push(Token::Percent);
                    self.pos += 1;
                }
                '(' => {
                    tokens.push(Token::LParen);
                    self.pos += 1;
                }
                ')' => {
                    tokens.push(Token::RParen);
                    self.pos += 1;
                }
                '0'..='9' => {
                    let start = self.pos;
                    while self.pos < self.chars.len() && self.chars[self.pos].is_ascii_digit() {
                        self.pos += 1;
                    }
                    let num: String = self.chars[start..self.pos].iter().collect();
                    tokens.push(Token::Num(num));
                }
                _ => return Err(()),
            }
        }
        Ok(tokens)
    }
}

// Big integer implementation (simple base-10^9)
#[derive(Debug, Clone, PartialEq, Eq)]
struct BigInt {
    // sign: true = negative
    neg: bool,
    // digits in base 1e9, little-endian
    digits: Vec<u32>,
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self {
        BigInt { neg: false, digits: vec![] }
    }

    fn from_u64(mut n: u64) -> Self {
        if n == 0 {
            return BigInt::zero();
        }
        let mut digits = Vec::new();
        while n > 0 {
            digits.push((n % BASE) as u32);
            n /= BASE;
        }
        BigInt { neg: false, digits }
    }

    fn from_str(s: &str) -> Self {
        let mut digits = Vec::new();
        let bytes: Vec<char> = s.chars().collect();
        let mut i = bytes.len();
        while i > 0 {
            let start = if i >= 9 { i - 9 } else { 0 };
            let chunk: String = bytes[start..i].iter().collect();
            digits.push(chunk.parse::<u32>().unwrap());
            i = start;
        }
        let mut b = BigInt { neg: false, digits };
        b.normalize();
        b
    }

    fn normalize(&mut self) {
        while self.digits.last() == Some(&0) {
            self.digits.pop();
        }
        if self.digits.is_empty() {
            self.neg = false;
        }
    }

    fn is_zero(&self) -> bool {
        self.digits.is_empty()
    }

    fn abs_cmp(&self, other: &BigInt) -> std::cmp::Ordering {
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

    fn cmp(&self, other: &BigInt) -> std::cmp::Ordering {
        use std::cmp::Ordering;
        if self.neg != other.neg {
            return if self.neg { Ordering::Less } else { Ordering::Greater };
        }
        let ord = self.abs_cmp(other);
        if self.neg {
            ord.reverse()
        } else {
            ord
        }
    }

    fn abs_add(a: &BigInt, b: &BigInt) -> BigInt {
        let mut digits = Vec::new();
        let mut carry = 0u64;
        let n = a.digits.len().max(b.digits.len());
        for i in 0..n {
            let da = *a.digits.get(i).unwrap_or(&0) as u64;
            let db = *b.digits.get(i).unwrap_or(&0) as u64;
            let sum = da + db + carry;
            digits.push((sum % BASE) as u32);
            carry = sum / BASE;
        }
        if carry > 0 {
            digits.push(carry as u32);
        }
        BigInt { neg: false, digits }
    }

    // assumes |a| >= |b|
    fn abs_sub(a: &BigInt, b: &BigInt) -> BigInt {
        let mut digits = Vec::new();
        let mut borrow = 0i64;
        for i in 0..a.digits.len() {
            let da = a.digits[i] as i64;
            let db = *b.digits.get(i).unwrap_or(&0) as i64;
            let mut diff = da - db - borrow;
            if diff < 0 {
                diff += BASE as i64;
                borrow = 1;
            } else {
                borrow = 0;
            }
            digits.push(diff as u32);
        }
        let mut r = BigInt { neg: false, digits };
        r.normalize();
        r
    }

    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            let mut r = BigInt::abs_add(self, other);
            r.neg = self.neg;
            r.normalize();
            r
        } else {
            let cmp = self.abs_cmp(other);
            use std::cmp::Ordering;
            match cmp {
                Ordering::Equal => BigInt::zero(),
                Ordering::Greater => {
                    let mut r = BigInt::abs_sub(self, other);
                    r.neg = self.neg;
                    r
                }
                Ordering::Less => {
                    let mut r = BigInt::abs_sub(other, self);
                    r.neg = other.neg;
                    r
                }
            }
        }
    }

    fn neg(&self) -> BigInt {
        if self.is_zero() {
            BigInt::zero()
        } else {
            BigInt { neg: !self.neg, digits: self.digits.clone() }
        }
    }

    fn sub(&self, other: &BigInt) -> BigInt {
        self.add(&other.neg())
    }

    fn mul(&self, other: &BigInt) -> BigInt {
        if self.is_zero() || other.is_zero() {
            return BigInt::zero();
        }
        let mut digits = vec![0u64; self.digits.len() + other.digits.len()];
        for i in 0..self.digits.len() {
            let mut carry = 0u64;
            for j in 0..other.digits.len() {
                let cur = digits[i + j] + (self.digits[i] as u64) * (other.digits[j] as u64) + carry;
                digits[i + j] = cur % BASE;
                carry = cur / BASE;
            }
            let mut k = i + other.digits.len();
            while carry > 0 {
                let cur = digits[k] + carry;
                digits[k] = cur % BASE;
                carry = cur / BASE;
                k += 1;
            }
        }
        let mut r = BigInt {
            neg: self.neg != other.neg,
            digits: digits.into_iter().map(|x| x as u32).collect(),
        };
        r.normalize();
        r
    }

    // Truncating division: returns (quotient, remainder) with remainder having sign of self
    fn div_rem(&self, other: &BigInt) -> Option<(BigInt, BigInt)> {
        if other.is_zero() {
            return None;
        }
        let abs_a = BigInt { neg: false, digits: self.digits.clone() };
        let abs_b = BigInt { neg: false, digits: other.digits.clone() };

        // Simple long division using binary search per digit (base 1e9)
        // We'll do schoolbook long division on base 1e9 digits
        if abs_a.abs_cmp(&abs_b) == std::cmp::Ordering::Less {
            let q = BigInt::zero();
            let r = BigInt { neg: self.neg, digits: self.digits.clone() };
            let mut r = r;
            r.normalize();
            return Some((q, r));
        }

        let mut quotient_digits = vec![0u32; abs_a.digits.len()];
        let mut rem = BigInt::zero();

        for i in (0..abs_a.digits.len()).rev() {
            // rem = rem * BASE + abs_a.digits[i]
            // Shift rem left by one digit
            if !rem.is_zero() {
                rem.digits.insert(0, 0);
            }
            // Add digit
            if abs_a.digits[i] != 0 || !rem.is_zero() {
                if rem.digits.is_empty() {
                    rem.digits.push(abs_a.digits[i]);
                } else {
                    rem.digits[0] = abs_a.digits[i];
                }
            }
            rem.normalize();

            // Find q such that q * abs_b <= rem < (q+1) * abs_b
            // Binary search q in [0, BASE-1]
            let mut lo = 0u64;
            let mut hi = BASE - 1;
            let mut best = 0u64;
            while lo <= hi {
                let mid = (lo + hi) / 2;
                let prod = abs_b.mul(&BigInt::from_u64(mid));
                match prod.abs_cmp(&rem) {
                    std::cmp::Ordering::Greater => {
                        if mid == 0 { break; }
                        hi = mid - 1;
                    }
                    _ => {
                        best = mid;
                        lo = mid + 1;
                    }
                }
            }
            quotient_digits[i] = best as u32;
            let prod = abs_b.mul(&BigInt::from_u64(best));
            rem = rem.abs_sub(&prod);
        }

        let mut q = BigInt { neg: self.neg != other.neg, digits: quotient_digits };
        q.normalize();
        let mut r = BigInt { neg: self.neg, digits: rem.digits };
        r.normalize();
        Some((q, r))
    }

    fn to_string(&self) -> String {
        if self.is_zero() {
            return "0".to_string();
        }
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        let mut first = true;
        for i in (0..self.digits.len()).rev() {
            if first {
                s.push_str(&self.digits[i].to_string());
                first = false;
            } else {
                s.push_str(&format!("{:09}", self.digits[i]));
            }
        }
        s
    }
}

struct Parser {
    tokens: Vec<Token>,
    pos: usize,
}

impl Parser {
    fn new(tokens: Vec<Token>) -> Self {
        Parser { tokens, pos: 0 }
    }

    fn peek(&self) -> Option<&Token> {
        self.tokens.get(self.pos)
    }

    fn advance(&mut self) -> Option<Token> {
        let t = self.tokens.get(self.pos).cloned();
        if t.is_some() {
            self.pos += 1;
        }
        t
    }

    fn parse_expr(&mut self) -> Result<(), ()> {
        self.parse_term()?;
        loop {
            match self.peek() {
                Some(Token::Plus) | Some(Token::Minus) => {
                    self.advance();
                    self.parse_term()?;
                }
                _ => break,
            }
        }
        Ok(())
    }

    fn parse_term(&mut self) -> Result<(), ()> {
        self.parse_unary()?;
        loop {
            match self.peek() {
                Some(Token::Star) | Some(Token::Slash) | Some(Token::Percent) => {
                    self.advance();
                    self.parse_unary()?;
                }
                _ => break,
            }
        }
        Ok(())
    }

    fn parse_unary(&mut self) -> Result<(), ()> {
        if let Some(Token::Minus) = self.peek() {
            self.advance();
            self.parse_unary()?;
            Ok(())
        } else {
            self.parse_atom()
        }
    }

    fn parse_atom(&mut self) -> Result<(), ()> {
        match self.peek() {
            Some(Token::Num(_)) => {
                self.advance();
                Ok(())
            }
            Some(Token::LParen) => {
                self.advance();
                self.parse_expr()?;
                match self.peek() {
                    Some(Token::RParen) => {
                        self.advance();
                        Ok(())
                    }
                    _ => Err(()),
                }
            }
            _ => Err(()),
        }
    }
}

struct Evaluator {
    tokens: Vec<Token>,
    pos: usize,
}

impl Evaluator {
    fn new(tokens: Vec<Token>) -> Self {
        Evaluator { tokens, pos: 0 }
    }

    fn peek(&self) -> Option<&Token> {
        self.tokens.get(self.pos)
    }

    fn advance(&mut self) -> Option<Token> {
        let t = self.tokens.get(self.pos).cloned();
        if t.is_some() {
            self.pos += 1;
        }
        t
    }

    fn eval_expr(&mut self) -> Result<BigInt, ()> {
        let mut left = self.eval_term()?;
        loop {
            match self.peek() {
                Some(Token::Plus) => {
                    self.advance();
                    let right = self.eval_term()?;
                    left = left.add(&right);
                }
                Some(Token::Minus) => {
                    self.advance();
                    let right = self.eval_term()?;
                    left = left.sub(&right);
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn eval_term(&mut self) -> Result<BigInt, ()> {
        let mut left = self.eval_unary()?;
        loop {
            match self.peek() {
                Some(Token::Star) => {
                    self.advance();
                    let right = self.eval_unary()?;
                    left = left.mul(&right);
                }
                Some(Token::Slash) => {
                    self.advance();
                    let right = self.eval_unary()?;
                    match left.div_rem(&right) {
                        Some((q, _)) => left = q,
                        None => return Err(()), // div by zero
                    }
                }
                Some(Token::Percent) => {
                    self.advance();
                    let right = self.eval_unary()?;
                    match left.div_rem(&right) {
                        Some((_, r)) => left = r,
                        None => return Err(()),
                    }
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn eval_unary(&mut self) -> Result<BigInt, ()> {
        if let Some(Token::Minus) = self.peek() {
            self.advance();
            let v = self.eval_unary()?;
            Ok(v.neg())
        } else {
            self.eval_atom()
        }
    }

    fn eval_atom(&mut self) -> Result<BigInt, ()> {
        match self.peek() {
            Some(Token::Num(_)) => {
                if let Some(Token::Num(s)) = self.advance() {
                    Ok(BigInt::from_str(&s))
                } else {
                    unreachable!()
                }
            }
            Some(Token::LParen) => {
                self.advance();
                let v = self.eval_expr()?;
                match self.peek() {
                    Some(Token::RParen) => {
                        self.advance();
                        Ok(v)
                    }
                    _ => Err(()),
                }
            }
            _ => Err(()),
        }
    }
}

fn process_line(line: &str) -> String {
    let mut lexer = Lexer::new(line);
    let tokens = match lexer.tokenize() {
        Ok(t) => t,
        Err(_) => return "ERR parse".to_string(),
    };

    if tokens.is_empty() {
        return "ERR parse".to_string();
    }

    // First check syntax with a parser
    let mut parser = Parser::new(tokens.clone());
    if parser.parse_expr().is_err() {
        return "ERR parse".to_string();
    }
    if parser.pos != tokens.len() {
        return "ERR parse".to_string();
    }

    // Now evaluate
    let mut evaluator = Evaluator::new(tokens);
    match evaluator.eval_expr() {
        Ok(v) => {
            if evaluator.pos != evaluator.tokens.len() {
                return "ERR parse".to_string();
            }
            v.to_string()
        }
        Err(_) => "ERR div0".to_string(),
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let result = process_line(trimmed);
        writeln!(out, "{}", result).unwrap();
    }
}
