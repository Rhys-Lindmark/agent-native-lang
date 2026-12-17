use std::io::{self, Read, Write};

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

fn tokenize(line: &str) -> Option<Vec<Token>> {
    let bytes = line.as_bytes();
    let mut i = 0;
    let mut tokens = Vec::new();
    while i < bytes.len() {
        let c = bytes[i];
        match c {
            b' ' | b'\t' | b'\r' => {
                i += 1;
            }
            b'+' => { tokens.push(Token::Plus); i += 1; }
            b'-' => { tokens.push(Token::Minus); i += 1; }
            b'*' => { tokens.push(Token::Star); i += 1; }
            b'/' => { tokens.push(Token::Slash); i += 1; }
            b'%' => { tokens.push(Token::Percent); i += 1; }
            b'(' => { tokens.push(Token::LParen); i += 1; }
            b')' => { tokens.push(Token::RParen); i += 1; }
            b'0'..=b'9' => {
                let start = i;
                while i < bytes.len() && bytes[i].is_ascii_digit() {
                    i += 1;
                }
                tokens.push(Token::Num(line[start..i].to_string()));
            }
            _ => return None,
        }
    }
    Some(tokens)
}

// Big integer as sign + magnitude of decimal digits (little-endian u32 limbs base 1e9).
#[derive(Debug, Clone)]
struct BigInt {
    neg: bool,
    limbs: Vec<u32>, // base 1e9, little-endian, no trailing zeros (empty = zero)
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self { BigInt { neg: false, limbs: Vec::new() } }
    fn from_u64(mut v: u64) -> Self {
        let mut limbs = Vec::new();
        if v == 0 { return BigInt::zero(); }
        while v > 0 {
            limbs.push((v % BASE) as u32);
            v /= BASE;
        }
        BigInt { neg: false, limbs }
    }
    fn from_str(s: &str) -> Self {
        let mut limbs: Vec<u32> = Vec::new();
        let bytes = s.as_bytes();
        let mut i = bytes.len();
        while i > 0 {
            let start = if i >= 9 { i - 9 } else { 0 };
            let mut chunk: u64 = 0;
            for j in start..i {
                chunk = chunk * 10 + (bytes[j] - b'0') as u64;
            }
            limbs.push(chunk as u32);
            i = start;
        }
        // trim
        while limbs.len() > 0 && *limbs.last().unwrap() == 0 {
            limbs.pop();
        }
        BigInt { neg: false, limbs }
    }
    fn is_zero(&self) -> bool { self.limbs.is_empty() }

    fn cmp_mag(a: &[u32], b: &[u32]) -> std::cmp::Ordering {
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

    fn add_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        let mut res = Vec::with_capacity(a.len().max(b.len()) + 1);
        let mut carry: u64 = 0;
        let n = a.len().max(b.len());
        for i in 0..n {
            let av = if i < a.len() { a[i] as u64 } else { 0 };
            let bv = if i < b.len() { b[i] as u64 } else { 0 };
            let s = av + bv + carry;
            res.push((s % BASE) as u32);
            carry = s / BASE;
        }
        if carry > 0 { res.push(carry as u32); }
        res
    }

    // a >= b required
    fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        let mut res = Vec::with_capacity(a.len());
        let mut borrow: i64 = 0;
        for i in 0..a.len() {
            let av = a[i] as i64;
            let bv = if i < b.len() { b[i] as i64 } else { 0 };
            let mut d = av - bv - borrow;
            if d < 0 { d += BASE as i64; borrow = 1; } else { borrow = 0; }
            res.push(d as u32);
        }
        while res.len() > 0 && *res.last().unwrap() == 0 { res.pop(); }
        res
    }

    fn mul_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        if a.is_empty() || b.is_empty() { return Vec::new(); }
        let mut res = vec![0u32; a.len() + b.len()];
        for i in 0..a.len() {
            let mut carry: u64 = 0;
            let av = a[i] as u64;
            for j in 0..b.len() {
                let idx = i + j;
                let cur = res[idx] as u64 + av * (b[j] as u64) + carry;
                res[idx] = (cur % BASE) as u32;
                carry = cur / BASE;
            }
            let mut idx = i + b.len();
            while carry > 0 {
                let cur = res[idx] as u64 + carry;
                res[idx] = (cur % BASE) as u32;
                carry = cur / BASE;
                idx += 1;
            }
        }
        while res.len() > 0 && *res.last().unwrap() == 0 { res.pop(); }
        res
    }

    // divide magnitude by small u32, returns (quotient, remainder)
    fn divmod_small(a: &[u32], d: u32) -> (Vec<u32>, u32) {
        let mut res = vec![0u32; a.len()];
        let mut rem: u64 = 0;
        for i in (0..a.len()).rev() {
            let cur = rem * BASE + a[i] as u64;
            res[i] = (cur / d as u64) as u32;
            rem = cur % d as u64;
        }
        while res.len() > 0 && *res.last().unwrap() == 0 { res.pop(); }
        (res, rem as u32)
    }

    fn to_string_mag(limbs: &[u32]) -> String {
        if limbs.is_empty() { return "0".to_string(); }
        let mut s = String::new();
        s.push_str(&limbs.last().unwrap().to_string());
        for i in (0..limbs.len()-1).rev() {
            s.push_str(&format!("{:09}", limbs[i]));
        }
        s
    }

    fn to_string(&self) -> String {
        if self.is_zero() { return "0".to_string(); }
        let mut s = String::new();
        if self.neg { s.push('-'); }
        s.push_str(&Self::to_string_mag(&self.limbs));
        s
    }

    fn negate(&self) -> BigInt {
        if self.is_zero() { return self.clone(); }
        BigInt { neg: !self.neg, limbs: self.limbs.clone() }
    }

    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            BigInt { neg: self.neg, limbs: Self::add_mag(&self.limbs, &other.limbs) }
        } else {
            match Self::cmp_mag(&self.limbs, &other.limbs) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => BigInt { neg: self.neg, limbs: Self::sub_mag(&self.limbs, &other.limbs) },
                std::cmp::Ordering::Less => BigInt { neg: other.neg, limbs: Self::sub_mag(&other.limbs, &self.limbs) },
            }
        }
    }

    fn sub(&self, other: &BigInt) -> BigInt {
        self.add(&other.negate())
    }

    fn mul(&self, other: &BigInt) -> BigInt {
        let limbs = Self::mul_mag(&self.limbs, &other.limbs);
        let neg = if limbs.is_empty() { false } else { self.neg != other.neg };
        BigInt { neg, limbs }
    }

    // Truncating division
    fn div(&self, other: &BigInt) -> BigInt {
        // long division of magnitudes
        let (q, _r) = divmod_mag(&self.limbs, &other.limbs);
        let neg = if q.is_empty() { false } else { self.neg != other.neg };
        BigInt { neg, limbs: q }
    }

    fn rem(&self, other: &BigInt) -> BigInt {
        let (_q, r) = divmod_mag(&self.limbs, &other.limbs);
        let neg = if r.is_empty() { false } else { self.neg };
        BigInt { neg, limbs: r }
    }
}

// Long division of magnitudes: returns (quotient, remainder)
fn divmod_mag(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
    if a.is_empty() { return (Vec::new(), Vec::new()); }
    if b.is_empty() { panic!("division by zero"); }
    if BigInt::cmp_mag(a, b) == std::cmp::Ordering::Less {
        return (Vec::new(), a.to_vec());
    }
    if b.len() == 1 {
        let (q, r) = BigInt::divmod_small(a, b[0]);
        let mut rem = Vec::new();
        if r != 0 { rem.push(r); }
        return (q, rem);
    }
    // General long division using base-1e9 limbs, schoolbook with binary search per limb.
    // Convert to base 1e9 division. Use algorithm: process limbs from most significant.
    let mut quotient = vec![0u32; a.len()];
    let mut rem: Vec<u32> = Vec::new();
    for i in (0..a.len()).rev() {
        // rem = rem * BASE + a[i]
        if !rem.is_empty() {
            rem.insert(0, a[i]);
        } else if a[i] != 0 {
            rem.push(a[i]);
        }
        // trim leading zeros (high)
        while rem.len() > 0 && *rem.last().unwrap() == 0 { rem.pop(); }
        // find q such that b*q <= rem < b*(q+1)
        // binary search q in [0, BASE-1]
        let mut lo: u64 = 0;
        let mut hi: u64 = BASE - 1;
        let mut best: u64 = 0;
        while lo <= hi {
            let mid = (lo + hi) / 2;
            let prod = BigInt::mul_mag(b, &[mid as u32]);
            match BigInt::cmp_mag(&prod, &rem) {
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
        quotient[i] = best as u32;
        if best > 0 {
            let prod = BigInt::mul_mag(b, &[best as u32]);
            rem = BigInt::sub_mag(&rem, &prod);
        }
    }
    while quotient.len() > 0 && *quotient.last().unwrap() == 0 { quotient.pop(); }
    while rem.len() > 0 && *rem.last().unwrap() == 0 { rem.pop(); }
    (quotient, rem)
}

struct Parser<'a> {
    tokens: &'a [Token],
    pos: usize,
    div0: bool,
}

impl<'a> Parser<'a> {
    fn peek(&self) -> Option<&Token> {
        self.tokens.get(self.pos)
    }
    fn advance(&mut self) -> Option<&Token> {
        let t = self.tokens.get(self.pos);
        if t.is_some() { self.pos += 1; }
        t
    }

    fn parse_expr(&mut self) -> Option<BigInt> {
        let mut left = self.parse_term()?;
        loop {
            match self.peek() {
                Some(Token::Plus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = left.add(&right);
                }
                Some(Token::Minus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = left.sub(&right);
                }
                _ => break,
            }
        }
        Some(left)
    }

    fn parse_term(&mut self) -> Option<BigInt> {
        let mut left = self.parse_unary()?;
        loop {
            match self.peek() {
                Some(Token::Star) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = left.mul(&right);
                }
                Some(Token::Slash) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    if right.is_zero() { self.div0 = true; return Some(BigInt::zero()); }
                    left = left.div(&right);
                }
                Some(Token::Percent) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    if right.is_zero() { self.div0 = true; return Some(BigInt::zero()); }
                    left = left.rem(&right);
                }
                _ => break,
            }
        }
        Some(left)
    }

    fn parse_unary(&mut self) -> Option<BigInt> {
        match self.peek() {
            Some(Token::Minus) => {
                self.advance();
                let v = self.parse_unary()?;
                Some(v.negate())
            }
            _ => self.parse_atom(),
        }
    }

    fn parse_atom(&mut self) -> Option<BigInt> {
        match self.peek().cloned() {
            Some(Token::Num(s)) => {
                self.advance();
                Some(BigInt::from_str(&s))
            }
            Some(Token::LParen) => {
                self.advance();
                let v = self.parse_expr()?;
                match self.peek() {
                    Some(Token::RParen) => { self.advance(); Some(v) }
                    _ => None,
                }
            }
            _ => None,
        }
    }
}

fn eval_line(line: &str) -> String {
    let tokens = match tokenize(line) {
        Some(t) => t,
        None => return "ERR parse".to_string(),
    };
    if tokens.is_empty() {
        return "ERR parse".to_string();
    }
    let mut p = Parser { tokens: &tokens, pos: 0, div0: false };
    let result = p.parse_expr();
    match result {
        Some(v) => {
            if p.pos != tokens.len() {
                return "ERR parse".to_string();
            }
            if p.div0 {
                return "ERR div0".to_string();
            }
            v.to_string()
        }
        None => "ERR parse".to_string(),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in input.lines() {
        if line.trim().is_empty() {
            continue;
        }
        let res = eval_line(line);
        writeln!(out, "{}", res).unwrap();
    }
}
