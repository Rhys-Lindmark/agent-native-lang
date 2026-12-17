use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for line in input.split('\n') {
        // Handle possible trailing '\r' from CRLF line endings
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.is_empty() {
            continue;
        }

        let mut stack: Vec<(char, usize)> = Vec::new();
        let mut err: Option<usize> = None;

        for (idx, ch) in line.chars().enumerate() {
            let col = idx + 1;
            match ch {
                '(' | '[' | '{' | '<' => stack.push((ch, col)),
                ')' | ']' | '}' | '>' => {
                    let expected = match ch {
                        ')' => '(',
                        ']' => '[',
                        '}' => '{',
                        '>' => '<',
                        _ => unreachable!(),
                    };
                    match stack.pop() {
                        Some((open, _)) if open == expected => {}
                        _ => {
                            err = Some(col);
                            break;
                        }
                    }
                }
                _ => {}
            }
        }

        match err {
            Some(c) => {
                let _ = writeln!(out, "ERR {}", c);
            }
            None => {
                if let Some(&(_, c)) = stack.last() {
                    let _ = writeln!(out, "ERR {}", c);
                } else {
                    let _ = writeln!(out, "OK {}", stack_depth_max(&line));
                }
            }
        }
    }
}

fn stack_depth_max(line: &str) -> usize {
    let mut depth = 0usize;
    let mut max_depth = 0usize;
    for ch in line.chars() {
        match ch {
            '(' | '[' | '{' | '<' => {
                depth += 1;
                if depth > max_depth {
                    max_depth = depth;
                }
            }
            ')' | ']' | '}' | '>' => {
                if depth > 0 {
                    depth -= 1;
                }
            }
            _ => {}
        }
    }
    max_depth
}
