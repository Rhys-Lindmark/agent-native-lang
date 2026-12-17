use std::io::{self, Read, Write};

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
    let bytes = s.as_bytes();
    let mut i = 0;
    let mut toks = Vec::new();
    while i < bytes.len() {
        let c = bytes[i];
        match c {
            b' ' | b'\t' | b'\r' | b'\n' => {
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

// Big signed integer using base 10^9 limbs, little-endian.
#[derive(Debug, Clone)]
struct BigInt {
    neg: bool,
    mag: Vec<u32>, // base 1e9, little-endian, no trailing zeros (except zero -> empty)
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> BigInt { BigInt { neg: false, mag: Vec::new() } }

    fn from_u64(mut v: u64) -> BigInt {
        if v == 0 { return BigInt::zero(); }
        let mut mag = Vec::new();
        while v > 0 {
            mag.push((v % BASE) as u32);
            v /= BASE;
        }
        BigInt { neg: false, mag }
    }

    fn from_str(s: &str) -> BigInt {
        let mut mag: Vec<u32> = Vec::new();
        let bytes = s.as_bytes();
        let mut i = bytes.len();
        while i > 0 {
            let start = if i >= 9 { i - 9 } else { 0 };
            let chunk = &s[start..i];
            let v: u32 = chunk.parse().unwrap();
            mag.push(v);
            i = start;
        }
        while mag.len() > 1 && *mag.last().unwrap() == 0 {
            mag.pop();
        }
        if mag.len() == 1 && mag[0] == 0 {
            mag.clear();
        }
        BigInt { neg: false, mag }
    }

    fn is_zero(&self) -> bool { self.mag.is_empty() }

    fn trim(&mut self) {
        while self.mag.len() > 1 && *self.mag.last().unwrap() == 0 {
            self.mag.pop();
        }
        if self.mag.len() == 1 && self.mag[0] == 0 {
            self.mag.clear();
        }
        if self.mag.is_empty() { self.neg = false; }
    }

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
        let mut res = Vec::with_capacity(std::cmp::max(a.len(), b.len()) + 1);
        let mut carry = 0u64;
        for i in 0..std::cmp::max(a.len(), b.len()) {
            let av = if i < a.len() { a[i] as u64 } else { 0 };
            let bv = if i < b.len() { b[i] as u64 } else { 0 };
            let s = av + bv + carry;
            res.push((s % BASE) as u32);
            carry = s / BASE;
        }
        if carry > 0 { res.push(carry as u32); }
        res
    }

    // requires a >= b
    fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        let mut res = Vec::with_capacity(a.len());
        let mut borrow = 0i64;
        for i in 0..a.len() {
            let av = a[i] as i64;
            let bv = if i < b.len() { b[i] as i64 } else { 0 };
            let mut d = av - bv - borrow;
            if d < 0 { d += BASE as i64; borrow = 1; } else { borrow = 0; }
            res.push(d as u32);
        }
        while res.len() > 1 && *res.last().unwrap() == 0 { res.pop(); }
        if res.len() == 1 && res[0] == 0 { res.clear(); }
        res
    }

    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            let mag = BigInt::add_mag(&self.mag, &other.mag);
            let mut r = BigInt { neg: self.neg, mag };
            r.trim();
            r
        } else {
            match BigInt::cmp_mag(&self.mag, &other.mag) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    let mag = BigInt::sub_mag(&self.mag, &other.mag);
                    let mut r = BigInt { neg: self.neg, mag };
                    r.trim();
                    r
                }
                std::cmp::Ordering::Less => {
                    let mag = BigInt::sub_mag(&other.mag, &self.mag);
                    let mut r = BigInt { neg: other.neg, mag };
                    r.trim();
                    r
                }
            }
        }
    }

    fn neg(&self) -> BigInt {
        if self.is_zero() { return BigInt::zero(); }
        BigInt { neg: !self.neg, mag: self.mag.clone() }
    }

    fn sub(&self, other: &BigInt) -> BigInt {
        self.add(&other.neg())
    }

    fn mul(&self, other: &BigInt) -> BigInt {
        if self.is_zero() || other.is_zero() { return BigInt::zero(); }
        let mut res = vec![0u64; self.mag.len() + other.mag.len()];
        for i in 0..self.mag.len() {
            let mut carry = 0u64;
            let a = self.mag[i] as u64;
            for j in 0..other.mag.len() {
                let b = other.mag[j] as u64;
                let cur = res[i + j] + a * b + carry;
                res[i + j] = cur % BASE;
                carry = cur / BASE;
            }
            let mut k = i + other.mag.len();
            while carry > 0 {
                let cur = res[k] + carry;
                res[k] = cur % BASE;
                carry = cur / BASE;
                k += 1;
            }
        }
        let mut mag: Vec<u32> = res.iter().map(|&x| x as u32).collect();
        while mag.len() > 1 && *mag.last().unwrap() == 0 { mag.pop(); }
        if mag.len() == 1 && mag[0] == 0 { mag.clear(); }
        let mut r = BigInt { neg: self.neg != other.neg, mag };
        r.trim();
        r
    }

    // divide magnitude by small u32, return (quotient, remainder)
    fn divmod_small(mag: &[u32], d: u32) -> (Vec<u32>, u32) {
        let mut q = vec![0u32; mag.len()];
        let mut rem: u64 = 0;
        for i in (0..mag.len()).rev() {
            let cur = rem * BASE + mag[i] as u64;
            q[i] = (cur / d as u64) as u32;
            rem = cur % d as u64;
        }
        while q.len() > 1 && *q.last().unwrap() == 0 { q.pop(); }
        if q.len() == 1 && q[0] == 0 { q.clear(); }
        (q, rem as u32)
    }

    // Divide self by other (truncating toward zero). Returns (q, r) with r same sign as self.
    fn divmod(&self, other: &BigInt) -> Option<(BigInt, BigInt)> {
        if other.is_zero() { return None; }
        // Truncating division: sign(q) = sign(self)*sign(other), sign(r) = sign(self)
        // Compute on magnitudes.
        let (q_mag, r_mag) = Self::divmod_mag(&self.mag, &other.mag);
        let q = BigInt { neg: self.neg != other.neg, mag: q_mag };
        let r = BigInt { neg: self.neg, mag: r_mag };
        let mut q = q; q.trim();
        let mut r = r; r.trim();
        Some((q, r))
    }

    fn divmod_mag(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
        if BigInt::cmp_mag(a, b) == std::cmp::Ordering::Less {
            return (Vec::new(), a.to_vec());
        }
        // Long division. Use simple schoolbook with base 1e9.
        // Normalize by estimating quotient digit.
        let mut rem: Vec<u32> = Vec::new();
        let mut q: Vec<u32> = vec![0u32; a.len()];
        for i in (0..a.len()).rev() {
            rem.insert(0, a[i]);
            // trim rem
            while rem.len() > 1 && *rem.last().unwrap() == 0 { rem.pop(); }
            if rem.len() == 1 && rem[0] == 0 { rem.clear(); }

            // Find digit d in [0, BASE-1] such that d*b <= rem < (d+1)*b
            // Binary search
            let mut lo: u64 = 0;
            let mut hi: u64 = BASE - 1;
            let mut best: u64 = 0;
            while lo <= hi {
                let mid = (lo + hi) / 2;
                let prod = Self::mul_mag_small(b, mid as u32);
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
            q[i] = best as u32;
            // rem -= best * b
            let prod = Self::mul_mag_small(b, best as u32);
            rem = BigInt::sub_mag(&rem, &prod);
        }
        while q.len() > 1 && *q.last().unwrap() == 0 { q.pop(); }
        if q.len() == 1 && q[0] == 0 { q.clear(); }
        (q, rem)
    }

    fn mul_mag_small(a: &[u32], m: u32) -> Vec<u32> {
        if m == 0 || a.is_empty() { return Vec::new(); }
        let mut res = Vec::with_capacity(a.len() + 1);
        let mut carry = 0u64;
        for &x in a {
            let cur = x as u64 * m as u64 + carry;
            res.push((cur % BASE) as u32);
            carry = cur / BASE;
        }
        while carry > 0 {
            res.push((carry % BASE) as u32);
            carry /= BASE;
        }
        while res.len() > 1 && *res.last().unwrap() == 0 { res.pop(); }
        res
    }

    fn to_string(&self) -> String {
        if self.is_zero() { return "0".to_string(); }
        let mut s = String::new();
        if self.neg { s.push('-'); }
        let mut it = self.mag.iter().rev();
        if let Some(first) = it.next() {
            s.push_str(&first.to_string());
        }
        for x in it {
            s.push_str(&format!("{:09}", x));
        }
        s
    }
}

struct Parser<'a> {
    toks: &'a [Tok],
    pos: usize,
}

impl<'a> Parser<'a> {
    fn peek(&self) -> Option<&Tok> {
        self.toks.get(self.pos)
    }

    fn advance(&mut self) -> Option<&Tok> {
        let t = self.toks.get(self.pos);
        if t.is_some() { self.pos += 1; }
        t
    }

    fn parse_expr(&mut self) -> Option<Expr> {
        let mut left = self.parse_term()?;
        loop {
            match self.peek() {
                Some(Tok::Plus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = Expr::Add(Box::new(left), Box::new(right));
                }
                Some(Tok::Minus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = Expr::Sub(Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Some(left)
    }

    fn parse_term(&mut self) -> Option<Expr> {
        let mut left = self.parse_unary()?;
        loop {
            match self.peek() {
                Some(Tok::Star) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Expr::Mul(Box::new(left), Box::new(right));
                }
                Some(Tok::Slash) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Expr::Div(Box::new(left), Box::new(right));
                }
                Some(Tok::Percent) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Expr::Mod(Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Some(left)
    }

    fn parse_unary(&mut self) -> Option<Expr> {
        match self.peek() {
            Some(Tok::Minus) => {
                self.advance();
                let inner = self.parse_unary()?;
                Some(Expr::Neg(Box::new(inner)))
            }
            _ => self.parse_atom(),
        }
    }

    fn parse_atom(&mut self) -> Option<Expr> {
        match self.peek().cloned() {
            Some(Tok::Num(s)) => {
                self.advance();
                Some(Expr::Num(BigInt::from_str(&s)))
            }
            Some(Tok::LParen) => {
                self.advance();
                let e = self.parse_expr()?;
                match self.peek() {
                    Some(Tok::RParen) => { self.advance(); Some(e) }
                    _ => None,
                }
            }
            _ => None,
        }
    }
}

#[derive(Debug)]
enum Expr {
    Num(BigInt),
    Add(Box<Expr>, Box<Expr>),
    Sub(Box<Expr>, Box<Expr>),
    Mul(Box<Expr>, Box<Expr>),
    Div(Box<Expr>, Box<Expr>),
    Mod(Box<Expr>, Box<Expr>),
    Neg(Box<Expr>),
}

enum EvalErr { Div0 }

fn eval(e: &Expr) -> Result<BigInt, EvalErr> {
    match e {
        Expr::Num(b) => Ok(b.clone()),
        Expr::Add(a, b) => Ok(eval(a)?.add(&eval(b)?)),
        Expr::Sub(a, b) => Ok(eval(a)?.sub(&eval(b)?)),
        Expr::Mul(a, b) => Ok(eval(a)?.mul(&eval(b)?)),
        Expr::Neg(a) => Ok(eval(a)?.neg()),
        Expr::Div(a, b) => {
            let av = eval(a)?;
            let bv = eval(b)?;
            match av.divmod(&bv) {
                Some((q, _)) => Ok(q),
                None => Err(EvalErr::Div0),
            }
        }
        Expr::Mod(a, b) => {
            let av = eval(a)?;
            let bv = eval(b)?;
            match av.divmod(&bv) {
                Some((_, r)) => Ok(r),
                None => Err(EvalErr::Div0),
            }
        }
    }
}

fn process_line(line: &str) -> String {
    let toks = match tokenize(line) {
        Some(t) => t,
        None => return "ERR parse".to_string(),
    };
    if toks.is_empty() {
        return String::new(); // shouldn't happen, blank lines filtered
    }
    let mut p = Parser { toks: &toks, pos: 0 };
    let expr = match p.parse_expr() {
        Some(e) => e,
        None => return "ERR parse".to_string(),
    };
    if p.pos != toks.len() {
        return "ERR parse".to_string();
    }
    match eval(&expr) {
        Ok(v) => v.to_string(),
        Err(EvalErr::Div0) => "ERR div0".to_string(),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).ok();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in input.lines() {
        if line.trim().is_empty() { continue; }
        let res = process_line(line);
        writeln!(out, "{}", res).ok();
    }
}
