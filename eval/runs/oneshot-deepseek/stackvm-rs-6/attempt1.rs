use std::collections::HashMap;
use std::io::{self, Read, Write};

#[derive(Clone)]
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

struct Program {
    instrs: Vec<Instr>,
}

fn parse_label(s: &str) -> bool {
    let bytes = s.as_bytes();
    if bytes.is_empty() {
        return false;
    }
    let first = bytes[0];
    if !(first.is_ascii_alphabetic() || first == b'_') {
        return false;
    }
    bytes[1..]
        .iter()
        .all(|&c| c.is_ascii_alphanumeric() || c == b'_')
}

fn parse_int(s: &str) -> Option<i128> {
    let bytes = s.as_bytes();
    if bytes.is_empty() {
        return None;
    }
    let (neg, digits) = if bytes[0] == b'-' {
        (true, &bytes[1..])
    } else {
        (false, bytes)
    };
    if digits.is_empty() {
        return None;
    }
    if !digits.iter().all(|&c| c.is_ascii_digit()) {
        return None;
    }
    let mut val: i128 = 0;
    for &d in digits {
        val = val.checked_mul(10)?.checked_add((d - b'0') as i128)?;
    }
    Some(if neg { -val } else { val })
}

fn parse_program(input: &str) -> Result<Program, String> {
    // First pass: collect lines, strip comments, trim, skip empty.
    let mut raw_lines: Vec<String> = Vec::new();
    for line in input.lines() {
        let no_comment = match line.find('#') {
            Some(i) => &line[..i],
            None => line,
        };
        let trimmed = no_comment.trim();
        if trimmed.is_empty() {
            continue;
        }
        raw_lines.push(trimmed.to_string());
    }

    // First pass: find labels, and build a list of (label, index) where index
    // is the position in the "instruction stream".
    let mut labels: HashMap<String, usize> = HashMap::new();
    let mut instr_lines: Vec<(usize, String)> = Vec::new(); // (line number in raw_lines, content)
    let mut instr_count = 0usize;

    for (lineno, line) in raw_lines.iter().enumerate() {
        if let Some(stripped) = line.strip_suffix(':') {
            if parse_label(stripped) {
                if labels.contains_key(stripped) {
                    return Err("ERR duplicate label".to_string());
                }
                labels.insert(stripped.to_string(), instr_count);
                continue;
            }
            // Not a valid label definition; fall through to treat as instruction.
        }
        instr_lines.push((lineno, line.clone()));
        instr_count += 1;
    }

    // Second pass: parse instructions.
    let mut instrs: Vec<Instr> = Vec::with_capacity(instr_lines.len());
    for (_, line) in &instr_lines {
        let parts: Vec<&str> = line.split_whitespace().collect();
        let opcode = parts[0];
        let operand_count = parts.len() - 1;
        let instr = match opcode {
            "push" => {
                if operand_count != 1 {
                    return Err("ERR bad instruction".to_string());
                }
                match parse_int(parts[1]) {
                    Some(n) => Instr::Push(n),
                    None => return Err("ERR bad instruction".to_string()),
                }
            }
            "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over"
            | "drop" | "print" | "ret" | "halt" => {
                if operand_count != 0 {
                    return Err("ERR bad instruction".to_string());
                }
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
            "jmp" | "jz" | "call" => {
                if operand_count != 1 {
                    return Err("ERR bad instruction".to_string());
                }
                let target = match labels.get(parts[1]) {
                    Some(&t) => t,
                    None => return Err("ERR unknown label".to_string()),
                };
                match opcode {
                    "jmp" => Instr::Jmp(target),
                    "jz" => Instr::Jz(target),
                    "call" => Instr::Call(target),
                    _ => unreachable!(),
                }
            }
            _ => return Err("ERR bad instruction".to_string()),
        };
        instrs.push(instr);
    }

    Ok(Program { instrs })
}

enum RunError {
    StackUnderflow,
    DivisionByZero,
    ReturnWithoutCall,
    CallDepth,
    StepLimit,
}

impl RunError {
    fn msg(&self) -> &'static str {
        match self {
            RunError::StackUnderflow => "ERR stack underflow",
            RunError::DivisionByZero => "ERR division by zero",
            RunError::ReturnWithoutCall => "ERR return without call",
            RunError::CallDepth => "ERR call depth",
            RunError::StepLimit => "ERR step limit",
        }
    }
}

fn run(program: &Program, out: &mut impl Write) -> Result<(), RunError> {
    let mut stack: Vec<i128> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc: usize = 0;
    let mut steps: u64 = 0;

    loop {
        if pc >= program.instrs.len() {
            return Ok(());
        }
        steps += 1;
        if steps > 100_000 {
            return Err(RunError::StepLimit);
        }
        let instr = &program.instrs[pc];
        match instr {
            Instr::Push(n) => stack.push(*n),
            Instr::Add => {
                if stack.len() < 2 {
                    return Err(RunError::StackUnderflow);
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.wrapping_add(b));
            }
            Instr::Sub => {
                if stack.len() < 2 {
                    return Err(RunError::StackUnderflow);
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.wrapping_sub(b));
            }
            Instr::Mul => {
                if stack.len() < 2 {
                    return Err(RunError::StackUnderflow);
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.wrapping_mul(b));
            }
            Instr::Div => {
                if stack.len() < 2 {
                    return Err(RunError::StackUnderflow);
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 {
                    return Err(RunError::DivisionByZero);
                }
                stack.push(a.wrapping_div(b));
            }
            Instr::Mod => {
                if stack.len() < 2 {
                    return Err(RunError::StackUnderflow);
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 {
                    return Err(RunError::DivisionByZero);
                }
                stack.push(a.wrapping_rem(b));
            }
            Instr::Lt => {
                if stack.len() < 2 {
                    return Err(RunError::StackUnderflow);
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a < b { 1 } else { 0 });
            }
            Instr::Eq => {
                if stack.len() < 2 {
                    return Err(RunError::StackUnderflow);
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a == b { 1 } else { 0 });
            }
            Instr::Dup => {
                if stack.is_empty() {
                    return Err(RunError::StackUnderflow);
                }
                let a = *stack.last().unwrap();
                stack.push(a);
            }
            Instr::Swap => {
                if stack.len() < 2 {
                    return Err(RunError::StackUnderflow);
                }
                let n = stack.len();
                stack.swap(n - 1, n - 2);
            }
            Instr::Over => {
                if stack.len() < 2 {
                    return Err(RunError::StackUnderflow);
                }
                let a = stack[stack.len() - 2];
                stack.push(a);
            }
            Instr::Drop => {
                if stack.is_empty() {
                    return Err(RunError::StackUnderflow);
                }
                stack.pop();
            }
            Instr::Print => {
                if stack.is_empty() {
                    return Err(RunError::StackUnderflow);
                }
                let v = stack.pop().unwrap();
                writeln!(out, "{}", v).map_err(|_| RunError::StackUnderflow)?;
            }
            Instr::Jmp(target) => {
                pc = *target;
                continue;
            }
            Instr::Jz(target) => {
                if stack.is_empty() {
                    return Err(RunError::StackUnderflow);
                }
                let v = stack.pop().unwrap();
                if v == 0 {
                    pc = *target;
                    continue;
                }
            }
            Instr::Call(target) => {
                if call_stack.len() >= 1000 {
                    return Err(RunError::CallDepth);
                }
                call_stack.push(pc + 1);
                pc = *target;
                continue;
            }
            Instr::Ret => {
                match call_stack.pop() {
                    Some(ret) => {
                        pc = ret;
                        continue;
                    }
                    None => return Err(RunError::ReturnWithoutCall),
                }
            }
            Instr::Halt => return Ok(()),
        }
        pc += 1;
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = stdout.lock();

    let program = match parse_program(&input) {
        Ok(p) => p,
        Err(e) => {
            writeln!(out, "{}", e).unwrap();
            return;
        }
    };

    match run(&program, &mut out) {
        Ok(()) => {}
        Err(e) => {
            writeln!(out, "{}", e.msg()).unwrap();
        }
    }
}
