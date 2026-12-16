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

fn parse_label(line: &str) -> Option<String> {
    let s = line.trim();
    if !s.ends_with(':') {
        return None;
    }
    let name = &s[..s.len() - 1];
    if name.is_empty() {
        return None;
    }
    let mut chars = name.chars();
    let first = chars.next().unwrap();
    if !(first.is_ascii_alphabetic() || first == '_') {
        return None;
    }
    for c in chars {
        if !(c.is_ascii_alphanumeric() || c == '_') {
            return None;
        }
    }
    Some(name.to_string())
}

fn parse_int(s: &str) -> Option<i128> {
    if s.is_empty() {
        return None;
    }
    let (neg, digits) = if let Some(rest) = s.strip_prefix('-') {
        (true, rest)
    } else {
        (false, s)
    };
    if digits.is_empty() || !digits.chars().all(|c| c.is_ascii_digit()) {
        return None;
    }
    let mut val: i128 = 0;
    for c in digits.chars() {
        let d = c as i128 - '0' as i128;
        val = val.checked_mul(10)?.checked_add(d)?;
    }
    if neg {
        val = -val;
    }
    Some(val)
}

fn parse_instr(line: &str) -> Option<Instr> {
    let parts: Vec<&str> = line.split_whitespace().collect();
    if parts.is_empty() {
        return None;
    }
    let op = parts[0];
    let n = parts.len();
    match op {
        "push" => {
            if n != 2 {
                return None;
            }
            parse_int(parts[1]).map(Instr::Push)
        }
        "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over"
        | "drop" | "print" | "ret" | "halt" => {
            if n != 1 {
                return None;
            }
            Some(match op {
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
            })
        }
        "jmp" | "jz" | "call" => {
            if n != 2 {
                return None;
            }
            let name = parts[1].to_string();
            Some(match op {
                "jmp" => Instr::Jmp(name),
                "jz" => Instr::Jz(name),
                "call" => Instr::Call(name),
                _ => unreachable!(),
            })
        }
        _ => None,
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).ok();
    let stdout = io::stdout();
    let mut out = stdout.lock();

    // First pass: strip comments, trim, skip empty.
    let mut lines: Vec<String> = Vec::new();
    for raw in input.lines() {
        let no_comment = match raw.find('#') {
            Some(i) => &raw[..i],
            None => raw,
        };
        let trimmed = no_comment.trim();
        if trimmed.is_empty() {
            continue;
        }
        lines.push(trimmed.to_string());
    }

    // Second pass: extract labels and instructions.
    let mut labels: HashMap<String, usize> = HashMap::new();
    let mut instructions: Vec<Instr> = Vec::new();
    let mut label_names_in_order: Vec<String> = Vec::new();
    let mut duplicate = false;

    for line in &lines {
        if let Some(name) = parse_label(line) {
            if labels.contains_key(&name) {
                duplicate = true;
            } else {
                labels.insert(name.clone(), instructions.len());
                label_names_in_order.push(name);
            }
        } else {
            // Parse instruction; if bad, mark with a sentinel to detect later.
            // We'll store Option-like: use a separate vec for parse success.
            // Simpler: store parsed and a parallel validity flag.
            match parse_instr(line) {
                Some(ins) => instructions.push(ins),
                None => {
                    // Push a placeholder; mark invalid via separate vector.
                    instructions.push(Instr::Halt);
                    // We'll track invalid with a parallel vec.
                    // Actually easier: store validity in a parallel Vec<bool>.
                    // Let's do that.
                }
            }
        }
    }

    // Re-do properly with validity tracking.
    // Reset and rebuild.
    labels.clear();
    instructions.clear();
    label_names_in_order.clear();
    duplicate = false;
    let mut valid: Vec<bool> = Vec::new();

    for line in &lines {
        if let Some(name) = parse_label(line) {
            if labels.contains_key(&name) {
                duplicate = true;
            } else {
                labels.insert(name.clone(), instructions.len());
                label_names_in_order.push(name);
            }
        } else {
            match parse_instr(line) {
                Some(ins) => {
                    instructions.push(ins);
                    valid.push(true);
                }
                None => {
                    instructions.push(Instr::Halt);
                    valid.push(false);
                }
            }
        }
    }

    if duplicate {
        writeln!(out, "ERR duplicate label").ok();
        return;
    }

    // Scan instructions in order for bad instruction.
    for i in 0..instructions.len() {
        if !valid[i] {
            writeln!(out, "ERR bad instruction").ok();
            return;
        }
    }

    // Check unknown labels.
    for ins in &instructions {
        let name_opt = match ins {
            Instr::Jmp(n) | Instr::Jz(n) | Instr::Call(n) => Some(n),
            _ => None,
        };
        if let Some(n) = name_opt {
            if !labels.contains_key(n) {
                writeln!(out, "ERR unknown label").ok();
                return;
            }
        }
    }

    // Execution.
    let mut stack: Vec<i128> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc: usize = 0;
    let mut steps: u64 = 0;
    let n_instr = instructions.len();

    loop {
        if steps >= 100000 {
            writeln!(out, "ERR step limit").ok();
            return;
        }
        if pc >= n_instr {
            break;
        }
        steps += 1;
        let ins = instructions[pc].clone();
        pc += 1;
        match ins {
            Instr::Push(v) => stack.push(v),
            Instr::Add | Instr::Sub | Instr::Mul | Instr::Div | Instr::Mod | Instr::Lt
            | Instr::Eq => {
                if stack.len() < 2 {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                let r = match ins {
                    Instr::Add => a + b,
                    Instr::Sub => a - b,
                    Instr::Mul => a * b,
                    Instr::Div => {
                        if b == 0 {
                            writeln!(out, "ERR division by zero").ok();
                            return;
                        }
                        a / b
                    }
                    Instr::Mod => {
                        if b == 0 {
                            writeln!(out, "ERR division by zero").ok();
                            return;
                        }
                        a % b
                    }
                    Instr::Lt => {
                        if a < b { 1 } else { 0 }
                    }
                    Instr::Eq => {
                        if a == b { 1 } else { 0 }
                    }
                    _ => unreachable!(),
                };
                stack.push(r);
            }
            Instr::Dup => {
                if stack.is_empty() {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let v = *stack.last().unwrap();
                stack.push(v);
            }
            Instr::Swap => {
                if stack.len() < 2 {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let len = stack.len();
                stack.swap(len - 1, len - 2);
            }
            Instr::Over => {
                if stack.len() < 2 {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let len = stack.len();
                let v = stack[len - 2];
                stack.push(v);
            }
            Instr::Drop => {
                if stack.is_empty() {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                stack.pop();
            }
            Instr::Print => {
                if stack.is_empty() {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let v = stack.pop().unwrap();
                writeln!(out, "{}", v).ok();
            }
            Instr::Jmp(name) => {
                pc = labels[&name];
            }
            Instr::Jz(name) => {
                if stack.is_empty() {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let v = stack.pop().unwrap();
                if v == 0 {
                    pc = labels[&name];
                }
            }
            Instr::Call(name) => {
                if call_stack.len() >= 1000 {
                    writeln!(out, "ERR call depth").ok();
                    return;
                }
                call_stack.push(pc);
                pc = labels[&name];
            }
            Instr::Ret => {
                if call_stack.is_empty() {
                    writeln!(out, "ERR return without call").ok();
                    return;
                }
                pc = call_stack.pop().unwrap();
            }
            Instr::Halt => {
                break;
            }
        }
    }
}
