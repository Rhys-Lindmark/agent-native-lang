use std::io::{self, BufRead, Write};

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
    End,
}

struct Lexer<'a> {
    s: &'a [u8],
    pos: usize,
}

impl<'a> Lexer<'a> {
    fn new(s: &'a [u8]) -> Self {
        Lexer { s, pos: 0 }
    }
    fn skip_ws(&mut self) {
        while self.pos < self.s.len() && (self.s[self.pos] == b' ' || self.s[self.pos] == b'\t') {
            self.pos += 1;
        }
    }
    fn peek(&mut self) -> Tok {
        self.skip_ws();
        if self.pos >= self.s.len() {
            return Tok::End;
        }
        match self.s[self.pos] {
            b'+' => Tok::Plus,
            b'-' => Tok::Minus,
            b'*' => Tok::Star,
            b'/' => Tok::Slash,
            b'%' => Tok::Percent,
            b'(' => Tok::LParen,
            b')' => Tok::RParen,
            b'0'..=b'9' => Tok::Num,
            _ => Tok::End, // will be treated as parse error via sentinel
        }
    }
    fn next(&mut self) -> Tok {
        let t = self.peek();
        if t == Tok::Num {
            while self.pos < self.s.len() && self.s[self.pos].is_ascii_digit() {
                self.pos += 1;
            }
        } else if t != Tok::End {
            self.pos += 1;
        }
        t
    }
    fn valid_after_end(&mut self) -> bool {
        self.skip_ws();
        self.pos >= self.s.len()
    }
}

// Big integer as sign + vector of decimal digits (little-endian), base 10.
#[derive(Clone)]
struct Big {
    neg: bool,
    digits: Vec<u8>, // each 0..9, little-endian, no leading zeros except zero itself
}

impl Big {
    fn zero() -> Big {
        Big { neg: false, digits: vec![0] }
    }
    fn from_u64(mut v: u64) -> Big {
        if v == 0 {
            return Big::zero();
        }
        let mut d = Vec::new();
        while v > 0 {
            d.push((v % 10) as u8);
            v /= 10;
        }
        Big { neg: false, digits: d }
    }
    fn is_zero(&self) -> bool {
        self.digits.len() == 1 && self.digits[0] == 0
    }
    fn trim(mut self) -> Big {
        while self.digits.len() > 1 && *self.digits.last().unwrap() == 0 {
            self.digits.pop();
        }
        if self.is_zero() {
            self.neg = false;
        }
        self
    }
    fn cmp_abs(&self, other: &Big) -> std::cmp::Ordering {
        if self.digits.len() != other.digits.len() {
            return self.digits.len().cmp(&other.digits.len());
        }
        for i in (0..self.digits.len()).rev() {
            if self.digits[i] != other.digits[i] {
                return self.digits[i].cmp(&other.digits[i]);
            }
        }
        std::cmp::Ordering::Equal
    }
    fn add_abs(a: &Big, b: &Big) -> Big {
        let n = a.digits.len().max(b.digits.len());
        let mut d = Vec::with_capacity(n + 1);
        let mut carry = 0u8;
        for i in 0..n {
            let x = if i < a.digits.len() { a.digits[i] } else { 0 };
            let y = if i < b.digits.len() { b.digits[i] } else { 0 };
            let s = x + y + carry;
            d.push(s % 10);
            carry = s / 10;
        }
        if carry > 0 {
            d.push(carry);
        }
        Big { neg: false, digits: d }.trim()
    }
    // requires a >= b in absolute value
    fn sub_abs(a: &Big, b: &Big) -> Big {
        let mut d = Vec::with_capacity(a.digits.len());
        let mut borrow = 0i16;
        for i in 0..a.digits.len() {
            let x = a.digits[i] as i16;
            let y = if i < b.digits.len() { b.digits[i] as i16 } else { 0 };
            let mut s = x - y - borrow;
            if s < 0 {
                s += 10;
                borrow = 1;
            } else {
                borrow = 0;
            }
            d.push(s as u8);
        }
        Big { neg: false, digits: d }.trim()
    }
    fn add(&self, other: &Big) -> Big {
        if self.neg == other.neg {
            let mut r = Big::add_abs(self, other);
            r.neg = self.neg;
            r.trim()
        } else {
            // different signs
            match self.cmp_abs(other) {
                std::cmp::Ordering::Equal => Big::zero(),
                std::cmp::Ordering::Greater => {
                    let mut r = Big::sub_abs(self, other);
                    r.neg = self.neg;
                    r.trim()
                }
                std::cmp::Ordering::Less => {
                    let mut r = Big::sub_abs(other, self);
                    r.neg = other.neg;
                    r.trim()
                }
            }
        }
    }
    fn neg(&self) -> Big {
        if self.is_zero() {
            return Big::zero();
        }
        Big { neg: !self.neg, digits: self.digits.clone() }
    }
    fn sub(&self, other: &Big) -> Big {
        self.add(&other.neg())
    }
    fn mul(&self, other: &Big) -> Big {
        if self.is_zero() || other.is_zero() {
            return Big::zero();
        }
        let mut res = vec![0u32; self.digits.len() + other.digits.len()];
        for i in 0..self.digits.len() {
            for j in 0..other.digits.len() {
                res[i + j] += (self.digits[i] as u32) * (other.digits[j] as u32);
            }
        }
        // normalize
        let mut carry = 0u32;
        let mut out = Vec::with_capacity(res.len() + 1);
        for v in res.iter() {
            let s = v + carry;
            out.push((s % 10) as u8);
            carry = s / 10;
        }
        while carry > 0 {
            out.push((carry % 10) as u8);
            carry /= 10;
        }
        Big { neg: self.neg != other.neg, digits: out }.trim()
    }
    // long division: returns (quotient, remainder). Caller ensures divisor != 0.
    fn divmod(&self, other: &Big) -> (Big, Big) {
        // Work with absolute values; adjust signs after.
        let a = Big { neg: false, digits: self.digits.clone() };
        let b = Big { neg: false, digits: other.digits.clone() };
        // Simple long division on decimal digits, most significant first.
        let mut q_digits: Vec<u8> = Vec::new();
        let mut rem = Big::zero();
        let mut idx = a.digits.len();
        while idx > 0 {
            idx -= 1;
            // rem = rem*10 + a.digits[idx]
            rem = rem.mul(&Big::from_u64(10));
            rem = rem.add(&Big::from_u64(a.digits[idx] as u64));
            // find largest q digit 0..9 with b*q <= rem
            let mut qd = 0u8;
            for cand in (0u8..=9).rev() {
                let prod = b.mul(&Big::from_u64(cand as u64));
                if prod.cmp_abs(&rem) != std::cmp::Ordering::Greater {
                    qd = cand;
                    break;
                }
            }
            let prod = b.mul(&Big::from_u64(qd as u64));
            rem = rem.sub_abs(&prod);
            q_digits.push(qd);
        }
        // q_digits is most-significant first; reverse to little-endian
        q_digits.reverse();
        let mut q = Big { neg: false, digits: q_digits };
        q = q.trim();
        // q sign
        q.neg = self.neg != other.neg;
        if q.is_zero() {
            q.neg = false;
        }
        // remainder sign follows dividend (self)
        rem.neg = self.neg;
        if rem.is_zero() {
            rem.neg = false;
        }
        (q.trim(), rem.trim())
    }
    fn to_string(&self) -> String {
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        for &d in self.digits.iter().rev() {
            s.push((b'0' + d) as char);
        }
        s
    }
}

struct Parser<'a> {
    lx: Lexer<'a>,
    ok: bool,
}

impl<'a> Parser<'a> {
    fn new(s: &'a [u8]) -> Self {
        Parser { lx: Lexer::new(s), ok: true }
    }
    fn fail(&mut self) -> Big {
        self.ok = false;
        Big::zero()
    }
    fn parse_expr(&mut self) -> Big {
        let mut acc = self.parse_term();
        if !self.ok {
            return acc;
        }
        loop {
            let t = self.lx.peek();
            if t == Tok::Plus || t == Tok::Minus {
                self.lx.next();
                let rhs = self.parse_term();
                if !self.ok {
                    return acc;
                }
                if t == Tok::Plus {
                    acc = acc.add(&rhs);
                } else {
                    acc = acc.sub(&rhs);
                }
            } else {
                break;
            }
        }
        acc
    }
    fn parse_term(&mut self) -> Big {
        let mut acc = self.parse_unary();
        if !self.ok {
            return acc;
        }
        loop {
            let t = self.lx.peek();
            if t == Tok::Star || t == Tok::Slash || t == Tok::Percent {
                self.lx.next();
                let rhs = self.parse_unary();
                if !self.ok {
                    return acc;
                }
                match t {
                    Tok::Star => acc = acc.mul(&rhs),
                    Tok::Slash => {
                        if rhs.is_zero() {
                            return self.fail();
                        }
                        let (q, _) = acc.divmod(&rhs);
                        acc = q;
                    }
                    Tok::Percent => {
                        if rhs.is_zero() {
                            return self.fail();
                        }
                        let (_, r) = acc.divmod(&rhs);
                        acc = r;
                    }
                    _ => unreachable!(),
                }
            } else {
                break;
            }
        }
        acc
    }
    fn parse_unary(&mut self) -> Big {
        let t = self.lx.peek();
        if t == Tok::Minus {
            self.lx.next();
            let v = self.parse_unary();
            if !self.ok {
                return v;
            }
            return v.neg();
        }
        self.parse_atom()
    }
    fn parse_atom(&mut self) -> Big {
        let t = self.lx.peek();
        match t {
            Tok::Num => {
                // read the number
                self.lx.skip_ws();
                let start = self.lx.pos;
                while self.lx.pos < self.lx.s.len() && self.lx.s[self.lx.pos].is_ascii_digit() {
                    self.lx.pos += 1;
                }
                let mut v = Big::zero();
                let ten = Big::from_u64(10);
                for &c in &self.lx.s[start..self.lx.pos] {
                    v = v.mul(&ten);
                    v = v.add(&Big::from_u64((c - b'0') as u64));
                }
                v
            }
            Tok::LParen => {
                self.lx.next();
                let v = self.parse_expr();
                if !self.ok {
                    return v;
                }
                let t2 = self.lx.peek();
                if t2 == Tok::RParen {
                    self.lx.next();
                    v
                } else {
                    self.fail()
                }
            }
            _ => self.fail(),
        }
    }
    fn check_end(&mut self) -> bool {
        self.lx.skip_ws();
        self.lx.pos >= self.lx.s.len()
    }
}

fn eval_line(line: &[u8]) -> Result<Big, &'static str> {
    let mut p = Parser::new(line);
    let v = p.parse_expr();
    if !p.ok {
        return Err("ERR parse");
    }
    if !p.check_end() {
        return Err("ERR parse");
    }
    Ok(v)
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();
    let mut reader = stdin.lock();
    let mut buf = Vec::new();
    loop {
        buf.clear();
        match reader.read_until(b'\n', &mut buf) {
            Ok(0) => break,
            Ok(_) => {}
            Err(_) => break,
        }
        // strip trailing \r\n
        let mut line = &buf[..];
        if let Some(&b'\n') = line.last() {
            line = &line[..line.len() - 1];
        }
        if let Some(&b'\r') = line.last() {
            line = &line[..line.len() - 1];
        }
        // ignore blank lines (only spaces/tabs)
        let mut blank = true;
        for &c in line {
            if c != b' ' && c != b'\t' {
                blank = false;
                break;
            }
        }
        if blank {
            continue;
        }
        match eval_line(line) {
            Ok(v) => {
                let s = v.to_string();
                out.write_all(s.as_bytes()).unwrap();
                out.write_all(b"\n").unwrap();
            }
            Err(e) => {
                out.write_all(e.as_bytes()).unwrap();
                out.write_all(b"\n").unwrap();
            }
        }
    }
}
