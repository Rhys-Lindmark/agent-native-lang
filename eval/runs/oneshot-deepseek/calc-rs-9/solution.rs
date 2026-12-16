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
    let bytes = s.as_bytes();
    let mut i = 0;
    while i < bytes.len() {
        let c = bytes[i] as char;
        if c.is_whitespace() {
            i += 1;
            continue;
        }
        match c {
            '+' => { tokens.push(Token::Plus); i += 1; }
            '-' => { tokens.push(Token::Minus); i += 1; }
            '*' => { tokens.push(Token::Star); i += 1; }
            '/' => { tokens.push(Token::Slash); i += 1; }
            '%' => { tokens.push(Token::Percent); i += 1; }
            '(' => { tokens.push(Token::LParen); i += 1; }
            ')' => { tokens.push(Token::RParen); i += 1; }
            '0'..='9' => {
                let start = i;
                while i < bytes.len() && (bytes[i] as char).is_ascii_digit() {
                    i += 1;
                }
                tokens.push(Token::Num(s[start..i].to_string()));
            }
            _ => return None,
        }
    }
    Some(tokens)
}

// Big integer represented as sign + magnitude (little-endian base 10^9 limbs).
#[derive(Clone)]
struct BigInt {
    neg: bool,
    // limbs little-endian, each < 1_000_000_000, no trailing zeros
    limbs: Vec<u32>,
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> BigInt {
        BigInt { neg: false, limbs: vec![] }
    }
    fn from_u64(mut v: u64) -> BigInt {
        if v == 0 {
            return BigInt::zero();
        }
        let mut limbs = Vec::new();
        while v > 0 {
            limbs.push((v % BASE) as u32);
            v /= BASE;
        }
        BigInt { neg: false, limbs }
    }
    fn is_zero(&self) -> bool {
        self.limbs.is_empty()
    }
    fn normalize(&mut self) {
        while let Some(&last) = self.limbs.last() {
            if last == 0 {
                self.limbs.pop();
            } else {
                break;
            }
        }
        if self.limbs.is_empty() {
            self.neg = false;
        }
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
    fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        // assumes a >= b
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
        res
    }
    fn mul_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        if a.is_empty() || b.is_empty() {
            return vec![];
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
        let mut out: Vec<u32> = res.into_iter().map(|x| x as u32).collect();
        while let Some(&last) = out.last() {
            if last == 0 {
                out.pop();
            } else {
                break;
            }
        }
        out
    }
    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            let mut r = BigInt { neg: self.neg, limbs: Self::add_mag(&self.limbs, &other.limbs) };
            r.normalize();
            r
        } else {
            match Self::cmp_mag(&self.limbs, &other.limbs) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    let mut r = BigInt { neg: self.neg, limbs: Self::sub_mag(&self.limbs, &other.limbs) };
                    r.normalize();
                    r
                }
                std::cmp::Ordering::Less => {
                    let mut r = BigInt { neg: other.neg, limbs: Self::sub_mag(&other.limbs, &self.limbs) };
                    r.normalize();
                    r
                }
            }
        }
    }
    fn neg(&self) -> BigInt {
        let mut r = self.clone();
        if !r.is_zero() {
            r.neg = !r.neg;
        }
        r
    }
    fn sub(&self, other: &BigInt) -> BigInt {
        self.add(&other.neg())
    }
    fn mul(&self, other: &BigInt) -> BigInt {
        let mut r = BigInt { neg: self.neg != other.neg, limbs: Self::mul_mag(&self.limbs, &other.limbs) };
        r.normalize();
        r
    }
    // Compare absolute values
    fn cmp_abs(&self, other: &BigInt) -> std::cmp::Ordering {
        Self::cmp_mag(&self.limbs, &other.limbs)
    }
    fn div_rem(&self, other: &BigInt) -> (BigInt, BigInt) {
        // Compute truncated division: q = trunc(a/b), r = a - q*b
        // Work with absolute values, then fix signs.
        if other.is_zero() {
            panic!("division by zero");
        }
        if self.is_zero() {
            return (BigInt::zero(), BigInt::zero());
        }
        let (q_abs, r_abs) = Self::div_rem_abs(&self.limbs, &other.limbs);
        let mut q = BigInt { neg: self.neg != other.neg, limbs: q_abs };
        q.normalize();
        let mut r = BigInt { neg: self.neg, limbs: r_abs };
        r.normalize();
        (q, r)
    }
    fn div_rem_abs(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
        // Long division in base 10^9 using binary search on quotient digit.
        // Simple approach: divide by single limb if b fits in one limb; else
        // do general long division.
        if b.len() == 1 {
            let d = b[0] as u64;
            let mut q = vec![0u32; a.len()];
            let mut rem = 0u64;
            for i in (0..a.len()).rev() {
                let cur = rem * BASE + a[i] as u64;
                q[i] = (cur / d) as u32;
                rem = cur % d;
            }
            while let Some(&last) = q.last() {
                if last == 0 { q.pop(); } else { break; }
            }
            let mut r = Vec::new();
            if rem > 0 {
                r.push(rem as u32);
            }
            return (q, r);
        }
        // General case: use schoolbook long division with estimation.
        // We'll implement using u128 intermediate and binary search per digit.
        let mut q = vec![0u32; a.len()];
        let mut rem: Vec<u32> = Vec::new(); // current remainder, little-endian
        for i in (0..a.len()).rev() {
            // rem = rem * BASE + a[i]
            if rem.is_empty() {
                if a[i] != 0 {
                    rem.push(a[i]);
                }
            } else {
                rem.insert(0, a[i]);
            }
            // remove leading zeros
            while let Some(&last) = rem.last() {
                if last == 0 { rem.pop(); } else { break; }
            }
            // Find largest qd in [0, BASE-1] such that qd * b <= rem
            let mut lo: u64 = 0;
            let mut hi: u64 = BASE - 1;
            let mut best: u64 = 0;
            while lo <= hi {
                let mid = (lo + hi) / 2;
                let prod = Self::mul_small(b, mid as u32);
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
                let prod = Self::mul_small(b, best as u32);
                rem = Self::sub_mag(&rem, &prod);
                while let Some(&last) = rem.last() {
                    if last == 0 { rem.pop(); } else { break; }
                }
            }
        }
        while let Some(&last) = q.last() {
            if last == 0 { q.pop(); } else { break; }
        }
        (q, rem)
    }
    fn mul_small(a: &[u32], m: u32) -> Vec<u32> {
        if m == 0 || a.is_empty() {
            return vec![];
        }
        let mut res = Vec::with_capacity(a.len() + 1);
        let mut carry = 0u64;
        for &limb in a {
            let cur = (limb as u64) * (m as u64) + carry;
            res.push((cur % BASE) as u32);
            carry = cur / BASE;
        }
        while carry > 0 {
            res.push((carry % BASE) as u32);
            carry /= BASE;
        }
        while let Some(&last) = res.last() {
            if last == 0 { res.pop(); } else { break; }
        }
        res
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
        for i in (0..self.limbs.len()).rev() {
            if first {
                s.push_str(&self.limbs[i].to_string());
                first = false;
            } else {
                s.push_str(&format!("{:09}", self.limbs[i]));
            }
        }
        s
    }
}

struct Parser {
    tokens: Vec<Token>,
    pos: usize,
}

enum ParseErr {
    Syntax,
    Div0,
}

impl Parser {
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

    // First parse the entire expression into an AST, then evaluate.
    fn parse_full(&mut self) -> Result<Ast, ()> {
        let e = self.parse_expr()?;
        if self.pos != self.tokens.len() {
            return Err(());
        }
        Ok(e)
    }

    fn parse_expr(&mut self) -> Result<Ast, ()> {
        let mut left = self.parse_term()?;
        loop {
            match self.peek() {
                Some(Token::Plus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = Ast::Add(Box::new(left), Box::new(right));
                }
                Some(Token::Minus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = Ast::Sub(Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn parse_term(&mut self) -> Result<Ast, ()> {
        let mut left = self.parse_unary()?;
        loop {
            match self.peek() {
                Some(Token::Star) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Ast::Mul(Box::new(left), Box::new(right));
                }
                Some(Token::Slash) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Ast::Div(Box::new(left), Box::new(right));
                }
                Some(Token::Percent) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Ast::Mod(Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn parse_unary(&mut self) -> Result<Ast, ()> {
        match self.peek() {
            Some(Token::Minus) => {
                self.advance();
                let e = self.parse_unary()?;
                Ok(Ast::Neg(Box::new(e)))
            }
            _ => self.parse_atom(),
        }
    }

    fn parse_atom(&mut self) -> Result<Ast, ()> {
        match self.advance() {
            Some(Token::Num(s)) => {
                let v = parse_decimal(&s);
                Ok(Ast::Num(v))
            }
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

enum Ast {
    Num(BigInt),
    Neg(Box<Ast>),
    Add(Box<Ast>, Box<Ast>),
    Sub(Box<Ast>, Box<Ast>),
    Mul(Box<Ast>, Box<Ast>),
    Div(Box<Ast>, Box<Ast>),
    Mod(Box<Ast>, Box<Ast>),
}

fn parse_decimal(s: &str) -> BigInt {
    // parse arbitrary length decimal string into BigInt
    let mut result = BigInt::zero();
    let ten = BigInt::from_u64(10);
    for c in s.chars() {
        let d = c.to_digit(10).unwrap();
        result = result.mul(&ten).add(&BigInt::from_u64(d as u64));
    }
    result
}

fn eval(ast: &Ast) -> Result<BigInt, ParseErr> {
    match ast {
        Ast::Num(n) => Ok(n.clone()),
        Ast::Neg(e) => {
            let v = eval(e)?;
            Ok(v.neg())
        }
        Ast::Add(a, b) => {
            let va = eval(a)?;
            let vb = eval(b)?;
            Ok(va.add(&vb))
        }
        Ast::Sub(a, b) => {
            let va = eval(a)?;
            let vb = eval(b)?;
            Ok(va.sub(&vb))
        }
        Ast::Mul(a, b) => {
            let va = eval(a)?;
            let vb = eval(b)?;
            Ok(va.mul(&vb))
        }
        Ast::Div(a, b) => {
            let va = eval(a)?;
            let vb = eval(b)?;
            if vb.is_zero() {
                return Err(ParseErr::Div0);
            }
            let (q, _) = va.div_rem(&vb);
            Ok(q)
        }
        Ast::Mod(a, b) => {
            let va = eval(a)?;
            let vb = eval(b)?;
            if vb.is_zero() {
                return Err(ParseErr::Div0);
            }
            let (_, r) = va.div_rem(&vb);
            Ok(r)
        }
    }
}

fn process_line(line: &str) -> String {
    let tokens = match tokenize(line) {
        Some(t) => t,
        None => return "ERR parse".to_string(),
    };
    let mut parser = Parser { tokens, pos: 0 };
    let ast = match parser.parse_full() {
        Ok(a) => a,
        Err(_) => return "ERR parse".to_string(),
    };
    match eval(&ast) {
        Ok(v) => v.to_string(),
        Err(ParseErr::Div0) => "ERR div0".to_string(),
        Err(ParseErr::Syntax) => "ERR parse".to_string(),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut out = io::BufWriter::new(io::stdout());
    for line in input.lines() {
        if line.trim().is_empty() {
            continue;
        }
        let result = process_line(line);
        writeln!(out, "{}", result).unwrap();
    }
}
