use std::io::{self, Read};

#[derive(Debug, Clone, PartialEq)]
enum Tok {
    Num(String),
    Plus,
    Minus,
    Star,
    Slash,
    Percent,
    LParen,
    RParen,
}

fn tokenize(s: &str) -> Option<Vec<Tok>> {
    let mut toks = Vec::new();
    let bytes = s.as_bytes();
    let mut i = 0;
    while i < bytes.len() {
        let c = bytes[i];
        match c {
            b' ' | b'\t' | b'\r' => {
                i += 1;
            }
            b'+' => { toks.push(Tok::Plus); i += 1; }
            b'-' => { toks.push(Tok::Minus); i += 1; }
            b'*' => { toks.push(Tok::Star); i += 1; }
            b'/' => { toks.push(Tok::Slash); i += 1; }
            b'%' => { toks.push(Tok::Percent); i += 1; }
            b'(' => { toks.push(Tok::LParen); i += 1; }
            b')' => { toks.push(Tok::RParen); i += 1; }
            b'0'..=b'9' => {
                let start = i;
                while i < bytes.len() && bytes[i].is_ascii_digit() {
                    i += 1;
                }
                toks.push(Tok::Num(s[start..i].to_string()));
            }
            _ => return None,
        }
    }
    Some(toks)
}

struct Parser {
    toks: Vec<Tok>,
    pos: usize,
}

impl Parser {
    fn peek(&self) -> Option<&Tok> {
        self.toks.get(self.pos)
    }
    fn advance(&mut self) -> Option<Tok> {
        let t = self.toks.get(self.pos).cloned();
        if t.is_some() { self.pos += 1; }
        t
    }

    fn parse_expr(&mut self) -> Option<Ast> {
        let mut left = self.parse_term()?;
        loop {
            match self.peek() {
                Some(Tok::Plus) => { self.advance(); let r = self.parse_term()?; left = Ast::Add(Box::new(left), Box::new(r)); }
                Some(Tok::Minus) => { self.advance(); let r = self.parse_term()?; left = Ast::Sub(Box::new(left), Box::new(r)); }
                _ => break,
            }
        }
        Some(left)
    }

    fn parse_term(&mut self) -> Option<Ast> {
        let mut left = self.parse_unary()?;
        loop {
            match self.peek() {
                Some(Tok::Star) => { self.advance(); let r = self.parse_unary()?; left = Ast::Mul(Box::new(left), Box::new(r)); }
                Some(Tok::Slash) => { self.advance(); let r = self.parse_unary()?; left = Ast::Div(Box::new(left), Box::new(r)); }
                Some(Tok::Percent) => { self.advance(); let r = self.parse_unary()?; left = Ast::Mod(Box::new(left), Box::new(r)); }
                _ => break,
            }
        }
        Some(left)
    }

    fn parse_unary(&mut self) -> Option<Ast> {
        if let Some(Tok::Minus) = self.peek() {
            self.advance();
            let e = self.parse_unary()?;
            Some(Ast::Neg(Box::new(e)))
        } else {
            self.parse_atom()
        }
    }

    fn parse_atom(&mut self) -> Option<Ast> {
        match self.advance()? {
            Tok::Num(s) => Some(Ast::Num(s)),
            Tok::LParen => {
                let e = self.parse_expr()?;
                match self.advance()? {
                    Tok::RParen => Some(e),
                    _ => None,
                }
            }
            _ => None,
        }
    }
}

#[derive(Debug)]
enum Ast {
    Num(String),
    Neg(Box<Ast>),
    Add(Box<Ast>, Box<Ast>),
    Sub(Box<Ast>, Box<Ast>),
    Mul(Box<Ast>, Box<Ast>),
    Div(Box<Ast>, Box<Ast>),
    Mod(Box<Ast>, Box<Ast>),
}

// Arbitrary precision signed integer using Vec<u8> magnitude (little-endian) and sign.
#[derive(Clone, Debug)]
struct BigInt {
    neg: bool,
    mag: Vec<u8>, // little-endian, no trailing zeros, empty means zero
}

impl BigInt {
    fn zero() -> Self { BigInt { neg: false, mag: Vec::new() } }
    fn from_digits(s: &str) -> Self {
        let mut mag: Vec<u8> = s.bytes().rev().map(|b| b - b'0').collect();
        while mag.last() == Some(&0) { mag.pop(); }
        BigInt { neg: false, mag }
    }
    fn is_zero(&self) -> bool { self.mag.is_empty() }
    fn cmp_mag(a: &[u8], b: &[u8]) -> std::cmp::Ordering {
        use std::cmp::Ordering::*;
        if a.len() != b.len() { return a.len().cmp(&b.len()); }
        for i in (0..a.len()).rev() {
            if a[i] != b[i] { return a[i].cmp(&b[i]); }
        }
        Equal
    }
    fn add_mag(a: &[u8], b: &[u8]) -> Vec<u8> {
        let mut r = Vec::with_capacity(a.len().max(b.len()) + 1);
        let mut carry = 0u16;
        for i in 0..a.len().max(b.len()) {
            let da = *a.get(i).unwrap_or(&0) as u16;
            let db = *b.get(i).unwrap_or(&0) as u16;
            let s = da + db + carry;
            r.push((s % 10) as u8);
            carry = s / 10;
        }
        if carry > 0 { r.push(carry as u8); }
        r
    }
    // requires a >= b
    fn sub_mag(a: &[u8], b: &[u8]) -> Vec<u8> {
        let mut r = Vec::with_capacity(a.len());
        let mut borrow = 0i16;
        for i in 0..a.len() {
            let da = a[i] as i16;
            let db = *b.get(i).unwrap_or(&0) as i16;
            let mut d = da - db - borrow;
            if d < 0 { d += 10; borrow = 1; } else { borrow = 0; }
            r.push(d as u8);
        }
        while r.last() == Some(&0) { r.pop(); }
        r
    }
    fn mul_mag(a: &[u8], b: &[u8]) -> Vec<u8> {
        if a.is_empty() || b.is_empty() { return Vec::new(); }
        let mut r = vec![0u32; a.len() + b.len()];
        for i in 0..a.len() {
            let mut carry = 0u32;
            for j in 0..b.len() {
                let cur = r[i + j] + (a[i] as u32) * (b[j] as u32) + carry;
                r[i + j] = cur % 10;
                carry = cur / 10;
            }
            let mut k = i + b.len();
            while carry > 0 {
                let cur = r[k] + carry;
                r[k] = cur % 10;
                carry = cur / 10;
                k += 1;
            }
        }
        let mut out: Vec<u8> = r.into_iter().map(|x| x as u8).collect();
        while out.last() == Some(&0) { out.pop(); }
        out
    }
    // divide magnitude by small u32, returning (quotient, remainder)
    fn divmod_small(a: &[u8], d: u32) -> (Vec<u8>, u32) {
        let mut q = vec![0u8; a.len()];
        let mut rem: u32 = 0;
        for i in (0..a.len()).rev() {
            let cur = rem * 10 + a[i] as u32;
            q[i] = (cur / d) as u8;
            rem = cur % d;
        }
        while q.last() == Some(&0) { q.pop(); }
        (q, rem)
    }
    // full division magnitude: returns (quotient, remainder)
    fn divmod_mag(a: &[u8], b: &[u8]) -> (Vec<u8>, Vec<u8>) {
        // long division
        if b.is_empty() { panic!("div by zero"); }
        if Self::cmp_mag(a, b) == std::cmp::Ordering::Less {
            return (Vec::new(), a.to_vec());
        }
        let mut q = vec![0u8; a.len()];
        let mut rem: Vec<u8> = Vec::new();
        for i in (0..a.len()).rev() {
            // rem = rem * 10 + a[i]
            if !(rem.is_empty() && a[i] == 0) {
                rem.insert(0, a[i]);
                if rem.last() == Some(&0) && rem.len() > 1 {
                    // trim leading zeros (which are at the end since little-endian)
                }
            }
            // normalize: remove trailing zeros
            while rem.last() == Some(&0) { rem.pop(); }
            // find largest d in 0..=9 such that b*d <= rem
            let mut d = 0u8;
            for cand in (0u8..=9).rev() {
                let prod = Self::mul_small(b, cand as u32);
                if Self::cmp_mag(&prod, &rem) != std::cmp::Ordering::Greater {
                    d = cand;
                    break;
                }
            }
            if d > 0 {
                let prod = Self::mul_small(b, d as u32);
                rem = Self::sub_mag(&rem, &prod);
            }
            q[i] = d;
        }
        while q.last() == Some(&0) { q.pop(); }
        while rem.last() == Some(&0) { rem.pop(); }
        (q, rem)
    }
    fn mul_small(a: &[u8], d: u32) -> Vec<u8> {
        if d == 0 || a.is_empty() { return Vec::new(); }
        let mut r = Vec::with_capacity(a.len() + 1);
        let mut carry = 0u32;
        for &x in a {
            let cur = (x as u32) * d + carry;
            r.push((cur % 10) as u8);
            carry = cur / 10;
        }
        while carry > 0 {
            r.push((carry % 10) as u8);
            carry /= 10;
        }
        while r.last() == Some(&0) { r.pop(); }
        r
    }
    fn negate(&self) -> Self {
        if self.is_zero() { return self.clone(); }
        BigInt { neg: !self.neg, mag: self.mag.clone() }
    }
    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            BigInt { neg: self.neg, mag: Self::add_mag(&self.mag, &other.mag) }
        } else {
            match Self::cmp_mag(&self.mag, &other.mag) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => BigInt { neg: self.neg, mag: Self::sub_mag(&self.mag, &other.mag) },
                std::cmp::Ordering::Less => BigInt { neg: other.neg, mag: Self::sub_mag(&other.mag, &self.mag) },
            }
        }
    }
    fn sub(&self, other: &BigInt) -> BigInt {
        self.add(&other.negate())
    }
    fn mul(&self, other: &BigInt) -> BigInt {
        let mag = Self::mul_mag(&self.mag, &other.mag);
        if mag.is_empty() { return BigInt::zero(); }
        BigInt { neg: self.neg != other.neg, mag }
    }
    // truncated division
    fn div(&self, other: &BigInt) -> BigInt {
        let (q, _) = Self::divmod_mag(&self.mag, &other.mag);
        if q.is_empty() { return BigInt::zero(); }
        BigInt { neg: self.neg != other.neg, mag: q }
    }
    // remainder with sign of dividend
    fn rem(&self, other: &BigInt) -> BigInt {
        let (_, r) = Self::divmod_mag(&self.mag, &other.mag);
        if r.is_empty() { return BigInt::zero(); }
        BigInt { neg: self.neg, mag: r }
    }
    fn to_string(&self) -> String {
        if self.is_zero() { return "0".to_string(); }
        let mut s = String::new();
        if self.neg { s.push('-'); }
        for &d in self.mag.iter().rev() {
            s.push((b'0' + d) as char);
        }
        s
    }
}

fn eval(a: &Ast) -> Result<BigInt, ()> {
    match a {
        Ast::Num(s) => Ok(BigInt::from_digits(s)),
        Ast::Neg(e) => Ok(eval(e)?.negate()),
        Ast::Add(l, r) => Ok(eval(l)?.add(&eval(r)?)),
        Ast::Sub(l, r) => Ok(eval(l)?.sub(&eval(r)?)),
        Ast::Mul(l, r) => Ok(eval(l)?.mul(&eval(r)?)),
        Ast::Div(l, r) => {
            let a = eval(l)?;
            let b = eval(r)?;
            if b.is_zero() { return Err(()); }
            Ok(a.div(&b))
        }
        Ast::Mod(l, r) => {
            let a = eval(l)?;
            let b = eval(r)?;
            if b.is_zero() { return Err(()); }
            Ok(a.rem(&b))
        }
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();
    for line in input.lines() {
        if line.trim().is_empty() { continue; }
        let toks = match tokenize(line) {
            Some(t) => t,
            None => { out.push_str("ERR parse\n"); continue; }
        };
        let mut p = Parser { toks, pos: 0 };
        let ast = match p.parse_expr() {
            Some(a) => a,
            None => { out.push_str("ERR parse\n"); continue; }
        };
        if p.pos != p.toks.len() {
            out.push_str("ERR parse\n");
            continue;
        }
        match eval(&ast) {
            Ok(v) => { out.push_str(&v.to_string()); out.push('\n'); }
            Err(()) => out.push_str("ERR div0\n"),
        }
    }
    print!("{}", out);
}
