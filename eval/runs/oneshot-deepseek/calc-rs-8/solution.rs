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

fn tokenize(s: &str) -> Option<Vec<Token>> {
    let mut tokens = Vec::new();
    let bytes = s.as_bytes();
    let mut i = 0;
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
                tokens.push(Token::Num(s[start..i].to_string()));
            }
            _ => return None,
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

    fn parse_expr(&mut self) -> Option<Node> {
        let mut left = self.parse_term()?;
        loop {
            match self.peek() {
                Some(Token::Plus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = Node::Add(Box::new(left), Box::new(right));
                }
                Some(Token::Minus) => {
                    self.advance();
                    let right = self.parse_term()?;
                    left = Node::Sub(Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Some(left)
    }

    fn parse_term(&mut self) -> Option<Node> {
        let mut left = self.parse_unary()?;
        loop {
            match self.peek() {
                Some(Token::Star) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Node::Mul(Box::new(left), Box::new(right));
                }
                Some(Token::Slash) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Node::Div(Box::new(left), Box::new(right));
                }
                Some(Token::Percent) => {
                    self.advance();
                    let right = self.parse_unary()?;
                    left = Node::Mod(Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Some(left)
    }

    fn parse_unary(&mut self) -> Option<Node> {
        match self.peek() {
            Some(Token::Minus) => {
                self.advance();
                let inner = self.parse_unary()?;
                Some(Node::Neg(Box::new(inner)))
            }
            _ => self.parse_atom(),
        }
    }

    fn parse_atom(&mut self) -> Option<Node> {
        match self.advance() {
            Some(Token::Num(s)) => Some(Node::Num(s)),
            Some(Token::LParen) => {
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

#[derive(Debug)]
enum Node {
    Num(String),
    Neg(Box<Node>),
    Add(Box<Node>, Box<Node>),
    Sub(Box<Node>, Box<Node>),
    Mul(Box<Node>, Box<Node>),
    Div(Box<Node>, Box<Node>),
    Mod(Box<Node>, Box<Node>),
}

// Big integer as sign + magnitude (little-endian u32 limbs base 1e9)
#[derive(Clone, Debug)]
struct BigInt {
    neg: bool,
    // magnitude in base 1e9, little endian
    mag: Vec<u32>,
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self {
        BigInt { neg: false, mag: vec![0] }
    }

    fn from_str(s: &str) -> Self {
        let mut mag = Vec::new();
        let bytes = s.as_bytes();
        let mut i = bytes.len();
        while i > 0 {
            let start = if i >= 9 { i - 9 } else { 0 };
            let mut v: u32 = 0;
            for j in start..i {
                v = v * 10 + (bytes[j] - b'0') as u32;
            }
            mag.push(v);
            i = start;
        }
        let mut b = BigInt { neg: false, mag };
        b.normalize();
        b
    }

    fn normalize(&mut self) {
        while self.mag.len() > 1 && *self.mag.last().unwrap() == 0 {
            self.mag.pop();
        }
        if self.mag.len() == 1 && self.mag[0] == 0 {
            self.neg = false;
        }
    }

    fn is_zero(&self) -> bool {
        self.mag.len() == 1 && self.mag[0] == 0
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

    // a >= b required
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
        res
    }

    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            let mag = Self::add_mag(&self.mag, &other.mag);
            let mut r = BigInt { neg: self.neg, mag };
            r.normalize();
            r
        } else {
            match Self::cmp_mag(&self.mag, &other.mag) {
                std::cmp::Ordering::Equal => BigInt::zero(),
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
        let mut res = vec![0u64; self.mag.len() + other.mag.len()];
        for i in 0..self.mag.len() {
            let mut carry = 0u64;
            for j in 0..other.mag.len() {
                let cur = res[i + j] + (self.mag[i] as u64) * (other.mag[j] as u64) + carry;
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
        let mag: Vec<u32> = res.into_iter().map(|x| x as u32).collect();
        let mut r = BigInt { neg: self.neg != other.neg, mag };
        r.normalize();
        r
    }

    // divide magnitude by small u32 divisor, return (quotient, remainder)
    fn divmod_small_mag(a: &[u32], d: u32) -> (Vec<u32>, u32) {
        let mut q = vec![0u32; a.len()];
        let mut rem: u64 = 0;
        for i in (0..a.len()).rev() {
            let cur = rem * BASE + a[i] as u64;
            q[i] = (cur / d as u64) as u32;
            rem = cur % d as u64;
        }
        (q, rem as u32)
    }

    // long division: a / b (a >= b, both positive). Returns (quotient, remainder).
    fn divmod_mag(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
        // If b is single limb, use fast path
        if b.len() == 1 {
            let (q, r) = Self::divmod_small_mag(a, b[0]);
            let mut qq = q;
            while qq.len() > 1 && *qq.last().unwrap() == 0 { qq.pop(); }
            if qq.is_empty() { qq.push(0); }
            let mut rr = vec![r];
            while rr.len() > 1 && *rr.last().unwrap() == 0 { rr.pop(); }
            return (qq, rr);
        }

        // Schoolbook long division in base 1e9
        let mut quotient = vec![0u32; a.len()];
        let mut rem: Vec<u32> = Vec::new();
        for i in (0..a.len()).rev() {
            // rem = rem * BASE + a[i]
            rem.insert(0, a[i]);
            while rem.len() > 1 && *rem.last().unwrap() == 0 {
                rem.pop();
            }
            // find q such that q*b <= rem
            // binary search q in [0, BASE-1]
            let mut lo: u64 = 0;
            let mut hi: u64 = BASE - 1;
            let mut best: u64 = 0;
            while lo <= hi {
                let mid = (lo + hi) / 2;
                let prod = Self::mul_small(b, mid as u32);
                if Self::cmp_mag(&prod, &rem) != std::cmp::Ordering::Greater {
                    best = mid;
                    lo = mid + 1;
                } else {
                    if mid == 0 { break; }
                    hi = mid - 1;
                }
            }
            quotient[i] = best as u32;
            if best > 0 {
                let prod = Self::mul_small(b, best as u32);
                rem = Self::sub_mag(&rem, &prod);
                while rem.len() > 1 && *rem.last().unwrap() == 0 {
                    rem.pop();
                }
            }
        }
        while quotient.len() > 1 && *quotient.last().unwrap() == 0 {
            quotient.pop();
        }
        if quotient.is_empty() { quotient.push(0); }
        if rem.is_empty() { rem.push(0); }
        (quotient, rem)
    }

    fn mul_small(a: &[u32], m: u32) -> Vec<u32> {
        let mut res = Vec::with_capacity(a.len() + 1);
        let mut carry = 0u64;
        for &x in a {
            let cur = (x as u64) * (m as u64) + carry;
            res.push((cur % BASE) as u32);
            carry = cur / BASE;
        }
        while carry > 0 {
            res.push((carry % BASE) as u32);
            carry /= BASE;
        }
        while res.len() > 1 && *res.last().unwrap() == 0 {
            res.pop();
        }
        if res.is_empty() { res.push(0); }
        res
    }

    // Truncated division (toward zero)
    fn div(&self, other: &BigInt) -> BigInt {
        let neg = self.neg != other.neg;
        let (q, _) = Self::divmod_mag(&self.mag, &other.mag);
        let mut r = BigInt { neg, mag: q };
        r.normalize();
        r
    }

    // Remainder with sign of dividend
    fn rem(&self, other: &BigInt) -> BigInt {
        let (_, r) = Self::divmod_mag(&self.mag, &other.mag);
        let mut res = BigInt { neg: self.neg, mag: r };
        res.normalize();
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
        s.push_str(&self.mag.last().unwrap().to_string());
        for i in (0..self.mag.len() - 1).rev() {
            s.push_str(&format!("{:09}", self.mag[i]));
        }
        s
    }
}

enum EvalResult {
    Ok(BigInt),
    Div0,
}

fn eval(node: &Node) -> EvalResult {
    match node {
        Node::Num(s) => EvalResult::Ok(BigInt::from_str(s)),
        Node::Neg(inner) => match eval(inner) {
            EvalResult::Ok(v) => EvalResult::Ok(v.neg()),
            EvalResult::Div0 => EvalResult::Div0,
        },
        Node::Add(a, b) => match (eval(a), eval(b)) {
            (EvalResult::Ok(x), EvalResult::Ok(y)) => EvalResult::Ok(x.add(&y)),
            _ => EvalResult::Div0,
        },
        Node::Sub(a, b) => match (eval(a), eval(b)) {
            (EvalResult::Ok(x), EvalResult::Ok(y)) => EvalResult::Ok(x.sub(&y)),
            _ => EvalResult::Div0,
        },
        Node::Mul(a, b) => match (eval(a), eval(b)) {
            (EvalResult::Ok(x), EvalResult::Ok(y)) => EvalResult::Ok(x.mul(&y)),
            _ => EvalResult::Div0,
        },
        Node::Div(a, b) => match (eval(a), eval(b)) {
            (EvalResult::Ok(x), EvalResult::Ok(y)) => {
                if y.is_zero() { EvalResult::Div0 } else { EvalResult::Ok(x.div(&y)) }
            }
            _ => EvalResult::Div0,
        },
        Node::Mod(a, b) => match (eval(a), eval(b)) {
            (EvalResult::Ok(x), EvalResult::Ok(y)) => {
                if y.is_zero() { EvalResult::Div0 } else { EvalResult::Ok(x.rem(&y)) }
            }
            _ => EvalResult::Div0,
        },
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();
    for line in input.split('\n') {
        let line = line.trim_end_matches('\r');
        if line.trim().is_empty() {
            continue;
        }
        let result = (|| -> Result<String, &'static str> {
            let tokens = tokenize(line).ok_or("ERR parse")?;
            if tokens.is_empty() {
                return Err("ERR parse");
            }
            let mut parser = Parser::new(tokens);
            let ast = parser.parse_expr().ok_or("ERR parse")?;
            if parser.pos != parser.tokens.len() {
                return Err("ERR parse");
            }
            match eval(&ast) {
                EvalResult::Ok(v) => Ok(v.to_string()),
                EvalResult::Div0 => Err("ERR div0"),
            }
        })();
        match result {
            Ok(s) => out.push_str(&s),
            Err(e) => out.push_str(e),
        }
        out.push('\n');
    }
    print!("{}", out);
}
