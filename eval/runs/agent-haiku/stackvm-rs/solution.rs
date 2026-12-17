use std::cmp::Ordering;
use std::collections::HashMap;
use std::io::{self, Read, Write};

const BASE: u64 = 1_000_000_000;
const STEP_LIMIT: usize = 100_000;
const CALL_LIMIT: usize = 1000;

const BAD: &str = "ERR bad instruction";
const UNKNOWN: &str = "ERR unknown label";
const UNDERFLOW: &str = "ERR stack underflow";
const DIV0: &str = "ERR division by zero";
const NO_CALL: &str = "ERR return without call";
const CALL_DEPTH: &str = "ERR call depth";
const STEPS: &str = "ERR step limit";

// ---------- arbitrary-precision signed integers (base 1e9, little-endian) ----------

#[derive(Clone, Debug)]
struct Big {
    neg: bool,
    mag: Vec<u32>,
}

fn trim(v: &mut Vec<u32>) {
    while let Some(&0) = v.last() {
        v.pop();
    }
}

impl Big {
    fn zero() -> Big {
        Big { neg: false, mag: Vec::new() }
    }

    fn make(neg: bool, mut mag: Vec<u32>) -> Big {
        trim(&mut mag);
        let neg = neg && !mag.is_empty();
        Big { neg, mag }
    }

    fn from_i64(x: i64) -> Big {
        let neg = x < 0;
        let mut u = x.unsigned_abs();
        let mut mag = Vec::new();
        while u > 0 {
            mag.push((u % BASE) as u32);
            u /= BASE;
        }
        Big::make(neg, mag)
    }

    fn is_zero(&self) -> bool {
        self.mag.is_empty()
    }

    fn parse(s: &str) -> Option<Big> {
        let (neg, digits) = match s.strip_prefix('-') {
            Some(rest) => (true, rest),
            None => (false, s),
        };
        if digits.is_empty() || !digits.bytes().all(|c| c.is_ascii_digit()) {
            return None;
        }
        let mut mag = Vec::new();
        let mut end = digits.len();
        while end > 0 {
            let start = end.saturating_sub(9);
            mag.push(digits[start..end].parse::<u32>().ok()?);
            end = start;
        }
        Some(Big::make(neg, mag))
    }

    fn render(&self) -> String {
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
    let mut carry = 0u64;
    for i in 0..n {
        let s = carry + *a.get(i).unwrap_or(&0) as u64 + *b.get(i).unwrap_or(&0) as u64;
        r.push((s % BASE) as u32);
        carry = s / BASE;
    }
    if carry > 0 {
        r.push(carry as u32);
    }
    trim(&mut r);
    r
}

// requires |a| >= |b|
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
        return Vec::new();
    }
    let mut r = vec![0u64; a.len() + b.len()];
    for (i, &x) in a.iter().enumerate() {
        let mut carry = 0u64;
        for (j, &y) in b.iter().enumerate() {
            let cur = r[i + j] + x as u64 * y as u64 + carry;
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
    let mut out: Vec<u32> = r.into_iter().map(|x| x as u32).collect();
    trim(&mut out);
    out
}

fn mul_small(a: &[u32], m: u64) -> Vec<u32> {
    let mut r = Vec::with_capacity(a.len() + 1);
    let mut carry = 0u64;
    for &x in a {
        let cur = x as u64 * m + carry;
        r.push((cur % BASE) as u32);
        carry = cur / BASE;
    }
    while carry > 0 {
        r.push((carry % BASE) as u32);
        carry /= BASE;
    }
    trim(&mut r);
    r
}

// magnitude quotient and remainder; b must be nonzero
fn divrem_mag(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
    if cmp_mag(a, b) == Ordering::Less {
        return (Vec::new(), a.to_vec());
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
    let mut r: Vec<u32> = Vec::new();
    for i in (0..a.len()).rev() {
        r.insert(0, a[i]);
        trim(&mut r);
        let (mut lo, mut hi) = (0u64, BASE - 1);
        while lo < hi {
            let mid = (lo + hi + 1) / 2;
            if cmp_mag(&mul_small(b, mid), &r) != Ordering::Greater {
                lo = mid;
            } else {
                hi = mid - 1;
            }
        }
        if lo > 0 {
            r = sub_mag(&r, &mul_small(b, lo));
        }
        q[i] = lo as u32;
    }
    trim(&mut q);
    (q, r)
}

fn add(a: &Big, b: &Big) -> Big {
    if a.neg == b.neg {
        return Big::make(a.neg, add_mag(&a.mag, &b.mag));
    }
    match cmp_mag(&a.mag, &b.mag) {
        Ordering::Equal => Big::zero(),
        Ordering::Greater => Big::make(a.neg, sub_mag(&a.mag, &b.mag)),
        Ordering::Less => Big::make(b.neg, sub_mag(&b.mag, &a.mag)),
    }
}

fn negate(a: &Big) -> Big {
    Big::make(!a.neg, a.mag.clone())
}

fn sub(a: &Big, b: &Big) -> Big {
    add(a, &negate(b))
}

fn mul(a: &Big, b: &Big) -> Big {
    Big::make(a.neg != b.neg, mul_mag(&a.mag, &b.mag))
}

// truncated division: quotient rounds toward zero, remainder takes the sign of a
fn divrem_signed(a: &Big, b: &Big) -> (Big, Big) {
    let (q, r) = divrem_mag(&a.mag, &b.mag);
    (Big::make(a.neg != b.neg, q), Big::make(a.neg, r))
}

fn cmp_big(a: &Big, b: &Big) -> Ordering {
    match (a.neg, b.neg) {
        (false, true) => Ordering::Greater,
        (true, false) => Ordering::Less,
        (false, false) => cmp_mag(&a.mag, &b.mag),
        (true, true) => cmp_mag(&b.mag, &a.mag),
    }
}

fn bool_big(b: bool) -> Big {
    Big::from_i64(b as i64)
}

// ---------- lexing and validation ----------

enum Op {
    Push(Big),
    Add,
    Sub,
    Mul,
    Div,
    Mod,
    Lt,
    Eq,
    Dup,
    Swap,
    Over,
    Drop,
    Print,
    Jmp(usize),
    Jz(usize),
    Call(usize),
    Ret,
    Halt,
}

fn is_ident(s: &str) -> bool {
    let mut chars = s.chars();
    match chars.next() {
        Some(c) if c.is_ascii_alphabetic() || c == '_' => {}
        _ => return false,
    }
    chars.all(|c| c.is_ascii_alphanumeric() || c == '_')
}

fn lookup(labels: &HashMap<String, usize>, name: &str) -> Result<usize, &'static str> {
    labels.get(name).copied().ok_or(UNKNOWN)
}

fn parse_inst(toks: &[&str], labels: &HashMap<String, usize>) -> Result<Op, &'static str> {
    let (op, args) = toks.split_first().ok_or(BAD)?;
    match (*op, args.len()) {
        ("push", 1) => Big::parse(args[0]).map(Op::Push).ok_or(BAD),
        ("add", 0) => Ok(Op::Add),
        ("sub", 0) => Ok(Op::Sub),
        ("mul", 0) => Ok(Op::Mul),
        ("div", 0) => Ok(Op::Div),
        ("mod", 0) => Ok(Op::Mod),
        ("lt", 0) => Ok(Op::Lt),
        ("eq", 0) => Ok(Op::Eq),
        ("dup", 0) => Ok(Op::Dup),
        ("swap", 0) => Ok(Op::Swap),
        ("over", 0) => Ok(Op::Over),
        ("drop", 0) => Ok(Op::Drop),
        ("print", 0) => Ok(Op::Print),
        ("jmp", 1) => Ok(Op::Jmp(lookup(labels, args[0])?)),
        ("jz", 1) => Ok(Op::Jz(lookup(labels, args[0])?)),
        ("call", 1) => Ok(Op::Call(lookup(labels, args[0])?)),
        ("ret", 0) => Ok(Op::Ret),
        ("halt", 0) => Ok(Op::Halt),
        _ => Err(BAD),
    }
}

// ---------- execution ----------

fn run(ops: &[Op]) -> String {
    let mut out = String::new();
    let mut err: Option<&'static str> = None;
    let mut stack: Vec<Big> = Vec::new();
    let mut calls: Vec<usize> = Vec::new();
    let mut pc = 0usize;
    let mut steps = 0usize;

    'exec: while pc < ops.len() {
        if steps >= STEP_LIMIT {
            err = Some(STEPS);
            break 'exec;
        }
        steps += 1;
        let mut next = pc + 1;
        match &ops[pc] {
            Op::Push(v) => stack.push(v.clone()),
            Op::Add | Op::Sub | Op::Mul | Op::Div | Op::Mod | Op::Lt | Op::Eq => {
                if stack.len() < 2 {
                    err = Some(UNDERFLOW);
                    break 'exec;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                let r = match &ops[pc] {
                    Op::Add => add(&a, &b),
                    Op::Sub => sub(&a, &b),
                    Op::Mul => mul(&a, &b),
                    Op::Lt => bool_big(cmp_big(&a, &b) == Ordering::Less),
                    Op::Eq => bool_big(cmp_big(&a, &b) == Ordering::Equal),
                    op => {
                        if b.is_zero() {
                            err = Some(DIV0);
                            break 'exec;
                        }
                        let (q, m) = divrem_signed(&a, &b);
                        if matches!(op, Op::Div) { q } else { m }
                    }
                };
                stack.push(r);
            }
            Op::Dup => {
                let top = match stack.last() {
                    Some(t) => t.clone(),
                    None => {
                        err = Some(UNDERFLOW);
                        break 'exec;
                    }
                };
                stack.push(top);
            }
            Op::Swap => {
                let n = stack.len();
                if n < 2 {
                    err = Some(UNDERFLOW);
                    break 'exec;
                }
                stack.swap(n - 1, n - 2);
            }
            Op::Over => {
                let n = stack.len();
                if n < 2 {
                    err = Some(UNDERFLOW);
                    break 'exec;
                }
                let second = stack[n - 2].clone();
                stack.push(second);
            }
            Op::Drop => {
                if stack.pop().is_none() {
                    err = Some(UNDERFLOW);
                    break 'exec;
                }
            }
            Op::Print => {
                let v = match stack.pop() {
                    Some(v) => v,
                    None => {
                        err = Some(UNDERFLOW);
                        break 'exec;
                    }
                };
                out.push_str(&v.render());
                out.push('\n');
            }
            Op::Jmp(t) => next = *t,
            Op::Jz(t) => {
                let v = match stack.pop() {
                    Some(v) => v,
                    None => {
                        err = Some(UNDERFLOW);
                        break 'exec;
                    }
                };
                if v.is_zero() {
                    next = *t;
                }
            }
            Op::Call(t) => {
                if calls.len() >= CALL_LIMIT {
                    err = Some(CALL_DEPTH);
                    break 'exec;
                }
                calls.push(pc + 1);
                next = *t;
            }
            Op::Ret => match calls.pop() {
                Some(ret) => next = ret,
                None => {
                    err = Some(NO_CALL);
                    break 'exec;
                }
            },
            Op::Halt => break 'exec,
        }
        pc = next;
    }

    if let Some(e) = err {
        out.push_str(e);
        out.push('\n');
    }
    out
}

fn main() {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();
    let text = String::from_utf8_lossy(&input);

    // pass 1: split into instructions and labels
    let mut insts: Vec<Vec<&str>> = Vec::new();
    let mut labels: HashMap<String, usize> = HashMap::new();
    let mut duplicate = false;
    for raw in text.lines() {
        let line = match raw.find('#') {
            Some(i) => &raw[..i],
            None => raw,
        }
        .trim();
        if line.is_empty() {
            continue;
        }
        if let Some(name) = line.strip_suffix(':') {
            if is_ident(name) {
                if labels.contains_key(name) {
                    duplicate = true;
                } else {
                    labels.insert(name.to_string(), insts.len());
                }
                continue;
            }
        }
        insts.push(line.split_whitespace().collect());
    }

    let mut stdout = io::stdout().lock();
    if duplicate {
        let _ = writeln!(stdout, "ERR duplicate label");
        return;
    }

    // pass 2: validate instructions in order
    let mut ops: Vec<Op> = Vec::with_capacity(insts.len());
    for toks in &insts {
        match parse_inst(toks, &labels) {
            Ok(op) => ops.push(op),
            Err(e) => {
                let _ = writeln!(stdout, "{}", e);
                return;
            }
        }
    }

    let out = run(&ops);
    let _ = stdout.write_all(out.as_bytes());
    let _ = stdout.flush();
}
