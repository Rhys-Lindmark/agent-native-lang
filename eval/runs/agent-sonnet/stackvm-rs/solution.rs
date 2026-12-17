use std::cmp::Ordering;
use std::collections::HashMap;
use std::io::{Read, Write};

const BASE: u64 = 1_000_000_000;

#[derive(Clone, Debug)]
struct Big {
    neg: bool,
    m: Vec<u32>, // little endian, no trailing zeros; zero = empty
}

fn trim(v: &mut Vec<u32>) {
    while let Some(&0) = v.last() {
        v.pop();
    }
}

fn cmp_mag(a: &[u32], b: &[u32]) -> Ordering {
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
    let n = a.len().max(b.len());
    let mut r = Vec::with_capacity(n + 1);
    let mut c = 0u64;
    for i in 0..n {
        let s = c + *a.get(i).unwrap_or(&0) as u64 + *b.get(i).unwrap_or(&0) as u64;
        r.push((s % BASE) as u32);
        c = s / BASE;
    }
    if c > 0 {
        r.push(c as u32);
    }
    r
}

// a >= b
fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
    let mut r = Vec::with_capacity(a.len());
    let mut borrow = 0i64;
    for i in 0..a.len() {
        let mut d = a[i] as i64 - borrow - *b.get(i).unwrap_or(&0) as i64;
        if d < 0 {
            d += BASE as i64;
            borrow = 1;
        } else {
            borrow = 0;
        }
        r.push(d as u32);
    }
    trim(&mut r);
    r
}

fn mul_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
    if a.is_empty() || b.is_empty() {
        return vec![];
    }
    let mut r = vec![0u64; a.len() + b.len() + 1];
    for i in 0..a.len() {
        let mut c = 0u64;
        let ai = a[i] as u64;
        for j in 0..b.len() {
            let cur = r[i + j] + ai * b[j] as u64 + c;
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
    let mut v: Vec<u32> = r.into_iter().map(|x| x as u32).collect();
    trim(&mut v);
    v
}

fn mul_small(a: &[u32], s: u64) -> Vec<u32> {
    let mut r = Vec::with_capacity(a.len() + 2);
    let mut c = 0u64;
    for &x in a {
        let cur = x as u64 * s + c;
        r.push((cur % BASE) as u32);
        c = cur / BASE;
    }
    while c > 0 {
        r.push((c % BASE) as u32);
        c /= BASE;
    }
    trim(&mut r);
    r
}

fn divmod_mag(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
    if cmp_mag(a, b) == Ordering::Less {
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
        trim(&mut q);
        let mut r = vec![rem as u32];
        trim(&mut r);
        return (q, r);
    }
    let mut q = vec![0u32; a.len()];
    let mut rem: Vec<u32> = vec![];
    for i in (0..a.len()).rev() {
        rem.insert(0, a[i]);
        trim(&mut rem);
        if cmp_mag(&rem, b) == Ordering::Less {
            continue;
        }
        let (mut lo, mut hi) = (1u64, BASE - 1);
        while lo < hi {
            let mid = (lo + hi + 1) / 2;
            if cmp_mag(&mul_small(b, mid), &rem) != Ordering::Greater {
                lo = mid;
            } else {
                hi = mid - 1;
            }
        }
        q[i] = lo as u32;
        rem = sub_mag(&rem, &mul_small(b, lo));
    }
    trim(&mut q);
    (q, rem)
}

impl Big {
    fn zero() -> Big {
        Big { neg: false, m: vec![] }
    }
    fn mk(neg: bool, m: Vec<u32>) -> Big {
        let neg = neg && !m.is_empty();
        Big { neg, m }
    }
    fn parse(s: &str) -> Option<Big> {
        let (neg, d) = match s.strip_prefix('-') {
            Some(r) => (true, r),
            None => (false, s),
        };
        if d.is_empty() || !d.bytes().all(|c| c.is_ascii_digit()) {
            return None;
        }
        let bytes = d.as_bytes();
        let mut m = vec![];
        let mut end = bytes.len();
        while end > 0 {
            let st = end.saturating_sub(9);
            let mut v = 0u32;
            for &c in &bytes[st..end] {
                v = v * 10 + (c - b'0') as u32;
            }
            m.push(v);
            end = st;
        }
        trim(&mut m);
        Some(Big::mk(neg, m))
    }
    fn is_zero(&self) -> bool {
        self.m.is_empty()
    }
    fn add(&self, o: &Big) -> Big {
        if self.neg == o.neg {
            return Big::mk(self.neg, add_mag(&self.m, &o.m));
        }
        match cmp_mag(&self.m, &o.m) {
            Ordering::Equal => Big::zero(),
            Ordering::Greater => Big::mk(self.neg, sub_mag(&self.m, &o.m)),
            Ordering::Less => Big::mk(o.neg, sub_mag(&o.m, &self.m)),
        }
    }
    fn negate(&self) -> Big {
        Big::mk(!self.neg, self.m.clone())
    }
    fn sub(&self, o: &Big) -> Big {
        self.add(&o.negate())
    }
    fn mul(&self, o: &Big) -> Big {
        Big::mk(self.neg != o.neg, mul_mag(&self.m, &o.m))
    }
    fn divmod(&self, o: &Big) -> (Big, Big) {
        let (q, r) = divmod_mag(&self.m, &o.m);
        (Big::mk(self.neg != o.neg, q), Big::mk(self.neg, r))
    }
    fn lt(&self, o: &Big) -> bool {
        match (self.neg, o.neg) {
            (true, false) => true,
            (false, true) => false,
            (false, false) => cmp_mag(&self.m, &o.m) == Ordering::Less,
            (true, true) => cmp_mag(&self.m, &o.m) == Ordering::Greater,
        }
    }
    fn eq(&self, o: &Big) -> bool {
        self.neg == o.neg && self.m == o.m
    }
    fn to_string(&self) -> String {
        if self.m.is_empty() {
            return "0".to_string();
        }
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        s.push_str(&format!("{}", self.m[self.m.len() - 1]));
        for i in (0..self.m.len() - 1).rev() {
            s.push_str(&format!("{:09}", self.m[i]));
        }
        s
    }
    fn from_i(v: i64) -> Big {
        Big::parse(&v.to_string()).unwrap()
    }
}

#[derive(Clone, Copy, PartialEq)]
enum Op {
    Push, Add, Sub, Mul, Div, Mod, Lt, Eq, Dup, Swap, Over, Drop, Print, Jmp, Jz, Call, Ret, Halt,
}

fn is_label(l: &str) -> bool {
    if let Some(n) = l.strip_suffix(':') {
        let mut ch = n.chars();
        match ch.next() {
            Some(c) if c.is_ascii_alphabetic() || c == '_' => {}
            _ => return false,
        }
        n.chars().all(|c| c.is_ascii_alphanumeric() || c == '_')
    } else {
        false
    }
}

fn main() {
    let mut inp = String::new();
    std::io::stdin().read_to_string(&mut inp).unwrap();
    let mut labels: HashMap<String, usize> = HashMap::new();
    let mut raw: Vec<Vec<String>> = vec![];
    let mut dup = false;
    for line in inp.lines() {
        let l = match line.find('#') {
            Some(i) => &line[..i],
            None => line,
        };
        let l = l.trim();
        if l.is_empty() {
            continue;
        }
        if is_label(l) {
            let name = l[..l.len() - 1].to_string();
            if labels.contains_key(&name) {
                dup = true;
            }
            labels.insert(name, raw.len());
            continue;
        }
        raw.push(l.split_whitespace().map(|s| s.to_string()).collect());
    }
    let out = std::io::stdout();
    let mut out = out.lock();
    if dup {
        writeln!(out, "ERR duplicate label").unwrap();
        return;
    }
    let mut prog: Vec<(Op, Big, usize)> = vec![];
    for t in &raw {
        let argc = t.len() - 1;
        let (op, need) = match t[0].as_str() {
            "push" => (Op::Push, 1),
            "add" => (Op::Add, 0),
            "sub" => (Op::Sub, 0),
            "mul" => (Op::Mul, 0),
            "div" => (Op::Div, 0),
            "mod" => (Op::Mod, 0),
            "lt" => (Op::Lt, 0),
            "eq" => (Op::Eq, 0),
            "dup" => (Op::Dup, 0),
            "swap" => (Op::Swap, 0),
            "over" => (Op::Over, 0),
            "drop" => (Op::Drop, 0),
            "print" => (Op::Print, 0),
            "jmp" => (Op::Jmp, 1),
            "jz" => (Op::Jz, 1),
            "call" => (Op::Call, 1),
            "ret" => (Op::Ret, 0),
            "halt" => (Op::Halt, 0),
            _ => {
                writeln!(out, "ERR bad instruction").unwrap();
                return;
            }
        };
        if argc != need {
            writeln!(out, "ERR bad instruction").unwrap();
            return;
        }
        let mut val = Big::zero();
        let mut tgt = 0;
        match op {
            Op::Push => match Big::parse(&t[1]) {
                Some(b) => val = b,
                None => {
                    writeln!(out, "ERR bad instruction").unwrap();
                    return;
                }
            },
            Op::Jmp | Op::Jz | Op::Call => match labels.get(&t[1]) {
                Some(&i) => tgt = i,
                None => {
                    writeln!(out, "ERR unknown label").unwrap();
                    return;
                }
            },
            _ => {}
        }
        prog.push((op, val, tgt));
    }

    let mut buf = String::new();
    let mut st: Vec<Big> = vec![];
    let mut calls: Vec<usize> = vec![];
    let mut pc = 0usize;
    let mut steps = 0usize;
    let mut err: Option<&str> = None;
    while pc < prog.len() {
        if steps >= 100000 {
            err = Some("ERR step limit");
            break;
        }
        steps += 1;
        let (op, ref val, tgt) = prog[pc];
        pc += 1;
        let need = match op {
            Op::Add | Op::Sub | Op::Mul | Op::Div | Op::Mod | Op::Lt | Op::Eq | Op::Swap | Op::Over => 2,
            Op::Dup | Op::Drop | Op::Print | Op::Jz => 1,
            _ => 0,
        };
        if st.len() < need {
            err = Some("ERR stack underflow");
            break;
        }
        match op {
            Op::Push => st.push(val.clone()),
            Op::Add | Op::Sub | Op::Mul | Op::Div | Op::Mod | Op::Lt | Op::Eq => {
                if (op == Op::Div || op == Op::Mod) && st[st.len() - 1].is_zero() {
                    err = Some("ERR division by zero");
                    break;
                }
                let b = st.pop().unwrap();
                let a = st.pop().unwrap();
                let r = match op {
                    Op::Add => a.add(&b),
                    Op::Sub => a.sub(&b),
                    Op::Mul => a.mul(&b),
                    Op::Div => a.divmod(&b).0,
                    Op::Mod => a.divmod(&b).1,
                    Op::Lt => Big::from_i(a.lt(&b) as i64),
                    _ => Big::from_i(a.eq(&b) as i64),
                };
                st.push(r);
            }
            Op::Dup => {
                let t = st[st.len() - 1].clone();
                st.push(t);
            }
            Op::Swap => {
                let n = st.len();
                st.swap(n - 1, n - 2);
            }
            Op::Over => {
                let t = st[st.len() - 2].clone();
                st.push(t);
            }
            Op::Drop => {
                st.pop();
            }
            Op::Print => {
                let v = st.pop().unwrap();
                buf.push_str(&v.to_string());
                buf.push('\n');
            }
            Op::Jmp => pc = tgt,
            Op::Jz => {
                if st.pop().unwrap().is_zero() {
                    pc = tgt;
                }
            }
            Op::Call => {
                if calls.len() >= 1000 {
                    err = Some("ERR call depth");
                    break;
                }
                calls.push(pc);
                pc = tgt;
            }
            Op::Ret => match calls.pop() {
                Some(p) => pc = p,
                None => {
                    err = Some("ERR return without call");
                    break;
                }
            },
            Op::Halt => break,
        }
    }
    out.write_all(buf.as_bytes()).unwrap();
    if let Some(e) = err {
        writeln!(out, "{}", e).unwrap();
    }
}
