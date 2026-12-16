use std::io::{self, Read, Write};

#[derive(Clone, Copy, PartialEq)]
enum Tok {
    Num,
    Plus,
    Minus,
    Star,
    Slash,
    Percent,
    LParen,
    RParen,
}

struct Lexer {
    tokens: Vec<(Tok, Vec<u8>)>,
}

fn is_digit(b: u8) -> bool {
    b.is_ascii_digit()
}

fn lex(input: &[u8]) -> Option<Vec<(Tok, Vec<u8>)>> {
    let mut tokens = Vec::new();
    let mut i = 0;
    let n = input.len();
    while i < n {
        let c = input[i];
        if c == b' ' || c == b'\t' {
            i += 1;
            continue;
        }
        if is_digit(c) {
            let start = i;
            while i < n && is_digit(input[i]) {
                i += 1;
            }
            tokens.push((Tok::Num, input[start..i].to_vec()));
        } else {
            let t = match c {
                b'+' => Tok::Plus,
                b'-' => Tok::Minus,
                b'*' => Tok::Star,
                b'/' => Tok::Slash,
                b'%' => Tok::Percent,
                b'(' => Tok::LParen,
                b')' => Tok::RParen,
                _ => return None,
            };
            tokens.push((t, vec![c]));
            i += 1;
        }
    }
    Some(tokens)
}

// Big integer as sign + magnitude (little-endian base 1e9)
#[derive(Clone)]
struct BigInt {
    neg: bool,
    mag: Vec<u32>, // little-endian, base 1e9, no trailing zeros (except zero itself: empty)
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> BigInt {
        BigInt { neg: false, mag: Vec::new() }
    }
    fn is_zero(&self) -> bool {
        self.mag.is_empty()
    }
    fn from_digits(digits: &[u8]) -> BigInt {
        let mut mag = Vec::new();
        let mut i = digits.len();
        while i > 0 {
            let start = i.saturating_sub(9);
            let mut v: u64 = 0;
            for &d in &digits[start..i] {
                v = v * 10 + (d - b'0') as u64;
            }
            mag.push(v as u32);
            i = start;
        }
        BigInt::normalize(BigInt { neg: false, mag })
    }
    fn normalize(mut b: BigInt) -> BigInt {
        while let Some(&0) = b.mag.last() {
            b.mag.pop();
        }
        if b.mag.is_empty() {
            b.neg = false;
        }
        b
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
        let mut r = Vec::with_capacity(a.len().max(b.len()) + 1);
        let mut carry: u64 = 0;
        let n = a.len().max(b.len());
        for i in 0..n {
            let av = if i < a.len() { a[i] as u64 } else { 0 };
            let bv = if i < b.len() { b[i] as u64 } else { 0 };
            let s = av + bv + carry;
            r.push((s % BASE) as u32);
            carry = s / BASE;
        }
        if carry > 0 {
            r.push(carry as u32);
        }
        r
    }
    // a >= b
    fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        let mut r = Vec::with_capacity(a.len());
        let mut borrow: i64 = 0;
        for i in 0..a.len() {
            let av = a[i] as i64;
            let bv = if i < b.len() { b[i] as i64 } else { 0 };
            let mut d = av - bv - borrow;
            if d < 0 {
                d += BASE as i64;
                borrow = 1;
            } else {
                borrow = 0;
            }
            r.push(d as u32);
        }
        r
    }
    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            let mag = Self::add_mag(&self.mag, &other.mag);
            BigInt::normalize(BigInt { neg: self.neg, mag })
        } else {
            match Self::cmp_mag(&self.mag, &other.mag) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    let mag = Self::sub_mag(&self.mag, &other.mag);
                    BigInt::normalize(BigInt { neg: self.neg, mag })
                }
                std::cmp::Ordering::Less => {
                    let mag = Self::sub_mag(&other.mag, &self.mag);
                    BigInt::normalize(BigInt { neg: other.neg, mag })
                }
            }
        }
    }
    fn neg(&self) -> BigInt {
        if self.is_zero() {
            BigInt::zero()
        } else {
            BigInt { neg: !self.neg, mag: self.mag.clone() }
        }
    }
    fn sub(&self, other: &BigInt) -> BigInt {
        self.add(&other.neg())
    }
    fn mul(&self, other: &BigInt) -> BigInt {
        if self.is_zero() || other.is_zero() {
            return BigInt::zero();
        }
        let mut r = vec![0u64; self.mag.len() + other.mag.len()];
        for i in 0..self.mag.len() {
            let mut carry: u64 = 0;
            for j in 0..other.mag.len() {
                let cur = r[i + j] + (self.mag[i] as u64) * (other.mag[j] as u64) + carry;
                r[i + j] = cur % BASE;
                carry = cur / BASE;
            }
            let mut k = i + other.mag.len();
            while carry > 0 {
                let cur = r[k] + carry;
                r[k] = cur % BASE;
                carry = cur / BASE;
                k += 1;
            }
        }
        let mag: Vec<u32> = r.into_iter().map(|x| x as u32).collect();
        BigInt::normalize(BigInt { neg: self.neg != other.neg, mag })
    }
    // Division: returns (quotient, remainder), truncated toward zero
    fn div_rem(&self, other: &BigInt) -> (BigInt, BigInt) {
        assert!(!other.is_zero());
        if self.is_zero() {
            return (BigInt::zero(), BigInt::zero());
        }
        let q_neg = self.neg != other.neg;
        let r_neg = self.neg;
        // unsigned long division on magnitudes
        let a = &self.mag;
        let b = &other.mag;
        if Self::cmp_mag(a, b) == std::cmp::Ordering::Less {
            return (BigInt::zero(), self.clone());
        }
        // normalize: divide using base 1e9, but easier: use base 1e9 with 64-bit intermediate
        // We'll do a simple algorithm: process digits from most significant
        let mut q: Vec<u32> = vec![0; a.len()];
        let mut rem: Vec<u32> = Vec::new();
        for i in (0..a.len()).rev() {
            // rem = rem * BASE + a[i]
            rem.insert(0, a[i]);
            // remove trailing zeros
            while let Some(&0) = rem.last() {
                if rem.len() == 1 { break; }
                rem.pop();
            }
            // binary search for quotient digit
            let mut lo: u64 = 0;
            let mut hi: u64 = BASE - 1;
            let mut best: u64 = 0;
            while lo <= hi {
                let mid = (lo + hi) / 2;
                // compute mid * b
                let mut prod = vec![0u64; b.len() + 1];
                let mut carry: u64 = 0;
                for j in 0..b.len() {
                    let cur = (b[j] as u64) * mid + carry;
                    prod[j] = cur % BASE;
                    carry = cur / BASE;
                }
                let mut k = b.len();
                while carry > 0 {
                    prod[k] += carry;
                    carry = prod[k] / BASE;
                    prod[k] %= BASE;
                    k += 1;
                }
                // trim
                while prod.len() > 1 && *prod.last().unwrap() == 0 {
                    prod.pop();
                }
                let prod_u32: Vec<u32> = prod.into_iter().map(|x| x as u32).collect();
                match Self::cmp_mag(&prod_u32, &rem) {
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
            if best > 0 {
                // rem -= best * b
                let mut prod = vec![0u64; b.len() + 1];
                let mut carry: u64 = 0;
                for j in 0..b.len() {
                    let cur = (b[j] as u64) * best + carry;
                    prod[j] = cur % BASE;
                    carry = cur / BASE;
                }
                let mut k = b.len();
                while carry > 0 {
                    prod[k] += carry;
                    carry = prod[k] / BASE;
                    prod[k] %= BASE;
                    k += 1;
                }
                while prod.len() > 1 && *prod.last().unwrap() == 0 {
                    prod.pop();
                }
                let prod_u32: Vec<u32> = prod.into_iter().map(|x| x as u32).collect();
                rem = Self::sub_mag(&rem, &prod_u32);
                while let Some(&0) = rem.last() {
                    rem.pop();
                }
            }
        }
        let mut quotient = BigInt::normalize(BigInt { neg: q_neg, mag: q });
        let mut remainder = BigInt::normalize(BigInt { neg: r_neg, mag: rem });
        // Adjust for truncation toward zero: if remainder nonzero and signs differ from quotient's expected, ...
        // Actually with magnitudes: quotient sign = q_neg, remainder sign = self.neg.
        // Truncation toward zero: quotient = trunc(a/b). We computed magnitude quotient, sign q_neg. That's correct for truncation.
        // Remainder = a - q*b, sign should match a. We have remainder magnitude = |a| - |q|*|b|, sign = self.neg. Correct.
        let _ = &mut quotient;
        let _ = &mut remainder;
        (quotient, remainder)
    }
    fn to_string(&self) -> String {
        if self.is_zero() {
            return "0".to_string();
        }
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        let n = self.mag.len();
        s.push_str(&self.mag[n - 1].to_string());
        for i in (0..n - 1).rev() {
            s.push_str(&format!("{:09}", self.mag[i]));
        }
        s
    }
}

struct Parser<'a> {
    tokens: &'a [(Tok, Vec<u8>)],
    pos: usize,
}

impl<'a> Parser<'a> {
    fn peek(&self) -> Option<Tok> {
        self.tokens.get(self.pos).map(|t| t.0)
    }
    fn advance(&mut self) -> Option<Tok> {
        let t = self.tokens.get(self.pos).map(|t| t.0);
        if t.is_some() {
            self.pos += 1;
        }
        t
    }
    fn parse_expr(&mut self) -> Option<BigInt> {
        let mut left = self.parse_term()?;
        loop {
            match self.peek() {
                Some(Tok::Plus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = left.add(&right);
                }
                Some(Tok::Minus) => {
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
                Some(Tok::Star) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = left.mul(&right);
                }
                Some(Tok::Slash) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    if right.is_zero() {
                        return None; // signal div0 - but we need distinguish parse vs div0
                    }
                    let (q, _) = left.div_rem(&right);
                    left = q;
                }
                Some(Tok::Percent) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    if right.is_zero() {
                        return None;
                    }
                    let (_, r) = left.div_rem(&right);
                    left = r;
                }
                _ => break,
            }
        }
        Some(left)
    }
    fn parse_unary(&mut self) -> Option<BigInt> {
        match self.peek() {
            Some(Tok::Minus) => {
                self.advance();
                let v = self.parse_unary()?;
                Some(v.neg())
            }
            _ => self.parse_atom(),
        }
    }
    fn parse_atom(&mut self) -> Option<BigInt> {
        match self.peek() {
            Some(Tok::Num) => {
                let digits = self.tokens[self.pos].1.clone();
                self.advance();
                Some(BigInt::from_digits(&digits))
            }
            Some(Tok::LParen) => {
                self.advance();
                let v = self.parse_expr()?;
                match self.peek() {
                    Some(Tok::RParen) => {
                        self.advance();
                        Some(v)
                    }
                    _ => None,
                }
            }
            _ => None,
        }
    }
}

enum EvalResult {
    Ok(BigInt),
    ParseErr,
    Div0,
}

fn eval_line(line: &[u8]) -> EvalResult {
    let tokens = match lex(line) {
        Some(t) => t,
        None => return EvalResult::ParseErr,
    };
    if tokens.is_empty() {
        return EvalResult::ParseErr;
    }
    // First, syntax check by parsing without evaluation (but we need to detect div0 separately)
    // We'll parse with a flag: parse fully, tracking div0 without stopping.
    // Simpler: do a syntax-only parse first, then evaluate.
    // Syntax check:
    {
        let mut p = Parser { tokens: &tokens, pos: 0 };
        // We need a syntax-only parse that doesn't evaluate div0. We'll write a separate check.
        if !syntax_check(&tokens) {
            return EvalResult::ParseErr;
        }
    }
    // Now evaluate, catching div0
    let mut p = Parser { tokens: &tokens, pos: 0 };
    match eval_expr(&mut p) {
        Ok(v) => EvalResult::Ok(v),
        Err(EvalErr::Parse) => EvalResult::ParseErr,
        Err(EvalErr::Div0) => EvalResult::Div0,
    }
}

enum EvalErr {
    Parse,
    Div0,
}

fn eval_expr(p: &mut Parser) -> Result<BigInt, EvalErr> {
    let mut left = eval_term(p)?;
    loop {
        match p.peek() {
            Some(Tok::Plus) => {
                p.advance();
                let right = eval_term(p)?;
                left = left.add(&right);
            }
            Some(Tok::Minus) => {
                p.advance();
                let right = eval_term(p)?;
                left = left.sub(&right);
            }
            _ => break,
        }
    }
    Ok(left)
}

fn eval_term(p: &mut Parser) -> Result<BigInt, EvalErr> {
    let mut left = eval_unary(p)?;
    loop {
        match p.peek() {
            Some(Tok::Star) => {
                p.advance();
                let right = eval_unary(p)?;
                left = left.mul(&right);
            }
            Some(Tok::Slash) => {
                p.advance();
                let right = eval_unary(p)?;
                if right.is_zero() {
                    return Err(EvalErr::Div0);
                }
                let (q, _) = left.div_rem(&right);
                left = q;
            }
            Some(Tok::Percent) => {
                p.advance();
                let right = eval_unary(p)?;
                if right.is_zero() {
                    return Err(EvalErr::Div0);
                }
                let (_, r) = left.div_rem(&right);
                left = r;
            }
            _ => break,
        }
    }
    Ok(left)
}

fn eval_unary(p: &mut Parser) -> Result<BigInt, EvalErr> {
    match p.peek() {
        Some(Tok::Minus) => {
            p.advance();
            let v = eval_unary(p)?;
            Ok(v.neg())
        }
        _ => eval_atom(p),
    }
}

fn eval_atom(p: &mut Parser) -> Result<BigInt, EvalErr> {
    match p.peek() {
        Some(Tok::Num) => {
            let digits = p.tokens[p.pos].1.clone();
            p.advance();
            Ok(BigInt::from_digits(&digits))
        }
        Some(Tok::LParen) => {
            p.advance();
            let v = eval_expr(p)?;
            match p.peek() {
                Some(Tok::RParen) => {
                    p.advance();
                    Ok(v)
                }
                _ => Err(EvalErr::Parse),
            }
        }
        _ => Err(EvalErr::Parse),
    }
}

// Syntax-only check (no div0 detection)
fn syntax_check(tokens: &[(Tok, Vec<u8>)]) -> bool {
    let mut pos = 0;
    if !syn_expr(tokens, &mut pos) {
        return false;
    }
    pos == tokens.len()
}

fn syn_expr(tokens: &[(Tok, Vec<u8>)], pos: &mut usize) -> bool {
    if !syn_term(tokens, pos) {
        return false;
    }
    loop {
        match tokens.get(*pos).map(|t| t.0) {
            Some(Tok::Plus) | Some(Tok::Minus) => {
                *pos += 1;
                if !syn_term(tokens, pos) {
                    return false;
                }
            }
            _ => break,
        }
    }
    true
}

fn syn_term(tokens: &[(Tok, Vec<u8>)], pos: &mut usize) -> bool {
    if !syn_unary(tokens, pos) {
        return false;
    }
    loop {
        match tokens.get(*pos).map(|t| t.0) {
            Some(Tok::Star) | Some(Tok::Slash) | Some(Tok::Percent) => {
                *pos += 1;
                if !syn_unary(tokens, pos) {
                    return false;
                }
            }
            _ => break,
        }
    }
    true
}

fn syn_unary(tokens: &[(Tok, Vec<u8>)], pos: &mut usize) -> bool {
    match tokens.get(*pos).map(|t| t.0) {
        Some(Tok::Minus) => {
            *pos += 1;
            syn_unary(tokens, pos)
        }
        _ => syn_atom(tokens, pos),
    }
}

fn syn_atom(tokens: &[(Tok, Vec<u8>)], pos: &mut usize) -> bool {
    match tokens.get(*pos).map(|t| t.0) {
        Some(Tok::Num) => {
            *pos += 1;
            true
        }
        Some(Tok::LParen) => {
            *pos += 1;
            if !syn_expr(tokens, pos) {
                return false;
            }
            match tokens.get(*pos).map(|t| t.0) {
                Some(Tok::RParen) => {
                    *pos += 1;
                    true
                }
                _ => false,
            }
        }
        _ => false,
    }
}

fn main() {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();
    let mut out = io::BufWriter::new(io::stdout());
    for line in input.split(|&b| b == b'\n') {
        // trim trailing \r
        let line = if line.last() == Some(&b'\r') {
            &line[..line.len() - 1]
        } else {
            line
        };
        // skip blank lines (only spaces/tabs)
        if line.iter().all(|&b| b == b' ' || b == b'\t') {
            continue;
        }
        match eval_line(line) {
            EvalResult::Ok(v) => {
                writeln!(out, "{}", v.to_string()).unwrap();
            }
            EvalResult::ParseErr => {
                writeln!(out, "ERR parse").unwrap();
            }
            EvalResult::Div0 => {
                writeln!(out, "ERR div0").unwrap();
            }
        }
    }
    out.flush().unwrap();
}
