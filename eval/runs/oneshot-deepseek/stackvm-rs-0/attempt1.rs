use std::io::{self, Read, Write};
use std::collections::HashMap;

#[derive(Debug, Clone)]
enum Instr {
    Push(String),      // store as string, validated later
    Add, Sub, Mul, Div, Mod,
    Lt, Eq,
    Dup, Swap, Over, Drop,
    Print,
    Jmp(String),
    Jz(String),
    Call(String),
    Ret,
    Halt,
}

fn is_ident_start(c: char) -> bool {
    c.is_ascii_alphabetic() || c == '_'
}
fn is_ident_char(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_'
}

fn is_label_line(line: &str) -> Option<String> {
    // must end with ':' and the part before must be a valid identifier
    if let Some(stripped) = line.strip_suffix(':') {
        if stripped.is_empty() {
            return None;
        }
        let mut chars = stripped.chars();
        let first = chars.next().unwrap();
        if !is_ident_start(first) {
            return None;
        }
        if !chars.all(is_ident_char) {
            return None;
        }
        return Some(stripped.to_string());
    }
    None
}

fn parse_int(s: &str) -> Option<BigInt> {
    BigInt::parse(s)
}

#[derive(Debug, Clone)]
struct BigInt {
    neg: bool,
    digits: Vec<u8>, // little-endian base 10^9
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> BigInt {
        BigInt { neg: false, digits: vec![] }
    }
    fn from_u64(mut x: u64) -> BigInt {
        if x == 0 {
            return BigInt::zero();
        }
        let mut digits = vec![];
        while x > 0 {
            digits.push((x % BASE) as u8 as u32 as u8); // placeholder
            x /= BASE;
        }
        // Actually store as u32 vec; let's restructure
        unreachable!()
    }
    fn parse(s: &str) -> Option<BigInt> {
        if s.is_empty() {
            return None;
        }
        let (neg, rest) = if let Some(r) = s.strip_prefix('-') {
            if r.is_empty() { return None; }
            (true, r)
        } else if let Some(r) = s.strip_prefix('+') {
            if r.is_empty() { return None; }
            (false, r)
        } else {
            (false, s)
        };
        if !rest.chars().all(|c| c.is_ascii_digit()) {
            return None;
        }
        let mut bi = BigInt { neg: false, digits: vec![] };
        // parse in chunks from the right
        let bytes = rest.as_bytes();
        let mut i = bytes.len();
        while i > 0 {
            let start = i.saturating_sub(9);
            let chunk = std::str::from_utf8(&bytes[start..i]).unwrap();
            let val: u32 = chunk.parse().unwrap();
            bi.digits.push(val);
            i = start;
        }
        // remove leading zeros (high digits)
        while bi.digits.len() > 1 && *bi.digits.last().unwrap() == 0 {
            bi.digits.pop();
        }
        if bi.digits.is_empty() {
            bi.digits.push(0);
        }
        if bi.digits.len() == 1 && bi.digits[0] == 0 {
            bi.neg = false;
        } else {
            bi.neg = neg;
        }
        Some(bi)
    }
    fn is_zero(&self) -> bool {
        self.digits.len() == 1 && self.digits[0] == 0
    }
    fn cmp_abs(&self, other: &BigInt) -> std::cmp::Ordering {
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
    fn cmp(&self, other: &BigInt) -> std::cmp::Ordering {
        if self.is_zero() && other.is_zero() {
            return std::cmp::Ordering::Equal;
        }
        if self.neg != other.neg {
            return if self.neg { std::cmp::Ordering::Less } else { std::cmp::Ordering::Greater };
        }
        let ord = self.cmp_abs(other);
        if self.neg { ord.reverse() } else { ord }
    }
    fn add_abs(a: &BigInt, b: &BigInt) -> BigInt {
        let mut res = BigInt { neg: false, digits: vec![] };
        let mut carry = 0u64;
        let n = a.digits.len().max(b.digits.len());
        for i in 0..n {
            let av = if i < a.digits.len() { a.digits[i] as u64 } else { 0 };
            let bv = if i < b.digits.len() { b.digits[i] as u64 } else { 0 };
            let s = av + bv + carry;
            res.digits.push((s % BASE) as u32);
            carry = s / BASE;
        }
        if carry > 0 {
            res.digits.push(carry as u32);
        }
        res
    }
    fn sub_abs(a: &BigInt, b: &BigInt) -> BigInt {
        // assumes |a| >= |b|
        let mut res = BigInt { neg: false, digits: vec![] };
        let mut borrow = 0i64;
        for i in 0..a.digits.len() {
            let av = a.digits[i] as i64;
            let bv = if i < b.digits.len() { b.digits[i] as i64 } else { 0 };
            let mut s = av - bv - borrow;
            if s < 0 {
                s += BASE as i64;
                borrow = 1;
            } else {
                borrow = 0;
            }
            res.digits.push(s as u32);
        }
        while res.digits.len() > 1 && *res.digits.last().unwrap() == 0 {
            res.digits.pop();
        }
        res
    }
    fn add(a: &BigInt, b: &BigInt) -> BigInt {
        if a.neg == b.neg {
            let mut r = BigInt::add_abs(a, b);
            r.neg = a.neg;
            if r.is_zero() { r.neg = false; }
            r
        } else {
            let ord = a.cmp_abs(b);
            match ord {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    let mut r = BigInt::sub_abs(a, b);
                    r.neg = a.neg;
                    r
                }
                std::cmp::Ordering::Less => {
                    let mut r = BigInt::sub_abs(b, a);
                    r.neg = b.neg;
                    r
                }
            }
        }
    }
    fn sub(a: &BigInt, b: &BigInt) -> BigInt {
        let nb = BigInt { neg: !b.neg, digits: b.digits.clone() };
        let mut r = BigInt::add(a, &nb);
        if r.is_zero() { r.neg = false; }
        r
    }
    fn mul(a: &BigInt, b: &BigInt) -> BigInt {
        if a.is_zero() || b.is_zero() {
            return BigInt::zero();
        }
        let mut res = vec![0u64; a.digits.len() + b.digits.len()];
        for i in 0..a.digits.len() {
            let mut carry = 0u64;
            for j in 0..b.digits.len() {
                let cur = res[i+j] + (a.digits[i] as u64) * (b.digits[j] as u64) + carry;
                res[i+j] = cur % BASE;
                carry = cur / BASE;
            }
            let mut k = i + b.digits.len();
            while carry > 0 {
                let cur = res[k] + carry;
                res[k] = cur % BASE;
                carry = cur / BASE;
                k += 1;
            }
        }
        while res.len() > 1 && *res.last().unwrap() == 0 {
            res.pop();
        }
        BigInt {
            neg: a.neg != b.neg,
            digits: res.into_iter().map(|x| x as u32).collect(),
        }
    }
    fn divmod(a: &BigInt, b: &BigInt) -> Option<(BigInt, BigInt)> {
        if b.is_zero() {
            return None;
        }
        // Work with absolute values
        let a_abs = BigInt { neg: false, digits: a.digits.clone() };
        let b_abs = BigInt { neg: false, digits: b.digits.clone() };
        if a_abs.cmp_abs(&b_abs) == std::cmp::Ordering::Less {
            // quotient 0, remainder a
            let rem = a.clone();
            return Some((BigInt::zero(), rem));
        }
        // Long division base 10^9
        let mut quotient_digits: Vec<u32> = vec![0; a_abs.digits.len()];
        let mut rem = BigInt::zero();
        for i in (0..a_abs.digits.len()).rev() {
            // rem = rem * BASE + a_abs.digits[i]
            // multiply rem by BASE (shift digits)
            let mut new_rem = BigInt { neg: false, digits: vec![0; rem.digits.len()+1] };
            for j in 0..rem.digits.len() {
                new_rem.digits[j+1] = rem.digits[j];
            }
            new_rem.digits[0] = a_abs.digits[i];
            // remove leading zeros
            while new_rem.digits.len() > 1 && *new_rem.digits.last().unwrap() == 0 {
                new_rem.digits.pop();
            }
            rem = new_rem;
            // find how many times b_abs fits into rem (binary search 0..BASE-1)
            let mut lo = 0u64;
            let mut hi = BASE - 1;
            let mut q = 0u64;
            while lo <= hi {
                let mid = (lo + hi) / 2;
                let prod = BigInt::mul(&b_abs, &BigInt { neg: false, digits: vec![mid as u32] });
                match prod.cmp_abs(&rem) {
                    std::cmp::Ordering::Greater => {
                        if mid == 0 { break; }
                        hi = mid - 1;
                    }
                    _ => {
                        q = mid;
                        lo = mid + 1;
                    }
                }
            }
            quotient_digits[i] = q as u32;
            let prod = BigInt::mul(&b_abs, &BigInt { neg: false, digits: vec![q as u32] });
            rem = BigInt::sub_abs(&rem, &prod);
        }
        while quotient_digits.len() > 1 && *quotient_digits.last().unwrap() == 0 {
            quotient_digits.pop();
        }
        let mut q = BigInt { neg: false, digits: quotient_digits };
        if q.is_zero() { q.neg = false; }
        let mut r = rem;
        if r.is_zero() { r.neg = false; }
        // Adjust signs: truncated toward zero
        if a.neg != b.neg && !q.is_zero() {
            q.neg = true;
        }
        // remainder has sign of a
        if !r.is_zero() {
            r.neg = a.neg;
        }
        Some((q, r))
    }
    fn to_string(&self) -> String {
        if self.is_zero() {
            return "0".to_string();
        }
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        s.push_str(&self.digits.last().unwrap().to_string());
        for i in (0..self.digits.len()-1).rev() {
            s.push_str(&format!("{:09}", self.digits[i]));
        }
        s
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Lex: collect lines
    let mut raw_lines: Vec<String> = vec![];
    for line in input.lines() {
        let line = if let Some(pos) = line.find('#') {
            &line[..pos]
        } else {
            line
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        raw_lines.push(line.to_string());
    }

    // Parse into labels + instructions
    let mut labels: HashMap<String, usize> = HashMap::new();
    let mut instrs: Vec<Instr> = vec![];
    let mut duplicate_label = false;

    for line in &raw_lines {
        if let Some(name) = is_label_line(line) {
            if labels.contains_key(&name) {
                duplicate_label = true;
            } else {
                labels.insert(name, instrs.len());
            }
            continue;
        }
        // instruction
        let parts: Vec<&str> = line.split_whitespace().collect();
        let opcode = parts[0];
        let instr = match opcode {
            "push" => {
                if parts.len() != 2 {
                    Instr::Push("__invalid__".to_string())
                } else {
                    Instr::Push(parts[1].to_string())
                }
            }
            "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" |
            "dup" | "swap" | "over" | "drop" | "print" | "ret" | "halt" => {
                if parts.len() != 1 {
                    Instr::Push("__invalid__".to_string())
                } else {
                    match opcode {
                        "add" => Instr::Add,
                        "sub" => Instr::Sub,
                        "mul" => Instr::Mul,
                        "div" => Instr::Div,
                        "mod" => Instr::Mod,
                        "lt" => Instr::Lt,
                        "eq" => Instr::Eq,
                        "dup" => Instr::Dup,
                        "swap" => Instr::Swap,
                        "over" => Instr::Over,
                        "drop" => Instr::Drop,
                        "print" => Instr::Print,
                        "ret" => Instr::Ret,
                        "halt" => Instr::Halt,
                        _ => unreachable!(),
                    }
                }
            }
            "jmp" | "jz" | "call" => {
                if parts.len() != 2 {
                    Instr::Push("__invalid__".to_string())
                } else {
                    match opcode {
                        "jmp" => Instr::Jmp(parts[1].to_string()),
                        "jz" => Instr::Jz(parts[1].to_string()),
                        "call" => Instr::Call(parts[1].to_string()),
                        _ => unreachable!(),
                    }
                }
            }
            _ => Instr::Push("__invalid__".to_string()),
        };
        instrs.push(instr);
    }

    let mut out = io::stdout();
    let mut output = String::new();

    // Validate
    if duplicate_label {
        output.push_str("ERR duplicate label\n");
        out.write_all(output.as_bytes()).unwrap();
        return;
    }

    // Validate instructions in order
    for instr in &instrs {
        match instr {
            Instr::Push(s) => {
                if s == "__invalid__" || parse_int(s).is_none() {
                    output.push_str("ERR bad instruction\n");
                    out.write_all(output.as_bytes()).unwrap();
                    return;
                }
            }
            Instr::Jmp(l) | Instr::Jz(l) | Instr::Call(l) => {
                if !labels.contains_key(l) {
                    output.push_str("ERR unknown label\n");
                    out.write_all(output.as_bytes()).unwrap();
                    return;
                }
            }
            _ => {}
        }
    }
    // Also check that non-push, non-jump instructions weren't marked invalid
    // We used "__invalid__" push as sentinel for bad instruction. But a real push
    // with operand "__invalid__" would be caught by parse_int. Good.

    // Execute
    let mut stack: Vec<BigInt> = vec![];
    let mut call_stack: Vec<usize> = vec![];
    let mut pc: usize = 0;
    let mut steps: u64 = 0;

    macro_rules! pop {
        () => {
            match stack.pop() {
                Some(v) => v,
                None => {
                    output.push_str("ERR stack underflow\n");
                    out.write_all(output.as_bytes()).unwrap();
                    return;
                }
            }
        };
    }

    loop {
        if pc >= instrs.len() {
            break;
        }
        steps += 1;
        if steps > 100_000 {
            output.push_str("ERR step limit\n");
            out.write_all(output.as_bytes()).unwrap();
            return;
        }
        let instr = &instrs[pc];
        match instr {
            Instr::Push(s) => {
                let v = parse_int(s).unwrap();
                stack.push(v);
                pc += 1;
            }
            Instr::Add => {
                let b = pop!();
                let a = pop!();
                stack.push(BigInt::add(&a, &b));
                pc += 1;
            }
            Instr::Sub => {
                let b = pop!();
                let a = pop!();
                stack.push(BigInt::sub(&a, &b));
                pc += 1;
            }
            Instr::Mul => {
                let b = pop!();
                let a = pop!();
                stack.push(BigInt::mul(&a, &b));
                pc += 1;
            }
            Instr::Div => {
                let b = pop!();
                let a = pop!();
                match BigInt::divmod(&a, &b) {
                    Some((q, _)) => {
                        stack.push(q);
                        pc += 1;
                    }
                    None => {
                        output.push_str("ERR division by zero\n");
                        out.write_all(output.as_bytes()).unwrap();
                        return;
                    }
                }
            }
            Instr::Mod => {
                let b = pop!();
                let a = pop!();
                match BigInt::divmod(&a, &b) {
                    Some((_, r)) => {
                        stack.push(r);
                        pc += 1;
                    }
                    None => {
                        output.push_str("ERR division by zero\n");
                        out.write_all(output.as_bytes()).unwrap();
                        return;
                    }
                }
            }
            Instr::Lt => {
                let b = pop!();
                let a = pop!();
                let v = if a.cmp(&b) == std::cmp::Ordering::Less {
                    BigInt::parse("1").unwrap()
                } else {
                    BigInt::parse("0").unwrap()
                };
                stack.push(v);
                pc += 1;
            }
            Instr::Eq => {
                let b = pop!();
                let a = pop!();
                let v = if a.cmp(&b) == std::cmp::Ordering::Equal {
                    BigInt::parse("1").unwrap()
                } else {
                    BigInt::parse("0").unwrap()
                };
                stack.push(v);
                pc += 1;
            }
            Instr::Dup => {
                let a = match stack.last() {
                    Some(v) => v.clone(),
                    None => {
                        output.push_str("ERR stack underflow\n");
                        out.write_all(output.as_bytes()).unwrap();
                        return;
                    }
                };
                stack.push(a);
                pc += 1;
            }
            Instr::Swap => {
                if stack.len() < 2 {
                    output.push_str("ERR stack underflow\n");
                    out.write_all(output.as_bytes()).unwrap();
                    return;
                }
                let n = stack.len();
                stack.swap(n-1, n-2);
                pc += 1;
            }
            Instr::Over => {
                if stack.len() < 2 {
                    output.push_str("ERR stack underflow\n");
                    out.write_all(output.as_bytes()).unwrap();
                    return;
                }
                let n = stack.len();
                let v = stack[n-2].clone();
                stack.push(v);
                pc += 1;
            }
            Instr::Drop => {
                pop!();
                pc += 1;
            }
            Instr::Print => {
                let v = pop!();
                output.push_str(&v.to_string());
                output.push('\n');
                pc += 1;
            }
            Instr::Jmp(l) => {
                pc = labels[l];
            }
            Instr::Jz(l) => {
                let v = pop!();
                if v.is_zero() {
                    pc = labels[l];
                } else {
                    pc += 1;
                }
            }
            Instr::Call(l) => {
                if call_stack.len() >= 1000 {
                    output.push_str("ERR call depth\n");
                    out.write_all(output.as_bytes()).unwrap();
                    return;
                }
                call_stack.push(pc + 1);
                pc = labels[l];
            }
            Instr::Ret => {
                match call_stack.pop() {
                    Some(addr) => {
                        pc = addr;
                    }
                    None => {
                        output.push_str("ERR return without call\n");
                        out.write_all(output.as_bytes()).unwrap();
                        return;
                    }
                }
            }
            Instr::Halt => {
                break;
            }
        }
    }

    out.write_all(output.as_bytes()).unwrap();
}
