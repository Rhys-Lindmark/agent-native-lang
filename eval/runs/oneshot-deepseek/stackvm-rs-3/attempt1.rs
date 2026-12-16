use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut out = String::new();

    // Parse lines into raw entries: either Label(name) or Instr(opcode, operands)
    enum Raw {
        Label(String),
        Instr(String, Vec<String>),
    }

    let mut raws: Vec<Raw> = Vec::new();
    for line in input.lines() {
        // strip comment
        let line = match line.find('#') {
            Some(i) => &line[..i],
            None => line,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        // Check label: name:  (name = letter or underscore, then letters/digits/underscores)
        if let Some(colon) = line.find(':') {
            // must be exactly "name:" with nothing after (after trim, but colon may not be last?)
            // Task: "A line `name:` ... defines a label". So format is name followed by colon, nothing else.
            let (name_part, rest) = line.split_at(colon);
            let rest_after = rest[1..].trim();
            if rest_after.is_empty() && is_label_name(name_part) {
                raws.push(Raw::Label(name_part.to_string()));
                continue;
            }
            // otherwise fall through to instruction parsing (e.g. "push 1" contains no colon, but if colon present and not label form, treat as instruction -> probably bad)
        }
        // instruction: split by whitespace
        let mut parts = line.split_whitespace();
        let opcode = parts.next().unwrap().to_string();
        let operands: Vec<String> = parts.map(|s| s.to_string()).collect();
        raws.push(Raw::Instr(opcode, operands));
    }

    // Build instruction list: each instruction has opcode, operands, and label attached (label points to next instruction index)
    struct Instr {
        opcode: String,
        operands: Vec<String>,
    }

    let mut labels: Vec<(String, usize)> = Vec::new(); // label name -> instruction index
    let mut instrs: Vec<Instr> = Vec::new();
    let mut pending_labels: Vec<String> = Vec::new();

    for raw in raws {
        match raw {
            Raw::Label(name) => {
                pending_labels.push(name);
            }
            Raw::Instr(opcode, operands) => {
                let idx = instrs.len();
                for l in pending_labels.drain(..) {
                    labels.push((l, idx));
                }
                instrs.push(Instr { opcode, operands });
            }
        }
    }
    // labels at end point to instrs.len() (past end) - that's fine, but jump there means halt effectively? 
    // Actually jumping past end: execution stops after last instruction, so jumping to end is like halt.
    for l in pending_labels.drain(..) {
        labels.push((l, instrs.len()));
    }

    // Validate: duplicate labels first
    {
        let mut seen = std::collections::HashSet::new();
        let mut dup = false;
        for (name, _) in &labels {
            if !seen.insert(name.clone()) {
                dup = true;
                break;
            }
        }
        if dup {
            out.push_str("ERR duplicate label\n");
            print!("{}", out);
            return;
        }
    }

    // Validate instructions in order: bad instruction or unknown label
    // Build label map
    let mut label_map: std::collections::HashMap<String, usize> = std::collections::HashMap::new();
    for (name, idx) in &labels {
        label_map.insert(name.clone(), *idx);
    }

    for ins in &instrs {
        let op = ins.opcode.as_str();
        let ok = match op {
            "push" => {
                ins.operands.len() == 1 && parse_int(&ins.operands[0]).is_some()
            }
            "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over"
            | "drop" | "print" | "ret" | "halt" => ins.operands.is_empty(),
            "jmp" | "jz" | "call" => {
                ins.operands.len() == 1 && is_label_name(&ins.operands[0])
            }
            _ => false,
        };
        if !ok {
            out.push_str("ERR bad instruction\n");
            print!("{}", out);
            return;
        }
        if op == "jmp" || op == "jz" || op == "call" {
            if !label_map.contains_key(&ins.operands[0]) {
                out.push_str("ERR unknown label\n");
                print!("{}", out);
                return;
            }
        }
    }

    // Execution
    // Big integers: use i128? No, unbounded. Implement simple big integer using Vec<u32> base 1e9 or use string? 
    // Simpler: use i128? Task says unbounded, so need bigint. Implement minimal bigint supporting add, sub, mul, div, mod, comparison, sign.
    // Let's implement signed bigint with Vec<u32> magnitude, base 1_000_000_000, sign bool (true = negative).
    // Operations needed: add, sub, mul, div (truncated toward zero), mod (sign of a), comparison, equality, zero check, parse from decimal, print.

    #[derive(Clone, Debug)]
    struct BigInt {
        neg: bool,
        mag: Vec<u32>, // little-endian base 1e9, no trailing zeros; zero represented as empty vec
    }

    const BASE: u64 = 1_000_000_000;

    impl BigInt {
        fn zero() -> BigInt {
            BigInt { neg: false, mag: Vec::new() }
        }
        fn is_zero(&self) -> bool {
            self.mag.is_empty()
        }
        fn from_i64(v: i64) -> BigInt {
            if v == 0 {
                return BigInt::zero();
            }
            let neg = v < 0;
            let mut u = if neg { (v as i128).unsigned_abs() as u128 } else { v as u128 };
            let mut mag = Vec::new();
            while u > 0 {
                mag.push((u % BASE as u128) as u32);
                u /= BASE as u128;
            }
            BigInt { neg, mag }
        }
        fn parse(s: &str) -> Option<BigInt> {
            let (neg, digits) = if let Some(rest) = s.strip_prefix('-') {
                (true, rest)
            } else if let Some(rest) = s.strip_prefix('+') {
                (false, rest)
            } else {
                (false, s)
            };
            if digits.is_empty() {
                return None;
            }
            if !digits.chars().all(|c| c.is_ascii_digit()) {
                return None;
            }
            let mut mag: Vec<u32> = Vec::new();
            // parse in chunks of 9 from the right
            let bytes = digits.as_bytes();
            let mut i = bytes.len();
            while i > 0 {
                let start = if i >= 9 { i - 9 } else { 0 };
                let chunk = std::str::from_utf8(&bytes[start..i]).unwrap();
                let v: u32 = chunk.parse().unwrap();
                mag.push(v);
                i = start;
            }
            // remove trailing zero chunks
            while let Some(&0) = mag.last() {
                mag.pop();
            }
            if mag.is_empty() {
                return Some(BigInt::zero());
            }
            Some(BigInt { neg, mag })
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
            for &chunk in self.mag.iter().rev() {
                if first {
                    s.push_str(&chunk.to_string());
                    first = false;
                } else {
                    s.push_str(&format!("{:09}", chunk));
                }
            }
            s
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
                let av = if i < a.len() { a[i] as u64 } else { 0 };
                let bv = if i < b.len() { b[i] as u64 } else { 0 };
                let sum = av + bv + carry;
                res.push((sum % BASE) as u32);
                carry = sum / BASE;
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
                let mut diff = av - bv - borrow;
                if diff < 0 {
                    diff += BASE as i64;
                    borrow = 1;
                } else {
                    borrow = 0;
                }
                res.push(diff as u32);
            }
            while let Some(&0) = res.last() {
                res.pop();
            }
            res
        }
        fn add(a: &BigInt, b: &BigInt) -> BigInt {
            if a.neg == b.neg {
                let mag = Self::add_mag(&a.mag, &b.mag);
                let mut r = BigInt { neg: a.neg, mag };
                if r.mag.is_empty() {
                    r.neg = false;
                }
                r
            } else {
                // different signs: subtract smaller magnitude from larger
                match Self::cmp_mag(&a.mag, &b.mag) {
                    std::cmp::Ordering::Equal => BigInt::zero(),
                    std::cmp::Ordering::Greater => {
                        let mag = Self::sub_mag(&a.mag, &b.mag);
                        let mut r = BigInt { neg: a.neg, mag };
                        if r.mag.is_empty() {
                            r.neg = false;
                        }
                        r
                    }
                    std::cmp::Ordering::Less => {
                        let mag = Self::sub_mag(&b.mag, &a.mag);
                        let mut r = BigInt { neg: b.neg, mag };
                        if r.mag.is_empty() {
                            r.neg = false;
                        }
                        r
                    }
                }
            }
        }
        fn negate(a: &BigInt) -> BigInt {
            if a.is_zero() {
                BigInt::zero()
            } else {
                BigInt { neg: !a.neg, mag: a.mag.clone() }
            }
        }
        fn sub(a: &BigInt, b: &BigInt) -> BigInt {
            Self::add(a, &Self::negate(b))
        }
        fn mul(a: &BigInt, b: &BigInt) -> BigInt {
            if a.is_zero() || b.is_zero() {
                return BigInt::zero();
            }
            let mut res = vec![0u64; a.mag.len() + b.mag.len()];
            for i in 0..a.mag.len() {
                let mut carry = 0u64;
                for j in 0..b.mag.len() {
                    let cur = res[i + j] + (a.mag[i] as u64) * (b.mag[j] as u64) + carry;
                    res[i + j] = cur % BASE;
                    carry = cur / BASE;
                }
                let mut k = i + b.mag.len();
                while carry > 0 {
                    let cur = res[k] + carry;
                    res[k] = cur % BASE;
                    carry = cur / BASE;
                    k += 1;
                }
            }
            let mut mag: Vec<u32> = res.iter().map(|&x| x as u32).collect();
            while let Some(&0) = mag.last() {
                mag.pop();
            }
            if mag.is_empty() {
                return BigInt::zero();
            }
            BigInt { neg: a.neg != b.neg, mag }
        }
        fn cmp(a: &BigInt, b: &BigInt) -> std::cmp::Ordering {
            if a.neg != b.neg {
                if a.neg { std::cmp::Ordering::Less } else { std::cmp::Ordering::Greater }
            } else if a.neg {
                // both negative: reverse magnitude comparison
                Self::cmp_mag(&b.mag, &a.mag)
            } else {
                Self::cmp_mag(&a.mag, &b.mag)
            }
        }
        fn eq(a: &BigInt, b: &BigInt) -> bool {
            a.neg == b.neg && a.mag == b.mag
        }
        // divmod: returns (quotient truncated toward zero, remainder with sign of a)
        fn divmod(a: &BigInt, b: &BigInt) -> Option<(BigInt, BigInt)> {
            if b.is_zero() {
                return None;
            }
            if a.is_zero() {
                return Some((BigInt::zero(), BigInt::zero()));
            }
            // Work with magnitudes, do long division
            let (q_mag, r_mag) = Self::divmod_mag(&a.mag, &b.mag);
            let q_neg = a.neg != b.neg;
            let r_neg = a.neg;
            let mut q = BigInt { neg: q_neg, mag: q_mag };
            if q.mag.is_empty() {
                q.neg = false;
            }
            let mut r = BigInt { neg: r_neg, mag: r_mag };
            if r.mag.is_empty() {
                r.neg = false;
            }
            Some((q, r))
        }
        // divide magnitudes, return (quotient, remainder) as magnitudes
        fn divmod_mag(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
            // Simple long division using base 1e9, but with bit-by-bit? That's slow but fine for tests.
            // Better: use base 1e9 chunks and do schoolbook division. 
            // We'll implement using repeated subtraction with binary search per digit? 
            // Actually simpler: convert to base 1e9 and do long division with normalization.
            // For simplicity and correctness, implement using u128? No, magnitudes can be huge.
            // Implement schoolbook long division on base 1e9 digits.
            // We'll do: process from most significant digit, maintain remainder R (as Vec<u32>), 
            // for each digit d of a (from MS to LS): R = R * BASE + d; then find q_digit = max q such that b * q <= R.
            // q_digit in [0, BASE-1]. Since b can be large, comparing b*q with R requires multiplication.
            // We can binary search q in [0, BASE-1] using mul_mag_by_u32 and compare.
            // This is O(n * log(BASE) * m) which is acceptable.
            let b_len = b.len();
            if b_len == 1 {
                // fast path: divide by single digit
                let bv = b[0] as u64;
                let mut q = vec![0u32; a.len()];
                let mut rem = 0u64;
                for i in (0..a.len()).rev() {
                    let cur = rem * BASE + a[i] as u64;
                    q[i] = (cur / bv) as u32;
                    rem = cur % bv;
                }
                while let Some(&0) = q.last() {
                    q.pop();
                }
                let mut r = Vec::new();
                if rem > 0 {
                    r.push(rem as u32);
                }
                return (q, r);
            }
            // general case
            let mut q = vec![0u32; a.len()];
            let mut rem: Vec<u32> = Vec::new(); // remainder magnitude
            for i in (0..a.len()).rev() {
                // rem = rem * BASE + a[i]
                // shift rem left by one base digit: insert a[i] at front (since little-endian, multiply by BASE means shift up)
                rem.insert(0, a[i]);
                // remove leading zeros
                while let Some(&0) = rem.last() {
                    rem.pop();
                }
                // binary search q_digit in [0, BASE-1] such that b * q_digit <= rem
                let mut lo = 0u64;
                let mut hi = BASE - 1;
                let mut best = 0u64;
                while lo <= hi {
                    let mid = (lo + hi) / 2;
                    let prod = Self::mul_mag_by_u32(b, mid as u32);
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
                    let prod = Self::mul_mag_by_u32(b, best as u32);
                    rem = Self::sub_mag(&rem, &prod);
                }
            }
            while let Some(&0) = q.last() {
                q.pop();
            }
            (q, rem)
        }
        fn mul_mag_by_u32(a: &[u32], m: u32) -> Vec<u32> {
            if m == 0 || a.is_empty() {
                return Vec::new();
            }
            let mut res = Vec::with_capacity(a.len() + 1);
            let mut carry = 0u64;
            for &d in a {
                let cur = d as u64 * m as u64 + carry;
                res.push((cur % BASE) as u32);
                carry = cur / BASE;
            }
            while carry > 0 {
                res.push((carry % BASE) as u32);
                carry /= BASE;
            }
            while let Some(&0) = res.last() {
                res.pop();
            }
            res
        }
    }

    fn parse_int(s: &str) -> Option<BigInt> {
        BigInt::parse(s)
    }

    // Execution state
    let mut stack: Vec<BigInt> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc: usize = 0;
    let mut steps: u64 = 0;
    let step_limit: u64 = 100_000;

    loop {
        if steps >= step_limit {
            out.push_str("ERR step limit\n");
            break;
        }
        if pc >= instrs.len() {
            break; // normal termination
        }
        let ins = &instrs[pc];
        steps += 1;
        let op = ins.opcode.as_str();
        let mut next_pc = pc + 1;
        let mut error: Option<&'static str> = None;

        match op {
            "push" => {
                let v = parse_int(&ins.operands[0]).unwrap();
                stack.push(v);
            }
            "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" => {
                if stack.len() < 2 {
                    error = Some("ERR stack underflow");
                } else {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    match op {
                        "add" => stack.push(BigInt::add(&a, &b)),
                        "sub" => stack.push(BigInt::sub(&a, &b)),
                        "mul" => stack.push(BigInt::mul(&a, &b)),
                        "div" | "mod" => {
                            match BigInt::divmod(&a, &b) {
                                None => {
                                    error = Some("ERR division by zero");
                                    // push back? No, error stops. But we already popped. Fine.
                                }
                                Some((q, r)) => {
                                    if op == "div" {
                                        stack.push(q);
                                    } else {
                                        stack.push(r);
                                    }
                                }
                            }
                        }
                        "lt" => {
                            let v = if BigInt::cmp(&a, &b) == std::cmp::Ordering::Less { 1 } else { 0 };
                            stack.push(BigInt::from_i64(v));
                        }
                        "eq" => {
                            let v = if BigInt::eq(&a, &b) { 1 } else { 0 };
                            stack.push(BigInt::from_i64(v));
                        }
                        _ => unreachable!(),
                    }
                }
            }
            "dup" => {
                if stack.is_empty() {
                    error = Some("ERR stack underflow");
                } else {
                    let v = stack.last().unwrap().clone();
                    stack.push(v);
                }
            }
            "swap" => {
                if stack.len() < 2 {
                    error = Some("ERR stack underflow");
                } else {
                    let n = stack.len();
                    stack.swap(n - 1, n - 2);
                }
            }
            "over" => {
                if stack.len() < 2 {
                    error = Some("ERR stack underflow");
                } else {
                    let v = stack[stack.len() - 2].clone();
                    stack.push(v);
                }
            }
            "drop" => {
                if stack.is_empty() {
                    error = Some("ERR stack underflow");
                } else {
                    stack.pop();
                }
            }
            "print" => {
                if stack.is_empty() {
                    error = Some("ERR stack underflow");
                } else {
                    let v = stack.pop().unwrap();
                    out.push_str(&v.to_string());
                    out.push('\n');
                }
            }
            "jmp" => {
                let target = label_map[&ins.operands[0]];
                next_pc = target;
            }
            "jz" => {
                if stack.is_empty() {
                    error = Some("ERR stack underflow");
                } else {
                    let v = stack.pop().unwrap();
                    if v.is_zero() {
                        next_pc = label_map[&ins.operands[0]];
                    }
                }
            }
            "call" => {
                if call_stack.len() >= 1000 {
                    error = Some("ERR call depth");
                } else {
                    call_stack.push(pc + 1);
                    next_pc = label_map[&ins.operands[0]];
                }
            }
            "ret" => {
                if call_stack.is_empty() {
                    error = Some("ERR return without call");
                } else {
                    next_pc = call_stack.pop().unwrap();
                }
            }
            "halt" => {
                break;
            }
            _ => unreachable!(),
        }

        if let Some(e) = error {
            out.push_str(e);
            out.push('\n');
            break;
        }

        pc = next_pc;
    }

    print!("{}", out);
}

fn is_label_name(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    let mut chars = s.chars();
    let first = chars.next().unwrap();
    if !(first.is_ascii_alphabetic() || first == '_') {
        return false;
    }
    for c in chars {
        if !(c.is_ascii_alphanumeric() || c == '_') {
            return false;
        }
    }
    true
}
