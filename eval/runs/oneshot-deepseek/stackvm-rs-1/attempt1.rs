use std::collections::HashMap;
use std::io::{self, Read, Write};

#[derive(Clone, Debug)]
enum Instr {
    Push(i128),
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

fn parse_label_def(line: &str) -> Option<String> {
    // A line `name:` (name = letter or underscore, then letters, digits, underscores)
    if !line.ends_with(':') {
        return None;
    }
    let name = &line[..line.len() - 1];
    if name.is_empty() {
        return None;
    }
    let mut chars = name.chars();
    let first = chars.next().unwrap();
    if !is_ident_start(first) {
        return None;
    }
    for c in chars {
        if !is_ident_char(c) {
            return None;
        }
    }
    Some(name.to_string())
}

fn parse_int(s: &str) -> Option<i128> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    let (neg, digits) = if bytes[0] == b'-' {
        (true, &s[1..])
    } else {
        (false, s)
    };
    if digits.is_empty() {
        return None;
    }
    for c in digits.chars() {
        if !c.is_ascii_digit() {
            return None;
        }
    }
    let val: i128 = digits.parse().ok()?;
    Some(if neg { -val } else { val })
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Lexing: strip comments and whitespace, skip empty lines.
    // We collect lines as (label_defs, instructions) preserving order.
    // Labels point at "next instruction".
    let mut raw_lines: Vec<String> = Vec::new();
    for line in input.lines() {
        let line = match line.find('#') {
            Some(i) => &line[..i],
            None => line,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        raw_lines.push(line.to_string());
    }

    // Parse into items preserving order; we need to know label -> instruction index.
    // We'll build instructions and labels, where a label points to the index of the
    // next instruction that will be added.
    let mut instrs: Vec<Instr> = Vec::new();
    let mut labels: HashMap<String, usize> = HashMap::new();
    let mut duplicate_label = false;

    // Also need to know for validation: instruction index -> list of label names used.
    // We'll store label references in the Instr variants already.
    // But we must check duplicate labels first over the whole program.
    // So first pass: collect label definitions and detect duplicates.
    // Actually we need to detect duplicate labels before checking bad instructions.
    // So do a first pass collecting all label defs.

    // First pass: find duplicates.
    {
        let mut seen: HashMap<String, ()> = HashMap::new();
        for line in &raw_lines {
            if let Some(name) = parse_label_def(line) {
                if seen.contains_key(&name) {
                    duplicate_label = true;
                    break;
                }
                seen.insert(name, ());
            }
        }
    }

    if duplicate_label {
        println!("ERR duplicate label");
        return;
    }

    // Second pass: build instructions and label map.
    let mut bad_instruction = false;
    for line in &raw_lines {
        if let Some(name) = parse_label_def(line) {
            // label points at next instruction
            labels.insert(name, instrs.len());
            continue;
        }
        // parse instruction
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }
        let op = parts[0];
        let operand_count = parts.len() - 1;
        let instr = match op {
            "push" => {
                if operand_count != 1 {
                    bad_instruction = true;
                    break;
                }
                match parse_int(parts[1]) {
                    Some(n) => Instr::Push(n),
                    None => {
                        bad_instruction = true;
                        break;
                    }
                }
            }
            "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over"
            | "drop" | "print" | "ret" | "halt" => {
                if operand_count != 0 {
                    bad_instruction = true;
                    break;
                }
                match op {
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
            "jmp" | "jz" | "call" => {
                if operand_count != 1 {
                    bad_instruction = true;
                    break;
                }
                let name = parts[1].to_string();
                // Validate label name syntax? Task says operand is a label; we should
                // check it's a valid identifier? The task doesn't explicitly say to
                // validate label operand syntax, but "unknown label" if undefined.
                // We'll accept any non-space token as label name for lookup.
                match op {
                    "jmp" => Instr::Jmp(name),
                    "jz" => Instr::Jz(name),
                    "call" => Instr::Call(name),
                    _ => unreachable!(),
                }
            }
            _ => {
                bad_instruction = true;
                break;
            }
        };
        instrs.push(instr);
    }

    if bad_instruction {
        println!("ERR bad instruction");
        return;
    }

    // Check unknown labels.
    let mut unknown_label = false;
    for instr in &instrs {
        let name = match instr {
            Instr::Jmp(n) | Instr::Jz(n) | Instr::Call(n) => Some(n),
            _ => None,
        };
        if let Some(n) = name {
            if !labels.contains_key(n) {
                unknown_label = true;
                break;
            }
        }
    }
    if unknown_label {
        println!("ERR unknown label");
        return;
    }

    // Execute.
    let mut stack: Vec<i128> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc: usize = 0;
    let mut steps: u64 = 0;
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    // We must ensure output so far is printed before error. Using BufWriter and
    // flushing on error.
    let mut runtime_error: Option<&'static str> = None;

    loop {
        if pc >= instrs.len() {
            break;
        }
        steps += 1;
        if steps > 100000 {
            runtime_error = Some("ERR step limit");
            break;
        }
        let instr = instrs[pc].clone();
        let mut next_pc = pc + 1;
        match instr {
            Instr::Push(n) => stack.push(n),
            Instr::Add => {
                if stack.len() < 2 {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.wrapping_add(b));
            }
            Instr::Sub => {
                if stack.len() < 2 {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.wrapping_sub(b));
            }
            Instr::Mul => {
                if stack.len() < 2 {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.wrapping_mul(b));
            }
            Instr::Div => {
                if stack.len() < 2 {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 {
                    runtime_error = Some("ERR division by zero");
                    break;
                }
                stack.push(a.wrapping_div(b));
            }
            Instr::Mod => {
                if stack.len() < 2 {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 {
                    runtime_error = Some("ERR division by zero");
                    break;
                }
                stack.push(a.wrapping_rem(b));
            }
            Instr::Lt => {
                if stack.len() < 2 {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a < b { 1 } else { 0 });
            }
            Instr::Eq => {
                if stack.len() < 2 {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a == b { 1 } else { 0 });
            }
            Instr::Dup => {
                if stack.is_empty() {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let a = *stack.last().unwrap();
                stack.push(a);
            }
            Instr::Swap => {
                if stack.len() < 2 {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let n = stack.len();
                stack.swap(n - 1, n - 2);
            }
            Instr::Over => {
                if stack.len() < 2 {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let n = stack.len();
                let a = stack[n - 2];
                stack.push(a);
            }
            Instr::Drop => {
                if stack.is_empty() {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                stack.pop();
            }
            Instr::Print => {
                if stack.is_empty() {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let v = stack.pop().unwrap();
                writeln!(out, "{}", v).unwrap();
            }
            Instr::Jmp(name) => {
                next_pc = labels[&name];
            }
            Instr::Jz(name) => {
                if stack.is_empty() {
                    runtime_error = Some("ERR stack underflow");
                    break;
                }
                let v = stack.pop().unwrap();
                if v == 0 {
                    next_pc = labels[&name];
                }
            }
            Instr::Call(name) => {
                if call_stack.len() >= 1000 {
                    runtime_error = Some("ERR call depth");
                    break;
                }
                call_stack.push(pc + 1);
                next_pc = labels[&name];
            }
            Instr::Ret => {
                if call_stack.is_empty() {
                    runtime_error = Some("ERR return without call");
                    break;
                }
                next_pc = call_stack.pop().unwrap();
            }
            Instr::Halt => {
                break;
            }
        }
        pc = next_pc;
    }

    out.flush().unwrap();
    if let Some(err) = runtime_error {
        println!("{}", err);
    }
}
