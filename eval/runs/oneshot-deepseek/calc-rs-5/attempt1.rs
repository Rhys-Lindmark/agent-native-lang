use std::io::{self, Read};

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

fn tokenize(input: &str) -> Result<Vec<Token>, ()> {
    let mut tokens = Vec::new();
    let chars: Vec<char> = input.chars().collect();
    let mut i = 0;
    while i < chars.len() {
        let c = chars[i];
        match c {
            ' ' | '\t' | '\r' => {
                i += 1;
            }
            '+' => {
                tokens.push(Token::Plus);
                i += 1;
            }
            '-' => {
                tokens.push(Token::Minus);
                i += 1;
            }
            '*' => {
                tokens.push(Token::Star);
                i += 1;
            }
            '/' => {
                tokens.push(Token::Slash);
                i += 1;
            }
            '%' => {
                tokens.push(Token::Percent);
                i += 1;
            }
            '(' => {
                tokens.push(Token::LParen);
                i += 1;
            }
            ')' => {
                tokens.push(Token::RParen);
                i += 1;
            }
            '0'..='9' => {
                let start = i;
                while i < chars.len() && chars[i].is_ascii_digit() {
                    i += 1;
                }
                let s: String = chars[start..i].iter().collect();
                tokens.push(Token::Num(s));
            }
            _ => return Err(()),
        }
    }
    Ok(tokens)
}

// Parse into AST first (syntax check), then evaluate.
#[derive(Debug)]
enum Ast {
    Num(String),
    Neg(Box<Ast>),
    BinOp(char, Box<Ast>, Box<Ast>),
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
    fn parse_expr(&mut self) -> Result<Ast, ()> {
        let mut left = self.parse_term()?;
        loop {
            match self.peek() {
                Some(Token::Plus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = Ast::BinOp('+', Box::new(left), Box::new(right));
                }
                Some(Token::Minus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = Ast::BinOp('-', Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Ok(left)
    }

    // term := unary (('*' | '/' | '%') unary)*
    fn parse_term(&mut self) -> Result<Ast, ()> {
        let mut left = self.parse_unary()?;
        loop {
            match self.peek() {
                Some(Token::Star) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Ast::BinOp('*', Box::new(left), Box::new(right));
                }
                Some(Token::Slash) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Ast::BinOp('/', Box::new(left), Box::new(right));
                }
                Some(Token::Percent) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Ast::BinOp('%', Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Ok(left)
    }

    // unary := '-' unary | atom
    fn parse_unary(&mut self) -> Result<Ast, ()> {
        if let Some(Token::Minus) = self.peek() {
            self.advance();
            let inner = self.parse_unary()?;
            Ok(Ast::Neg(Box::new(inner)))
        } else {
            self.parse_atom()
        }
    }

    // atom := non-negative decimal integer | '(' expr ')'
    fn parse_atom(&mut self) -> Result<Ast, ()> {
        match self.advance() {
            Some(Token::Num(s)) => Ok(Ast::Num(s)),
            Some(Token::LParen) => {
                let e = self.parse_expr()?;
                match self.advance() {
                    Some(Token::RParen) => Ok(e),
                    _ => Err(()),
                }
            }
            _ => Err(()),
        }
    }
}

fn parse_line(input: &str) -> Result<Ast, ()> {
    let tokens = tokenize(input)?;
    if tokens.is_empty() {
        return Err(());
    }
    let mut p = Parser::new(tokens);
    let ast = p.parse_expr()?;
    if p.pos != p.tokens.len() {
        return Err(());
    }
    Ok(ast)
}

// Big integer arithmetic using Vec<u32> limbs base 1_000_000_000, little-endian.
// Sign is stored separately (bool: true = negative).

#[derive(Debug, Clone)]
struct BigInt {
    // magnitude, little-endian limbs
    mag: Vec<u32>,
    neg: bool,
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self {
        BigInt { mag: vec![], neg: false }
    }

    fn from_str(s: &str) -> Self {
        let mut mag = Vec::new();
        let bytes = s.as_bytes();
        let mut end = bytes.len();
        while end > 0 {
            let start = if end >= 9 { end - 9 } else { 0 };
            let chunk: u64 = s[start..end].parse().unwrap();
            mag.push(chunk as u32);
            end = start;
        }
        Self::normalize(BigInt { mag, neg: false })
    }

    fn normalize(mut self) -> Self {
        while let Some(&0) = self.mag.last() {
            self.mag.pop();
        }
        if self.mag.is_empty() {
            self.neg = false;
        }
        self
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
        for i in 0..a.len().max(b.len()) {
            let x = if i < a.len() { a[i] as u64 } else { 0 };
            let y = if i < b.len() { b[i] as u64 } else { 0 };
            let s = x + y + carry;
            res.push((s % BASE) as u32);
            carry = s / BASE;
        }
        if carry > 0 {
            res.push(carry as u32);
        }
        res
    }

    // requires a >= b
    fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        let mut res = Vec::with_capacity(a.len());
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
            res.push(d as u32);
        }
        while let Some(&0) = res.last() {
            res.pop();
        }
        res
    }

    fn mul_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        if a.is_empty() || b.is_empty() {
            return vec![];
        }
        let mut res = vec![0u64; a.len() + b.len()];
        for i in 0..a.len() {
            let mut carry = 0u64;
            let ai = a[i] as u64;
            for j in 0..b.len() {
                let idx = i + j;
                let cur = res[idx] + ai * (b[j] as u64) + carry;
                res[idx] = cur % BASE;
                carry = cur / BASE;
            }
            let mut idx = i + b.len();
            while carry > 0 {
                let cur = res[idx] + carry;
                res[idx] = cur % BASE;
                carry = cur / BASE;
                idx += 1;
            }
        }
        let mut out: Vec<u32> = res.iter().map(|&x| x as u32).collect();
        while let Some(&0) = out.last() {
            out.pop();
        }
        out
    }

    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            let mag = Self::add_mag(&self.mag, &other.mag);
            BigInt { mag, neg: self.neg }.normalize()
        } else {
            match Self::cmp_mag(&self.mag, &other.mag) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    let mag = Self::sub_mag(&self.mag, &other.mag);
                    BigInt { mag, neg: self.neg }.normalize()
                }
                std::cmp::Ordering::Less => {
                    let mag = Self::sub_mag(&other.mag, &self.mag);
                    BigInt { mag, neg: other.neg }.normalize()
                }
            }
        }
    }

    fn neg_val(&self) -> BigInt {
        if self.is_zero() {
            BigInt::zero()
        } else {
            BigInt { mag: self.mag.clone(), neg: !self.neg }
        }
    }

    fn sub(&self, other: &BigInt) -> BigInt {
        self.add(&other.neg_val())
    }

    fn mul(&self, other: &BigInt) -> BigInt {
        let mag = Self::mul_mag(&self.mag, &other.mag);
        BigInt { mag, neg: self.neg != other.neg }.normalize()
    }

    // division truncating toward zero; returns (quotient, remainder)
    fn div_rem(&self, other: &BigInt) -> Option<(BigInt, BigInt)> {
        if other.is_zero() {
            return None;
        }
        // Long division on magnitudes
        let (q_mag, r_mag) = Self::div_rem_mag(&self.mag, &other.mag);
        let q_neg = self.neg != other.neg;
        let r_neg = self.neg; // remainder takes sign of dividend
        let q = BigInt { mag: q_mag, neg: q_neg }.normalize();
        let r = BigInt { mag: r_mag, neg: r_neg }.normalize();
        Some((q, r))
    }

    fn div_rem_mag(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
        // Simple schoolbook long division, base 1e9.
        // For typical test sizes this is acceptable.
        if Self::cmp_mag(a, b) == std::cmp::Ordering::Less {
            return (vec![], a.to_vec());
        }
        if b.len() == 1 {
            let d = b[0] as u64;
            let mut q = vec![0u32; a.len()];
            let mut rem = 0u64;
            for i in (0..a.len()).rev() {
                let cur = rem * BASE + a[i] as u64;
                q[i] = (cur / d) as u32;
                rem = cur % d;
            }
            while let Some(&0) = q.last() {
                q.pop();
            }
            let mut r = vec![];
            if rem > 0 {
                r.push(rem as u32);
            }
            return (q, r);
        }
        // General case: bit-by-bit style using base arithmetic.
        // Use binary long division on magnitudes via repeated subtraction with shifting is complex.
        // Instead, do classic long division digit by digit in base 1e9.
        let n = a.len();
        let mut q = vec![0u32; n];
        let mut rem: Vec<u32> = vec![];
        for i in (0..n).rev() {
            // rem = rem * BASE + a[i]
            rem.insert(0, a[i]);
            while let Some(&0) = rem.last() {
                rem.pop();
            }
            // Find largest qd in [0, BASE-1] such that b * qd <= rem
            // Binary search
            let mut lo = 0u64;
            let mut hi = BASE - 1;
            let mut best = 0u64;
            while lo <= hi {
                let mid = (lo + hi) / 2;
                let prod = Self::mul_mag(b, &[(mid as u32)]);
                // Actually mid can be up to 1e9-1 which fits in u32
                match Self::cmp_mag(&prod, &rem) {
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
                let prod = Self::mul_mag(b, &[best as u32]);
                rem = Self::sub_mag(&rem, &prod);
            }
        }
        while let Some(&0) = q.last() {
            q.pop();
        }
        (q, rem)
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
        for &limb in self.mag.iter().rev() {
            if first {
                s.push_str(&limb.to_string());
                first = false;
            } else {
                s.push_str(&format!("{:09}", limb));
            }
        }
        s
    }
}

fn eval(ast: &Ast) -> Result<BigInt, ()> {
    match ast {
        Ast::Num(s) => Ok(BigInt::from_str(s)),
        Ast::Neg(inner) => {
            let v = eval(inner)?;
            Ok(v.neg_val())
        }
        Ast::BinOp(op, l, r) => {
            let lv = eval(l)?;
            let rv = eval(r)?;
            match op {
                '+' => Ok(lv.add(&rv)),
                '-' => Ok(lv.sub(&rv)),
                '*' => Ok(lv.mul(&rv)),
                '/' => {
                    match lv.div_rem(&rv) {
                        Some((q, _)) => Ok(q),
                        None => Err(()),
                    }
                }
                '%' => {
                    match lv.div_rem(&rv) {
                        Some((_, r)) => Ok(r),
                        None => Err(()),
                    }
                }
                _ => unreachable!(),
            }
        }
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();
    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        match parse_line(trimmed) {
            Err(_) => out.push_str("ERR parse\n"),
            Ok(ast) => match eval(&ast) {
                Ok(v) => {
                    out.push_str(&v.to_string());
                    out.push('\n');
                }
                Err(_) => out.push_str("ERR div0\n"),
            },
        }
    }
    print!("{}", out);
}
