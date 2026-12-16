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
    let mut toks = Vec::new();
    let bytes = s.as_bytes();
    let mut i = 0;
    while i < bytes.len() {
        let c = bytes[i] as char;
        match c {
            ' ' | '\t' | '\r' | '\n' => {
                i += 1;
            }
            '+' => {
                toks.push(Tok::Plus);
                i += 1;
            }
            '-' => {
                toks.push(Tok::Minus);
                i += 1;
            }
            '*' => {
                toks.push(Tok::Star);
                i += 1;
            }
            '/' => {
                toks.push(Tok::Slash);
                i += 1;
            }
            '%' => {
                toks.push(Tok::Percent);
                i += 1;
            }
            '(' => {
                toks.push(Tok::LParen);
                i += 1;
            }
            ')' => {
                toks.push(Tok::RParen);
                i += 1;
            }
            '0'..='9' => {
                let start = i;
                while i < bytes.len() && (bytes[i] as char).is_ascii_digit() {
                    i += 1;
                }
                toks.push(Tok::Num(s[start..i].to_string()));
                // Reject if next char is alphanumeric (invalid token)
                if i < bytes.len() {
                    let nc = bytes[i] as char;
                    if nc.is_ascii_alphanumeric() || nc == '_' {
                        return None;
                    }
                }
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
        if t.is_some() {
            self.pos += 1;
        }
        t
    }

    // Returns Ok(Some(expr)) if parsed, Ok(None) if no expression at this position,
    // Err(()) if syntax error.
    fn parse_expr(&mut self) -> Result<Option<Expr>, ()> {
        let mut left = match self.parse_term()? {
            Some(e) => e,
            None => return Ok(None),
        };
        loop {
            match self.peek() {
                Some(Tok::Plus) => {
                    self.advance();
                    let right = self.parse_term()?.ok_or(())?;
                    left = Expr::Bin(Op::Add, Box::new(left), Box::new(right));
                }
                Some(Tok::Minus) => {
                    self.advance();
                    let right = self.parse_term()?.ok_or(())?;
                    left = Expr::Bin(Op::Sub, Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Ok(Some(left))
    }

    fn parse_term(&mut self) -> Result<Option<Expr>, ()> {
        let mut left = match self.parse_unary()? {
            Some(e) => e,
            None => return Ok(None),
        };
        loop {
            match self.peek() {
                Some(Tok::Star) => {
                    self.advance();
                    let right = self.parse_unary()?.ok_or(())?;
                    left = Expr::Bin(Op::Mul, Box::new(left), Box::new(right));
                }
                Some(Tok::Slash) => {
                    self.advance();
                    let right = self.parse_unary()?.ok_or(())?;
                    left = Expr::Bin(Op::Div, Box::new(left), Box::new(right));
                }
                Some(Tok::Percent) => {
                    self.advance();
                    let right = self.parse_unary()?.ok_or(())?;
                    left = Expr::Bin(Op::Mod, Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Ok(Some(left))
    }

    fn parse_unary(&mut self) -> Result<Option<Expr>, ()> {
        match self.peek() {
            Some(Tok::Minus) => {
                self.advance();
                let inner = self.parse_unary()?.ok_or(())?;
                Ok(Some(Expr::Neg(Box::new(inner))))
            }
            _ => self.parse_atom(),
        }
    }

    fn parse_atom(&mut self) -> Result<Option<Expr>, ()> {
        match self.peek() {
            Some(Tok::Num(_)) => {
                if let Some(Tok::Num(s)) = self.advance() {
                    Ok(Some(Expr::Num(s)))
                } else {
                    unreachable!()
                }
            }
            Some(Tok::LParen) => {
                self.advance();
                let inner = self.parse_expr()?.ok_or(())?;
                match self.peek() {
                    Some(Tok::RParen) => {
                        self.advance();
                        Ok(Some(inner))
                    }
                    _ => Err(()),
                }
            }
            _ => Ok(None),
        }
    }
}

#[derive(Debug, Clone, Copy)]
enum Op {
    Add,
    Sub,
    Mul,
    Div,
    Mod,
}

#[derive(Debug, Clone)]
enum Expr {
    Num(String),
    Neg(Box<Expr>),
    Bin(Op, Box<Expr>, Box<Expr>),
}

// Big integer represented as sign + magnitude (Vec<u32> little-endian base 1e9)
#[derive(Debug, Clone)]
struct BigInt {
    neg: bool,
    mag: Vec<u32>, // little-endian, base 1e9, normalized (no trailing zeros, zero => empty)
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self {
        BigInt { neg: false, mag: Vec::new() }
    }
    fn from_u64(mut n: u64) -> Self {
        if n == 0 {
            return Self::zero();
        }
        let mut mag = Vec::new();
        while n > 0 {
            mag.push((n % BASE) as u32);
            n /= BASE;
        }
        BigInt { neg: false, mag }
    }
    fn from_str(s: &str) -> Self {
        let mut mag = Vec::new();
        let bytes = s.as_bytes();
        let mut i = bytes.len();
        while i > 0 {
            let start = if i >= 9 { i - 9 } else { 0 };
            let part = &s[start..i];
            let v: u32 = part.parse().unwrap();
            mag.push(v);
            i = start;
        }
        let mut r = BigInt { neg: false, mag };
        r.normalize();
        r
    }
    fn normalize(&mut self) {
        while let Some(&0) = self.mag.last() {
            self.mag.pop();
        }
        if self.mag.is_empty() {
            self.neg = false;
        }
    }
    fn is_zero(&self) -> bool {
        self.mag.is_empty()
    }
    fn cmp_mag(a: &[u32], b: &[u32]) -> std::cmp::Ordering {
        use std::cmp::Ordering;
        if a.len() != b.len() {
            return a.len().cmp(&b.len());
        }
        for i in (0..a.len()).rev() {
            if a[i] != b[i] {
                return a[i].cmp(&b[i]);
            }
        }
        Ordering::Equal
    }
    fn add_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        let mut r = Vec::new();
        let mut carry = 0u64;
        let n = a.len().max(b.len());
        for i in 0..n {
            let x = if i < a.len() { a[i] as u64 } else { 0 };
            let y = if i < b.len() { b[i] as u64 } else { 0 };
            let s = x + y + carry;
            r.push((s % BASE) as u32);
            carry = s / BASE;
        }
        if carry > 0 {
            r.push(carry as u32);
        }
        r
    }
    // requires a >= b
    fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        let mut r = Vec::new();
        let mut borrow = 0i64;
        for i in 0..a.len() {
            let x = a[i] as i64;
            let y = if i < b.len() { b[i] as i64 } else { 0 };
            let mut d = x - y - borrow;
            if d < 0 {
                d += BASE as i64;
                borrow = 1;
            } else {
                borrow = 0;
            }
            r.push(d as u32);
        }
        // normalize
        while let Some(&0) = r.last() {
            r.pop();
        }
        r
    }
    fn mul_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        if a.is_empty() || b.is_empty() {
            return Vec::new();
        }
        let mut r = vec![0u64; a.len() + b.len()];
        for i in 0..a.len() {
            let mut carry = 0u64;
            for j in 0..b.len() {
                let cur = r[i + j] + (a[i] as u64) * (b[j] as u64) + carry;
                r[i + j] = cur % BASE;
                carry = cur / BASE;
            }
            let mut k = i + b.len();
            while carry > 0 {
                let cur = r[k] + carry;
                r[k] = cur % BASE;
                carry = cur / BASE;
                k += 1;
            }
        }
        let mut res: Vec<u32> = r.into_iter().map(|x| x as u32).collect();
        while let Some(&0) = res.last() {
            res.pop();
        }
        res
    }
    // Long division: returns (quotient, remainder) of magnitudes
    fn divmod_mag(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
        // b must be nonzero
        if Self::cmp_mag(a, b) == std::cmp::Ordering::Less {
            return (Vec::new(), a.to_vec());
        }
        let mut q = vec![0u32; a.len()];
        let mut rem: Vec<u32> = Vec::new();
        for i in (0..a.len()).rev() {
            // rem = rem * BASE + a[i]
            rem.insert(0, a[i]);
            while let Some(&0) = rem.last() {
                rem.pop();
            }
            // binary search digit
            let mut lo = 0u32;
            let mut hi = BASE as u32 - 1;
            let mut best = 0u32;
            let mut best_rem: Vec<u32> = Vec::new();
            // find largest d such that b*d <= rem
            while lo <= hi {
                let mid = lo + (hi - lo) / 2;
                let prod = Self::mul_mag(b, &Self::from_u64(mid as u64).mag);
                if Self::cmp_mag(&prod, &rem) != std::cmp::Ordering::Greater {
                    best = mid;
                    best_rem = Self::sub_mag(&rem, &prod);
                    if mid == u32::MAX { break; }
                    lo = mid + 1;
                } else {
                    if mid == 0 { break; }
                    hi = mid - 1;
                }
            }
            q[i] = best;
            rem = best_rem;
        }
        while let Some(&0) = q.last() {
            q.pop();
        }
        (q, rem)
    }
    fn negate(&self) -> Self {
        if self.is_zero() {
            return Self::zero();
        }
        BigInt { neg: !self.neg, mag: self.mag.clone() }
    }
    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            let mag = Self::add_mag(&self.mag, &other.mag);
            let mut r = BigInt { neg: self.neg, mag };
            r.normalize();
            r
        } else {
            match Self::cmp_mag(&self.mag, &other.mag) {
                std::cmp::Ordering::Equal => Self::zero(),
                std::cmp::Ordering::Greater => {
                    let mag = Self::sub_mag(&self.mag, &other.mag);
                    let mut r = BigInt { neg: self.neg, mag };
                    r.normalize();
                    r
                }
                std::cmp::Ordering::Less => {
                    let mag = Self::sub_mag(&other.mag, &self.mag);
                    let mut r = BigInt { neg: other.neg, mag };
                    r.normalize();
                    r
                }
            }
        }
    }
    fn sub(&self, other: &BigInt) -> BigInt {
        self.add(&other.negate())
    }
    fn mul(&self, other: &BigInt) -> BigInt {
        let mag = Self::mul_mag(&self.mag, &other.mag);
        let mut r = BigInt { neg: self.neg != other.neg, mag };
        r.normalize();
        r
    }
    // truncating division (toward zero)
    fn div_trunc(&self, other: &BigInt) -> BigInt {
        let (q, _) = Self::divmod_mag(&self.mag, &other.mag);
        let mut r = BigInt { neg: self.neg != other.neg, mag: q };
        r.normalize();
        r
    }
    // remainder with sign of dividend
    fn rem(&self, other: &BigInt) -> BigInt {
        let (_, r) = Self::divmod_mag(&self.mag, &other.mag);
        let mut res = BigInt { neg: self.neg, mag: r };
        res.normalize();
        res
    }
    fn to_string(&self) -> String {
        if self.mag.is_empty() {
            return "0".to_string();
        }
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        s.push_str(&self.mag.last().unwrap().to_string());
        for i in (0..self.mag.len() - 1).rev() {
            s.push_str(&format!("{:09}", self.mag[i]));
        }
        s
    }
}

fn eval(e: &Expr) -> Result<BigInt, ()> {
    match e {
        Expr::Num(s) => Ok(BigInt::from_str(s)),
        Expr::Neg(inner) => Ok(eval(inner)?.negate()),
        Expr::Bin(op, l, r) => {
            let a = eval(l)?;
            let b = eval(r)?;
            match op {
                Op::Add => Ok(a.add(&b)),
                Op::Sub => Ok(a.sub(&b)),
                Op::Mul => Ok(a.mul(&b)),
                Op::Div => {
                    if b.is_zero() {
                        Err(())
                    } else {
                        Ok(a.div_trunc(&b))
                    }
                }
                Op::Mod => {
                    if b.is_zero() {
                        Err(())
                    } else {
                        Ok(a.rem(&b))
                    }
                }
            }
        }
    }
}

fn process_line(line: &str, out: &mut dyn Write) {
    let trimmed = line.trim();
    if trimmed.is_empty() {
        return;
    }
    let toks = match tokenize(trimmed) {
        Some(t) => t,
        None => {
            writeln!(out, "ERR parse").unwrap();
            return;
        }
    };
    if toks.is_empty() {
        return;
    }
    let mut p = Parser { toks, pos: 0 };
    let expr = match p.parse_expr() {
        Ok(Some(e)) => e,
        _ => {
            writeln!(out, "ERR parse").unwrap();
            return;
        }
    };
    if p.pos != p.toks.len() {
        writeln!(out, "ERR parse").unwrap();
        return;
    }
    match eval(&expr) {
        Ok(v) => writeln!(out, "{}", v.to_string()).unwrap(),
        Err(()) => writeln!(out, "ERR div0").unwrap(),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in input.lines() {
        process_line(line, &mut out);
    }
    out.flush().unwrap();
}
