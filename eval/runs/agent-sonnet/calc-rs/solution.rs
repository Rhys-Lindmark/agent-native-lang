use std::cmp::Ordering;
use std::io::{self, Read, Write};

const BASE: u64 = 1_000_000_000;

type Mag = Vec<u64>;

fn trim(a: &mut Mag) {
    while let Some(&0) = a.last() {
        a.pop();
    }
}
fn cmp_mag(a: &Mag, b: &Mag) -> Ordering {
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
fn add_mag(a: &Mag, b: &Mag) -> Mag {
    let n = a.len().max(b.len());
    let mut r = Vec::with_capacity(n + 1);
    let mut c = 0;
    for i in 0..n {
        let s = a.get(i).copied().unwrap_or(0) + b.get(i).copied().unwrap_or(0) + c;
        r.push(s % BASE);
        c = s / BASE;
    }
    if c > 0 {
        r.push(c);
    }
    r
}
// a >= b
fn sub_mag(a: &Mag, b: &Mag) -> Mag {
    let mut r = Vec::with_capacity(a.len());
    let mut borrow = 0i64;
    for i in 0..a.len() {
        let mut d = a[i] as i64 - borrow - b.get(i).copied().unwrap_or(0) as i64;
        if d < 0 {
            d += BASE as i64;
            borrow = 1;
        } else {
            borrow = 0;
        }
        r.push(d as u64);
    }
    trim(&mut r);
    r
}
fn mul_small(a: &Mag, m: u64) -> Mag {
    if m == 0 || a.is_empty() {
        return vec![];
    }
    let mut r = Vec::with_capacity(a.len() + 1);
    let mut c = 0;
    for &x in a {
        let p = x * m + c;
        r.push(p % BASE);
        c = p / BASE;
    }
    if c > 0 {
        r.push(c);
    }
    r
}
fn mul_mag(a: &Mag, b: &Mag) -> Mag {
    if a.is_empty() || b.is_empty() {
        return vec![];
    }
    let mut r = vec![0u64; a.len() + b.len() + 1];
    for i in 0..a.len() {
        let mut c = 0u64;
        for j in 0..b.len() {
            let cur = r[i + j] + a[i] * b[j] + c;
            r[i + j] = cur % BASE;
            c = cur / BASE;
        }
        let mut k = i + b.len();
        while c > 0 {
            let cur = r[k] + c;
            r[k] = cur % BASE;
            c = cur / BASE;
            k += 1;
        }
    }
    trim(&mut r);
    r
}
fn divmod_mag(a: &Mag, b: &Mag) -> (Mag, Mag) {
    if cmp_mag(a, b) == Ordering::Less {
        return (vec![], a.clone());
    }
    let mut q = vec![0u64; a.len()];
    let mut rem: Mag = vec![];
    for i in (0..a.len()).rev() {
        rem.insert(0, a[i]);
        trim(&mut rem);
        let (mut lo, mut hi) = (0u64, BASE - 1);
        while lo < hi {
            let mid = (lo + hi + 1) / 2;
            if cmp_mag(&mul_small(b, mid), &rem) != Ordering::Greater {
                lo = mid;
            } else {
                hi = mid - 1;
            }
        }
        if lo > 0 {
            rem = sub_mag(&rem, &mul_small(b, lo));
        }
        q[i] = lo;
    }
    trim(&mut q);
    (q, rem)
}

#[derive(Clone)]
struct Big {
    neg: bool,
    mag: Mag,
}
impl Big {
    fn new(neg: bool, mag: Mag) -> Big {
        let neg = neg && !mag.is_empty();
        Big { neg, mag }
    }
    fn neg(&self) -> Big {
        Big::new(!self.neg, self.mag.clone())
    }
    fn add(&self, o: &Big) -> Big {
        if self.neg == o.neg {
            return Big::new(self.neg, add_mag(&self.mag, &o.mag));
        }
        match cmp_mag(&self.mag, &o.mag) {
            Ordering::Equal => Big::new(false, vec![]),
            Ordering::Greater => Big::new(self.neg, sub_mag(&self.mag, &o.mag)),
            Ordering::Less => Big::new(o.neg, sub_mag(&o.mag, &self.mag)),
        }
    }
    fn mul(&self, o: &Big) -> Big {
        Big::new(self.neg != o.neg, mul_mag(&self.mag, &o.mag))
    }
    fn divmod(&self, o: &Big) -> (Big, Big) {
        let (q, r) = divmod_mag(&self.mag, &o.mag);
        (Big::new(self.neg != o.neg, q), Big::new(self.neg, r))
    }
    fn to_string(&self) -> String {
        if self.mag.is_empty() {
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

enum Ast {
    Num(Big),
    Neg(Box<Ast>),
    Bin(u8, Box<Ast>, Box<Ast>),
}

struct Parser<'a> {
    s: &'a [u8],
    p: usize,
}
impl<'a> Parser<'a> {
    fn ws(&mut self) {
        while self.p < self.s.len() && matches!(self.s[self.p], b' ' | b'\t' | b'\r') {
            self.p += 1;
        }
    }
    fn peek(&mut self) -> Option<u8> {
        self.ws();
        self.s.get(self.p).copied()
    }
    fn expr(&mut self) -> Option<Ast> {
        let mut l = self.term()?;
        while let Some(c) = self.peek() {
            if c == b'+' || c == b'-' {
                self.p += 1;
                let r = self.term()?;
                l = Ast::Bin(c, Box::new(l), Box::new(r));
            } else {
                break;
            }
        }
        Some(l)
    }
    fn term(&mut self) -> Option<Ast> {
        let mut l = self.unary()?;
        while let Some(c) = self.peek() {
            if c == b'*' || c == b'/' || c == b'%' {
                self.p += 1;
                let r = self.unary()?;
                l = Ast::Bin(c, Box::new(l), Box::new(r));
            } else {
                break;
            }
        }
        Some(l)
    }
    fn unary(&mut self) -> Option<Ast> {
        match self.peek()? {
            b'-' => {
                self.p += 1;
                Some(Ast::Neg(Box::new(self.unary()?)))
            }
            b'(' => {
                self.p += 1;
                let e = self.expr()?;
                if self.peek()? != b')' {
                    return None;
                }
                self.p += 1;
                Some(e)
            }
            c if c.is_ascii_digit() => {
                let st = self.p;
                while self.p < self.s.len() && self.s[self.p].is_ascii_digit() {
                    self.p += 1;
                }
                let d = &self.s[st..self.p];
                let mut mag: Mag = vec![];
                let mut end = d.len();
                while end > 0 {
                    let start = end.saturating_sub(9);
                    let mut v = 0u64;
                    for &ch in &d[start..end] {
                        v = v * 10 + (ch - b'0') as u64;
                    }
                    mag.push(v);
                    end = start;
                }
                trim(&mut mag);
                Some(Ast::Num(Big::new(false, mag)))
            }
            _ => None,
        }
    }
}

fn eval(a: &Ast) -> Option<Big> {
    match a {
        Ast::Num(b) => Some(b.clone()),
        Ast::Neg(x) => Some(eval(x)?.neg()),
        Ast::Bin(op, l, r) => {
            let x = eval(l)?;
            let y = eval(r)?;
            match op {
                b'+' => Some(x.add(&y)),
                b'-' => Some(x.add(&y.neg())),
                b'*' => Some(x.mul(&y)),
                _ => {
                    if y.mag.is_empty() {
                        return None;
                    }
                    let (q, r) = x.divmod(&y);
                    Some(if *op == b'/' { q } else { r })
                }
            }
        }
    }
}

fn run() {
    let mut inp = String::new();
    io::stdin().read_to_string(&mut inp).unwrap();
    let mut out = String::new();
    for line in inp.split('\n') {
        if line.trim().is_empty() {
            continue;
        }
        let mut p = Parser { s: line.as_bytes(), p: 0 };
        let ast = p.expr();
        let ok = match &ast {
            Some(_) => p.peek().is_none(),
            None => false,
        };
        if !ok {
            out.push_str("ERR parse\n");
            continue;
        }
        match eval(&ast.unwrap()) {
            Some(v) => {
                out.push_str(&v.to_string());
                out.push('\n');
            }
            None => out.push_str("ERR div0\n"),
        }
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
}

fn main() {
    let h = std::thread::Builder::new()
        .stack_size(1 << 29)
        .spawn(run)
        .unwrap();
    h.join().unwrap();
}
