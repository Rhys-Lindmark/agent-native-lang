use std::io::{self, BufRead, Write};

#[derive(Debug)]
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

fn tokenize(line: &str) -> Result<Vec<Tok>, ()> {
    let mut tokens = Vec::new();
    let bytes = line.as_bytes();
    let mut i = 0;
    while i < bytes.len() {
        let c = bytes[i];
        if c == b' ' || c == b'\t' || c == b'\r' || c == b'\n' {
            i += 1;
            continue;
        }
        if c.is_ascii_digit() {
            let start = i;
            while i < bytes.len() && bytes[i].is_ascii_digit() {
                i += 1;
            }
            tokens.push(Tok::Num(line[start..i].to_string()));
            continue;
        }
        match c {
            b'+' => tokens.push(Tok::Plus),
            b'-' => tokens.push(Tok::Minus),
            b'*' => tokens.push(Tok::Star),
            b'/' => tokens.push(Tok::Slash),
            b'%' => tokens.push(Tok::Percent),
            b'(' => tokens.push(Tok::LParen),
            b')' => tokens.push(Tok::RParen),
            _ => return Err(()),
        }
        i += 1;
    }
    Ok(tokens)
}

// Big integer as sign + magnitude (base 10^9 limbs, little-endian).
#[derive(Clone, Debug)]
struct BigInt {
    neg: bool,
    limbs: Vec<u32>,
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self {
        BigInt { neg: false, limbs: vec![] }
    }
    fn from_u64(mut n: u64) -> Self {
        let mut limbs = Vec::new();
        while n > 0 {
            limbs.push((n % BASE) as u32);
            n /= BASE;
        }
        BigInt { neg: false, limbs }
    }
    fn is_zero(&self) -> bool {
        self.limbs.is_empty()
    }
    fn normalize(&mut self) {
        while let Some(&0) = self.limbs.last() {
            self.limbs.pop();
        }
        if self.limbs.is_empty() {
            self.neg = false;
        }
    }
    fn parse(s: &str) -> Self {
        let mut limbs = Vec::new();
        let bytes = s.as_bytes();
        let mut i = bytes.len();
        while i > 0 {
            let start = if i >= 9 { i - 9 } else { 0 };
            let chunk = &s[start..i];
            limbs.push(chunk.parse::<u32>().unwrap());
            i = start;
        }
        let mut r = BigInt { neg: false, limbs };
        r.normalize();
        r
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
        let mut carry = 0u64;
        let n = a.len().max(b.len());
        for i in 0..n {
            let x = *a.get(i).unwrap_or(&0) as u64;
            let y = *b.get(i).unwrap_or(&0) as u64;
            let s = x + y + carry;
            r.push((s % BASE) as u32);
            carry = s / BASE;
        }
        if carry > 0 {
            r.push(carry as u32);
        }
        r
    }
    fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        // assumes a >= b
        let mut r = Vec::with_capacity(a.len());
        let mut borrow = 0i64;
        for i in 0..a.len() {
            let x = a[i] as i64;
            let y = *b.get(i).unwrap_or(&0) as i64;
            let mut d = x - y - borrow;
            if d < 0 {
                d += BASE as i64;
                borrow = 1;
            } else {
                borrow = 0;
            }
            r.push(d as u32);
        }
        while let Some(&0) = r.last() {
            r.pop();
        }
        r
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
        if self.is_zero() {
            BigInt::zero()
        } else {
            BigInt { neg: !self.neg, limbs: self.limbs.clone() }
        }
    }
    fn sub(&self, other: &BigInt) -> BigInt {
        self.add(&other.neg())
    }
    fn mul(&self, other: &BigInt) -> BigInt {
        if self.is_zero() || other.is_zero() {
            return BigInt::zero();
        }
        let mut r = vec![0u64; self.limbs.len() + other.limbs.len()];
        for (i, &x) in self.limbs.iter().enumerate() {
            let mut carry = 0u64;
            for (j, &y) in other.limbs.iter().enumerate() {
                let prod = x as u64 * y as u64 + r[i + j] + carry;
                r[i + j] = prod % BASE;
                carry = prod / BASE;
            }
            let mut k = i + other.limbs.len();
            while carry > 0 {
                if k >= r.len() {
                    r.push(0);
                }
                let s = r[k] + carry;
                r[k] = s % BASE;
                carry = s / BASE;
                k += 1;
            }
        }
        let mut limbs: Vec<u32> = r.into_iter().map(|v| v as u32).collect();
        while let Some(&0) = limbs.last() {
            limbs.pop();
        }
        let mut res = BigInt { neg: self.neg != other.neg, limbs };
        res.normalize();
        res
    }
    fn mul_small(&self, m: u64) -> BigInt {
        if m == 0 || self.is_zero() {
            return BigInt::zero();
        }
        let mut r = Vec::with_capacity(self.limbs.len() + 1);
        let mut carry = 0u64;
        for &x in &self.limbs {
            let p = x as u64 * m + carry;
            r.push((p % BASE) as u32);
            carry = p / BASE;
        }
        while carry > 0 {
            r.push((carry % BASE) as u32);
            carry /= BASE;
        }
        let mut res = BigInt { neg: self.neg, limbs: r };
        res.normalize();
        res
    }
    // divide magnitudes: returns (quotient, remainder)
    fn divmod_mag(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
        // b != 0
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
            let r = if rem == 0 { vec![] } else { vec![rem as u32] };
            return (q, r);
        }
        // Long division: process limbs from most significant
        let mut q = vec![0u32; a.len()];
        let mut rem: Vec<u32> = Vec::new(); // little-endian
        for i in (0..a.len()).rev() {
            // rem = rem * BASE + a[i]
            if !rem.is_empty() {
                rem.insert(0, a[i]);
            } else if a[i] != 0 {
                rem.push(a[i]);
            }
            // find digit d in [0, BASE-1] such that d*b <= rem
            // binary search
            let mut lo = 0u64;
            let mut hi = BASE - 1;
            let mut best = 0u64;
            while lo <= hi {
                let mid = (lo + hi) / 2;
                let prod = Self::mul_small_vec(b, mid);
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
                let prod = Self::mul_small_vec(b, best);
                rem = Self::sub_mag(&rem, &prod);
            }
        }
        while let Some(&0) = q.last() {
            q.pop();
        }
        while let Some(&0) = rem.last() {
            rem.pop();
        }
        (q, rem)
    }
    fn mul_small_vec(a: &[u32], m: u64) -> Vec<u32> {
        if m == 0 || a.is_empty() {
            return vec![];
        }
        let mut r = Vec::with_capacity(a.len() + 1);
        let mut carry = 0u64;
        for &x in a {
            let p = x as u64 * m + carry;
            r.push((p % BASE) as u32);
            carry = p / BASE;
        }
        while carry > 0 {
            r.push((carry % BASE) as u32);
            carry /= BASE;
        }
        while let Some(&0) = r.last() {
            r.pop();
        }
        r
    }
    // Truncated division toward zero, remainder with sign of dividend.
    fn div_rem(&self, other: &BigInt) -> (BigInt, BigInt) {
        let (q_limbs, r_limbs) = Self::divmod_mag(&self.limbs, &other.limbs);
        let mut q = BigInt { neg: (self.neg != other.neg) && !q_limbs.is_empty(), limbs: q_limbs };
        q.normalize();
        let mut r = BigInt { neg: self.neg && !r_limbs.is_empty(), limbs: r_limbs };
        r.normalize();
        (q, r)
    }
    fn to_string(&self) -> String {
        if self.limbs.is_empty() {
            return "0".to_string();
        }
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        let mut it = self.limbs.iter().rev();
        s.push_str(&it.next().unwrap().to_string());
        for l in it {
            s.push_str(&format!("{:09}", l));
        }
        s
    }
}

struct Parser<'a> {
    tokens: &'a [Tok],
    pos: usize,
}

impl<'a> Parser<'a> {
    fn peek(&self) -> Option<&Tok> {
        self.tokens.get(self.pos)
    }
    fn expr(&mut self) -> Result<BigInt, ()> {
        let mut left = self.term()?;
        loop {
            match self.peek() {
                Some(Tok::Plus) => {
                    self.pos += 1;
                    let right = self.term()?;
                    left = left.add(&right);
                }
                Some(Tok::Minus) => {
                    self.pos += 1;
                    let right = self.term()?;
                    left = left.sub(&right);
                }
                _ => break,
            }
        }
        Ok(left)
    }
    fn term(&mut self) -> Result<BigInt, ()> {
        let mut left = self.unary()?;
        loop {
            match self.peek() {
                Some(Tok::Star) => {
                    self.pos += 1;
                    let right = self.unary()?;
                    left = left.mul(&right);
                }
                Some(Tok::Slash) => {
                    self.pos += 1;
                    let right = self.unary()?;
                    if right.is_zero() {
                        return Err(());
                    }
                    let (q, _) = left.div_rem(&right);
                    left = q;
                }
                Some(Tok::Percent) => {
                    self.pos += 1;
                    let right = self.unary()?;
                    if right.is_zero() {
                        return Err(());
                    }
                    let (_, r) = left.div_rem(&right);
                    left = r;
                }
                _ => break,
            }
        }
        Ok(left)
    }
    fn unary(&mut self) -> Result<BigInt, ()> {
        match self.peek() {
            Some(Tok::Minus) => {
                self.pos += 1;
                let v = self.unary()?;
                Ok(v.neg())
            }
            _ => self.atom(),
        }
    }
    fn atom(&mut self) -> Result<BigInt, ()> {
        match self.peek() {
            Some(Tok::Num(s)) => {
                let s = s.clone();
                self.pos += 1;
                Ok(BigInt::parse(&s))
            }
            Some(Tok::LParen) => {
                self.pos += 1;
                let v = self.expr()?;
                match self.peek() {
                    Some(Tok::RParen) => {
                        self.pos += 1;
                        Ok(v)
                    }
                    _ => Err(()),
                }
            }
            _ => Err(()),
        }
    }
}

// Separate pass to check syntax before evaluation (to avoid div0 masking parse errors)
fn parse_tokens(tokens: &[Tok]) -> Result<(), ()> {
    struct Checker<'a> { tokens: &'a [Tok], pos: usize }
    impl<'a> Checker<'a> {
        fn peek(&self) -> Option<&Tok> { self.tokens.get(self.pos) }
        fn expr(&mut self) -> Result<(), ()> {
            self.term()?;
            loop {
                match self.peek() {
                    Some(Tok::Plus) | Some(Tok::Minus) => { self.pos += 1; self.term()?; }
                    _ => break,
                }
            }
            Ok(())
        }
        fn term(&mut self) -> Result<(), ()> {
            self.unary()?;
            loop {
                match self.peek() {
                    Some(Tok::Star) | Some(Tok::Slash) | Some(Tok::Percent) => { self.pos += 1; self.unary()?; }
                    _ => break,
                }
            }
            Ok(())
        }
        fn unary(&mut self) -> Result<(), ()> {
            match self.peek() {
                Some(Tok::Minus) => { self.pos += 1; self.unary() }
                _ => self.atom(),
            }
        }
        fn atom(&mut self) -> Result<(), ()> {
            match self.peek() {
                Some(Tok::Num(_)) => { self.pos += 1; Ok(()) }
                Some(Tok::LParen) => {
                    self.pos += 1;
                    self.expr()?;
                    match self.peek() {
                        Some(Tok::RParen) => { self.pos += 1; Ok(()) }
                        _ => Err(()),
                    }
                }
                _ => Err(()),
            }
        }
    }
    let mut c = Checker { tokens, pos: 0 };
    c.expr()?;
    if c.pos != tokens.len() { return Err(()); }
    Ok(())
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
        let tokens = match tokenize(&line) {
            Ok(t) => t,
            Err(_) => {
                let _ = writeln!(out, "ERR parse");
                continue;
            }
        };
        if tokens.is_empty() {
            continue;
        }
        if parse_tokens(&tokens).is_err() {
            let _ = writeln!(out, "ERR parse");
            continue;
        }
        // Now evaluate; any error here must be div0
        let mut p = Parser { tokens: &tokens, pos: 0 };
        match p.expr() {
            Ok(v) if p.pos == tokens.len() => {
                let _ = writeln!(out, "{}", v.to_string());
            }
            Ok(_) => {
                let _ = writeln!(out, "ERR parse");
            }
            Err(_) => {
                let _ = writeln!(out, "ERR div0");
            }
        }
    }
}
