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

fn tokenize(s: &str) -> Option<Vec<Token>> {
    let mut tokens = Vec::new();
    let chars: Vec<char> = s.chars().collect();
    let mut i = 0;
    while i < chars.len() {
        let c = chars[i];
        if c.is_whitespace() {
            i += 1;
        } else if c.is_ascii_digit() {
            let mut num = String::new();
            while i < chars.len() && chars[i].is_ascii_digit() {
                num.push(chars[i]);
                i += 1;
            }
            tokens.push(Token::Num(num));
        } else {
            let tok = match c {
                '+' => Token::Plus,
                '-' => Token::Minus,
                '*' => Token::Star,
                '/' => Token::Slash,
                '%' => Token::Percent,
                '(' => Token::LParen,
                ')' => Token::RParen,
                _ => return None,
            };
            tokens.push(tok);
            i += 1;
        }
    }
    Some(tokens)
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

    // expr := term (('+' | '-') term)*
    fn parse_expr(&mut self) -> Option<Expr> {
        let mut left = self.parse_term()?;
        loop {
            match self.peek() {
                Some(Token::Plus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = Expr::Add(Box::new(left), Box::new(right));
                }
                Some(Token::Minus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = Expr::Sub(Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Some(left)
    }

    // term := unary (('*' | '/' | '%') unary)*
    fn parse_term(&mut self) -> Option<Expr> {
        let mut left = self.parse_unary()?;
        loop {
            match self.peek() {
                Some(Token::Star) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Expr::Mul(Box::new(left), Box::new(right));
                }
                Some(Token::Slash) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Expr::Div(Box::new(left), Box::new(right));
                }
                Some(Token::Percent) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Expr::Rem(Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Some(left)
    }

    // unary := '-' unary | atom
    fn parse_unary(&mut self) -> Option<Expr> {
        match self.peek() {
            Some(Token::Minus) => {
                self.advance();
                let inner = self.parse_unary()?;
                Some(Expr::Neg(Box::new(inner)))
            }
            _ => self.parse_atom(),
        }
    }

    // atom := non-negative decimal integer | '(' expr ')'
    fn parse_atom(&mut self) -> Option<Expr> {
        match self.peek() {
            Some(Token::Num(_)) => {
                if let Some(Token::Num(s)) = self.advance() {
                    Some(Expr::Num(s))
                } else {
                    None
                }
            }
            Some(Token::LParen) => {
                self.advance();
                let e = self.parse_expr()?;
                match self.advance() {
                    Some(Token::RParen) => Some(e),
                    _ => None,
                }
            }
            _ => None,
        }
    }
}

#[derive(Debug, Clone)]
enum Expr {
    Num(String),
    Neg(Box<Expr>),
    Add(Box<Expr>, Box<Expr>),
    Sub(Box<Expr>, Box<Expr>),
    Mul(Box<Expr>, Box<Expr>),
    Div(Box<Expr>, Box<Expr>),
    Rem(Box<Expr>, Box<Expr>),
}

// Big integer as sign + magnitude (Vec<u32> little-endian)
#[derive(Debug, Clone, PartialEq)]
struct BigInt {
    neg: bool,
    mag: Vec<u32>, // base 1e9, little-endian, no trailing zeros (except zero = empty)
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self {
        BigInt { neg: false, mag: Vec::new() }
    }

    fn from_str(s: &str) -> Self {
        let mut mag = Vec::new();
        let bytes = s.as_bytes();
        let mut i = bytes.len();
        while i > 0 {
            let start = if i >= 9 { i - 9 } else { 0 };
            let chunk = &s[start..i];
            mag.push(chunk.parse::<u32>().unwrap());
            i = start;
        }
        // remove leading zeros in highest limb
        while let Some(&last) = mag.last() {
            if last == 0 {
                mag.pop();
            } else {
                break;
            }
        }
        BigInt { neg: false, mag }
    }

    fn is_zero(&self) -> bool {
        self.mag.is_empty()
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
        let mut res = Vec::with_capacity(a.len().max(b.len()) + 1);
        let mut carry = 0u64;
        let n = a.len().max(b.len());
        for i in 0..n {
            let av = if i < a.len() { a[i] as u64 } else { 0 };
            let bv = if i < b.len() { b[i] as u64 } else { 0 };
            let s = av + bv + carry;
            res.push((s % BASE) as u32);
            carry = s / BASE;
        }
        if carry > 0 {
            res.push(carry as u32);
        }
        res
    }

    // a >= b required
    fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        let mut res = Vec::with_capacity(a.len());
        let mut borrow = 0i64;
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
            res.push(d as u32);
        }
        while let Some(&last) = res.last() {
            if last == 0 {
                res.pop();
            } else {
                break;
            }
        }
        res
    }

    fn mul_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        if a.is_empty() || b.is_empty() {
            return Vec::new();
        }
        let mut res = vec![0u64; a.len() + b.len()];
        for i in 0..a.len() {
            let mut carry = 0u64;
            for j in 0..b.len() {
                let cur = res[i + j] + (a[i] as u64) * (b[j] as u64) + carry;
                res[i + j] = cur % BASE;
                carry = cur / BASE;
            }
            let mut k = i + b.len();
            while carry > 0 {
                let cur = res[k] + carry;
                res[k] = cur % BASE;
                carry = cur / BASE;
                k += 1;
            }
        }
        while let Some(&last) = res.last() {
            if last == 0 {
                res.pop();
            } else {
                break;
            }
        }
        res.into_iter().map(|x| x as u32).collect()
    }

    // divide magnitude by small u32, return (quotient, remainder)
    fn div_mag_small(a: &[u32], d: u32) -> (Vec<u32>, u32) {
        let mut res = vec![0u32; a.len()];
        let mut rem = 0u64;
        for i in (0..a.len()).rev() {
            let cur = rem * BASE + a[i] as u64;
            res[i] = (cur / d as u64) as u32;
            rem = cur % d as u64;
        }
        while let Some(&last) = res.last() {
            if last == 0 {
                res.pop();
            } else {
                break;
            }
        }
        (res, rem as u32)
    }

    fn negate(&self) -> Self {
        if self.is_zero() {
            BigInt::zero()
        } else {
            BigInt { neg: !self.neg, mag: self.mag.clone() }
        }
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
        if mag.is_empty() {
            BigInt::zero()
        } else {
            BigInt { neg: self.neg != other.neg, mag }
        }
    }

    // truncating division toward zero
    fn div(&self, other: &BigInt) -> Option<BigInt> {
        if other.is_zero() {
            return None;
        }
        let mut q_mag = Vec::new();
        let mut rem_mag = self.mag.clone();
        // We'll do long division by repeatedly estimating using top limb.
        // Simpler: binary search per limb is complex. Use schoolbook with small divisor if possible,
        // but general case: use Knuth algorithm D simplified.
        // For simplicity and correctness, implement via repeated subtraction with scaling.
        // Use algorithm: for each position from high to low, determine quotient digit by binary search 0..BASE.
        // This is O(n^2 * log(BASE)) which is acceptable for typical test sizes.
        let n = rem_mag.len();
        if n == 0 {
            return Some(BigInt::zero());
        }
        q_mag = vec![0u32; n];
        let mut cur_rem: Vec<u32> = Vec::new();
        // process from most significant limb down
        for i in (0..n).rev() {
            // cur_rem = cur_rem * BASE + rem_mag[i]
            if !cur_rem.is_empty() || rem_mag[i] != 0 {
                cur_rem.insert(0, rem_mag[i]);
            }
            // remove trailing zeros
            while let Some(&last) = cur_rem.last() {
                if last == 0 { cur_rem.pop(); } else { break; }
            }
            // binary search q in [0, BASE-1] such that other.mag * q <= cur_rem
            let mut lo = 0u32;
            let mut hi = BASE as u32 - 1;
            let mut best = 0u32;
            while lo <= hi {
                let mid = lo + (hi - lo) / 2;
                if mid == 0 {
                    best = 0;
                    lo = 1;
                    continue;
                }
                let prod = Self::mul_mag(&other.mag, &[mid]);
                match Self::cmp_mag(&prod, &cur_rem) {
                    std::cmp::Ordering::Greater => {
                        if mid == 0 { break; }
                        hi = mid - 1;
                    }
                    _ => {
                        best = mid;
                        if mid == u32::MAX { break; }
                        lo = mid + 1;
                    }
                }
            }
            q_mag[i] = best;
            if best > 0 {
                let prod = Self::mul_mag(&other.mag, &[best]);
                cur_rem = Self::sub_mag(&cur_rem, &prod);
            }
        }
        while let Some(&last) = q_mag.last() {
            if last == 0 { q_mag.pop(); } else { break; }
        }
        let neg = self.neg != other.neg;
        if q_mag.is_empty() {
            Some(BigInt::zero())
        } else {
            Some(BigInt { neg, mag: q_mag })
        }
    }

    fn rem(&self, other: &BigInt) -> Option<BigInt> {
        if other.is_zero() {
            return None;
        }
        let q = self.div(other)?;
        let prod = q.mul(other);
        Some(self.sub(&prod))
    }

    fn to_string(&self) -> String {
        if self.mag.is_empty() {
            return "0".to_string();
        }
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        let mut first = true;
        for i in (0..self.mag.len()).rev() {
            if first {
                s.push_str(&self.mag[i].to_string());
                first = false;
            } else {
                s.push_str(&format!("{:09}", self.mag[i]));
            }
        }
        s
    }
}

fn eval(e: &Expr) -> Result<BigInt, ()> {
    match e {
        Expr::Num(s) => Ok(BigInt::from_str(s)),
        Expr::Neg(inner) => {
            let v = eval(inner)?;
            Ok(v.negate())
        }
        Expr::Add(a, b) => {
            let av = eval(a)?;
            let bv = eval(b)?;
            Ok(av.add(&bv))
        }
        Expr::Sub(a, b) => {
            let av = eval(a)?;
            let bv = eval(b)?;
            Ok(av.sub(&bv))
        }
        Expr::Mul(a, b) => {
            let av = eval(a)?;
            let bv = eval(b)?;
            Ok(av.mul(&bv))
        }
        Expr::Div(a, b) => {
            let av = eval(a)?;
            let bv = eval(b)?;
            av.div(&bv).ok_or(())
        }
        Expr::Rem(a, b) => {
            let av = eval(a)?;
            let bv = eval(b)?;
            av.rem(&bv).ok_or(())
        }
    }
}

fn process_line(line: &str) -> String {
    let tokens = match tokenize(line) {
        Some(t) => t,
        None => return "ERR parse".to_string(),
    };
    if tokens.is_empty() {
        return "ERR parse".to_string();
    }
    let mut parser = Parser::new(tokens);
    let expr = match parser.parse_expr() {
        Some(e) => e,
        None => return "ERR parse".to_string(),
    };
    if parser.pos != parser.tokens.len() {
        return "ERR parse".to_string();
    }
    match eval(&expr) {
        Ok(v) => v.to_string(),
        Err(()) => "ERR div0".to_string(),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let res = process_line(trimmed);
        writeln!(out, "{}", res).unwrap();
    }
}
