use std::collections::HashMap;
use std::io::{self, Read};

#[derive(Debug, Clone)]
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
    Jmp(usize),
    Jz(usize),
    Call(usize),
    Ret,
    Halt,
}

#[derive(Debug, Clone)]
enum RawInstr {
    Push(String),
    Simple(&'static str),
    Jump(&'static str, String),
}

fn is_ident_start(c: char) -> bool {
    c.is_ascii_alphabetic() || c == '_'
}
fn is_ident_char(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_'
}
fn is_valid_label(s: &str) -> bool {
    let mut chars = s.chars();
    match chars.next() {
        Some(c) if is_ident_start(c) => {}
        _ => return false,
    }
    chars.all(is_ident_char)
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Parse lines: strip comments, trim, skip empty
    let mut labels: HashMap<String, usize> = HashMap::new();
    let mut raw_instrs: Vec<RawInstr> = Vec::new();
    let mut pending_labels: Vec<String> = Vec::new();

    for line in input.lines() {
        let line = match line.find('#') {
            Some(i) => &line[..i],
            None => line,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        // Check if it's a label definition: ends with ':' and the rest is a valid identifier
        if let Some(stripped) = line.strip_suffix(':') {
            let name = stripped.trim();
            if is_valid_label(name) {
                pending_labels.push(name.to_string());
                continue;
            }
        }
        // Instruction
        let parts: Vec<&str> = line.split_whitespace().collect();
        let opcode = parts[0];
        let raw = match opcode {
            "push" => {
                if parts.len() != 2 {
                    RawInstr::Simple("BAD")
                } else {
                    RawInstr::Push(parts[1].to_string())
                }
            }
            "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over"
            | "drop" | "print" | "ret" | "halt" => {
                if parts.len() != 1 {
                    RawInstr::Simple("BAD")
                } else {
                    let s: &'static str = match opcode {
                        "add" => "add",
                        "sub" => "sub",
                        "mul" => "mul",
                        "div" => "div",
                        "mod" => "mod",
                        "lt" => "lt",
                        "eq" => "eq",
                        "dup" => "dup",
                        "swap" => "swap",
                        "over" => "over",
                        "drop" => "drop",
                        "print" => "print",
                        "ret" => "ret",
                        "halt" => "halt",
                        _ => unreachable!(),
                    };
                    RawInstr::Simple(s)
                }
            }
            "jmp" | "jz" | "call" => {
                if parts.len() != 2 {
                    RawInstr::Simple("BAD")
                } else {
                    let s: &'static str = match opcode {
                        "jmp" => "jmp",
                        "jz" => "jz",
                        "call" => "call",
                        _ => unreachable!(),
                    };
                    RawInstr::Jump(s, parts[1].to_string())
                }
            }
            _ => RawInstr::Simple("BAD"),
        };
        // Attach pending labels to this instruction
        for lbl in pending_labels.drain(..) {
            if labels.contains_key(&lbl) {
                println!("ERR duplicate label");
                return;
            }
            labels.insert(lbl, raw_instrs.len());
        }
        raw_instrs.push(raw);
    }
    // Labels at end of program (point to "past end")
    for lbl in pending_labels.drain(..) {
        if labels.contains_key(&lbl) {
            println!("ERR duplicate label");
            return;
        }
        labels.insert(lbl, raw_instrs.len());
    }

    // Validate instructions in order
    let mut instrs: Vec<Instr> = Vec::with_capacity(raw_instrs.len());
    for raw in &raw_instrs {
        match raw {
            RawInstr::Push(s) => match s.parse::<i128>() {
                Ok(n) => instrs.push(Instr::Push(n)),
                Err(_) => {
                    println!("ERR bad instruction");
                    return;
                }
            },
            RawInstr::Simple(s) => {
                if *s == "BAD" {
                    println!("ERR bad instruction");
                    return;
                }
                let ins = match *s {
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
                };
                instrs.push(ins);
            }
            RawInstr::Jump(op, label) => {
                let target = match labels.get(label) {
                    Some(&t) => t,
                    None => {
                        println!("ERR unknown label");
                        return;
                    }
                };
                let ins = match *op {
                    "jmp" => Instr::Jmp(target),
                    "jz" => Instr::Jz(target),
                    "call" => Instr::Call(target),
                    _ => unreachable!(),
                };
                instrs.push(ins);
            }
        }
    }

    // Execute
    let mut stack: Vec<i128> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc: usize = 0;
    let mut steps: u64 = 0;
    let mut out = String::new();

    loop {
        if pc >= instrs.len() {
            break;
        }
        steps += 1;
        if steps > 100_000 {
            out.push_str("ERR step limit\n");
            break;
        }
        match &instrs[pc] {
            Instr::Push(n) => {
                stack.push(*n);
                pc += 1;
            }
            Instr::Add | Instr::Sub | Instr::Mul | Instr::Div | Instr::Mod | Instr::Lt
            | Instr::Eq => {
                if stack.len() < 2 {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                let r = match &instrs[pc] {
                    Instr::Add => a.wrapping_add(b),
                    Instr::Sub => a.wrapping_sub(b),
                    Instr::Mul => a.wrapping_mul(b),
                    Instr::Div => {
                        if b == 0 {
                            out.push_str("ERR division by zero\n");
                            break;
                        }
                        a.wrapping_div(b)
                    }
                    Instr::Mod => {
                        if b == 0 {
                            out.push_str("ERR division by zero\n");
                            break;
                        }
                        a.wrapping_rem(b)
                    }
                    Instr::Lt => {
                        if a < b {
                            1
                        } else {
                            0
                        }
                    }
                    Instr::Eq => {
                        if a == b {
                            1
                        } else {
                            0
                        }
                    }
                    _ => unreachable!(),
                };
                stack.push(r);
                pc += 1;
            }
            Instr::Dup => {
                if stack.is_empty() {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let top = *stack.last().unwrap();
                stack.push(top);
                pc += 1;
            }
            Instr::Swap => {
                if stack.len() < 2 {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let n = stack.len();
                stack.swap(n - 1, n - 2);
                pc += 1;
            }
            Instr::Over => {
                if stack.len() < 2 {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let n = stack.len();
                let v = stack[n - 2];
                stack.push(v);
                pc += 1;
            }
            Instr::Drop => {
                if stack.is_empty() {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                stack.pop();
                pc += 1;
            }
            Instr::Print => {
                if stack.is_empty() {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let v = stack.pop().unwrap();
                out.push_str(&format!("{}\n", v));
                pc += 1;
            }
            Instr::Jmp(t) => {
                pc = *t;
            }
            Instr::Jz(t) => {
                if stack.is_empty() {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let v = stack.pop().unwrap();
                if v == 0 {
                    pc = *t;
                } else {
                    pc += 1;
                }
            }
            Instr::Call(t) => {
                if call_stack.len() >= 1000 {
                    out.push_str("ERR call depth\n");
                    break;
                }
                call_stack.push(pc + 1);
                pc = *t;
            }
            Instr::Ret => {
                match call_stack.pop() {
                    Some(addr) => pc = addr,
                    None => {
                        out.push_str("ERR return without call\n");
                        break;
                    }
                }
            }
            Instr::Halt => {
                break;
            }
        }
    }

    print!("{}", out);
}
